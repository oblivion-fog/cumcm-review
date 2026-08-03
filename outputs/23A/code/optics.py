"""
optics.py
单镜及镜场光学效率计算（余弦 / 大气透射 / 截断 / 阴影遮挡），全部向量化。

说明与近似假设（重要）：
1. 余弦效率 = |n·L_s|，n 为镜面法向、L_s 为入射太阳光单位方向（指向地面），
   法向取“使主入射光线反射后过集热器中心”的平分法向： n_i ∝ r_hat_i − L_s。
2. 大气透射率用题目给定经验式 η_at(d_HR)。
3. 截断效率：以镜中心为原点，对反射主光线施加半角 sigma 的光束锥（含太阳锥形角
   与 Slope/tracking 误差的近似，默认 9 mrad，题目仅给太阳半角 4.65 mrad），
   统计击中集热器圆柱的射线比例。集热器：半径 3.5 m、轴向 z∈[76,84]。
4. 阴影遮挡效率 η_sb = 1 − (被塔遮挡 ∪ 被邻镜遮挡入射 ∪ 被邻镜遮挡反射) 的采样射线比例。
   采用“标准投影近似法”：在每面镜上布 Gx×Gy 个采样点，对每一对相邻镜
   (i,j) 用空间直线—平面求交判断 j 是否挡住 i 的入射/反射光线，不做全射线锥追迹
   （入射/反射方向取主光线，太阳锥形角对遮挡判定影响极小，故忽略——此为标准简化）。
   塔影用镜面采样点向上射线与塔圆柱(半径3.5,z∈[0,84])求交判定。
5. 邻镜列表由距离阈值 adj_radius 得到；低太阳高度角下远处镜的细长影子可能略被低估。
"""

import numpy as np
from solar import solar_angles, MONTH_DAYS, TIMES


# ---------------- 法向与镜面坐标系 ----------------
def heliostat_normal(centers, tower):
    """返回每面镜法向 (N,3)：平分 入射L_s 与 指向集热器 方向。L_s 为全局入射方向。"""
    r = tower[None, :] - centers
    d = np.linalg.norm(r, axis=1, keepdims=True)
    r_hat = r / d
    # 调用方传入 L_s： n ∝ r_hat − L_s
    return r_hat, d[:, 0]


def frame_from_normal(normals):
    """由法向构造镜面正交基 e_w(宽,水平) / e_h(高) 与旋转矩阵 T(列=[e_w,e_h,n])。"""
    N = normals.shape[0]
    horiz = np.stack([-normals[:, 1], normals[:, 0], np.zeros(N)], axis=1)
    hn = np.linalg.norm(horiz, axis=1, keepdims=True)
    zerom = hn[:, 0] < 1e-9
    horiz[zerom] = np.array([1.0, 0.0, 0.0])
    hn[zerom] = 1.0
    e_w = horiz / hn
    e_h = np.cross(e_w, normals)
    e_h = e_h / np.linalg.norm(e_h, axis=1, keepdims=True)
    T = np.stack([e_w, e_h, normals], axis=2)  # (N,3,3)
    return e_w, e_h, T


def sample_points(centers, normals, widths, heights, Gx=5, Gy=5):
    """在每面镜上生成 Gx×Gy 采样点（全局坐标），返回 (N,G,3)，G=Gx*Gy。"""
    _, _, T = frame_from_normal(normals)
    e_w = T[:, :, 0]
    e_h = T[:, :, 1]
    ax = np.linspace(-0.5, 0.5, Gx) * widths[:, None]   # (N,Gx)
    ay = np.linspace(-0.5, 0.5, Gy) * heights[:, None]  # (N,Gy)
    # 形成 (N,Gx,Gy,3)
    P = (centers[:, None, None, :]
         + ax[:, :, None, None] * e_w[:, None, None, :]
         + ay[:, None, :, None] * e_h[:, None, None, :])
    P = P.reshape(P.shape[0], Gx * Gy, 3)
    return P


# ---------------- 各效率分量 ----------------
def cosine_efficiency(normals, L_s):
    """η_cos = |n·L_s|（n,L_s 单位向量）。"""
    return np.abs(normals @ L_s)


def atmospheric(d_HR):
    """η_at = 0.99321 − 0.0001176 d + 1.97e-8 d^2, d≤1000。"""
    d = np.asarray(d_HR)
    return 0.99321 - 0.0001176 * d + 1.97e-8 * d ** 2


