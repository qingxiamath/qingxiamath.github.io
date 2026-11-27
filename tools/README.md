# tools

Scripts that make the site's computed figures. The website does not publish this folder (it is listed under `exclude:` in `_config.yml`). Run a script by hand when its figure should change, then commit what it wrote.

They need Python 3 with numpy, scipy, matplotlib and pillow. Run them from anywhere; they find the repository themselves.

| Script | What it writes |
|---|---|
| `make_wave.py` | the home-page figure: `images/wave-*.webp`, `_includes/wave-lens.svg`, `_data/wavefield.yml` |
| `wave_solver.py` | nothing; the solver behind `make_wave.py`. Run it on its own to repeat its accuracy checks |
| `make_research_figs.py` | the three schematics on the research page: `_includes/fig-*.svg` |

## The home-page figure

A Gaussian beam passes through a kite-shaped lens. This is the time-harmonic transmission problem for the Helmholtz equation:

- **Units.** The wavelength outside the lens is 1. The frame is 12 × 9.
- **Lens.** The kite of Colton and Kress, about 2.9 × 3.5, with refractive index 1.6.
- **Incident wave.** A Gaussian beam travelling to the right and focused at the centre of the lens. It is a sum of plane waves whose directions spread by θ₀ = 0.16 rad, so it solves the Helmholtz equation exactly. Its amplitude is 1 at the focus. Its 1/e half-width is 2.0 at the focus and 2.1 to 2.3 at the edges of the frame, so the beam is about four wavelengths wide.
- **Time dependence.** The field is a steady state at one frequency: the physical field is Re(u(x) e^{−iωt}). Every point oscillates with a fixed amplitude |u(x)| and the crests travel, more slowly inside the lens. The page animates exactly this by advancing the phase, so one period loops without a seam. Nothing is switched on or dies away.
- **Method.** The method of fundamental solutions. Both representations solve their Helmholtz equations exactly, so the only error is the mismatch in the conditions on the lens boundary. That mismatch is below 3 × 10⁻¹⁴, and a second, different discretisation agrees to 2 × 10⁻¹⁴. On a disk, the same code matches the exact series solution to 10⁻¹³ inside and 10⁻⁸ outside, where the truncated series is the limit.

To change the scene (shape, refractive index, beam), edit the scene section near the top of `make_wave.py` and run it; it takes about 15 seconds. `--preview DIR` also saves four frames of the animation for a quick look. Then update the caption in `_pages/about.md`. The colours are set twice, in `make_wave.py` and in `assets/js/wavefield.js`, and must match.
