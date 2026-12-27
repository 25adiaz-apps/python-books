import numpy as np
from vbi_lib import *

build_bridge()
ops.constraints('Plain')
ops.numberer('Plain')
ops.system('FullGeneral')
ops.test('NormDispIncr', 1.0, 1)
ops.algorithm('Linear')
ops.analysis('Transient')

def get_matrix(am, ac, ak):
    ops.integrator('GimmeMCK', am, ac, ak)
    ops.analyze(1, 0.0)
    n = ops.systemSize()
    return np.array(ops.printA('-ret')).reshape(n, n)

M = get_matrix(1.0, 0.0, 0.0)
K = get_matrix(0.0, 0.0, 1.0)
lam = np.sort(np.linalg.eigvals(np.linalg.solve(M, K)).real)
print(np.sqrt(lam[:3]) / (2 * np.pi))      # Hz
