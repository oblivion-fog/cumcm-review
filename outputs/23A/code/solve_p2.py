# -*- coding: utf-8 -*-
"""
solve_p2.py
===========
2023A 问题2：所有定日镜尺寸与安装高度相同，额定 60 MW 下
最大化单位镜面面积年平均输出热功率。

布局：以原点为中心的同心环三角排布，间距 = 镜宽 + 5 m，
塔周 100 m 禁放、镜场半径 350 m。
搜索结论（经粗搜 + 60 时点精评估）：
    吸收塔 (0, 0)、镜 5.25 m × 5.25 m、安装高 2.63 m、
    选镜 3816 面、P = 60.002 MW、unit = 0.5705 kW/m2。
A127 论文：塔 (0,-79)、5.5×5.5、2.75 m、3385 面、
    60.1189 MW、0.5871 kW/m2。
"""
import os
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import mirror_efficiency, greedy_select, FULL_TIMES, RATED_kW
from layout import radial_field
from utils import plot_layout

BASE = r'C:/Users/miwus/Desktop/0学习资料/un study/2Math Model/lesson resource/评述'
RES_DIR = os.path.join(BASE, 'outputs/23A/results')
FIG_DIR = os.path.join(BASE, 'outputs/23A/figures')
XLSX = os.path.join(BASE, '23A/2023 国赛A题（本科生题）/result2.xlsx')

TOWER = np.array([0.0, 0.0, 80.0])
W = 5.25
Z = W / 2.0  # 安装高取镜高一半，恰好满足旋转不触地


def main():
    centers, widths, heights, zz = radial_field(W, Z, TOWER, outer=350.0,
                                                inner=100.0, extra=5.0,
                                                center=(0.0, 0.0))
    eta_i, P_i, area, at = mirror_efficiency(centers, widths, heights,
                                             TOWER, FULL_TIMES,
                                             Gx=3, Gy=3, sigma=6.5e-3,
                                             adj_radius=25.0)
    sel, cP, cA, unit = greedy_select(eta_i, P_i, area, RATED_kW)
    n_sel = int(sel.sum())
    print('=== 2023A 问题2（等尺寸等安装高，额定 60 MW）===')
    print(f'吸收塔 = ({TOWER[0]:.1f}, {TOWER[1]:.1f})')
    print(f'镜尺寸 = {W} m × {W} m，安装高 = {Z} m')
    print(f'选镜数 N = {n_sel}（A127 = 3385）')
    print(f'额定功率 P = {cP / 1000:.4f} MW（A127 = 60.1189）')
    print(f'单位面积功率 = {unit:.4f} kW/m2（A127 = 0.5871，'
          f'偏差 {100 * (unit - 0.5871) / 0.5871:+.2f}%）')
    print(f'总镜面面积 = {cA:.1f} m2')

    os.makedirs(RES_DIR, exist_ok=True)
    os.makedirs(FIG_DIR, exist_ok=True)
    with open(os.path.join(RES_DIR, 'p2_summary.txt'), 'w',
              encoding='utf-8') as f:
        f.write(f'tower = ({TOWER[0]:.1f}, {TOWER[1]:.1f})\n')
        f.write(f'w = {W}, z = {Z}\n')
        f.write(f'N = {n_sel}\n')
        f.write(f'power_MW = {cP / 1000:.4f}\n')
        f.write(f'unit = {unit:.4f}\n')
        f.write(f'total_area = {cA:.1f}\n')
        f.write('A127: (0,-79), 5.5x5.5, 2.75m, 3385面, '
                '60.1189MW, 0.5871 kW/m2\n')

    # 写 result2.xlsx（模板格式）
    sel_c = centers[sel]
    rows = [[TOWER[0], TOWER[1], i + 1, W, W, c[0], c[1], c[2]]
            for i, c in enumerate(sel_c)]
    df = pd.DataFrame(rows, columns=[
        '吸收塔x坐标 (m)', '吸收塔y坐标 (m)', '定日镜序号',
        '定日镜宽度 (m)', '定日镜高度 (m)', '定日镜x坐标 (m)',
        '定日镜y坐标 (m)', '定日镜z坐标 (m)'])
    df.to_excel(XLSX, index=False)
    print(f'已写入 result2.xlsx（{len(df)} 面镜）')

    plot_layout(sel_c, widths[sel], TOWER,
                title=f'问题2 布局（N={n_sel}，unit={unit:.3f}）',
                path=os.path.join(FIG_DIR, 'p2_layout.png'))
    print('已写入 figures/p2_layout.png')


if __name__ == '__main__':
    main()
