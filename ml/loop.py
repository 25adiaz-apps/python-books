import numpy as np
import torch
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from ml_data import concrete_data

torch.manual_seed(0)
df = concrete_data()
X = df[['cement', 'water', 'fly_ash', 'aggregate', 'age']].to_numpy()
y = df[['strength']].to_numpy()
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=0)
X_fit, X_va, y_fit, y_va = train_test_split(X_tr, y_tr, test_size=0.2,
                                            random_state=0)
sx, sy = StandardScaler().fit(X_fit), StandardScaler().fit(y_fit)

def tensors(a, b):
    return (torch.tensor(sx.transform(a), dtype=torch.float32),
            torch.tensor(sy.transform(b), dtype=torch.float32))

loader = DataLoader(TensorDataset(*tensors(X_fit, y_fit)), batch_size=32,
                    shuffle=True)
xv, yv = tensors(X_va, y_va)

model = nn.Sequential(nn.Linear(5, 32), nn.ReLU(),
                      nn.Linear(32, 32), nn.ReLU(), nn.Linear(32, 1))
loss_fn = nn.MSELoss()
opt = torch.optim.AdamW(model.parameters(), lr=3e-3)
best, wait = np.inf, 0
for epoch in range(500):
    model.train()
    for xb, yb in loader:
        opt.zero_grad()                    # 1. clear gradients
        loss = loss_fn(model(xb), yb)      # 2. prediction and loss
        loss.backward()                    # 3. gradients
        opt.step()                         # 4. update
    model.eval()
    with torch.no_grad():
        val = loss_fn(model(xv), yv).item()
    if val < best:                         # keep the best weights
        best, wait = val, 0
        weights = {k: v.clone() for k, v in model.state_dict().items()}
    else:
        wait += 1
        if wait == 30:
            break

model.load_state_dict(weights)
with torch.no_grad():
    pred = sy.inverse_transform(model(tensors(X_te, y_te)[0]).numpy())
print('epochs', epoch + 1, 'R2', r2_score(y_te, pred))
