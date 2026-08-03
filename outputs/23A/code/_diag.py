import numpy as np, time, importlib, optics, utils
importlib.reload(optics); importlib.reload(utils)
from optics import shadow_blocking
from utils import load_attachment, build_adjacency
from solar import MONTH_DAYS, TIMES, solar_angles
ATT = r'C:/Users/miwus/Desktop/0学习资料/un study/2Math Model/lesson resource/评述/23A/2023 国赛A题（本科生题）/附件.xlsx'
xy = load_attachment(ATT); N = xy.shape[0]
TOWER = np.array([0., 0., 80.]); W = H = 6.0; Z = 4.0
centers = np.zeros((N, 3)); centers[:, :2] = xy; centers[:, 2] = Z
widths = np.full(N, W); heights = np.full(N, H)
for radius in [25, 40, 55, 70]:
    t0 = time.time()
    pair_idx = build_adjacency(centers, widths, radius)
    sbs = []
    for D in MONTH_DAYS:
        for ST in TIMES:
            s = solar_angles(D, ST); L_s = s['L_s']
            r_hat, _ = optics.heliostat_normal(centers, TOWER)
            normals = r_hat - L_s[None, :]; normals /= np.linalg.norm(normals, axis=1, keepdims=True)
            sb, _, _ = shadow_blocking(centers, normals, widths, heights, L_s, pair_idx,
                                       TOWER, R_tower=3.5, Gx=7, Gy=7, include_tower=True)
            sbs.append(sb.mean())
    print('radius=%d pairs=%d annual_sb=%.4f time=%.1fs' % (radius, len(pair_idx), np.mean(sbs), time.time() - t0), flush=True)