def truncation(centers, normals, widths, heights, L_s, tower, Rc=3.5, zlo=76.0, zhi=84.0,
               sigma=4.65e-3, Gx=3, Gy=3, Mc=5):
    """
    截断效率（改进）：考虑镜面有限尺寸 + 太阳锥形角。
    对每面镜在镜面上布 Gx×Gy 个采样点作为射线起点（平行光束，因平面镜各点法向相同，
    主反射方向一致、仅起点平移），再对每条主光线叠加半角 sigma(太阳半角4.65mrad)的锥，
    统计击中集热器圆柱(半径Rc, z∈[zlo,zhi])的射线比例。返回 (N,)。
    说明：旧版仅以镜中心为源、忽略镜面尺寸，会高估截断效率(→1)；平面镜反射的是一束
    与镜面同截面的平行光，故必须按镜面采样点判断遮挡。
    """
    N = centers.shape[0]
    P = sample_points(centers, normals, widths, heights, Gx, Gy)  # (N,G,3)
    G = P.shape[1]
    # 主反射方向（全镜同法向）
    dn = normals @ L_s
    r_main = L_s[None, :] - 2.0 * dn[:, None] * normals
    r_main = r_main / np.linalg.norm(r_main, axis=1, keepdims=True)
    # 构造与 r_main 垂直的两轴，叠加太阳锥
    tmp = np.array([1.0, 0.0, 0.0])
    if abs(np.dot(r_main[0], tmp)) > 0.9:
        tmp = np.array([0.0, 1.0, 0.0])
    p1v = np.cross(r_main, tmp[None, :])
    p1v = p1v / np.linalg.norm(p1v, axis=1, keepdims=True)
    p2v = np.cross(r_main, p1v)
    ang = np.linspace(0, 2 * np.pi, Mc, endpoint=False)
    # 构造锥面方向 (N, Mc, 3)：主方向 + 太阳半角 sigma 张成的环
    dirs = (r_main[:, None, :]
            + sigma * (np.cos(ang)[None, :, None] * p1v[:, None, :]
                       + np.sin(ang)[None, :, None] * p2v[:, None, :]))
    dirs = dirs / np.linalg.norm(dirs, axis=2, keepdims=True)  # (N,Mc,3)
    M = dirs.shape[1]

    # 射线起点 P(N,G,3) × 方向 dirs(N,M,3) -> (N,G,M)
    fx = P[:, :, 0][:, :, None] - tower[0]
    fy = P[:, :, 1][:, :, None] - tower[1]
    fz = P[:, :, 2][:, :, None]
    dxc = dirs[:, None, :, 0]            # (N,1,M)
    dyc = dirs[:, None, :, 1]
    dzc = dirs[:, None, :, 2]
    A = dxc ** 2 + dyc ** 2
    B = 2 * (fx * dxc + fy * dyc)
    C = fx ** 2 + fy ** 2 - Rc ** 2
    disc = B ** 2 - 4 * A * C
    disc = np.maximum(disc, 0.0)
    sq = np.sqrt(disc)
    t1 = (-B - sq) / (2 * A)
    t2 = (-B + sq) / (2 * A)
    z1 = fz + t1 * dzc
    z2 = fz + t2 * dzc
    hit1 = (t1 > 0) & (z1 >= zlo) & (z1 <= zhi)
    hit2 = (t2 > 0) & (z2 >= zlo) & (z2 <= zhi)
    hit = hit1 | hit2          # (N,G,M)
    return hit.mean(axis=(1, 2))


