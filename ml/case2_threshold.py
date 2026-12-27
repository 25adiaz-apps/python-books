import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, classification_report,
                             confusion_matrix, roc_auc_score)
from sklearn.model_selection import cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from ml_data import liquefaction_data

soil = liquefaction_data()
X, y = soil.drop(columns='liquefied'), soil['liquefied']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=0)
clf = make_pipeline(StandardScaler(), LogisticRegression())

# threshold that minimizes cost: a missed case costs 10 false alarms
COST_FN, COST_FP = 10, 1
p_cv = cross_val_predict(clf, X_train, y_train, cv=5,
                         method='predict_proba')[:, 1]
thresholds = np.linspace(0.01, 0.99, 99)

def cost(y_true, p, thr):
    tn, fp, fn, tp = confusion_matrix(y_true, p >= thr).ravel()
    return COST_FN * fn + COST_FP * fp

costs = [cost(y_train, p_cv, thr) for thr in thresholds]
best = thresholds[int(np.argmin(costs))]

clf.fit(X_train, y_train)
p_test = clf.predict_proba(X_test)[:, 1]
print('AUC', roc_auc_score(y_test, p_test),
      'AP', average_precision_score(y_test, p_test))
print('threshold', best)
for thr in (0.5, best):
    print(thr, confusion_matrix(y_test, p_test >= thr).ravel(),
          'cost', cost(y_test, p_test, thr))
print(classification_report(y_test, p_test >= best))
