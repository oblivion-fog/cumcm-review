"""
solve_p1.py
问题1：吸收塔建于镜场中心 (0,0)，所有定日镜 6m×6m、安装高度 4m，
给定 1745 面镜坐标（见附件）。计算：
  1) 年平均光学效率
  2) 年平均输出热功率 (MW)
  3) 单位镜面面积年平均输出热功率 (kW/m2)
并按表1(逐月)、表2(年度) 写入 csv。

直接运行：python solve_p1.py
复用模块：solar.py / optics.py / utils.py
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from optics import compute_field
from utils import load_attachment, save_tables_csv, plot_layout, plot_efficiency_bars

# ----- 路径 -----
BASE = r'C:/Users/miwus/Desktop/0学习资料/un study/2Math Model/lesson resource/评述'
ATT = os.path.join(BASE, r'23A/2023 国赛A题（本科生题）/附件.xlsx')
RES = os.path.join(BASE, r'output/23A/results'.replace('output/23A', 'outputs/23A'))
RES = os.path.join(BASE, r'outputs/23A/results')
FIG = os.path.join(BASE, r'outputs/23A/figures')
os.makedirs(RES, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

# ----- 问题1 参数 -----
TOWER = np.array([0.0, 0.0, 80.0])      # 塔在镜场中心，塔高 80m
W = H = 6.0                              # 镜 6m×6m
Z = 4.0                                  # 安装高度 4m


def main():
    xy = load_attachment(ATT)            # (N,2) 坐标
    N = xy.shape[0]
    centers = np.zeros((N, 3))
    centers[:, 0] = xy[:, 0]
    centers[:, 1] = xy[:, 1]
    centers[:, 2] = Z
    widths = np.full(N, W)
    heights = np.full(N, H)

    print(f'[P1] 镜数={N}，塔位={TOWER}，镜尺寸={W}x{H}，安装高={Z}')

    res = compute_field(centers, widths, heights, TOWER,
                        Gx=5, Gy=5, sigma=6.5e-3, trunc_K=13,
                        adj_radius=25.0, include_tower=True, verbose=True)

    # 终端汇总
    print('\n[P1] ===== 年度结果 =====')
    print(f'  年平均光学效率      η = {res["annual_eta"]:.4f}')
    print(f'  年平均余弦效率        = {res["annual_cos"]:.4f}')
    print(f'  年平均阴影遮挡效率    = {res["annual_sb"]:.4f}')
    print(f'  年平均截断效率        = {res["annual_tr"]:.4f}')
    print(f'  年平均输出热功率  P   = {res["annual_power_MW"]:.4f} MW')
    print(f'  单位面积年功率        = {res["annual_unit"]:.4f} kW/m2')
    print(f'  总镜面面积            = {res["total_area"]:.1f} m2')

    # 写 csv（表1/表2）
    csv_path = os.path.join(RES, 'p1_monthly_annual.csv')
    save_tables_csv(res, csv_path)
    print(f'\n[P1] 已写入 {csv_path}')

    # 图
    bfig = os.path.join(FIG, 'p1_efficiency_components.png')
    plot_efficiency_bars(res, path=bfig)
    lfig = os.path.join(FIG, 'p1_layout.png')
    plot_layout(centers, widths, TOWER, title='问题1 镜场俯视图(塔在中心)', path=lfig)
    print(f'[P1] 已写入 {bfig} , {lfig}')

    # 保存年度数值到简单文本，方便对照
    with open(os.path.join(RES, 'p1_summary.txt'), 'w', encoding='utf-8') as f:
        f.write(f'N={N}\n')
        f.write(f'annual_eta={res["annual_eta"]:.4f}\n')
        f.write(f'annual_power_MW={res["annual_power_MW"]:.4f}\n')
        f.write(f'annual_unit={res["annual_unit"]:.4f}\n')


if __name__ == '__main__':
    main()
