# -*- coding: utf-8 -*-
"""
solve_p3.py
===========
2020A 问题3：各温区设定温度与过炉速度均可调时，
使炉温曲线超过 217 ℃ 到峰值温度所覆盖面积最小。

优化变量：u1-5、u6、u7、u8-9（10~11 固定 25）与 v。
约束：制程界限（升温/降温斜率、150~190 ℃ 停留、>217 ℃ 时间、峰值 240~250 ℃），
      温区在实验设定 ±10 ℃ 内，v ∈ [65,100] cm/min。
A147 论文结果：面积 403.069 ℃·s，v=97 cm/min，
      温区 (185,203,238,265,25)。
"""
import numpy as np
from scipy.optimize import differential_evolution
import thermal_model as tm
import utils

A = 3.0e-8
B1 = 50.0
B2 = 10.0
A_PARA = 7.0

# 变量范围：u1-5, u6, u7, u8-9, v
BOUNDS = [(165.0, 185.0), (185.0, 205.0), (225.0, 245.0),
          (245.0, 265.0), (65.0, 100.0)]


def build_set(t15, t6, t7, t89):
    return [t15, t15, t15, t15, t15, t6, t7, t89, t89, 25.0, 25.0]


def objective(x):
    t15, t6, t7, t89, v = x
    set_temps = build_set(t15, t6, t7, t89)
    t_exit = tm.FURNACE_LENGTH / (v / 60.0)
    te = np.linspace(0.0, t_exit, 2500)
    grid, Tc = tm.simulate(set_temps, v, A, B1, B2, A_PARA,
                           t_eval=te, n_space=30, dt=0.2)
    Ts = np.interp(te, grid, Tc)
    met = tm.evaluate_curve(te, Ts)
    if not met['feasible']:
        # 制程不可行：按违规程度给惩罚
        pen = 0.0
        pen += max(0.0, met['max_rise_slope'] - 3.0) * 1000
        pen += max(0.0, met['max_fall_slope'] - 3.0) * 1000
        pen += max(0.0, 60.0 - met['dwell_150_190']) * 50
        pen += max(0.0, met['dwell_150_190'] - 120.0) * 50
        pen += max(0.0, 40.0 - met['over_217_time']) * 50
        pen += max(0.0, met['over_217_time'] - 90.0) * 50
        pen += max(0.0, 240.0 - met['peak_temp']) * 100
        pen += max(0.0, met['peak_temp'] - 250.0) * 100
        return 1e5 + pen
    area, _ = tm.area_over_217_to_peak(te, Ts)
    return float(area)


def main():
    print('=== 2020A 问题3（面积最小）===')
    res = differential_evolution(objective, BOUNDS, seed=0,
                                 maxiter=40, popsize=12,
                                 tol=1e-4, polish=True)
    t15, t6, t7, t89, v = res.x
    set_temps = build_set(t15, t6, t7, t89)
    t_exit = tm.FURNACE_LENGTH / (v / 60.0)
    te = np.linspace(0.0, t_exit, 2500)
    grid, Tc = tm.simulate(set_temps, v, A, B1, B2, A_PARA,
                           t_eval=te, n_space=30, dt=0.2)
    Ts = np.interp(te, grid, Tc)
    area, _ = tm.area_over_217_to_peak(te, Ts)
    met = tm.evaluate_curve(te, Ts)
    print(f'最优温区 (u1-5,u6,u7,u8-9,u10-11) = '
          f'({t15:.1f}, {t6:.1f}, {t7:.1f}, {t89:.1f}, 25)')
    print(f'最优速度 v = {v:.2f} cm/min（A147 = 97）')
    print(f'最小面积 = {area:.3f} ℃·s（A147 = 403.069）')
    print(f'偏差 = {100 * (area - 403.069) / 403.069:+.2f}%')
    print(f'制程指标：{met}')
    with open(utils.RES_DIR + '/p3_results.txt', 'w', encoding='utf-8') as f:
        f.write(f'u1-5={t15:.3f}, u6={t6:.3f}, u7={t7:.3f}, '
                f'u8-9={t89:.3f}, u10-11=25\n')
        f.write(f'v = {v:.4f} cm/min\n')
        f.write(f'area = {area:.4f} C*s\n')
        f.write(f'A147: area=403.069, v=97, '
                f'(185,203,238,265,25)\n')
        f.write(f'偏差 = {100 * (area - 403.069) / 403.069:.2f}%\n')
    # 最优炉温曲线图
    utils.plot_curve(te, Ts,
                     f'问题3 最优炉温曲线（面积={area:.1f} ℃·s, v={v:.1f}）',
                     'p3_optimal_curve.png')
    print('已写入 results/p3_results.txt 与 figures/p3_optimal_curve.png')


if __name__ == '__main__':
    main()
