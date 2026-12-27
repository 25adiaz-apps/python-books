import numpy as np
import openseespy.opensees as ops

ms, Js = 1600.0, 2500.0           # body mass and pitch inertia
mu1, mu2 = 100.0, 120.0           # axle masses
ks1, cs1, ks2, cs2 = 40e3, 2e3, 45e3, 2.2e3
kt1 = kt2 = 350e3
a1, a2 = 1.2, 1.5                 # distance from mass center to axles

ops.wipe()
ops.model('basic', '-ndm', 2, '-ndf', 3)
ops.node(1, 0.0, 0.0)             # body mass center
ops.node(2, a1, 0.0)              # front suspension mount
ops.node(3, -a2, 0.0)             # rear suspension mount
ops.node(4, a1, 0.0)              # front axle
ops.node(5, -a2, 0.0)             # rear axle
ops.node(6, a1, 0.0)              # front contact
ops.node(7, -a2, 0.0)             # rear contact
ops.fix(1, 1, 0, 0)               # heave and pitch are free
ops.fix(4, 1, 0, 1)
ops.fix(5, 1, 0, 1)
ops.fix(6, 1, 1, 1)               # replace by sp or imposedMotion
ops.fix(7, 1, 1, 1)
ops.mass(1, 0.0, ms, Js)
ops.mass(4, 0.0, mu1, 0.0)
ops.mass(5, 0.0, mu2, 0.0)
ops.rigidLink('beam', 1, 2)
ops.rigidLink('beam', 1, 3)
for tag, k, c in ((1, ks1, cs1), (2, ks2, cs2), (3, kt1, 0.0), (4, kt2, 0.0)):
    ops.uniaxialMaterial('Elastic', tag, k, c)
ops.element('zeroLength', 1, 4, 2, '-mat', 1, '-dir', 2)
ops.element('zeroLength', 2, 5, 3, '-mat', 2, '-dir', 2)
ops.element('zeroLength', 3, 6, 4, '-mat', 3, '-dir', 2)
ops.element('zeroLength', 4, 7, 5, '-mat', 4, '-dir', 2)

ops.constraints('Transformation')
lam = np.array(ops.eigen('-fullGenLapack', 4))
print(np.sqrt(lam) / (2 * np.pi))          # Hz
