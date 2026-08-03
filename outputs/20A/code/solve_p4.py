# -*- coding: utf-8 -*-
"""
solve_p4.py
===========
2020A 问题4：在问题3基础上增加“以峰值温度为中心线两侧超过 217 ℃
的炉温曲线尽量对称”目标，按 1:1 权重线性加权为单目标优化。

目标：
    z1 = 超过 217 ℃ 到峰值的面积（℃·s）
    z2 = 对称性指标 = mean( (T(t) - T(L+R-t))^2 )，t ∈ [L, (L+R)/2]，
         L/R 为首次/末次达到 217 ℃ 的时刻
    min z = z1 / max_z1 + z2 / max_z2（max 用采样样本近似）

A147 论文结果：温区 (183,197,240,264,25)，v=94 cm/min，Z=0.99386。
"""
import numpy as np
from scipy.optimize import differential_evolution
import thermal_model as tm
import utils

A = 3.0e-8
B1 = 50.0
B2 = 10.0
A_PARA = 7.0
BOUNDS = [(165.0, 185.0), (185.0, 205.0), (225.0, 245.0),
          (245.0, 265.0), (65.0, 100.0)]

# 归一化尺度（由预采样估计，见 main 中 estimate_scales）
SCALE_Z1 = 500.0
SCALE_Z2 = 60.0


def build_set(t15, t6, t7, t89):
    return [t15, t15, t15, t15, t15, t6, t7, t89, t89, 25.0, 25.0]


def simulate_curve(set_temps, v):
    te = np.linspace(0.0, tm.FURNACE_LENGTH / (v / 60.0), 2500)
    grid, Tc = tm.simulate(set_temps, v, A, B1, B2, A_PARA,
                           t_eval=te, n_space=30, dt=0.2)
    Ts = np.interp(te, grid, Tc)
    return te, Ts


def symmetry_metric(te, Ts, level=217.0):
    """对称性指标 z2：峰值中心线两侧温度偏差平方的均值。"""
    peak_idx = int(np.argmax(Ts))
    above = np.where(Ts >= level)[0]
    if above.size == 0:
        return 1e6
    L = float(te[above[0]])
    R = float(te[above[-1]])
    half = (L + R) / 2.0
    t_left = np.linspace(L, half, 80)
    t_right = L + R - t_left
    diff = np.interp(t_left, te, Ts) - np.interp(t_right, te, Ts)
    return float(np.mean(diff ** 2))


def objective(x):
    t15, t6, t7, t89, v = x
    set_temps = build_set(t15, t6, t7, t89)
    te, Ts = simulate_curve(set_temps, v)
    met = tm.evaluate_curve(te, Ts)
    if not met['feasible']:
        return 1e5
    z1, _ = tm.area_over_217_to_peak(te, Ts)
    z2 = symmetry_metric(te, Ts)
    return z1 / SCALE_Z1 + z2 / SCALE_Z2


def estimate_scales(n=120):
    """随机采样可行解估计 z1/z2 的最大量级（用于归一化）。"""
    rng = np.random.default_rng(7)
    z1s, z2s = [], []
    for _ in range(n):
        x = [rng.uniform(*b) for b in BOUNDS[:4]] + [rng.uniform(65, 100)]
        set_temps = build_set(*x[:4])
        te, Ts = simulate_curve(set_temps, x[4])
        met = tm.evaluate_curve(te, Ts)
        if not met['feasible']:
            continue
        z1, _ = tm.area_over_217_to_peak(te, Ts)
        z2 = symmetry_metric(te, Ts)
        z1s.append(z1)
        z2s.append(z2)
    return (max(z1s) if z1s else 500.0,
            max(z2s) if z2s else 60.0)


def main():
    print('=== 2020A 问题4（面积最小 + 对称性）===')
    global SCALE_Z1, SCALE_Z2
    m1, m2 = estimate_scales()
    SCALE_Z1, SCALE_Z2 = m1, m2
    print(f'归一化尺度: max_z1={m1:.1f}, max_z2={m2:.1f}')
    res = differential_evolution(objective, BOUNDS, seed=1,
                                 maxiter=40, popsize=12,
                                 tol=1e-4, polish=True)
    t15, t6, t7, t89, v = res.x
    set_temps = build_set(t15, t6, t7, t89)
    te, Ts = simulate_curve(set_temps, v)
    z1, _ = tm.area_over_217_to_peak(te, Ts)
    z2 = symmetry_metric(te, Ts)
    z = z1 / SCALE_Z1 + z2 / SCALE_Z2
    met = tm.evaluate_curve(te, Ts)
    print(f'最优温区 (u1-5,u6,u7,u8-9,u10-11) = '
          f'({t15:.1f}, {t6:.1f}, {t7:.1f}, {t89:.1f}, 25)')
    print(f'最优速度 v = {v:.2f} cm/min（A147 = 94）')
    print(f'面积 z1 = {z1:.3f} ℃·s，对称性 z2 = {z2:.3f}，'
          f'加权目标 Z = {z:.5f}（A147 Z = 0.99386）')
    print(f'制程指标：{met}')
    with open(utils.RES_DIR + '/p4_results.txt', 'w', encoding='utf-8') as f:
        f.write(f'u1-5={t15:.3f}, u6={t6:.3f}, u7={t7:.3f}, '
                f'u8-9={t89:.3f}, u10-11=25\n')
        f.write(f'v = {v:.4f} cm/min\n')
        f.write(f'z1(area) = {z1:.4f} C*s\n')
        f.write(f'z2(sym) = {z2:.4f}\n')
        f.write(f'Z = {z:.5f}\n')
        f.write('A147: (183,197,240,264,25), v=94, Z=0.99386\n')
    utils.plot_curve(te, Ts,
                     f'问题4 最优炉温曲线（z1={z1:.1f}，z2={z2:.2f}，v={v:.1f}）',
                     'p4_optimal_curve.png')
    print('已写入 results/p4_results.txt 与 figures/p4_optimal_curve.png')


if __name__ == '__main__':
    main()
