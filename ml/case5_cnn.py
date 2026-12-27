import numpy as np
import torch
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(0)
rng = np.random.default_rng(0)
FS, N = 100, 512                       # sampling rate (Hz), points

def signal(state):
    """Free vibration of two modes; damage lowers the frequencies."""
    t = np.arange(N) / FS
    k = [1.0, 0.95, 0.88][state] * rng.normal(1, 0.01)
    x = sum(rng.uniform(0.5, 1) * np.exp(-0.02 * 2 * np.pi * f * k * t)
            * np.sin(2 * np.pi * f * k * t + rng.uniform(0, 2 * np.pi))
            for f in (3.0, 9.5))
    x = x + rng.normal(0, 0.2, N)
    return (x - x.mean()) / x.std()

y = np.repeat([0, 1, 2], 400)          # healthy, minor, severe
X = np.array([signal(s) for s in y])[:, None, :]   # (sample, channel, point)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y,
                                          random_state=0)
X_tr, X_va, y_tr, y_va = train_test_split(X_tr, y_tr, test_size=0.2,
                                          stratify=y_tr, random_state=0)

def to_set(a, b):
    return TensorDataset(torch.tensor(a, dtype=torch.float32),
                         torch.tensor(b, dtype=torch.long))

train = DataLoader(to_set(X_tr, y_tr), batch_size=32, shuffle=True)
Xv, yv = to_set(X_va, y_va).tensors
Xt, yt = to_set(X_te, y_te).tensors

class CNN(nn.Module):
    def __init__(self):
        super().__init__()
        def block(a, b):
            return nn.Sequential(nn.Conv1d(a, b, 9, padding=4),
                                 nn.BatchNorm1d(b), nn.ReLU(), nn.MaxPool1d(4))
        self.net = nn.Sequential(block(1, 16), block(16, 32), block(32, 32),
                                 nn.Flatten(), nn.Dropout(0.3),
                                 nn.Linear(32 * (N // 64), 3))

    def forward(self, x):
        return self.net(x)

model = CNN()
loss_fn = nn.CrossEntropyLoss()
opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)
history, best, wait = [], np.inf, 0
for epoch in range(60):
    model.train()
    total = 0.0
    for xb, yb in train:
        opt.zero_grad()
        loss = loss_fn(model(xb), yb)
        loss.backward()
        opt.step()
        total += loss.item() * len(xb)
    model.eval()
    with torch.no_grad():
        val = loss_fn(model(Xv), yv).item()
    history.append((total / len(X_tr), val))
    if val < best:                     # early stopping
        best, wait = val, 0
        weights = {k: v.clone() for k, v in model.state_dict().items()}
    else:
        wait += 1
        if wait == 10:
            break
model.load_state_dict(weights)
model.eval()
with torch.no_grad():
    pred = model(Xt).argmax(dim=1)
print('epochs', len(history), 'accuracy', (pred == yt).float().mean().item())
print(confusion_matrix(yt, pred))
