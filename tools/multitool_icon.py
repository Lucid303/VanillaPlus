"""Double-headed multitool icon built from the vanilla axe of each tier (no Mojang pixels are stored in the repo)."""
from PIL import Image
import vanilla

TIERS = {"wooden": "wooden", "stone": "stone", "copper": "copper", "iron": "iron", "gold": "golden", "diamond": "diamond", "netherite": "netherite"}

def _is_head(p):  # the diamond axe's head is teal; everything else opaque is the handle
    return p[3] > 0 and p[1] >= p[0] + 3

def icon(tier):
    ref = vanilla.tex("diamond_axe", "item"); ax = vanilla.tex(TIERS[tier] + "_axe", "item")
    if ref is None or ax is None: return None
    mask = {(x, y) for y in range(16) for x in range(16) if _is_head(ref.getpixel((x, y)))}
    head = Image.new("RGBA", (16, 16)); handle = {}
    for y in range(16):
        for x in range(16):
            p = ax.getpixel((x, y))
            if p[3] == 0: continue
            if (x, y) in mask: head.putpixel((x, y), p)
            else: handle[(x, y)] = p
    out = Image.new("RGBA", (16, 16))
    def paste(img, dx, dy):
        for y in range(16):
            for x in range(16):
                q = img.getpixel((x, y)); nx, ny = x + dx, y + dy
                if q[3] and 0 <= nx < 16 and 0 <= ny < 16: out.putpixel((nx, ny), q)
    paste(head.transpose(Image.FLIP_LEFT_RIGHT), -1, 2)    # left blade
    paste(head, 2, -1)                                      # right blade
    # a stout two-pixel handle running bottom-left to upper-right, over both blades
    stick = vanilla.tex("wooden_axe", "item"); light, dark = (122, 84, 48, 255), (77, 51, 32, 255)
    if stick is not None:
        hs = sorted({stick.getpixel((x, y)) for y in range(15, 8, -1) for x in range(2, 8) if stick.getpixel((x, y))[3]}, key=lambda c: sum(c[:3]))
        if len(hs) >= 2: dark, light = hs[0], hs[-1]
    for k in range(11):
        x, y = 2 + k, 14 - k
        out.putpixel((x, y), light)
        if x + 1 < 16: out.putpixel((x + 1, y), dark)
        if k and x + 1 < 16: out.putpixel((x, y + 1), dark) if out.getpixel((x, y + 1))[3] == 0 else None
    return out
