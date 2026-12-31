"""Crisp type over the rendered sculpture: role, one line about the work and the live camera angle.
Usage: hero_text.py FRAMES_DIR OUT_DIR FONT_TTF_DIR"""
import math
import sys
from pathlib import Path

NF, HOLD = 108, .50


def orbit(f):
    """0..1 around the sculpture; the loop starts and ends inside the hold, so frame 0 is already the portrait."""
    u = min(1, max(0, (f / NF - HOLD / 2) / (1 - HOLD)))
    return u ** 3 * (u * (u * 6 - 15) + 10)


if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont
    src, out, fd = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    big, mono, small = (ImageFont.truetype(str(fd / n), s) for n, s in (("cp600.ttf", 31), ("jb400.ttf", 19), ("jb400.ttf", 17)))
    for p in sorted(src.glob("*.png")):
        f = int(p.stem)
        u = orbit(f)
        im = Image.open(p).convert("RGB")
        ly = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ly)
        deg = u * 360
        off = min(deg, 360 - deg)
        k = max(0, 1 - off / 9)
        k = k * k * (3 - 2 * k)                      # type is there only while the picture is together
        A = lambda h, a=1: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (int(255 * a),)
        d.text((60, 424), "AI Engineering student", font=big, fill=A("#E9ECF2", k), anchor="ls")
        d.text((61, 462), "Local LLMs, RAG systems and applied ML", font=mono, fill=A("#93A0B8", k), anchor="ls")
        d.text((61, 488), "that runs on real hardware", font=mono, fill=A("#93A0B8", k), anchor="ls")
        if int(f / NF * 16) % 2 == 0:
            d.rectangle((364, 473, 373, 492), fill=A("#62D2B0", k))
        # little compass: where the camera is
        cx, cy, r = 74, 523, 11
        d.rounded_rectangle((55, 505, 207, 541), 18, fill=(10, 13, 20, int(200 * (1 - k))))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=A("#93A0B8"), width=2)
        a = math.radians(deg - 90)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=A("#62D2B0"))
        d.text((98, 529), f"camera {int(round(deg)) % 360:>3}°", font=small, fill=A("#93A0B8"), anchor="ls")
        im.paste(ly, (0, 0), ly)
        im.save(out / p.name)
