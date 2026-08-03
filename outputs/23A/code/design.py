"""
design.py
问题2/问题3 镜场优化设计：复用 optics / solar / layout / utils。

核心思路：
  - 给定 (塔位, 镜尺寸 w, 安装高 z) 用 layout.radial_field 生成极坐标三角排布候选镜位；
  - 用 mirror_efficiency 计算每面候选镜的“年时点平均光学效率 η_i”与“年均输出功率 P_i”；
  - 按 η_i 降序贪心选取镜子集，直到累计功率≥额定 60MW（在达到额定前提下，优先保留高效率镜，
    使单位镜面面积功率尽量大）；
  - 在 (塔位, w, z) 网格上搜索使单位面积功率最大者（问题2 等尺寸/等高）；
    问题3 进一步按环半径差异化各镜尺寸与安装高后再评估。
"""
import numpy as np
from solar import solar_angles, MONTH_DAYS, TIMES
from optics import (heliostat_normal, cosine_efficiency, atmospheric,
                    truncation, shadow_blocking)
from utils import build_adjacency
from layout import radial_field, vary_heights_by_ring

RATED_MW = 60.0
RATED_kW = RATED_MW * 1000.0

# 粗采样时点（用于搜索阶段的快速排名）：四季代表月取 9/12/15 点，其余月取正午
_COARSE = []
for _mi, _D in enumerate(MONTH_DAYS):
    if _mi in (0, 3, 6, 9):
        _COARSE += [(_D, 9.0), (_D, 12.0), (_D, 15.0)]
    else:
        _COARSE += [(_D, 12.0)]
COARSE_TIMES = _COARSE
FULL_TIMES = [(D, ST) for D in MONTH_DAYS for ST in TIMES]


def mirror_efficiency(centers, widths, heights, tower, time_list,
                      Gx=5, Gy=5, sigma=6.5e-3, adj_radius=40.0,
                      include_tower=True):
    """返回每面镜在给定时点集合上的平均光学效率 η_i、年均功率 P_i(kW)、面积、大气透射。"""
    N = centers.shape[0]
    area = widths * heights
    dHR = np.linalg.norm(centers - tower[None, :], axis=1)
    at = atmospheric(dHR)
    pair_idx = build_adjacency(centers, widths, adj_radius)
    eta_sum = np.zeros(N)
    P_sum = np.zeros(N)
    cnt = 0
    for (D, ST) in time_list:
        s = solar_angles(D, ST)
        L_s = s['L_s']; DNI = s['DNI']
        r_hat, _ = heliostat_normal(centers, tower)
        normals = r_hat - L_s[None, :]
        normals = normals / np.linalg.norm(normals, axis=1, keepdims=True)
        cos = cosine_efficiency(normals, L_s)
        sb, _, _ = shadow_blocking(centers, normals, widths, heights, L_s, pair_idx,
                                   tower, R_tower=3.5, Gx=Gx, Gy=Gy, include_tower=include_tower)
        tr = truncation(centers, normals, widths, heights, L_s, tower,
                        Rc=3.5, zlo=76.0, zhi=84.0, sigma=sigma, Gx=3, Gy=3, Mc=13)
        eta = sb * cos * at * tr * 0.92
        eta_sum += eta
        P_sum += DNI * area * eta
        cnt += 1
    return eta_sum / cnt, P_sum / cnt, area, at


def greedy_select(eta_i, P_i, area, rated_kW):
    """按 η_i 降序贪心选镜，累计功率首次≥rated_kW 为止。返回掩码、累计P、累计面积、单位功率。"""
    order = np.argsort(-eta_i)
    cumP = np.cumsum(P_i[order])
    cumA = np.cumsum(area[order])
    k = int(np.searchsorted(cumP, rated_kW) + 1)
    k = min(max(k, 1), len(order))
    sel = np.zeros(len(eta_i), dtype=bool)
    sel[order[:k]] = True
    return sel, cumP[k - 1], cumA[k - 1], cumP[k - 1] / cumA[k - 1]


def evaluate_config(tower, w, z, time_list=COARSE_TIMES, Gx=3, Gy=3,
                    sigma=6.5e-3, spacing_extra=5.0, outer=350.0, inner=100.0,
                    refine=False):
    """
    评估一个 (塔位, 正方形镜边长 w, 安装高 z) 的等尺寸镜场。
    返回 dict: 选中掩码、塔位、w、z、N、总镜面面积、额定功率是否满足、单位面积功率(kW/m2)、
               年均总功率(kW)。
    refine=True 时，在初选子集上重算效率再贪心一次，提高精度。
    """
    centers, widths, heights, zz = radial_field(w, z, tower, outer=outer,
                                                inner=inner, extra=spacing_extra,
                                                center=(0.0, 0.0))
    eta_i, P_i, area, at = mirror_efficiency(centers, widths, heights, tower,
                                             time_list, Gx=Gx, Gy=Gy, sigma=sigma)
    sel, cP, cA, unit = greedy_select(eta_i, P_i, area, RATED_kW)
    if refine:
        eta2, P2, area2, _ = mirror_efficiency(centers[sel], widths[sel], heights[sel],
                                               tower, time_list, Gx=Gx, Gy=Gy, sigma=sigma)
        sel2, cP2, cA2, unit2 = greedy_select(eta2, P2, area2, RATED_kW)
        # 用 refined 子集（在原始索引上还原）
        new_sel = np.zeros(len(centers), dtype=bool)
        new_sel[np.where(sel)[0][sel2]] = True
        sel, cP, cA, unit = new_sel, cP2, cA2, unit2
    return dict(sel=sel, tower=tower, w=w, z=z, N=int(sel.sum()),
                total_area=float(cA), power_kW=float(cP),
                unit=float(unit), centers=centers, widths=widths, heights=heights,
                meet=(cP >= RATED_kW))
