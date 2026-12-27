import numpy as np
import openseespy.opensees as ops

ops.wipe()
ops.model('basic', '-ndm', 2, '-ndf', 3)
for i in range(1, 6):
    ops.node(i, i - 1.0, 0.0)
ops.fix(1, 1, 1, 0)
ops.fix(5, 0, 1, 0)

ops.uniaxialMaterial('Elastic', 1, 200e9)
ops.uniaxialMaterial('Steel02', 2, 345e6, 200e9, 0.01, 18, 0.925, 0.15)
ops.uniaxialMaterial('Concrete01', 3, -30e6, -0.00215, -6e6, -0.0035)

ops.section('Elastic', 1, 27.5e9, 2.0, 0.12)
ops.geomTransf('Linear', 1)
ops.beamIntegration('Lobatto', 1, 1, 5)
for e in range(1, 5):
    ops.element('elasticBeamColumn', e, e, e + 1, 2.0, 27.5e9, 0.12, 1,
                '-mass', 4800.0)