def shadow_blocking(centers, normals, widths, heights, L_s, pair_idx,
                    tower, R_tower=3.5, Gx=5, Gy=5, include_tower=True):
    """
    返回 (N,) 的阴影遮挡效率 η_sb，以及 (N,) 的纯阴影率、纯遮挡率(供分析)。
    采用投影近似：镜面 Gx×Gy 采样点，对每对相邻镜(i,j)判定 j 是否遮挡 i 的入射/反射光线。
    """
    N = centers.shape[0]
    G = Gx * Gy
    P = sample_points(centers, normals, widths, heights, Gx, Gy)  # (N,G,3)
    _, _, T = frame_from_normal(normals)

    u_sh = -L_s  # 指向太阳（向上）的入射射线方向
    # 主反射方向 r_i = reflect(L_s, n_i)
    dn = normals @ L_s
    r_i = L_s[None, :] - 2.0 * dn[:, None] * normals
    r_i = r_i / np.linalg.norm(r_i, axis=1, keepdims=True)

    # 取出每对 (i,j) 的邻居数据
    i_idx = pair_idx[:, 0]
    j_idx = pair_idx[:, 1]
    Np = pair_idx.shape[0]
    P_i = P[i_idx]                       # (Np,G,3)
    cj = centers[j_idx]                  # (Np,3)
    nj = normals[j_idx]                  # (Np,3)
    Tj = T[j_idx]                        # (Np,3,3)
    Wj = widths[j_idx]
    Hj = heights[j_idx]
    ri = r_i[i_idx]                      # (Np,3)

    def plane_test(Pi, dir_vec, cj, nj, Tj, Wj, Hj):
        # 对每对 (i,j)：射线从 Pi(g) 沿 dir_vec 出发，判断是否交 j 镜面内
        dv = np.asarray(dir_vec, dtype=float)
        if dv.ndim == 1:
            dv = np.tile(dv, (Pi.shape[0], 1))           # (Np,3)
        num = np.einsum('pgi,pi->pg', Pi - cj[:, None, :], nj)   # nj·(P-cj)
        den = np.einsum('pi,pi->p', nj, dv)              # (Np,)
        t = num / den[:, None]                           # (Np,G)
        Q = Pi + t[:, :, None] * dv[:, None, :]          # (Np,G,3)
        rel = Q - cj[:, None, :]
        local = np.einsum('pij,pgj->pgi', Tj, rel)       # (Np,G,3)
        blocked = (np.abs(local[:, :, 0]) <= Wj[:, None] / 2.0) & \
                  (np.abs(local[:, :, 1]) <= Hj[:, None] / 2.0) & (t > 0)
        return blocked  # (Np,G)

    sh = plane_test(P_i, u_sh, cj, nj, Tj, Wj, Hj)      # 被邻镜遮挡入射
    bl = plane_test(P_i, ri, cj, nj, Tj, Wj, Hj)        # 被邻镜遮挡反射

    # 汇总到每面镜 i
    shadow_loss = np.zeros((N, G), dtype=bool)
    block_loss = np.zeros((N, G), dtype=bool)
    np.logical_or.at(shadow_loss, i_idx, sh)
    np.logical_or.at(block_loss, i_idx, bl)

    # 塔影（镜面采样点向上射线与塔圆柱求交）
    if include_tower:
        fx = P[:, :, 0] - tower[0]                       # (N,G)
        fy = P[:, :, 1] - tower[1]
        dx = u_sh[0]
        dy = u_sh[1]
        dz = u_sh[2]
        A = dx ** 2 + dy ** 2
        B = 2 * (fx * dx + fy * dy)
        C = fx ** 2 + fy ** 2 - R_tower ** 2
        # 关键修正：只有当判别式 disc>0（射线与塔圆柱确有实交点）时才可能遮挡；
        # 之前的 np.maximum(disc,0) 会在“最近距离”处伪造交点，把大量不在塔影中的
        # 镜误判为被遮挡，导致损失高达 40%。这里要求真实相交。
        disc = B ** 2 - 4 * A * C
        real = disc > 0
        sq = np.sqrt(np.maximum(disc, 0.0))
        t1 = (-B - sq) / (2 * A)
        t2 = (-B + sq) / (2 * A)
        z1 = P[:, :, 2] + t1 * dz
        z2 = P[:, :, 2] + t2 * dz
        tower_loss = real & (((t1 > 0) & (z1 >= 0) & (z1 <= 84)) |
                             ((t2 > 0) & (z2 >= 0) & (z2 <= 84)))
    else:
        tower_loss = np.zeros((N, G), dtype=bool)

    lost = shadow_loss | block_loss | tower_loss
    eta_sb = 1.0 - lost.mean(axis=1)
    sh_rate = shadow_loss.mean(axis=1)
    bl_rate = block_loss.mean(axis=1)
    return eta_sb, sh_rate, bl_rate


