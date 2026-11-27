"""Time-harmonic transmission problem for a penetrable obstacle D:

    (Delta + k0^2) u = 0 outside D,   (Delta + k1^2) u = 0 inside D,   k1 = n k0,
    u and du/dn continuous across the boundary of D,   u - u_inc outgoing.

Method of fundamental solutions: outside D, u = u_inc + sum_j a_j H0(k0 |x - y_j|) with sources
y_j inside D; inside D, u = sum_j b_j H0(k1 |x - z_j|) with sources z_j outside D. Both sets lie on
the boundary curve pushed off by a complex shift of its parameter, z(t +- i delta). The
coefficients fit the two transmission conditions at boundary points by least squares.

Every representation solves its Helmholtz equation exactly, so the error is the mismatch left in
the transmission conditions, which residual() measures between the fitting points.

Run this file on its own to repeat the checks: the Gaussian beam solves the Helmholtz equation,
and the solver reproduces the exact series solution for a disk.
"""
import numpy as np
from scipy.special import j0, y0, j1, y1, jv, jvp, hankel1, h1vp
from matplotlib.path import Path


def H0(x): return j0(x) + 1j * y0(x)
def H1(x): return j1(x) + 1j * y1(x)


# ---------------------------------------------------------------------------------------------
# Boundary curves. Points of the plane are complex numbers; z and dz accept complex t.

class Curve:
    """Closed analytic curve z(t), 0 <= t < 2 pi, counterclockwise."""
    def __init__(self, z, dz): self.z, self.dz = z, dz

    def polygon(self, n=4000):
        w = self.z(2 * np.pi * np.arange(n) / n)
        return Path(np.c_[w.real, w.imag])


def kite(scale=1.0, rot=0.0, c=0j):
    """The kite of Colton and Kress, (cos t + 0.65 cos 2t - 0.65, 1.5 sin t)."""
    w = scale * np.exp(1j * rot)
    return Curve(lambda t: c + w * ((np.cos(t) + 0.65 * np.cos(2 * t) - 0.65) + 1.5j * np.sin(t)),
                 lambda t: w * ((-np.sin(t) - 1.3 * np.sin(2 * t)) + 1.5j * np.cos(t)))


def radial(r0, terms, rot=0.0, c=0j):
    """Star-shaped curve r(t) = r0 (1 + sum a cos(m t + p)), terms = [(m, a, p), ...]."""
    r = lambda t: r0 * (1 + sum(a * np.cos(m * t + p) for m, a, p in terms))
    dr = lambda t: r0 * sum(-a * m * np.sin(m * t + p) for m, a, p in terms)
    e = lambda t: np.exp(1j * (t + rot))
    return Curve(lambda t: c + r(t) * e(t), lambda t: (dr(t) + 1j * r(t)) * e(t))


def ellipse(a, b, rot=0.0, c=0j):
    w = np.exp(1j * rot)
    return Curve(lambda t: c + w * (a * np.cos(t) + 1j * b * np.sin(t)),
                 lambda t: w * (-a * np.sin(t) + 1j * b * np.cos(t)))


# ---------------------------------------------------------------------------------------------
# Incident fields: functions of the points x returning (u, du/dx, du/dy).

def plane(k0, d):
    """Plane wave exp(i k0 d.x); d is a unit complex number giving the direction."""
    def f(x):
        v = np.exp(1j * k0 * np.real(np.conj(d) * x))
        return v, 1j * k0 * d.real * v, 1j * k0 * d.imag * v
    return f


def beam(k0, alpha, theta0, xf=0j, n=161):
    """Gaussian beam travelling in direction alpha, focused at xf, amplitude 1 there.

    A sum of plane waves exp(i k0 d(alpha + theta).(x - xf)) with weights exp(-(theta/theta0)^2),
    |theta| <= 3.2 theta0, so it solves the Helmholtz equation exactly. Its 1/e half-width at the
    focus is about 2 / (k0 theta0)."""
    th = np.linspace(-3.2 * theta0, 3.2 * theta0, n)
    w = np.exp(-(th / theta0) ** 2); w /= w.sum()
    dirs = np.exp(1j * (alpha + th))
    def f(x):
        x = np.asarray(x)
        v = np.zeros(x.shape, complex); gx = np.zeros(x.shape, complex); gy = np.zeros(x.shape, complex)
        for wj, dj in zip(w, dirs):
            e = wj * np.exp(1j * k0 * np.real(np.conj(dj) * (x - xf)))
            v += e; gx += 1j * k0 * dj.real * e; gy += 1j * k0 * dj.imag * e
        return v, gx, gy
    return f


# ---------------------------------------------------------------------------------------------
# Solver

def solve(curve, k0, nidx, d=1 + 0j, N=300, delta=0.15, Mfac=2, inc=None):
    """N sources on each side, Mfac * N fitting points; inc defaults to the plane wave along d."""
    k1 = k0 * nidx
    M = Mfac * N
    t = 2 * np.pi * (np.arange(M) + 0.5) / M
    x, dx = curve.z(t), curve.dz(t)
    nu = -1j * dx / np.abs(dx)                       # outward unit normal
    s = 2 * np.pi * np.arange(N) / N
    yin, yout = curve.z(s + 1j * delta), curve.z(s - 1j * delta)
    poly = curve.polygon()
    assert poly.contains_points(np.c_[yin.real, yin.imag]).all(), "inner sources leave the body"
    assert not poly.contains_points(np.c_[yout.real, yout.imag]).any(), "outer sources enter the body"

    def blocks(k, src):
        dd = x[:, None] - src[None, :]
        r = np.abs(dd)
        return H0(k * r), -k * H1(k * r) * np.real(np.conj(nu)[:, None] * dd) / r

    Ae, dAe = blocks(k0, yin)
    Ai, dAi = blocks(k1, yout)
    inc = inc or plane(k0, d)
    ui, gx, gy = inc(x)
    dui = nu.real * gx + nu.imag * gy
    A = np.block([[Ae, -Ai], [dAe / k0, -dAi / k0]])
    rhs = -np.concatenate([ui, dui / k0])
    sol = np.linalg.lstsq(A, rhs, rcond=1e-15)[0]
    return dict(curve=curve, k0=k0, k1=k1, d=d, inc=inc, yin=yin, yout=yout, a=sol[:N], b=sol[N:], poly=poly)


