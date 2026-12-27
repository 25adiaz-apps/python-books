import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
idx = pd.date_range('2024-01-01', periods=730, freq='D')
day = np.arange(730)
flow = pd.Series(50 + 0.02 * day + 8 * np.sin(2 * np.pi * day / 7)
                 + rng.normal(0, 2, 730), index=idx, name='flow')
