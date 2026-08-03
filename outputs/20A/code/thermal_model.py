# -*- coding: utf-8 -*-
"""
thermal_model.py
================
2020 国赛 A 题「炉温曲线」一维热传导复现模型（对齐优秀论文 A147 的方法）。

物理模型：
    焊接区域视为厚度 0.15 mm 的竖直线段（对称取半厚 H = 0.075 mm），
    内部满足一维热传导方程
        du/dt = A * d2u/dh2
    中心（h=0）对称：du/dh = 0；
    表面（h=H）牛顿冷却：du/dh = B * (T_air(x) - u)，B 分加热段 B1 与冷却段 B2。
    未知参数 (a, A, B1, B2) 由附件实验数据最小二乘标定，
    其中 a 为炉前区域保持 25 ℃ 的长度（cm）。

炉内空气温度 T_air(x) 按 A147 表 2 规则构造：
    炉前 [0,a] 恒为 25 ℃，[a,25] 线性升至小温区 1 设定值；
    小温区内恒定等于设定值；相邻温区间隙线性过渡；
    温区 10~11 与炉后区域恒为 25 ℃。
"""
import numpy as np
from scipy.interpolate import interp1d

# ---------------- 炉体几何常量（cm） ----------------
L_FRONT = 25.0          # 炉前区域长度
L_ZONE = 30.5           # 每个小温区长度
L_GAP = 5.0             # 相邻小温区间隙
N_ZONE = 11             # 小温区数量
L_BACK = 25.0           # 炉后区域长度
AMBIENT = 25.0          # 车间/环境温度
FURNACE_LENGTH = L_FRONT + N_ZONE * L_ZONE + (N_ZONE - 1) * L_GAP + L_BACK
ZONE_START = [L_FRONT + i * (L_ZONE + L_GAP) for i in range(N_ZONE)]
ZONE_END = [ZONE_START[i] + L_ZONE for i in range(N_ZONE)]

# 焊接区域半厚（m）
H_HALF_M = 0.075e-3


def zone_midpoint_x(i: int) -> float:
    """第 i 个小温区（i 从 1 开始）中点的 x 坐标（cm）。"""
    return (ZONE_START[i - 1] + ZONE_END[i - 1]) / 2.0


def build_air_temp(set_temps, a: float = 7.0):
    """按 A147 表 2 规则构造炉内空气温度插值函数 T_air(x)。

    参数
    ----
    set_temps : list[float]，长度 11，各小温区设定温度。
    a         : 炉前区域保持 25 ℃ 的长度（cm），标定参数。
    """
    S = np.asarray(set_temps, dtype=float)
    xs, ys = [], []
    # 炉前区域：x in [0,a] 为 25 ℃；x in [a,25] 线性升至 S[0]
    xs += [0.0, a, L_FRONT]
    ys += [AMBIENT, AMBIENT, S[0]]
    pos = L_FRONT
    for i in range(N_ZONE):
        # 温区平台：起点与终点均为设定值
        xs.append(pos); ys.append(S[i])
        pos += L_ZONE
        xs.append(pos); ys.append(S[i])
        if i < N_ZONE - 1:
            # 间隙：从当前温区设定线性过渡到下一温区设定
            xs.append(pos); ys.append(S[i])
            pos += L_GAP
            xs.append(pos); ys.append(S[i + 1])
        else:
            # 炉后区域恒为 25 ℃
            xs.append(pos); ys.append(AMBIENT)
            pos += L_BACK
            xs.append(pos); ys.append(AMBIENT)
    xs = np.array(xs)
    ys = np.array(ys)
    # 合并重复 x（同一位置多个值取最后一个），保证 interp1d 合法
    xs, idx = np.unique(xs, return_index=True)
    ys = ys[idx]
    f = interp1d(xs, ys, kind='linear', bounds_error=False,
                 fill_value=(ys[0], ys[-1]))

    def T_air(x):
        xa = np.asarray(x, dtype=float)
        out = f(xa)
        out = np.where(xa < 0.0, AMBIENT, out)
        out = np.where(xa > FURNACE_LENGTH, AMBIENT, out)
        return out

    return T_air