def ext_field(S, q):
    k0 = S['k0']
    return S['inc'](q)[0] + H0(k0 * np.abs(q[:, None] - S['yin'][None, :])) @ S['a']


def int_field(S, q):
    return H0(S['k1'] * np.abs(q[:, None] - S['yout'][None, :])) @ S['b']


def residual(S, Mf=3000):
    """Largest jumps in u and in du/dn / k0 across the boundary, at Mf points between the fitting points."""
    c = S['curve']; k0, k1 = S['k0'], S['k1']
    t = 2 * np.pi * (np.arange(Mf) + 0.37) / Mf
    x, dx = c.z(t), c.dz(t)
    nu = -1j * dx / np.abs(dx)

    def grad_n(k, src, coef):
        dd = x[:, None] - src[None, :]; r = np.abs(dd)
        return (-k * H1(k * r) * np.real(np.conj(nu)[:, None] * dd) / r) @ coef

    ue, ui_ = ext_field(S, x), int_field(S, x)
    _, gx, gy = S['inc'](x)
    due = nu.real * gx + nu.imag * gy + grad_n(k0, S['yin'], S['a'])
    dui = grad_n(k1, S['yout'], S['b'])
    return np.abs(ue - ui_).max(), np.abs(due - dui).max() / k0


def field(S, P, chunk=12000):
    """Total field u at the points P (any shape); also returns which points lie inside."""
    flat = P.ravel()
    inside = S['poly'].contains_points(np.c_[flat.real, flat.imag])
    out = np.empty(flat.size, complex)
    for i in range(0, flat.size, chunk):
        p, ins = flat[i:i + chunk], inside[i:i + chunk]
        r = np.empty(p.size, complex)
        if (~ins).any(): r[~ins] = ext_field(S, p[~ins])
        if ins.any(): r[ins] = int_field(S, p[ins])
        out[i:i + chunk] = r
    return out.reshape(P.shape), inside.reshape(P.shape)


# ---------------------------------------------------------------------------------------------
# Checks

def mie_disk(R, c, k0, nidx, d, q):
    """Exact series solution for the disk |x - c| < R and the plane wave exp(i k0 d.x)."""
    k1 = k0 * nidx; alpha = np.angle(d)
    w = q - c; r, th = np.abs(w), np.angle(w)
    M = int(k1 * R) + 40
    u = np.zeros(q.shape, complex)
    inside = r < R
    for m in range(-M, M + 1):
        A = np.array([[hankel1(m, k0 * R), -jv(m, k1 * R)], [k0 * h1vp(m, k0 * R), -k1 * jvp(m, k1 * R)]])
        rhs = -(1j ** m) * np.array([jv(m, k0 * R), k0 * jvp(m, k0 * R)])
        cm, dm = np.linalg.solve(A, rhs)
        ang = np.exp(1j * m * (th - alpha))
        u += np.where(inside, dm * jv(m, k1 * r), (1j ** m) * jv(m, k0 * r) + cm * hankel1(m, k0 * r)) * ang
    return u * np.exp(1j * k0 * np.real(np.conj(d) * c))


def beam_check(k0):
    """The beam solves the Helmholtz equation: check with a fourth-order finite difference."""
    f = beam(k0, 0.3, 0.15, xf=0.5j)
    q = np.array([0.3 + 0.2j, -2 + 1j, 3 - 2j]); h = 1e-2
    L = (-f(q + 2*h)[0] + 16*f(q + h)[0] + 16*f(q - h)[0] - f(q - 2*h)[0]
         - f(q + 2j*h)[0] + 16*f(q + 1j*h)[0] + 16*f(q - 1j*h)[0] - f(q - 2j*h)[0] - 60*f(q)[0]) / (12*h*h)
    print(f"beam: |Lap u + k^2 u| = {np.abs(L + k0**2 * f(q)[0]).max():.1e} (finite-difference error),"
          f" |u| at the focus = {abs(f(np.array([0.5j]))[0][0]):.3f}")


if __name__ == "__main__":
    k0 = 2 * np.pi
    beam_check(k0)
    R, c, nidx, d = 1.3, 0.2 - 0.1j, 1.7, np.exp(-0.3j)
    disk = ellipse(R, R, c=c)
    rng = np.random.default_rng(1)
    q = rng.uniform(-4, 4, 3000) + 1j * rng.uniform(-3, 3, 3000)
    ue = mie_disk(R, c, k0, nidx, d, q)
    for N, delta in [(200, 0.15), (300, 0.15), (300, 0.25)]:
        S = solve(disk, k0, nidx, d, N=N, delta=delta)
        u, ins = field(S, q)
        r = residual(S)
        print(f"disk, N={N}, delta={delta}: jumps {r[0]:.1e} {r[1]:.1e};"
              f" |u - exact| inside {np.abs(u - ue)[ins].max():.1e}, outside {np.abs(u - ue)[~ins].max():.1e}"
              " (outside, the series is truncated)")
