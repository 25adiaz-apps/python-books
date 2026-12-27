import numpy as np
from scipy import signal
fs = 1000.0
t = np.arange(0, 2.5, 1/fs)
rng = np.random.default_rng(0)
x = np.sin(2*np.pi*2.1*t) + 0.5*np.sin(2*np.pi*9*t) + 0.1*rng.standard_normal(len(t)) + 9.81
y2 = np.roll(x, 50)
