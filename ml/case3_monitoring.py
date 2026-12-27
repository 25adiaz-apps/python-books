import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer

# synthetic daily natural frequency of a structure, two years
rng = np.random.default_rng(0)
days = pd.date_range('2024-01-01', periods=730, freq='D')
d = np.arange(730)
temp = 5 - 18 * np.cos(2 * np.pi * d / 365) + rng.normal(0, 3, 730)
stiffening = 0.012 * np.clip(-temp, 0, None)       # frozen surfacing
freq = 4.0 - 0.004 * temp + stiffening + rng.normal(0, 0.015, 730)
freq[600:] *= 0.985                                # damage: -1.5 %
data = pd.DataFrame({'temp': temp, 'freq': freq}, index=days)

# the first year describes the healthy state, with all seasons
train = data.iloc[:365]
model = make_pipeline(SplineTransformer(n_knots=5, extrapolation='linear'),
                      LinearRegression())
model.fit(train[['temp']], train['freq'])
residual = data['freq'] - model.predict(data[['temp']])

# control chart with the average of 7 days
sigma = residual.iloc[:365].std()
chart = residual.rolling(7).mean()
limit = 3 * sigma / np.sqrt(7)
alarm = chart < -limit
print('limit (Hz)', limit)
print('false alarms, days 365 to 599:', alarm.iloc[365:600].sum())
print('days to detect:', np.argmax(alarm.iloc[600:].to_numpy()))
