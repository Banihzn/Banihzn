"""Tiny SVG toolkit: palette, text with embedded subset fonts, file output."""
import base64
import io
import os
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

FONT_DIR = Path(os.environ["FONT_DIR"])  # .../node_modules/@fontsource
OUT = Path(__file__).resolve().parent.parent / "assets"

# Midnight ink with two calm accents: jade and periwinkle.
INK, INK2, LINE = "#0A0D14", "#121826", "#25304A"
PERI, JADE, PAPER, MUTE = "#7F8FE6", "#62D2B0", "#E9ECF2", "#93A0B8"

FILES = {
    ("d", 700): "chakra-petch/files/chakra-petch-latin-700-normal.woff2",
    ("d", 600): "chakra-petch/files/chakra-petch-latin-600-normal.woff2",
    ("m", 400): "jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2",
    ("m", 700): "jetbrains-mono/files/jetbrains-mono-latin-700-normal.woff2",
}


def font_b64(key, chars):
    f = TTFont(FONT_DIR / FILES[key])
    opt = subset.Options()
    opt.flavor = "woff2"
    opt.layout_features = ["kern"]
    s = subset.Subsetter(opt)
    s.populate(text="".join(sorted(chars)))
    s.subset(f)
    f.flavor = "woff2"
    buf = io.BytesIO()
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def ttf_path(key, dest):
    f = TTFont(FONT_DIR / FILES[key])
    f.flavor = None
    f.save(dest)
    return str(dest)


class Svg:
    def __init__(self, w, h, title, radius=18, bg=INK):
        self.w, self.h, self.title = w, h, title
        self.css, self.defs, self.body, self.used = [], [], [], {}
        self.defs.append(f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>')
        if bg:
            self.add(f'<rect width="{w}" height="{h}" fill="{bg}"/>')

    def add(self, *parts):
        self.body.extend(parts)

    def style(self, css):
        self.css.append(css)

    def text(self, x, y, s, size=16, font="m", weight=400, fill=PAPER, anchor="start", extra=""):
        self.used.setdefault((font, weight), set()).update(s)
        return (f'<text x="{x}" y="{y}" class="{font}{weight}" font-size="{size}" fill="{fill}" '
                f'text-anchor="{anchor}" xml:space="preserve" {extra}>{escape(s)}</text>')

    def save(self, name):
        faces = []
        for (f, w), chars in self.used.items():
            faces.append(f'@font-face{{font-family:{f}{w};src:url(data:font/woff2;base64,{font_b64((f, w), chars)})}}'
                         f'.{f}{w}{{font-family:{f}{w},{"monospace" if f == "m" else "sans-serif"}}}')
        css = "".join(faces) + "".join(self.css)
        css += "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
               f'height="{self.h}" role="img" aria-label="{escape(self.title)}"><title>{escape(self.title)}</title>'
               f'<style>{css}</style><defs>{"".join(self.defs)}</defs>'
               f'<g clip-path="url(#card)">{"".join(self.body)}</g></svg>')
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
        print(f"{name:22} {len(svg) / 1024:6.0f} KB")
