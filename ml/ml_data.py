import numpy as np
import pandas as pd


def concrete_data(n=600, seed=0):
    """Synthetic compressive strength of concrete (MPa)."""
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({
        'cement': rng.uniform(200, 500, n),        # kg/m3
        'water': rng.uniform(140, 220, n),         # kg/m3
        'fly_ash': rng.uniform(0, 150, n),         # kg/m3
        'aggregate': rng.uniform(1600, 1900, n),   # kg/m3
        'age': rng.choice([3., 7., 14., 28., 56., 90.], n),   # days
        'curing': rng.choice(['moist', 'air', 'steam'], n)})
    w_b = df['water'] / (df['cement'] + 0.4 * df['fly_ash'])
    factor = df['curing'].map({'moist': 1.0, 'air': 0.85, 'steam': 0.95})
    df['strength'] = (120 / 8 ** w_b * df['age'] / (4 + 0.85 * df['age'])
                      * factor + rng.normal(0, 2.5, n))
    return df


def liquefaction_data(n=800, seed=0):
    """Synthetic soil liquefaction cases (1 = liquefied)."""
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({
        'n_spt': rng.uniform(2, 40, n),            # blow count
        'csr': rng.uniform(0.05, 0.45, n),         # cyclic stress ratio
        'fines': rng.uniform(0, 40, n),            # fines content, %
        'depth': rng.uniform(2, 20, n)})           # m
    resistance = 0.08 + 0.011 * df['n_spt'] + 0.001 * df['fines']
    margin = df['csr'] - resistance + rng.normal(0, 0.04, n)
    df['liquefied'] = (margin > 0).astype(int)
    return df
