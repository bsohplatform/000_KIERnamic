import deepxde as dde
import numpy as np
import torch
from deepxde.utils.external import plot_best_state, plot_loss_history

dde.backend.load_backend("pytorch")

geom = dde.geometry.Interval(0, 1)

def pde(x, y):
    dy_xx = dde.grad.hessian(y, x)
    return dy_xx + torch.pi**2 * torch.sin(torch.pi * x)

bc = dde.DirichletBC(
    geom,
    lambda x: 0,
    lambda x, on_boundary: on_boundary
)

data = dde.data.PDE(
    geom, pde, bc,
    num_domain=20,
    num_boundary=2,
    solution=lambda x: np.sin(np.pi * x),
    num_test=100
)

net = dde.maps.FNN(
    [1] + [50] * 3 + [1],
    activation='tanh',
    kernel_initializer='Glorot normal'
)

model = dde.Model(data, net)
model.compile("adam", lr=0.001)

# ✅ 시각화 포함 학습
losshistory, train_state = model.train(epochs=5000)

plot_loss_history(losshistory)
plot_best_state(train_state)