# ---------------- 高层：镜场效率 ----------------
def compute_field(centers, widths, heights, tower, Rc=3.5, zlo=76.0, zhi=84.0,
                  Gx=5, Gy=5, sigma=9e-3, trunc_K=9, adj_radius=25.0,
                  include_tower=True, verbose=True):
    """
    对给定镜场(中心/宽/高/塔位)遍历 12月×5时刻，返回各效率与功率的月度/年度聚合。
    输出字典含：
      months: 12 月 平均光学/余弦/阴影遮挡/截断效率、单位面积功率(kW/m^2)
      annual: 年平均值(光学/余弦/阴影/截断)、年输出热功率(MW)、单位面积年功率(kW/m^2)
      per_mirror_eta: (12,5,N) 每面镜瞬时光学效率（用于散点绘图）
    """
    from utils import build_adjacency
    N = centers.shape[0]
    pair_idx = build_adjacency(centers, widths, adj_radius)
    area = widths * heights
    total_area = area.sum()

    # 距离(镜中心→集热器)固定（塔固定）
    dHR = np.linalg.norm(centers - tower[None, :], axis=1)
    at = atmospheric(dHR)  # (N,) 与时刻无关

    monthly = np.zeros((12, 5))   # 月-时 镜场总功率 kW
    eta_mt = np.zeros((12, 5, N))  # 每面镜瞬时光学效率
    cos_mt = np.zeros((12, 5, N))
    sb_mt = np.zeros((12, 5, N))
    trunc_mt = np.zeros((12, 5, N))

    for mi, D in enumerate(MONTH_DAYS):
        for ti, ST in enumerate(TIMES):
            s = solar_angles(D, ST)
            L_s = s['L_s']
            DNI = s['DNI']
            # 法向
            r_hat, _ = heliostat_normal(centers, tower)
            normals = r_hat - L_s[None, :]
            normals = normals / np.linalg.norm(normals, axis=1, keepdims=True)
            cos = cosine_efficiency(normals, L_s)
            sb, _, _ = shadow_blocking(centers, normals, widths, heights, L_s,
                                       pair_idx, tower, R_tower=Rc,
                                       Gx=Gx, Gy=Gy, include_tower=include_tower)
            tr = truncation(centers, normals, widths, heights, L_s, tower, Rc=Rc,
                            zlo=zlo, zhi=zhi, sigma=sigma, Gx=3, Gy=3, Mc=trunc_K)
            eta = sb * cos * at * tr * 0.92
            E = DNI * area * eta  # 每面镜瞬时功率 kW
            monthly[mi, ti] = E.sum()
            eta_mt[mi, ti] = eta
            cos_mt[mi, ti] = cos
            sb_mt[mi, ti] = sb
            trunc_mt[mi, ti] = tr
            if verbose and (mi * 5 + ti) % 15 == 0:
                print(f"  step {mi*5+ti+1}/60 D={D} ST={ST} done")

    # 月度平均（5 时刻平均）
    mean_eta_m = eta_mt.mean(axis=1).mean(axis=1)   # (12,)
    mean_cos_m = cos_mt.mean(axis=1).mean(axis=1)
    mean_sb_m = sb_mt.mean(axis=1).mean(axis=1)
    mean_tr_m = trunc_mt.mean(axis=1).mean(axis=1)
    monthly_power = monthly.mean(axis=1)             # 各月平均场功率 kW
    monthly_unit = monthly_power / total_area        # kW/m^2

    # 年度
    annual_eta = eta_mt.mean()
    annual_cos = cos_mt.mean()
    annual_sb = sb_mt.mean()
    annual_tr = trunc_mt.mean()
    annual_power_kW = monthly.mean()                 # 60 时刻平均场功率
    annual_power_MW = annual_power_kW / 1000.0
    annual_unit = annual_power_kW / total_area

    res = dict(
        month_names=list(range(1, 13)),
        mean_eta_m=mean_eta_m, mean_cos_m=mean_cos_m,
        mean_sb_m=mean_sb_m, mean_tr_m=mean_tr_m,
        monthly_power=monthly_power, monthly_unit=monthly_unit,
        annual_eta=annual_eta, annual_cos=annual_cos, annual_sb=annual_sb,
        annual_tr=annual_tr, annual_power_MW=annual_power_MW,
        annual_unit=annual_unit, total_area=total_area, N=N,
        per_mirror_eta=eta_mt,
    )
    return res
