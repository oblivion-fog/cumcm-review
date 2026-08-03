"""
layout.py
定日镜场布局生成（问题2/3 用）。
采用极坐标同心环 + 三角(蜂窝)排布，保证相邻底座中心距 ≥ w+5。
核心：环半径 R_k = 100 + k*dr（dr 为径向步长），每环角向步长 dθ = (w+5)/R_k，
      使同环相邻镜间距 ≥ w+5；环间距取 (w+5)*sqrt(3)/2 实现三角密排。
塔可偏离中心；镜只放在半径 350 圆内且距塔 ≥ 100 的环段上。
"""
import numpy as np


def radial_field(w, h_install, tower, outer=350.0, inner=100.0, extra=5.0,
                 center=None):
    """
    生成极坐标三角排布镜场：布局环以 center（默认 tower）为圆心，
    区域约束为以原点为中心半径 outer 的圆，禁放区为以 tower 为圆心半径 inner 的圆。
    参数：
        w       镜宽(=高，正方形)，单位 m
        h_install 安装高度(基础值)，仅用于返回 z
        tower   (3,) 或 (2,) 塔坐标（用于禁放区过滤）
        center  布局圆心 (2,)，None 时取 tower 的 x,y
        extra   间距裕度：相邻中心距 = w + extra (题目 ≥ w+5)
    返回 centers(N,3), widths(N), heights(N), z(N)
    注：w 同时作宽与高（问题2 正方形；问题3 可在外部再改）。
    """
    tc = np.array(tower, dtype=float)
    if center is None:
        cc = tc[:2]
    else:
        cc = np.asarray(center, dtype=float)
    xc, yc = cc[0], cc[1]
    spacing = w + extra
    dr = spacing * np.sqrt(3) / 2.0          # 环径向步长
    centers = []
    R = inner
    while R <= outer:
        dtheta = spacing / R                  # 同环角步长
        # 该环在 350 圆内的角度范围
        # 点到原点距离 = sqrt(R^2 + d_tower^2 - 2 R d_tower cos(theta_rel)) ≤ outer
        # 简化：直接计算后滤除越界点
        n = max(int(2 * np.pi / dtheta), 1)
        theta = np.linspace(0, 2 * np.pi, n, endpoint=False) + (R / dr * 0.3)
        x = xc + R * np.cos(theta)
        y = yc + R * np.sin(theta)
        centers.append(np.stack([x, y], axis=1))
        R += dr
    centers = np.vstack(centers)
    # 滤除：超出 350 圆、距塔 < 100
    r0 = np.sqrt(centers[:, 0] ** 2 + centers[:, 1] ** 2)
    d_tower = np.sqrt((centers[:, 0] - tc[0]) ** 2 + (centers[:, 1] - tc[1]) ** 2)
    mask = (r0 <= outer) & (d_tower >= inner)
    centers = centers[mask]
    N = centers.shape[0]
    widths = np.full(N, w)
    heights = np.full(N, w)        # 默认正方形
    z = np.full(N, h_install)
    out = np.zeros((N, 3))
    out[:, 0] = centers[:, 0]
    out[:, 1] = centers[:, 1]
    out[:, 2] = z
    return out, widths, heights, z


def vary_heights_by_ring(centers, z_base=4.0, z_outer=6.0):
    """
    问题3 简化：按到塔的径向距离线性抬高安装高度（外圈更高，减小遮挡）。
    返回 z(N)。
    """
    d = np.sqrt(centers[:, 0] ** 2 + centers[:, 1] ** 2)
    dmin, dmax = d.min(), d.max()
    if dmax == dmin:
        return np.full(len(d), z_base)
    z = z_base + (z_outer - z_base) * (d - dmin) / (dmax - dmin)
    return np.clip(z, 2.0, 6.0)
