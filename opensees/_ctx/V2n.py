import numpy as np
import openseespy.opensees as ops

ops.wipe()
ops.model('basic', '-ndm', 2, '-ndf', 3)
for i in range(1, 6):
    ops.node(i, i - 1.0, 0.0)