def simulate(set_temps, v_cmpmm: float, A: float, B1: float, B2: float,
             a: float, t_eval=None, T0: float = AMBIENT,
             n_space: int = 40, t_switch=None, dt: float = 0.1):
    """一维热传导有限差分求解焊接区域中心温度。

    参数
    ----
    set_temps : list[float]，长度 11。
    v_cmpmm   : 过炉速度 cm/min。
    A         : 热扩散系数 m^2/s。
    B1, B2    : 表面换热参数 1/m（加热段 / 冷却段）。
    a         : 炉前 25 ℃ 段长度 cm。
    t_eval    : 输出时间网格（s）；None 时自动生成。
    T0        : 初始温度 ℃。
    n_space   : 半厚方向空间网格数。
    t_switch  : B1 -> B2 切换时刻（s）；None 时取模拟峰值时刻。
    dt        : 隐式欧拉时间步长（s）。
    """
    v = v_cmpmm / 60.0  # cm/s
    if t_eval is None:
        t_exit = FURNACE_LENGTH / v
        t_eval = np.linspace(0.0, t_exit, 2000)
    t_eval = np.asarray(t_eval, dtype=float)
    t_end = float(max(t_eval[-1], 1.0))
    if t_switch is None:
        # 先用 B1 全程粗解，取中心温度峰值时刻作为切换点
        grid_tmp, Ttmp = _solve(set_temps, v, A, B1, B1, a, t_eval, T0,
                                n_space, dt, t_switch=None)
        t_switch = float(grid_tmp[np.argmax(Ttmp)])
    return _solve(set_temps, v, A, B1, B2, a, t_eval, T0, n_space, dt, t_switch)


def _solve(set_temps, v, A: float, B1: float, B2: float, a: float,
           t_eval, T0: float, n_space: int, dt: float, t_switch: float):
    """隐式欧拉求解，返回 (t_eval, 中心温度数组)。"""
    T_air = build_air_temp(set_temps, a)
    dh = H_HALF_M / n_space
    r = A / dh ** 2
    n = n_space
    u = np.full(n + 1, T0, dtype=float)
    t = 0.0
    grid = np.arange(0.0, t_eval[-1] + dt, dt)
    T_center = np.empty_like(grid)
    # 三对角系数（隐式欧拉）：a_i*u_{i-1} + b_i*u_i + c_i*u_{i+1} = u_i^j
    # 内部节点 i=1..n-1：-rdt*u_{i-1} + (1+2rdt)*u_i - rdt*u_{i+1} = u_i^j
    # 中心 i=0（镜像）：(1+2rdt)*u_0 - 2rdt*u_1 = u_0^j
    a_coef = np.full(n, -r * dt)
    c_coef = np.full(n, -r * dt)
    b_coef = np.full(n, 1.0 + 2.0 * r * dt)
    c_coef[0] = -2.0 * r * dt
    for k, tk in enumerate(grid):
        B = B1 if (t_switch is None or tk <= t_switch) else B2
        x_now = v * tk
        T_surf = float(T_air(x_now))
        # 表面 i=n 采用 Robin 边界，隐式代入 i=n-1 的方程：
        # u_n = (u_{n-1} + B*dh*T_air) / (1 + B*dh)
        b_coef[-1] = 1.0 + 2.0 * r * dt - (r * dt) / (1.0 + B * dh)
        c_coef[-1] = 0.0
        rhs = u[:-1].copy()
        # 表面边界贡献项
        rhs[-1] += (r * dt) * (B * dh * T_surf) / (1.0 + B * dh)
        u_new = _thomas(a_coef, b_coef, c_coef, rhs)
        u_n = (u_new[-1] + B * dh * T_surf) / (1.0 + B * dh)
        u = np.concatenate([u_new, [u_n]])
        T_center[k] = u[0]
    return grid, T_center


def _thomas(a_coef, b_coef, c_coef, rhs):
    """Thomas 算法解三对角方程组（不修改输入）。"""
    n = len(rhs)
    cp = np.zeros(n)
    dp = np.zeros(n)
    cp[0] = c_coef[0] / b_coef[0]
    dp[0] = rhs[0] / b_coef[0]
    for i in range(1, n):
        m = b_coef[i] - a_coef[i] * cp[i - 1]
        cp[i] = c_coef[i] / m
        dp[i] = (rhs[i] - a_coef[i] * dp[i - 1]) / m
    x = np.zeros(n)
    x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


def resample_to(t, T, t_eval):
    """把均匀网格 (t, T) 插值到任意时刻网格 t_eval。"""
    return np.interp(t_eval, t, T)


