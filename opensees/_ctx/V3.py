import numpy as np
import openseespy.opensees as ops
ops.wipe()
ops.model('basic', '-ndm', 3, '-ndf', 6)
ops.uniaxialMaterial('Steel02', 2, 345e6, 200e9, 0.01, 18, 0.925, 0.15)
