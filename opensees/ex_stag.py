from vbi_lib import *

def run_staggered(r):
    """Bridge and vehicle in one domain, coupled step by step."""
    build_bridge()
    bridge_damping()
    body, axle, contact = 1001, 1002, 1003
    for tag in (body, axle, contact):
        ops.node(tag, 0.0, 0.0)
        ops.fix(tag, 1, 0, 1)             # vertical motion only
    ops.mass(body, 0.0, ms, 0.0)
    ops.mass(axle, 0.0, mu, 0.0)
    ops.uniaxialMaterial('Elastic', 1, ks, cs)
    ops.uniaxialMaterial('Elastic', 2, kt)
    ops.element('zeroLength', 1001, axle, body, '-mat', 1, '-dir', 2)
    ops.element('zeroLength', 1002, contact, axle, '-mat', 2, '-dir', 2)
    ops.constraints('Transformation')
    ops.numberer('RCM')
    transient()
    ops.timeSeries('Constant', 1)

    W = (ms + mu) * g
    F, w = np.full(len(t), W), np.zeros(len(t))
    z = np.zeros((len(t), 3))
    mid = np.zeros(len(t))
    for k in range(1, len(t)):
        e, N = hermite(v * t[k])
        # linear extrapolation of the two exchanged quantities
        Fp = 2 * F[k-1] - F[k-2] if k > 1 else F[0]
        wp = 2 * w[k-1] - w[k-2] if k > 1 else 0.0
        if k > 1:
            ops.remove('loadPattern', 1)
        ops.pattern('Plain', 1, 1)
        ops.load(e + 1, 0.0, *(-Fp * N[:2]).tolist())
        ops.load(e + 2, 0.0, *(-Fp * N[2:]).tolist())
        ops.sp(contact, 2, float(wp + r[k]))
        if ops.analyze(1, dt) != 0:
            raise RuntimeError(f'No convergence at t = {t[k]:.3f} s')
        u = np.array(ops.nodeDisp(e + 1)[1:] + ops.nodeDisp(e + 2)[1:])
        w[k] = N @ u
        z[k] = (ops.nodeDisp(axle, 2), ops.nodeAccel(axle, 2),
                ops.nodeAccel(body, 2))
        F[k] = W - kt * (z[k, 0] - (w[k] + r[k]))
        mid[k] = ops.nodeDisp(n_el // 2 + 1, 2)
    return w, z, mid, F
if __name__=='__main__':
    r=roughness(v*t); r=r-r[0]
    w,z,mid,F=run_staggered(r); np.savez('stag.npz',w=w,z=z,mid=mid,F=F)
