# -*- coding: utf-8 -*-
"""
solve_p2.py
===========
2020A 问题2：温区设定 182/203/237/254（10~11=25）下，
求满足制程界限的最大过炉速度。A147 论文结果为 76 cm/min。
"""
import numpy as np
import thermal_model as tm
import utils

SET2 = [182, 182, 182, 182, 182, 203, 237, 254, 254, 25, 25]

# 标定参数（同问题1）
A = 3.0e-8
B1 = 50.0
B2 = 10.0
A_PARA = 7.0


def curve_metrics(v_cmpmm: float):
    """给定速度，返回 (指标dict, 峰值时刻)。"""
    t_exit = tm.FURNACE_LENGTH / (v_cmpmm / 60.0)
    te = np.linspace(0.0, t_exit, 3000)
    grid, Tc = tm.simulate(SET2, v_cmpmm, A, B1, B2, A_PARA,
                           t_eval=te, n_space=30, dt=0.2)
    Ts = np.interp(te, grid, Tc)
    met = tm.evaluate_curve(te, Ts)
    return met, float(te[np.argmax(Ts)])


def main():
    print('=== 2020A 问题2（温区 182/203/237/254）===')
    # 二分搜索最大可行速度
    lo, hi = 55.0, 120.0
    best_v = None
    best_met = None
    for _ in range(60):
        mid = (lo + hi) / 2.0
        met, _ = curve_metrics(mid)
        if met['feasible']:
            best_v, best_met = mid, met
            lo = mid
        else:
            hi = mid
    print(f'最大过炉速度 = {best_v:.4f} cm/min（A147 = 76 cm/min）')
    for k, v in best_met.items():
        print(f'  {k} = {v}')
    # 对照表
    diff = best_v - 76.0
    print(f'与 A147 偏差 = {diff:+.4f} cm/min ({100 * diff / 76.0:+.2f}%)')
    with open(utils.RES_DIR + '/p2_results.txt', 'w', encoding='utf-8') as f:
        f.write(f'v_max = {best_v:.4f} cm/min\n')
        f.write(f'A147 = 76 cm/min，偏差 = {diff:+.4f} '
                f'({100 * diff / 76.0:+.2f}%)\n')
        for k, v in best_met.items():
            f.write(f'{k} = {v}\n')
    # 图：最大速度下的炉温曲线
    t_exit = tm.FURNACE_LENGTH / (best_v / 60.0)
    te = np.linspace(0.0, t_exit, 3000)
    grid, Tc = tm.simulate(SET2, best_v, A, B1, B2, A_PARA,
                           t_eval=te, n_space=30, dt=0.2)
    Ts = np.interp(te, grid, Tc)
    utils.plot_curve(te, Ts,
                     f'问题2 最大速度下的炉温曲线（v={best_v:.2f} cm/min）',
                     'p2_max_speed_curve.png')


if __name__ == '__main__':
    main()
