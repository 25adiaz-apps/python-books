import torch
from torch import nn

# simply supported beam under uniform load, in dimensionless form:
# w'''' = 1 on (0, 1), with w = w'' = 0 at both ends.
# Real deflection = w * q L^4 / (E I)
torch.manual_seed(0)
torch.set_default_dtype(torch.float64)
net = nn.Sequential(nn.Linear(1, 24), nn.Tanh(), nn.Linear(24, 24), nn.Tanh(),
                    nn.Linear(24, 1))

def derivative(u, x):
    return torch.autograd.grad(u, x, torch.ones_like(u), create_graph=True)[0]

x = torch.linspace(0, 1, 41).reshape(-1, 1).requires_grad_()
ends = torch.tensor([[0.0], [1.0]], requires_grad=True)
SCALE = 0.01                           # expected size of w
opt = torch.optim.LBFGS(net.parameters(), max_iter=500, history_size=50,
                        line_search_fn='strong_wolfe')

def loss_fn():
    w = SCALE * net(x)
    w2 = derivative(derivative(w, x), x)
    w4 = derivative(derivative(w2, x), x)
    wb = SCALE * net(ends)
    wb2 = derivative(derivative(wb, ends), ends)
    return ((w4 - 1)**2).mean() + ((wb / SCALE)**2).mean() \
        + (100 * wb2**2).mean()

def closure():
    opt.zero_grad()
    loss = loss_fn()
    loss.backward()
    return loss

for _ in range(6):
    loss = opt.step(closure)
w = (SCALE * net(x)).detach()
exact = ((x**4 - 2 * x**3 + x) / 24).detach()
print('loss', loss.item())
print('midspan', w[20].item(), 'exact', 5 / 384)
print('max error (%)', (100 * (w - exact).abs().max() / exact.max()).item())
