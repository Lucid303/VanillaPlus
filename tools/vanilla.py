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
    if max(b) - min(b) < 20 and lum(b) >= 100: return tex("iron_block")   # light greys are iron
    best, bd = None, 1e9
    for name in _METAL_REFS:
        t = tex(name)
        if t is None: continue
        m = median_color(t)
        d = sum(abs(b[i] - m[i]) for i in range(3))
        if d < bd: best, bd = t, d
    return best if bd < 85 else None

def metal_tone(tpl, base_hex, pred=None, fallback_contrast=1.0, absolute=False):
    ref = metal_ref(base_hex)
    if ref is not None:
        return ramp_map(tpl, ref, pred)   # same ramp as the metal's block, so everything of one metal matches
    return retone(tpl, hexrgb(base_hex) if isinstance(base_hex, str) else tuple(base_hex[:3]), fallback_contrast)


def ramp_lum(tpl, ref, pred=None, normalize=False, scale0=1.0):
    """Recolour tpl with the colour ramp of ref, matching by brightness (not rank).
    normalize=True first scales the template so its median brightness equals the ref's (hue from ref, contrast from tpl).
    Brightness beyond the ref's range is extrapolated by scaling the nearest end colour."""
    refpx = sorted(((lum(p), p[:3]) for p in ref.getdata() if p[3] > 0), key=lambda q: q[0])
    sel = [p for p in tpl.getdata() if p[3] > 0 and (pred is None or pred(p))]
    if not refpx or not sel: return tpl
    ls = [q[0] for q in refpx]
    scale = scale0
    if normalize:
        tm = sorted(lum(p) for p in sel)[len(sel) // 2]
        scale = ls[len(ls) // 2] / max(1.0, tm)
    out = tpl.copy()
    for y in range(tpl.size[1]):
        for x in range(tpl.size[0]):
            p = tpl.getpixel((x, y))
            if p[3] == 0 or (pred is not None and not pred(p)): continue
            l = lum(p) * scale
            if l < ls[0]:
                c = refpx[0][1]; f = l / max(1.0, ls[0])
            elif l > ls[-1]:
                c = refpx[-1][1]; f = min(1.12, l / max(1.0, ls[-1]))
            else:
                i = bisect.bisect_left(ls, l); i = min(i, len(ls) - 1)
                if i > 0 and abs(ls[i - 1] - l) < abs(ls[i] - l): i -= 1
                c = refpx[i][1]; f = 1.0
            out.putpixel((x, y), (min(255, int(c[0] * f)), min(255, int(c[1] * f)), min(255, int(c[2] * f)), p[3]))
    return out

def _woodlike(p): return p[0] >= p[1] >= p[2] and p[0] - p[2] >= 14

def wood_tone(tpl, wood):
    """Recolour an oak-coloured template with the real planks palette of `wood`."""
    ref = tex(f"{wood}_planks")
    if ref is None or tpl is None: return None
    return ramp_lum(tpl, ref, _woodlike, True)


def gain(im, g, pred=None):
    """Multiply the brightness of (selected) pixels by g."""
    out = im.copy()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            p = im.getpixel((x, y))
            if p[3] == 0 or (pred is not None and not pred(p)): continue
            out.putpixel((x, y), (min(255, int(p[0] * g)), min(255, int(p[1] * g)), min(255, int(p[2] * g)), p[3]))
    return out

def ramp_image(colors):
    """A 1-row image holding a colour ramp, for ramp_map."""
    im = Image.new("RGBA", (len(colors), 1))
    for i, c in enumerate(colors): im.putpixel((i, 0), tuple(c[:3]) + (255,))
    return im


def iron_tone(tpl, pred=None):
    """Recolour a vanilla (dark) iron item with the light iron-block ramp, so it matches the iron doors and trapdoors."""
    ref = tex("iron_block")
    return tpl if ref is None or tpl is None else gain(ramp_map(tpl, ref, pred), 0.78, pred)


def read_asset(path):
    """Raw bytes of a file inside the Minecraft client jar (build-time only), or None."""
    if not available(): return None
    try: return _zip.read(path)
    except KeyError: return None

def read_json(path):
    b = read_asset(path)
    return json.loads(b) if b else None

def tex_full(name, folder="block"):
    """The whole texture (animated strips keep every frame), RGBA, or None."""
    b = read_asset(f"assets/minecraft/textures/{folder}/{name}.png")
    return Image.open(io.BytesIO(b)).convert("RGBA") if b else None
