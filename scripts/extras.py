"""Tech stack as a neural network, contact buttons, and the loss-landscape footer."""
import math

from lib import PERI, INK2, LINE, MUTE, JADE, PAPER, Svg

LAYERS = [
    ("Data", ["Python", "NumPy", "Pandas", "OpenCV", "MySQL"]),
    ("Models", ["PyTorch", "TensorFlow", "scikit-learn", "LightGBM"]),
    ("LLM + RAG", ["Qwen3", "Ollama", "ChromaDB"]),
    ("Serving", ["FastAPI", "Flask", "Streamlit"]),
    ("Shipping", ["Docker", "Git", "Linux"]),
]


def stack():
    W, H, T = 1200, 500, 8
    s = Svg(W, H, "Tech stack drawn as a neural network. " + ". ".join(f"{n}: {', '.join(t)}" for n, t in LAYERS))
    pw, ph, xs = 158, 50, [40 + i * 240.5 for i in range(5)]
    pos = [[(x, 270 + (i - (len(t) - 1) / 2) * 78) for i in range(len(t))] for x, (_, t) in zip(xs, LAYERS)]
    s.style(f".f{{stroke-dasharray:12 300;stroke-dashoffset:12;animation-duration:{T}s;animation-iteration-count:infinite;animation-timing-function:linear}}")
    for l in range(4):
        a, b = 4 + l * 11, 13 + l * 11          # forward pass
        c, d = 52 + (3 - l) * 10, 60 + (3 - l) * 10   # backward pass
        s.style(f"@keyframes f{l}{{0%,{a}%{{stroke-dashoffset:12}}{b}%,100%{{stroke-dashoffset:-100}}}}.f{l}{{animation-name:f{l}}}"
                f"@keyframes b{l}{{0%,{c}%{{stroke-dashoffset:-100}}{d}%,100%{{stroke-dashoffset:12}}}}.b{l}{{animation-name:b{l};stroke-dashoffset:-100}}")
        for i, p in enumerate(pos[l]):
            for j, q in enumerate(pos[l + 1]):
                x1, x2 = p[0] + pw, q[0]
                e = f"M{x1} {p[1]:.0f}C{x1 + 40} {p[1]:.0f} {x2 - 40} {q[1]:.0f} {x2} {q[1]:.0f}"
                s.add(f'<path d="{e}" fill="none" stroke="#33405F" stroke-width="1.3"/>'
                      f'<path class="f f{l}" pathLength="100" d="{e}" fill="none" stroke="{JADE}" stroke-width="3"/>'
                      f'<path class="f b{l}" pathLength="100" d="{e}" fill="none" stroke="{PERI}" stroke-width="3"/>')
    for l, (name, tools) in enumerate(LAYERS):
        a, c = max(1, l * 11 + 1), 52 + (4 - l) * 10 - 1
        s.style(f"@keyframes n{l}{{0%,{a}%{{fill:{INK2};stroke:#3B4870}}{a + 2}%{{fill:#1C5A4A;stroke:{JADE}}}{a + 11}%,{c}%{{fill:{INK2};stroke:#3B4870}}{c + 2}%{{fill:#343E80;stroke:{PERI}}}{min(c + 9, 100)}%{{fill:{INK2};stroke:#3B4870}}}}.n{l}{{animation:n{l} {T}s infinite}}")
        s.add(s.text(xs[l] + pw / 2, 46, name, 24, "d", 600, fill=MUTE, anchor="middle"))
        for (x, y), t in zip(pos[l], tools):
            s.add(f'<rect class="n{l}" x="{x}" y="{y - ph / 2}" width="{pw}" height="{ph}" rx="25" fill="{INK2}" stroke="#3B4870" stroke-width="2.5"/>',
                  s.text(x + pw / 2, y + 6, t, 18, weight=700, anchor="middle"))
    s.save("stack.svg")


def button(name, label, icon):
    s = Svg(260, 64, label, radius=14, bg=INK2)
    s.style("@keyframes o{to{stroke-dashoffset:-100}}.o{stroke-dasharray:18 82;animation:o 4s linear infinite}")
    s.add(f'<rect x="2" y="2" width="256" height="60" rx="12" fill="none" stroke="#33405F" stroke-width="2.5"/>'
          f'<rect class="o" pathLength="100" x="2" y="2" width="256" height="60" rx="12" fill="none" stroke="{JADE}" stroke-width="2.5"/>'
          f'<g transform="translate(40 32)" fill="none" stroke="{PAPER}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">{icon}</g>',
          s.text(74, 40, label, 24, "d", 600))
    s.save(name)


def footer():
    W, H = 1200, 240
    s = Svg(W, H, "Open to AI and ML engineering internships and junior roles")

    def f(x):
        u = x / W
        return 70 + 92 * math.exp(-((u - .80) / .11) ** 2) + 62 * math.exp(-((u - .40) / .07) ** 2) + 40 * u - 16 * math.cos(u * 21) * math.exp(-((u - .6) / .16) ** 2)

    pts = [(x, f(x)) for x in range(0, W + 1, 8)]
    d = "M" + "L".join(f"{x} {y:.1f}" for x, y in pts)
    s.defs.append(f'<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{PERI}" stop-opacity=".35"/><stop offset="1" stop-color="{PERI}" stop-opacity="0"/></linearGradient>')
    s.add(f'<path d="{d}V{H}H0Z" fill="url(#a)"/><path d="{d}" fill="none" stroke="{PERI}" stroke-width="3"/>')
    # gradient descent with momentum over the drawn curve
    x, v, path = 60.0, 7.0, []
    for i in range(1500):
        g = (f(x + 1) - f(x - 1)) / 2
        v = v * 0.994 + g * .075
        x += v
        if x < 20 or x > W - 20:
            v = -v
        if i % 10 == 0:
            path.append((x, f(x) - 12))
    n = len(path) - 1
    kf = "".join(f"{80 * i / n:.1f}%{{transform:translate({p[0]:.0f}px,{p[1]:.1f}px)}}" for i, p in enumerate(path))
    s.style(f"@keyframes gd{{{kf}100%{{transform:translate({path[-1][0]:.0f}px,{path[-1][1]:.1f}px)}}}}.gd{{animation:gd 14s linear infinite}}")
    s.add(f'<g class="gd" transform="translate({path[-1][0]:.0f} {path[-1][1]:.1f})"><circle r="19" fill="{JADE}" opacity=".25"/><circle r="10.5" fill="{JADE}"/></g>')
    s.add(s.text(40, 44, "Still descending.", 30, "d", 700))
    s.add(s.text(40, 214, "Open to AI / ML engineering internships and junior roles", 20, fill=PAPER))
    s.save("footer.svg")
    print("ball settles at x =", round(path[-1][0]))


if __name__ == "__main__":
    stack()
    button("btn-linkedin.svg", "LinkedIn", '<rect x="-15" y="-15" width="30" height="30" rx="5"/><path d="M-7 -1V8M-7 -7V-6.8M0 8V-1M0 3C0 -3 8 -3 8 3V8"/>')
    button("btn-medium.svg", "Medium", '<circle cx="-7" r="9"/><ellipse cx="8" rx="4" ry="9"/><path d="M17 -8V8"/>')
    button("btn-email.svg", "Email", '<rect x="-16" y="-12" width="32" height="24" rx="4"/><path d="M-15 -9L0 3L15 -9"/>')
    footer()
