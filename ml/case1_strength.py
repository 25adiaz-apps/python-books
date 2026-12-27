import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import RidgeCV
from sklearn.metrics import (mean_absolute_error, r2_score,
                             root_mean_squared_error)
from sklearn.model_selection import (KFold, RandomizedSearchCV,
                                     cross_validate, train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVR
from xgboost import XGBRegressor
from ml_data import concrete_data

# 1. data and a feature with physical meaning
df = concrete_data()
df['w_b'] = df['water'] / (df['cement'] + df['fly_ash'])
X, y = df.drop(columns='strength'), df['strength']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=0)

# 2. preprocessing shared by all models
num = X.columns.drop('curing').tolist()
prep = ColumnTransformer([('num', StandardScaler(), num),
                          ('cat', OneHotEncoder(), ['curing'])])

# 3. comparison by cross-validation, only with training data
models = {
    'Mean value': DummyRegressor(),
    'Ridge': RidgeCV(np.logspace(-3, 3, 20)),
    'Random forest': RandomForestRegressor(300, random_state=0),
    'SVR': SVR(C=100),
    'XGBoost': XGBRegressor(n_estimators=300, learning_rate=0.1,
                            max_depth=3, random_state=0)}
cv = KFold(5, shuffle=True, random_state=0)
rows = {}
for name, model in models.items():
    s = cross_validate(make_pipeline(prep, model), X_train, y_train, cv=cv,
                       scoring=('neg_root_mean_squared_error', 'r2'))
    rmse = -s['test_neg_root_mean_squared_error']
    rows[name] = (rmse.mean(), rmse.std(), s['test_r2'].mean())
table = pd.DataFrame(rows, index=['RMSE', 'Std', 'R2']).T.round(3)
print(table)

# 4. tuning of the best model
pipe = make_pipeline(prep, XGBRegressor(random_state=0))
search = RandomizedSearchCV(
    pipe, {'xgbregressor__n_estimators': [200, 400, 800],
           'xgbregressor__learning_rate': [0.03, 0.05, 0.1],
           'xgbregressor__max_depth': [2, 3, 4],
           'xgbregressor__subsample': [0.6, 0.8, 1.0],
           'xgbregressor__reg_lambda': [0.1, 1, 10]},
    n_iter=40, cv=cv, scoring='neg_root_mean_squared_error',
    random_state=0).fit(X_train, y_train)
print(search.best_params_, -search.best_score_)

# 5. single evaluation on the test set
pred = search.predict(X_test)
print('RMSE', root_mean_squared_error(y_test, pred))
print('MAE ', mean_absolute_error(y_test, pred))
print('R2  ', r2_score(y_test, pred))
