import numpy as np, time, importlib, optics, utils
importlib.reload(optics); importlib.reload(utils)
from optics import compute_field
from utils import load_attachment
ATT = r'C:/Users/miwus/Desktop/0学习资料/un study/2Math Model/lesson resource/评述/23A/2023 国赛A题（本科生题）/附件.xlsx'
xy = load_attachment(ATT); N = xy.shape[0]
TOWER = np.array([0., 0., 80.]); W = H = 6.0; Z = 4.0
centers = np.zeros((N, 3)); centers[:, :2] = xy; centers[:, 2] = Z
widths = np.full(N, W); heights = np.full(N, H)
for sigma in [4.65e-3, 5.5e-3, 6.5e-3, 7.5e-3, 9e-3]:
    t0 = time.time()
    res = compute_field(centers, widths, heights, TOWER, Gx=5, Gy=5, sigma=sigma,
                        trunc_K=13, adj_radius=25.0, include_tower=True, verbose=False)
    eta = res['annual_eta']; P = res['annual_power_MW']; u = res['annual_unit']
    dev = (eta / 0.6051 - 1) * 100
    print('sigma=%.4f eta=%.4f P=%.4f unit=%.4f tr=%.4f dev=%.1f%% t=%.1fs' %
          (sigma, eta, P, u, res['annual_tr'], dev, time.time() - t0), flush=True)
