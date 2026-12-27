import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import TimeSeriesSplit, cross_val_score

# synthetic hourly traffic volume, 26 weeks
rng = np.random.default_rng(0)
idx = pd.date_range('2025-01-06', periods=26 * 7 * 24, freq='h')
h, wd = idx.hour.to_numpy(), idx.dayofweek.to_numpy()
peak = np.exp(-(h - 8)**2 / 4) + 1.2 * np.exp(-(h - 17)**2 / 6)
volume = 200 + 900 * peak * np.where(wd < 5, 1, 0.45)
noise = np.zeros(len(idx))
for i in range(1, len(idx)):
    noise[i] = 0.8 * noise[i - 1] + rng.normal(0, 25)
data = pd.DataFrame({'volume': volume + noise}, index=idx)

# inputs known one hour before
data['hour'], data['weekday'] = h, wd
for lag in (1, 2, 24, 168):
    data[f'lag_{lag}'] = data['volume'].shift(lag)
data['mean_24'] = data['volume'].shift(1).rolling(24).mean()
data = data.dropna()
X, y = data.drop(columns='volume'), data['volume']

# the last four weeks are the test period
n_test = 4 * 168
X_train, X_test = X.iloc[:-n_test], X.iloc[-n_test:]
y_train, y_test = y.iloc[:-n_test], y.iloc[-n_test:]
model = HistGradientBoostingRegressor(random_state=0)
cv = TimeSeriesSplit(n_splits=5, test_size=168)
score = -cross_val_score(model, X_train, y_train, cv=cv,
                         scoring='neg_mean_absolute_error')
pred = model.fit(X_train, y_train).predict(X_test)
print('MAE validation', score.mean())
print('MAE model     ', mean_absolute_error(y_test, pred))
print('MAE last hour ', mean_absolute_error(y_test, X_test['lag_1']))
print('MAE last week ', mean_absolute_error(y_test, X_test['lag_168']))
