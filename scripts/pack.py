"""Pack PNG frames into a looping animated WebP (soft bloom, rounded corners, optional caption).
Usage: pack.py FRAMES_DIR OUT.webp FPS QUALITY [WIDTH] [CARD_NAME FONT_DIR]"""
import ast
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

src, dst, fps, q = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
width = int(sys.argv[5]) if len(sys.argv) > 5 else 0
bloom = "--no-bloom" not in sys.argv
cap = None
if len(sys.argv) > 7 and bloom:
    tree = ast.parse((Path(__file__).parent / "cards3d.py").read_text(encoding="utf-8"))
    info = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "INFO")
    fd = Path(sys.argv[7])
    cap = list(zip(info[sys.argv[6]], (("cp700.ttf", 38), ("jb400.ttf", 21.5), ("jb700.ttf", 21.5)), (346, 380, 415), ("#E9ECF2", "#A3AEC6", "#62D2B0")))
    cap = [(t, ImageFont.truetype(str(fd / f), s), y, c) for t, (f, s), y, c in cap]
out = []
for f in sorted(src.glob("*.png")):
    im = Image.open(f).convert("RGB")
    a = np.asarray(im, np.float32)
    if bloom:
        hot = Image.fromarray((a * np.clip((a.max(-1, keepdims=True) - 195) / 60, 0, 1) * .38).astype("uint8"))
        im = ImageChops.screen(im, hot.filter(ImageFilter.GaussianBlur(9)))
    if cap:
        a = np.asarray(im, np.float32)
        k = np.clip((np.arange(im.height) - 268) / 60, 0, 1)[:, None, None] * .93
        im = Image.fromarray((a * (1 - k) + np.array([16, 21, 36]) * k).astype("uint8"))
        d = ImageDraw.Draw(im)
        for t, font, y, c in cap:
            d.text((30, y), t, font=font, fill=c, anchor="ls")
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    m = Image.new("L", (im.width * 2, im.height * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, *m.size), im.width * .03, fill=255)
    im.putalpha(m.resize(im.size, Image.LANCZOS))
    out.append(im)
out[0].save(dst, save_all=True, append_images=out[1:], duration=round(1000 / fps), loop=0, quality=q, method=4, minimize_size=False)
print(dst, len(out), "frames", Path(dst).stat().st_size // 1024, "KB")
