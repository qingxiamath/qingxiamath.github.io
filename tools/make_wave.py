"""Home-page figure: a Gaussian beam passing through a kite-shaped lens.

The time-harmonic transmission problem

    (Delta + k0^2) u = 0 outside the lens,   (Delta + k1^2) u = 0 inside,   k1 = n k0,
    u and du/dn continuous across the lens boundary,   u - u_inc outgoing,

is solved with wave_solver.py. The physical field is Re(u(x) e^{-i omega t}). It repeats with
period 2 pi / omega, so the page animates it by advancing the phase; nothing is recomputed.

Scene, lengths in wavelengths outside the lens (k0 = 2 pi):
  frame      12 x 9, centred at the origin
  lens       the Colton-Kress kite (cos t + 0.65 cos 2t - 0.65, 1.5 sin t), scaled by 1.15 and
             centred at (-1.6, 0): about 2.9 x 3.5; refractive index n = 1.6
  incident   a Gaussian beam travelling in +x and focused at the lens centre (see beam() in
             wave_solver.py, theta0 = 0.16): amplitude 1 at the focus, 1/e half-width 2.0 there,
             2.1 and 2.3 at the left and right edges of the frame

Writes, relative to the repository root:
  images/wave-light.webp, wave-dark.webp   the still image, light and dark (960 x 720)
  images/wave-re.webp, wave-im.webp        Re u and Im u for the animation (512 x 384, 8 bits,
                                           lossless), scaled by amp
  _includes/wave-lens.svg                  the lens outline drawn over the image
  _data/wavefield.yml                      amp, read by _layouts/home.html

Usage: python tools/make_wave.py [--preview DIR]   (about 15 s; numpy, scipy, matplotlib, pillow)
--preview also writes DIR/phases.png: four phases of the animation, light and dark, rendered
from the textures exactly as the browser does.

If you change the scene, update the caption in _pages/about.md. If you change the colours,
change SCHEMES in assets/js/wavefield.js too.
"""
import sys, time
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from wave_solver import kite, solve, residual, field, beam

