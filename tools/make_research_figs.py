"""The three schematics on the research page: a boundary the grid does not fit, a boundary that
moves, and waves leaving through the infinite lattice. Writes _includes/fig-boundary.svg,
fig-moving.svg and fig-waves.svg (or into the folder given as the first argument).

Colours come from the site's CSS (classes .lt-* under .lattice), so they follow light and dark mode.
Usage: python tools/make_research_figs.py   (needs numpy)"""
import sys
from pathlib import Path
import numpy as np

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "_includes"
W, H, h = 240, 180, 20
xs, ys = np.arange(h / 2, W, h), np.arange(h / 2, H, h)
X, Y = np.meshgrid(xs, ys)
f = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")

def dots(px, py, r):
    return "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}"/>' for x, y in zip(px, py))

def fade(fid, r="62%", stop="55%"):
    return (f'<defs><radialGradient id="{fid}-g" cx="50%" cy="50%" r="{r}"><stop offset="{stop}" stop-color="#fff"/>'
            f'<stop offset="100%" stop-color="#000"/></radialGradient><mask id="{fid}"><rect width="{W}" height="{H}" fill="url(#{fid}-g)"/></mask></defs>')

grid = "".join(f"M{f(x)} 0V{H}" for x in xs) + "".join(f"M0 {f(y)}H{W}" for y in ys)
svg_open = f'<svg class="lattice" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">'

# (a) an interface between two materials --------------------------------------------
yc = lambda x: 92 + 24 * np.sin(2 * np.pi * x / 240 * 1.05 + 0.5) + 7 * np.sin(2 * np.pi * x / 240 * 2.6 + 1.4)
below = Y > yc(X)
nb = np.zeros_like(below)
for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
    S = np.roll(below, s, axis=ax); edge = np.zeros_like(below)
    if ax == 0: edge[0 if s == 1 else -1, :] = True
    else: edge[:, 0 if s == 1 else -1] = True
    nb |= (S != below) & ~edge
tx = np.linspace(-2, W + 2, 160)
curve = "M" + "L".join(f"{f(x)} {f(yc(x))}" for x in tx)
tint = curve + f"L{W + 2} {H + 2}L-2 {H + 2}Z"
a = (svg_open + fade("fa-fade") +
     f'<g mask="url(#fa-fade)"><path class="lt-domain" d="{tint}"/><path class="lt-grid" d="{grid}"/>'
     f'<g class="lt-out">{dots(X[~below & ~nb], Y[~below & ~nb], 1.5)}</g>'
     f'<g class="lt-in">{dots(X[below & ~nb], Y[below & ~nb], 1.7)}</g></g>'
     f'<path class="lt-curve" d="{curve}"/>'
     f'<g class="lt-gout">{dots(X[~below & nb], Y[~below & nb], 3.1)}</g>'
     f'<g class="lt-gin">{dots(X[below & nb], Y[below & nb], 3.3)}</g></svg>\n')
(out / "fig-boundary.svg").write_text(a, encoding="utf-8")

# (b) a boundary that moves on a fixed grid: earlier positions dashed, current one with its gamma nodes
cx, cy, R = 118.0, 92.0, 62.0
def contour(sc, rot):
    rho = lambda t: sc * (1 + 0.16 * np.cos(3 * (t - 0.4 - rot)) + 0.06 * np.cos(5 * (t - rot) + 1.0))
    return rho
def inside_of(rho, x, y):
    u, v = (x - cx) / (1.15 * R), (y - cy) / (0.95 * R)
    return np.hypot(u, v) < rho(np.arctan2(v, u))
def path_of(rho, n=200):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return "M" + "L".join(f"{f(cx + 1.15 * R * rho(q) * np.cos(q))} {f(cy + 0.95 * R * rho(q) * np.sin(q))}" for q in t) + "Z"
cur = contour(1.0, 0.0)
I = inside_of(cur, X, Y)
nb = np.zeros_like(I)
for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
    S = np.roll(I, sg, axis=ax); edge = np.zeros_like(I)
    if ax == 0: edge[0 if sg == 1 else -1, :] = True
    else: edge[:, 0 if sg == 1 else -1] = True
    nb |= (S != I) & ~edge
ghosts = "".join(f'<path class="lt-ghost" d="{path_of(contour(sc, rot))}"/>' for sc, rot in ((0.5, 0.5), (0.75, 0.25)))
b = (svg_open + fade("fb-fade") +
     f'<g mask="url(#fb-fade)"><path class="lt-grid" d="{grid}"/><g class="lt-out">{dots(X[~I & ~nb], Y[~I & ~nb], 1.5)}</g></g>'
     f'<path class="lt-domain" d="{path_of(cur)}"/>'
     f'<g class="lt-in">{dots(X[I & ~nb], Y[I & ~nb], 1.7)}</g>'
     f'{ghosts}<path class="lt-curve" d="{path_of(cur)}"/>'
     f'<g class="lt-gout">{dots(X[~I & nb], Y[~I & nb], 3.1)}</g>'
     f'<g class="lt-gin">{dots(X[I & nb], Y[I & nb], 3.3)}</g></svg>\n')
(out / "fig-moving.svg").write_text(b, encoding="utf-8")

# (c) an obstacle on the infinite lattice; outgoing wavefronts leave through the lattice, no absorbing layer
ox, oy = 74.0, 92.0
r_obs = lambda t: 21 * (1 + 0.28 * np.cos(2 * t + 0.6) + 0.1 * np.sin(3 * t))
t = np.linspace(0, 2 * np.pi, 120, endpoint=False)
front = lambda d: "M" + "L".join(f"{f(ox + (r_obs(q) + d) * np.cos(q))} {f(oy + (r_obs(q) + d) * np.sin(q))}" for q in t) + "Z"
U, V = X - ox, Y - oy
I = np.hypot(U, V) < r_obs(np.arctan2(V, U))
nb = np.zeros_like(I)
for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
    S = np.roll(I, sg, axis=ax); edge = np.zeros_like(I)
    if ax == 0: edge[0 if sg == 1 else -1, :] = True
    else: edge[:, 0 if sg == 1 else -1] = True
    nb |= (S != I) & ~edge
waves = "".join(f'<path d="{front(d)}" style="opacity:{o}"/>' for d, o in
                ((14, .6), (32, .5), (50, .42), (68, .34), (86, .27), (104, .21), (122, .16), (140, .12), (158, .08)))
c = (svg_open + fade("fc-fade", r="66%", stop="58%") +
     f'<g mask="url(#fc-fade)"><path class="lt-grid" d="{grid}"/><g class="lt-out">{dots(X[~I & ~nb], Y[~I & ~nb], 1.5)}</g>'
     f'<g class="lt-wave">{waves}</g></g>'
     f'<path class="lt-domain" d="{front(0)}"/><path class="lt-curve" d="{front(0)}"/>'
     f'<g class="lt-gout">{dots(X[~I & nb], Y[~I & nb], 3.1)}</g>'
     f'<g class="lt-gin">{dots(X[I & nb], Y[I & nb], 3.3)}</g></svg>\n')
(out / "fig-waves.svg").write_text(c, encoding="utf-8")
for n, s in (("boundary", a), ("moving", b), ("waves", c)):
    print(f"fig-{n}.svg {len(s)} bytes")
