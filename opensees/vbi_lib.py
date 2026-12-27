import numpy as np
import openseespy.opensees as ops

# Bridge data (N, m, kg, s)
L, E, I, A, m = 25.0, 27.5e9, 0.12, 2.0, 4800.0
n_el = 50
dx = L / n_el
xi_b = 0.01                       # bridge damping ratio
# Quarter-car data
ms, mu = 1000.0, 150.0            # body and axle mass
ks, cs = 60e3, 1500.0             # suspension
kt = 500e3                        # tire stiffness
g = 9.81
v = 10.0                          # vehicle speed
dt = 0.001
t = np.arange(0, L / v + dt / 2, dt)


def roughness(x, Gd0=16e-6, n_min=0.05, n_max=4.0, N=400, seed=1):
    """ISO 8608 road profile. Gd0 in m^3 at n0 = 0.1 cycle/m."""
    rng = np.random.default_rng(seed)
    n = np.linspace(n_min, n_max, N)
    dn = n[1] - n[0]
    amp = np.sqrt(2 * Gd0 * (n / 0.1) ** -2 * dn)
    phi = rng.uniform(0, 2 * np.pi, N)
    return (amp * np.cos(2 * np.pi * np.outer(x, n) + phi)).sum(axis=1)


def hermite(x):
    """Element index and beam shape functions at position x."""
    e = min(int(x / dx), n_el - 1)
    s = x / dx - e
    N = np.array([1 - 3*s**2 + 2*s**3, dx*(s - 2*s**2 + s**3),
                  3*s**2 - 2*s**3, dx*(-s**2 + s**3)])
    return e, N


def build_bridge():
    ops.wipe()
    ops.model('basic', '-ndm', 2, '-ndf', 3)
    for i in range(n_el + 1):
        ops.node(i + 1, i * dx, 0.0)
    ops.fix(1, 1, 1, 0)
    ops.fix(n_el + 1, 0, 1, 0)
    ops.geomTransf('Linear', 1)
    for e in range(1, n_el + 1):
        ops.element('elasticBeamColumn', e, e, e + 1, A, E, I, 1,
                    '-mass', m, '-cMass')


def bridge_damping():
    w1, w2 = np.sqrt(ops.eigen(2))
    a0 = 2 * xi_b * w1 * w2 / (w1 + w2)
    a1 = 2 * xi_b / (w1 + w2)
    ops.rayleigh(a0, 0.0, a1, 0.0)
    return w1, w2


def transient(tol=1e-10):
    ops.system('BandGeneral')
    ops.test('NormDispIncr', tol, 20)
    ops.algorithm('Newton')
    ops.integrator('Newmark', 0.5, 0.25)
    ops.analysis('Transient')
