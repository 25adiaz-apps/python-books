from vbi_lib import *

def run_vehicle(yc):
    """Vehicle in OpenSees with imposed motion at the wheel base."""
    ops.wipe()
    ops.model('basic', '-ndm', 1, '-ndf', 1)
    for tag in (1, 2, 3):                 # 1 contact, 2 axle, 3 body
        ops.node(tag, 0.0)
    ops.mass(2, mu)
    ops.mass(3, ms)
    ops.uniaxialMaterial('Elastic', 1, kt)
    ops.uniaxialMaterial('Elastic', 2, ks, cs)
    ops.element('zeroLength', 1, 1, 2, '-mat', 1, '-dir', 1)
    ops.element('zeroLength', 2, 2, 3, '-mat', 2, '-dir', 1)
    ops.timeSeries('Path', 1, '-dt', dt, '-values', *yc, '-useLast')
    ops.pattern('Plain', 1, 1)
    ops.sp(1, 1, 1.0)
    ops.constraints('Transformation')
    ops.numberer('Plain')
    transient()
    z = np.zeros((len(t), 3))
    for k in range(1, len(t)):
        ops.analyze(1, dt)
        z[k] = ops.nodeDisp(2, 1), ops.nodeAccel(2, 1), ops.nodeAccel(3, 1)
    return z                              # axle disp, axle acc, body acc


def run_bridge(F):
    """Bridge under the contact-force history F(t), positive downward."""
    P = np.zeros((len(t), n_el + 1, 2))
    for k in range(len(t)):
        e, N = hermite(v * t[k])
        P[k, e] += -F[k] * N[:2]
        P[k, e + 1] += -F[k] * N[2:]
    build_bridge()
    bridge_damping()
    for i in range(n_el + 1):
        for j, dof in enumerate((2, 3)):
            tag = 10 * (i + 1) + dof
            ops.timeSeries('Path', tag, '-dt', dt, '-values',
                           *P[:, i, j], '-useLast')
            ops.pattern('Plain', tag, tag)
            ref = [0.0, 0.0, 0.0]
            ref[dof - 1] = 1.0
            ops.load(i + 1, *ref)
    ops.constraints('Plain')
    ops.numberer('RCM')
    transient()
    w = np.zeros(len(t))
    mid = np.zeros(len(t))
    for k in range(1, len(t)):
        ops.analyze(1, dt)
        e, N = hermite(v * t[k])
        u = np.array(ops.nodeDisp(e + 1)[1:] + ops.nodeDisp(e + 2)[1:])
        w[k] = N @ u
        mid[k] = ops.nodeDisp(n_el // 2 + 1, 2)
    return w, mid


def run_iterative(r, tol=1e-6, max_iter=20):
    w = np.zeros(len(t))
    for it in range(1, max_iter + 1):
        z = run_vehicle(w + r)
        F = (ms + mu) * g - kt * (z[:, 0] - (w + r))
        w_new, mid = run_bridge(F)
        err = np.linalg.norm(w_new - w) / np.linalg.norm(w_new)
        w = w_new
        if err < tol:
            break
    return w, z, mid, F, it
if __name__=='__main__':
    r=roughness(v*t); r=r-r[0]
    w,z,mid,F,it=run_iterative(r); print('iter',it)
    np.savez('iter.npz',w=w,z=z,mid=mid,F=F)