ROOT = HERE.parent
preview = Path(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else None

# ---- scene ----------------------------------------------------------------------------------
k0 = 2 * np.pi                      # wavelength 1 outside the lens
W, H = 12.0, 9.0                    # frame
NIDX, C = 1.6, -1.6                 # refractive index, lens centre
lens = kite(1.15, 0.0, C)
inc = beam(k0, 0.0, 0.16, C)        # direction 0 (travelling in +x), theta0, focus

# ---- solve and check ------------------------------------------------------------------------
S = solve(lens, k0, NIDX, N=320, delta=0.12, inc=inc)
r = residual(S, 6000)
print(f"transmission conditions: largest jump in u {r[0]:.1e}, in du/dn / k0 {r[1]:.1e}")
S2 = solve(lens, k0, NIDX, N=420, delta=0.08, inc=inc)        # other sources, other fitting points
q = np.random.default_rng(0).uniform(-W / 2, W / 2, 4000) + 1j * np.random.default_rng(1).uniform(-H / 2, H / 2, 4000)
u1, _ = field(S, q); u2, _ = field(S2, q)
print(f"a second discretisation agrees to {np.abs(u1 - u2).max():.1e}")


def grid(nx, ny):
    """Pixel centres of an nx x ny image covering the frame, top row first."""
    x = -W / 2 + (np.arange(nx) + 0.5) * W / nx
    y = H / 2 - (np.arange(ny) + 0.5) * H / ny
    return x[None, :] + 1j * y[:, None]


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def fade(nx, ny, mx=0.10, my=0.12):
    """Soft edges: the field fades out over the outer 10% (sides) and 12% (top, bottom)."""
    u = (np.arange(nx) + 0.5) / nx; v = (np.arange(ny) + 0.5) / ny
    fx = smoothstep(0, mx, u) * smoothstep(0, mx, 1 - u)
    fy = smoothstep(0, my, v) * smoothstep(0, my, 1 - v)
    return fy[:, None] * fx[None, :]


# Colour rule, the same as the shader in assets/js/wavefield.js: t = tanh(value / SCALE) * gain,
# faded at the edges and raised to the power ex; the colour moves from bg towards pos (t > 0)
# or neg (t < 0) by |t|.
SCHEMES = {"light": dict(bg=(255, 255, 255), pos=(139, 30, 47), neg=(43, 91, 140), gain=0.9, ex=1.0),
           "dark":  dict(bg=(22, 21, 19), pos=(240, 135, 146), neg=(115, 168, 245), gain=1.0, ex=1.5)}
SCALE = 1.1


def colour(v, f, s):
    bg, pos, neg = (np.array(s[k], float) for k in ("bg", "pos", "neg"))
    t = np.tanh(v / SCALE) * s["gain"] * f
    t = (np.sign(t) * np.abs(t) ** s["ex"])[..., None]
    return np.clip(np.rint(bg + np.where(t > 0, (pos - bg) * t, (neg - bg) * (-t))), 0, 255).astype(np.uint8)


# ---- still images ---------------------------------------------------------------------------
t0 = time.time()
nx, ny = 960, 720
u, _ = field(S, grid(nx, ny))
print(f"still image {nx} x {ny}: {time.time() - t0:.0f} s, max |u| = {np.abs(u).max():.2f}")
for name, s in SCHEMES.items():
    out = ROOT / "images" / f"wave-{name}.webp"
    Image.fromarray(colour(u.real, fade(nx, ny), s)).save(out, quality=80, method=6)
    print(f"  {out.relative_to(ROOT)}  {out.stat().st_size} bytes")

# ---- textures: Re u and Im u, 8 bits each, linear in u ----------------------------------------
tx, ty = 512, 384
ut, _ = field(S, grid(tx, ty))
amp = float(np.ceil(max(np.abs(ut.real).max(), np.abs(ut.imag).max()) * 100) / 100)
for part, arr in (("re", ut.real), ("im", ut.imag)):
    g = np.clip(np.rint(127.5 + 127.5 * arr / amp), 0, 255).astype(np.uint8)
    out = ROOT / "images" / f"wave-{part}.webp"
    Image.fromarray(g, "L").save(out, lossless=True, method=6)
    back = np.asarray(Image.open(out).convert("L"), float)
    err = np.abs((back - 127.5) / 127.5 * amp - arr).max()
    print(f"  {out.relative_to(ROOT)}  {out.stat().st_size} bytes, largest 8-bit rounding error {err:.3f}")
(ROOT / "_data" / "wavefield.yml").write_text(
    "# Written by tools/make_wave.py; read by _layouts/home.html. Do not edit by hand.\n"
    "# amp: field values from -amp to amp are stored in images/wave-re.webp and wave-im.webp as 0 to 255.\n"
    f"amp: {amp}\n")
print(f"  _data/wavefield.yml  amp = {amp}")

# ---- lens outline, in the still image's pixel coordinates -----------------------------------
z = lens.z(2 * np.pi * np.arange(200) / 200)
px = (z.real + W / 2) / W * nx; py = (H / 2 - z.imag) / H * ny
d = "M" + " ".join(f"{a:.1f} {b:.1f}" for a, b in zip(px, py)) + "Z"
(ROOT / "_includes" / "wave-lens.svg").write_text(
    f'<svg class="wavefig__lens" viewBox="0 0 {nx} {ny}" aria-hidden="true" focusable="false">'
    f'<path d="{d}"/></svg>\n')
print("  _includes/wave-lens.svg")

# ---- optional preview: four phases, decoded from the textures as the browser does -----------
if preview:
    re_ = (np.asarray(Image.open(ROOT / "images" / "wave-re.webp").convert("L"), float) - 127.5) / 127.5 * amp
    im_ = (np.asarray(Image.open(ROOT / "images" / "wave-im.webp").convert("L"), float) - 127.5) / 127.5 * amp
    frames = [colour(re_ * np.cos(p) + im_ * np.sin(p), fade(tx, ty), SCHEMES[sch])
              for sch in ("light", "dark") for p in (0, np.pi / 2, np.pi, 1.5 * np.pi)]
    sheet = np.concatenate([np.concatenate(frames[:4], 1), np.concatenate(frames[4:], 1)], 0)
    preview.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet).save(preview / "phases.png")
    print(f"  {preview / 'phases.png'}")