# ---------------- 制程界限（官方表 1） ----------------
PROCESS_LIMITS = {
    'rise_slope_max': 3.0,     # ℃/s（升温斜率 0~3）
    'fall_slope_max': 3.0,     # ℃/s（降温斜率 -3~0，绝对值 ≤3）
    'dwell_150_190_min': 60.0, # s
    'dwell_150_190_max': 120.0,# s
    'over_217_min': 40.0,      # s
    'over_217_max': 90.0,      # s
    'peak_min': 240.0,         # ℃
    'peak_max': 250.0,         # ℃
}


def evaluate_curve(t, T, limits=PROCESS_LIMITS):
    """计算曲线各项制程指标，返回 dict（含是否可行）。"""
    t = np.asarray(t); T = np.asarray(T)
    dt_arr = np.diff(t)
    dT = np.diff(T)
    slope = dT / dt_arr
    rise = slope[slope > 0]
    fall = -slope[slope < 0]
    max_rise = rise.max() if rise.size else 0.0
    max_fall = fall.max() if fall.size else 0.0
    peak_idx = int(np.argmax(T))
    # 150~190 ℃ 停留时间：升温段首次达到 150 与 190 的时刻差（线性插值）
    t_150 = _first_cross_up(t, T, 150.0, peak_idx)
    t_190 = _first_cross_up(t, T, 190.0, peak_idx)
    dwell_time = max(0.0, t_190 - t_150)
    # >217 ℃ 时间：首次升到 217 到最后一次回落到 217 的时刻差
    t_up = _first_cross_up(t, T, 217.0, peak_idx)
    t_down = _last_cross_down(t, T, 217.0, peak_idx)
    over_time = max(0.0, t_down - t_up)
    peak = float(T.max())
    feasible = (
        max_rise <= limits['rise_slope_max'] + 1e-9 and
        max_fall <= limits['fall_slope_max'] + 1e-9 and
        limits['dwell_150_190_min'] <= dwell_time <= limits['dwell_150_190_max'] and
        limits['over_217_min'] <= over_time <= limits['over_217_max'] and
        limits['peak_min'] <= peak <= limits['peak_max']
    )
    return {
        'max_rise_slope': max_rise,
        'max_fall_slope': max_fall,
        'dwell_150_190': dwell_time,
        'over_217_time': over_time,
        'peak_temp': peak,
        'feasible': feasible,
    }


def _first_cross_up(t, T, level, peak_idx):
    """升温段首次达到 level 的时刻（线性插值）。"""
    seg_t = t[:peak_idx + 1]
    seg_T = T[:peak_idx + 1]
    above = np.where(seg_T >= level)[0]
    if above.size == 0:
        return np.inf
    i = above[0]
    if i == 0 or seg_T[i - 1] >= level:
        return float(seg_t[i])
    t0, t1 = seg_t[i - 1], seg_t[i]
    T0, T1 = seg_T[i - 1], seg_T[i]
    return float(t0 + (level - T0) / (T1 - T0) * (t1 - t0))


def _last_cross_down(t, T, level, peak_idx):
    """峰值后最后一次回落到 level 的时刻（线性插值）。"""
    seg_t = t[peak_idx:]
    seg_T = T[peak_idx:]
    below = np.where(seg_T <= level)[0]
    if below.size == 0:
        return float(t[-1])
    i = below[0]
    if i == 0:
        return float(seg_t[0])
    t0, t1 = seg_t[i - 1], seg_t[i]
    T0, T1 = seg_T[i - 1], seg_T[i]
    return float(t0 + (level - T0) / (T1 - T0) * (t1 - t0))


def area_over_217_to_peak(t, T):
    """超过 217 ℃ 到峰值温度所围面积（℃·s），即问题 3/4 的目标函数。"""
    t = np.asarray(t); T = np.asarray(T)
    peak_idx = int(np.argmax(T))
    mask = (T > 217.0) & (np.arange(len(T)) <= peak_idx)
    if not mask.any():
        return 0.0, None
    idx = np.where(mask)[0]
    lo, hi = idx[0], idx[-1]
    seg_t = t[lo:hi + 1]
    seg_T = T[lo:hi + 1]
    area = float(np.trapezoid(seg_T - 217.0, seg_t))
    return area, (int(lo), int(hi))


if __name__ == '__main__':
    print(f"FURNACE_LENGTH = {FURNACE_LENGTH:.2f} cm")
    print("ZONE_START:", [round(z, 2) for z in ZONE_START])
    print("zone3 midpoint x =", zone_midpoint_x(3))
    print("zone8 end x =", ZONE_END[7])
