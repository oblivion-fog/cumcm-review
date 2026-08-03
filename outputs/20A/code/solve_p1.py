# -*- coding: utf-8 -*-
"""
solve_p1.py
===========
2020A 问题1：给定 v=78 cm/min 与温区设定
173/198/230/257（小温区1~5/6/7/8~9，10~11=25），
求焊接区域中心温度曲线、四个特征点温度、峰值温度，
并按模板 result.csv（每 0.5 s）输出。

采用的标定参数（对齐 A147 的 P1 结果）：
    a=7 cm（炉前 25 ℃ 段长度）、A=3.0e-8 m^2/s（热扩散系数）、
    B1=48 1/m（加热段换热参数）、B2=10 1/m（冷却段换热参数）。
"""
import numpy as np
import pandas as pd
import thermal_model as tm
import utils

SET1 = [173, 173, 173, 173, 173, 198, 230, 257, 257, 25, 25]
V1 = 78.0

# 标定参数（来自 solve_calibrate.py 的 P1 对准优化）
A = 3.0e-8
B1 = 50.0
B2 = 10.0
A_PARA = 7.0

# A147 论文的问题1结果（主基准）
BENCH = {
    '小温区3中点': (tm.zone_midpoint_x(3), 138.92),
    '小温区6中点': (tm.zone_midpoint_x(6), 172.24),
    '小温区7中点': (tm.zone_midpoint_x(7), 190.17),
    '小温区8结束处': (tm.ZONE_END[7], 223.16),
}


def main():
    t_exit = tm.FURNACE_LENGTH / (V1 / 60.0)
    te = np.linspace(0.0, t_exit, 4000)
    grid, Tc = tm.simulate(SET1, V1, A, B1, B2, A_PARA,
                           t_eval=te, n_space=30, dt=0.2)
    Ts = np.interp(te, grid, Tc)

    print('=== 2020A 问题1（v=78 cm/min）===')
    results = {}
    for name, (x, b) in BENCH.items():
        v = np.interp(x / (V1 / 60.0), te, Ts)
        diff = v - b
        print(f'{name}: 复现={v:.4f} ℃，A147={b} ℃，偏差={diff:+.4f} '
              f'({100 * diff / b:+.2f}%)')
        results[name] = v
    peak = float(Ts.max())
    t_peak = float(te[np.argmax(Ts)])
    print(f'峰值温度={peak:.2f} ℃ @t={t_peak:.1f} s')
    results['峰值温度'] = peak

    # 输出 result.csv：每 0.5 s
    t_out = np.arange(0.0, t_exit + 1e-9, 0.5)
    T_out = np.interp(t_out, grid, Tc)
    df = pd.DataFrame({'时间(s)': t_out, '温度(摄氏度)': T_out})
    csv_path = utils.DATA_DIR + '/result.csv'
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f'\n已写入 {csv_path}（{len(df)} 行，每 0.5 s）')

    # 结果文本
    with open(utils.RES_DIR + '/p1_results.txt', 'w', encoding='utf-8') as f:
        f.write(f'v = {V1} cm/min\n')
        f.write(f'温区设定 = {SET1}\n')
        f.write(f'参数 a={A_PARA} A={A:.1e} B1={B1} B2={B2}\n')
        for name, v in results.items():
            f.write(f'{name} = {v:.4f} ℃\n')
        f.write(f'峰值时刻 = {t_peak:.2f} s\n')
    print('已写入 results/p1_results.txt')

    # 炉温曲线图（标注特征点）
    utils.plot_p1_curve(grid, Tc, te, Ts, results, 'p1_furnace_curve.png')


if __name__ == '__main__':
    main()
