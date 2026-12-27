"""Drawings of OpenSees models, elements and materials."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
import openseespy.opensees as ops
from bp import B, R, G, K, O, fig, lab


def blank(w=5.5, h=1.8, n=1):
    f, ax = plt.subplots(1, n, figsize=(w, h), layout='constrained', squeeze=False)
    for a in ax[0]:
        a.axis('off'); a.set_aspect('equal')
    return ax[0] if n > 1 else ax[0][0]


def arrow(ax, a, b, c=K, s='->', lw=1.2, rad=0):
    ax.annotate('', b, a, arrowprops=dict(arrowstyle=s, color=c, lw=lw, connectionstyle=f'arc3,rad={rad}', shrinkA=0, shrinkB=0), annotation_clip=False)
    ax.plot(*np.array([a, b]).T, alpha=0)


def pin(ax, x, y, s=.12):
    ax.add_patch(Polygon([(x, y), (x-s, y-1.6*s), (x+s, y-1.6*s)], fc='w', ec=K, lw=1))
    ax.plot([x-1.7*s, x+1.7*s], [y-1.6*s]*2, color=K, lw=1)


def roller(ax, x, y, s=.12):
    ax.add_patch(Circle((x, y-.8*s), .8*s, fc='w', ec=K, lw=1))
    ax.plot([x-1.7*s, x+1.7*s], [y-1.6*s]*2, color=K, lw=1)


def clamp(ax, x, y, s=.12):
    ax.add_patch(Rectangle((x-1.4*s, y-1.6*s), 2.8*s, 1.6*s, fc='0.8', ec=K, lw=1))


def spring(ax, a, b, n=5, w=.07, c=K):
    a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.hypot(*d); t = d/L; m = np.array([-t[1], t[0]])
    s = np.r_[0, .2, np.linspace(.25, .75, 2*n), .8, 1]; o = np.r_[0, 0, [w*(-1)**i for i in range(2*n)], 0, 0]
    p = a+np.outer(s, d)+np.outer(o, m); ax.plot(*p.T, color=c, lw=1.1)


def model(h=1.9, labels=True, only=None, elabels=True, loads=(), scale=.12, ylim=None, w=6, els=True):
    """Nodes, elements and supports of the current 2D model."""
    ax = blank(w, h); tags = [n for n in ops.getNodeTags() if only is None or n in only]
    for e in ops.getEleTags() if els else ():
        n = ops.eleNodes(e); p = np.array([ops.nodeCoord(i)[:2] for i in n]); ax.plot(*p.T, color=B, lw=2.2, zorder=1)
        if elabels and np.ptp(p) > 0:
            ax.text(*(p.mean(0)+[0, scale*.5]), f'({e})', ha='center', va='bottom', fontsize=7.5, color=B)
    fixed = set(ops.getFixedNodes() or [])
    for n in tags:
        x, y = ops.nodeCoord(n)[:2]
        if n in fixed:
            d = set(ops.getFixedDOFs(n))
            (clamp if {1, 2, 3} <= d else pin if {1, 2} <= d else roller)(ax, x, y, scale)
        ax.plot(x, y, 'o', color=K, ms=5, zorder=3)
        if labels:
            ax.text(x+scale*.5, y+scale*.6, n, fontsize=8, ha='left', va='bottom', color=K)
    for x, y, s in loads:
        arrow(ax, (x, y+4*scale), (x, y+.3*scale), R); ax.text(x, y+4.2*scale, s, ha='center', va='bottom', fontsize=8, color=R)
    ax.autoscale_view(); ax.margins(.06, .25)
    if ylim: ax.set_ylim(*ylim)
    return ax


def static(steps=1, alg='Newton', con=('Transformation',)):
    ops.wipeAnalysis(); ops.constraints(*con); ops.numberer('RCM'); ops.system('FullGeneral')
    ops.test('NormDispIncr', 1e-8, 50); ops.algorithm(alg); ops.integrator('LoadControl', 1/steps); ops.analysis('Static')
    if ops.analyze(steps) != 0:
        raise RuntimeError('No convergence')


def deflected(nodes=(1, 2, 3, 4, 5), n=20, ax=None, label=None, color=R):
    """Deflection (mm) along the beam using the Hermite shape functions."""
    ax = ax or fig(w=5.5, h=2.2); X = []; Y = []
    for i, j in zip(nodes[:-1], nodes[1:]):
        a, b = ops.nodeCoord(i, 1), ops.nodeCoord(j, 1); L = b-a; s = np.linspace(0, 1, n)
        N = [1-3*s**2+2*s**3, L*(s-2*s**2+s**3), 3*s**2-2*s**3, L*(s**3-s**2)]
        u = [ops.nodeDisp(i, 2), ops.nodeDisp(i, 3), ops.nodeDisp(j, 2), ops.nodeDisp(j, 3)]
        X += list(a+s*L); Y += list(sum(q*r for q, r in zip(N, u))*1e3)
    ax.plot(X, Y, color=color, label=label); ax.plot([ops.nodeCoord(i, 1) for i in nodes], [ops.nodeDisp(i, 2)*1e3 for i in nodes], 'o', color=color, ms=4)
    ax.axhline(0, color='0.5', lw=.8); lab(ax, 'Posición (m)', 'Deflexión (mm)', legend=bool(label)); return ax


def cycle(tag, peaks, n=120):
    """Stress history of a uniaxial material through the given strain peaks."""
    ops.testUniaxialMaterial(tag); e = [0.]; s = [0.]; p0 = 0.
    for p in peaks:
        for v in np.linspace(p0, p, n)[1:]:
            ops.setStrain(float(v)); e.append(v); s.append(ops.getStress())
        p0 = p
    return np.array(e), np.array(s)


def curve(tag, peaks, unit='MPa', x='Deformación unitaria (-)', y='Esfuerzo (MPa)', k=1e-6, kx=1, ax=None, label=None, **kw):
    ax = ax or fig(w=4.8, h=2.7); e, s = cycle(tag, peaks)
    ax.axhline(0, color='0.6', lw=.7); ax.axvline(0, color='0.6', lw=.7)
    ax.plot(e*kx, s*k, label=label, **kw); lab(ax, x, y, legend=bool(label)); return ax


FD = dict(x='Desplazamiento (mm)', y='Fuerza (kN)', k=1e-3, kx=1e3)


def beam_dofs(title=None, dashed=False, points=None, w=5.5):
    """2D beam element with its six degrees of freedom and optional integration points."""
    ax = blank(w, 1.7); ax.plot([0, 4], [0, 0], color=B, lw=5, solid_capstyle='butt', alpha=.35 if points is not None else 1)
    for x, n, k in ((0, 'i', 0), (4, 'j', 3)):
        ax.plot(x, 0, 'o', color=K, ms=7); ax.text(x+(-.2 if k == 0 else .2), -.4, n, fontsize=9, ha='center')
        arrow(ax, (x, .1), (x, .75), R); ax.text(x+.08, .6, f'$u_{k+2}$', fontsize=9)
        sx = 1 if k else -1; arrow(ax, (x+sx*.15 if k else -.85, 0), (x+.85 if k else -.15, 0), R); ax.text(x+sx*.75, .12, f'$u_{k+1}$', fontsize=9, ha='center')
        arrow(ax, (x+.28, -.18), (x+.1, .3), G, rad=.6); ax.text(x+.38, .08, f'$u_{k+3}$', fontsize=9)
    if points is not None:
        ax.plot(np.asarray(points)*4, np.zeros(len(points)), 'x', color=O, ms=9, mew=2)
    if title: ax.text(2, -.45, title, ha='center', fontsize=8.5)
    ax.set_xlim(-1.1, 5.1); ax.set_ylim(-.6, .95); return ax


def iso(p):
    p = np.asarray(p, float); return np.column_stack([p[:, 0]+.45*p[:, 1], .35*p[:, 1]+p[:, 2]])


def solid(ax, pts, edges, faces=(), numbers=True, first=1):
    q = iso(pts)
    for f in faces: ax.add_patch(Polygon(q[list(f)], fc='#dbe4f1', ec='none', alpha=.9))
    for a, b in edges: ax.plot(*q[[a, b]].T, color=B, lw=1.4)
    ax.plot(*q.T, 'o', color=K, ms=4)
    if numbers:
        for i, r in enumerate(q): ax.text(r[0]+.05, r[1]+.06, i+first, fontsize=8)
    ax.autoscale_view(); ax.margins(.12)


BOX = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]


def fibers(patches, bars=(), h=3, w=4, circ=None):
    """Fiber mesh. patches: (ny, nz, y1, z1, y2, z2, color); bars: (y, z)."""
    f, ax = plt.subplots(figsize=(w, h), layout='constrained')
    for ny, nz, y1, z1, y2, z2, c in patches:
        for i in range(ny):
            for j in range(nz):
                ax.add_patch(Rectangle((z1+j*(z2-z1)/nz, y1+i*(y2-y1)/ny), (z2-z1)/nz, (y2-y1)/ny, fc=c, ec='k', lw=.4))
    for y, z in bars: ax.plot(z, y, 'o', color=R, ms=6)
    ax.autoscale_view(); ax.set_aspect('equal'); ax.margins(.05); lab(ax, 'z (m)', 'y (m)'); return ax

