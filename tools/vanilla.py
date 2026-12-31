"""Access to vanilla Minecraft textures at build time, used only as a *structural template*: the generators recolour them
(keeping vanilla's pixel patterns and contrast) so the mod's blocks match vanilla's art style.  Nothing from the Minecraft
jar is stored in the repo.  If the jar can't be found or downloaded, tex() returns None and generators fall back to their own drawing."""
import glob, io, json, os, urllib.request, zipfile
from PIL import Image

_zip = None
_cache = {}

def _find_jar():
    cands = glob.glob(os.path.expanduser("~/.gradle/caches/neoformruntime/artifacts/minecraft_*_client.jar")) + \
            glob.glob(os.path.expanduser("~/.cache/vanillaplus/client.jar")) + \
            glob.glob("/root/.gradle/caches/neoformruntime/artifacts/minecraft_*_client.jar")
    if cands: return cands[0]
    try:  # download the official client jar from Mojang (works on GitHub Actions)
        ver = "26.3"
        try:
            for line in open(os.path.join(os.path.dirname(__file__), "..", "gradle.properties")):
                if line.startswith("minecraft_version="): ver = line.split("=", 1)[1].strip()
        except OSError: pass
        get = lambda u: urllib.request.urlopen(u, timeout=60).read()
        manifest = json.loads(get("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
        url = next(v["url"] for v in manifest["versions"] if v["id"] == ver)
        client = json.loads(get(url))["downloads"]["client"]["url"]
        path = os.path.expanduser("~/.cache/vanillaplus/client.jar")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(get(client))
        return path
    except Exception as e:
        print("vanilla.py: could not get the Minecraft jar:", e)
        return None

def available():
    global _zip
    if _zip is None:
        jar = _find_jar()
        _zip = zipfile.ZipFile(jar) if jar else False
    return bool(_zip)

def tex(name, folder="block"):
    """First 16x16 frame of vanilla texture <name>, RGBA, or None."""
    key = (folder, name)
    if key in _cache: return _cache[key]
    im = None
    if available():
        try:
            im = Image.open(io.BytesIO(_zip.read(f"assets/minecraft/textures/{folder}/{name}.png"))).convert("RGBA").crop((0, 0, 16, 16))
        except KeyError:
            im = None
    _cache[key] = im
    return im

def lum(c): return .299 * c[0] + .587 * c[1] + .114 * c[2]

def median_lum(im):
    ls = sorted(lum(p) for p in im.getdata() if p[3] > 0)
    return ls[len(ls) // 2] if ls else 128.0

def retone(tpl, mid, contrast=1.0):
    """Recolour template tpl so its median colour becomes `mid` (r,g,b), keeping every pixel's brightness relative to the median.
    Very bright targets get their contrast squeezed so highlights don't clip."""
    med = max(1.0, median_lum(tpl))
    ratios = [lum(p) / med for p in tpl.getdata() if p[3] > 0] or [1.0]
    rmax, rmin = max(ratios), min(ratios)
    k = contrast
    top = max(mid[:3])
    if top > 205:  # very bright targets: darken the midpoint a little so highlights have room instead of flattening everything
        mid = tuple(c * 205.0 / top for c in mid[:3]); top = 205.0
    if top * rmax > 255 and rmax > 1: k = min(k, max(0.35, (255.0 / top - 1.0) / (rmax - 1.0)))
    out = Image.new("RGBA", tpl.size)
    for y in range(tpl.size[1]):
        for x in range(tpl.size[0]):
            p = tpl.getpixel((x, y))
            if p[3] == 0: out.putpixel((x, y), p); continue
            f = 1.0 + (lum(p) / med - 1.0) * k
            out.putpixel((x, y), (min(255, max(0, int(mid[0] * f))), min(255, max(0, int(mid[1] * f))), min(255, max(0, int(mid[2] * f))), p[3]))
    return out

def diff_mask(a, b, thresh=18):
    """Set of (x,y) where textures a and b differ noticeably (used to lift moss / crack patterns out of vanilla)."""
    return {(x, y) for y in range(16) for x in range(16)
            if sum(abs(a.getpixel((x, y))[i] - b.getpixel((x, y))[i]) for i in range(3)) > thresh}

def shifted(mask, dx, dy): return {((x + dx) % 16, (y + dy) % 16) for x, y in mask}

def median_color(im):
    px = sorted((p for p in im.getdata() if p[3] > 0), key=lum)
    return px[len(px) // 2][:3] if px else (128, 128, 128)

def tint(tpl, src, dst):
    """Multiply every pixel by dst/src per channel: moves a template's overall colour from src to dst, keeping detail."""
    out = Image.new("RGBA", tpl.size)
    f = [dst[i] / max(1.0, src[i]) for i in range(3)]
    for y in range(tpl.size[1]):
        for x in range(tpl.size[0]):
            p = tpl.getpixel((x, y))
            out.putpixel((x, y), (min(255, int(p[0] * f[0])), min(255, int(p[1] * f[1])), min(255, int(p[2] * f[2])), p[3]))
    return out

def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

import bisect

def ramp_map(tpl, ref, pred=None):
    """Recolour tpl using the colour ramp of vanilla texture ref: each pixel gets the ref colour at the same brightness rank.
    This keeps vanilla's hue shifts (e.g. orange shadows -> pale yellow highlights on gold). pred(pixel) limits which pixels change."""
    refpx = sorted((p[:3] for p in ref.getdata() if p[3] > 0), key=lum)
    sel = [p for p in tpl.getdata() if p[3] > 0 and (pred is None or pred(p))]
    if not refpx or not sel: return tpl
    tl = sorted(lum(p) for p in sel)
    out = tpl.copy(); n = len(tl)
    for y in range(tpl.size[1]):
        for x in range(tpl.size[0]):
            p = tpl.getpixel((x, y))
            if p[3] == 0 or (pred is not None and not pred(p)): continue
            l = lum(p)
            rank = (bisect.bisect_left(tl, l) + bisect.bisect_right(tl, l)) / 2.0 / n
            c = refpx[min(len(refpx) - 1, int(rank * len(refpx)))]
            out.putpixel((x, y), (c[0], c[1], c[2], p[3]))
    return out

_METAL_REFS = ("iron_block", "gold_block", "copper_block", "netherite_block")

def metal_ref(base_hex):
    """The vanilla metal block whose colour is closest to base_hex, or None if none is close."""
    b = hexrgb(base_hex) if isinstance(base_hex, str) else tuple(base_hex[:3])
    best, bd = None, 1e9
    for name in _METAL_REFS:
        t = tex(name)
        if t is None: continue
        m = median_color(t)
        d = sum(abs(b[i] - m[i]) for i in range(3))
        if d < bd: best, bd = t, d
    return best if bd < 140 else None

def metal_tone(tpl, base_hex, pred=None, fallback_contrast=1.0):
    ref = metal_ref(base_hex)
    if ref is not None: return ramp_map(tpl, ref, pred)
    return retone(tpl, hexrgb(base_hex) if isinstance(base_hex, str) else tuple(base_hex[:3]), fallback_contrast)
