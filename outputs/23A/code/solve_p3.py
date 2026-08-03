# -*- coding: utf-8 -*-
"""
solve_p3.py
===========
2023A 问题3：定日镜尺寸与安装高度可以不同（同一环带相同），
在额定 60 MW 下最大化单位镜面面积年平均输出热功率。

布局：以原点为中心的同心环带三角排布，按径向分区：
    内带小镜（间距紧）、外带大镜（间距松）；安装高度分区取 7 种。
评估：60 个时点（每月 21 日 9:00~15:00）的光学效率与功率，
      按镜效率降序贪心选镜直至达到额定功率。
A127 论文结果：61.8593 MW、0.5307 kW/m2、吸收塔 (0,-79)、
      7 种安装高度、定日镜总面数 2846。
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import mirror_efficiency, greedy_select, FULL_TIMES, RATED_kW


def build_zones(w_list, z_list, r_edges, extra=5.0, inner=100.0, outer=350.0):
    """按环带生成镜场（每带镜宽/高/安装高一致）。

    返回 centers(N,3), widths(N), heights(N), z(N)。
    """
    centers, widths, heights, zs = [], [], [], []
    for band in range(len(w_list)):
        w = w_list[band]
        z = z_list[band]
        spacing = w + extra
        dr = spacing * np.sqrt(3) / 2.0
        R0, R1 = r_edges[band], r_edges[band + 1]
        R = R0
        while R <= R1:
            dtheta = spacing / R
            n = max(int(2 * np.pi / dtheta), 1)
            theta = np.linspace(0, 2 * np.pi, n, endpoint=False) + (R / dr * 0.3)
            x = R * np.cos(theta)
            y = R * np.sin(theta)
            centers.append(np.stack([x, y], axis=1))
            widths.append(np.full(n, w))
            heights.append(np.full(n, w))
            zs.append(np.full(n, z))
            R += dr
    centers = np.vstack(centers)
    widths = np.concatenate(widths)
    heights = np.concatenate(heights)
    zs = np.concatenate(zs)
    r0 = np.sqrt(centers[:, 0] ** 2 + centers[:, 1] ** 2)
    mask = (r0 <= outer) & (r0 >= inner)
    return (np.column_stack([centers[mask], zs[mask]]),
            widths[mask], heights[mask], zs[mask])


def evaluate(centers, widths, heights, z, tower):
    """全 60 时点评估并贪心选镜，返回汇总 dict。"""
    eta_i, P_i, area, at = mirror_efficiency(centers, widths, heights,
                                             tower, FULL_TIMES,
                                             Gx=3, Gy=3, sigma=6.5e-3,
                                             adj_radius=25.0)
    sel, cP, cA, unit = greedy_select(eta_i, P_i, area, RATED_kW)
    return dict(N=int(sel.sum()), power_kW=float(cP), total_area=float(cA),
                unit=float(unit), meet=cP >= RATED_kW, eta=eta_i, sel=sel)


def main():
    tower = np.array([0.0, 0.0, 80.0])
    # 方案1：内带小镜密排 → 外带大镜（安装高随带升高，7 级中的 3 级主用）
    w_list = [4.5, 5.0, 5.5, 6.0]
    z_list = [2.5, 3.0, 3.5, 4.0]
    r_edges = [100.0, 180.0, 260.0, 320.0, 350.0]
    print('=== 2023A 问题3（分区变尺寸/变高）===')
    best = None
    for scheme in range(2):
        if scheme == 0:
            # 7 种安装高度（对齐 A127），内圈大镜外圈小镜
            wl = [6.0, 5.75, 5.5, 5.25, 5.0, 4.75, 4.5]
            zl = [2.25, 2.5, 2.75, 3.0, 3.25, 3.5, 4.0]
            re = [100.0, 130.0, 170.0, 210.0, 260.0, 300.0, 330.0, 350.0]
        elif scheme == 1:
            wl = [4.5, 4.75, 5.0, 5.25, 5.5, 5.75, 6.0]
            zl = [2.25, 2.5, 2.75, 3.0, 3.25, 3.5, 4.0]
            re = [100.0, 130.0, 170.0, 210.0, 260.0, 300.0, 330.0, 350.0]
        c, wd, hh, zz = build_zones(wl, zl, re)
        r = evaluate(c, wd, hh, zz, tower)
        print(f'方案{scheme}: N={r["N"]} P={r["power_kW"] / 1000:.4f} MW '
              f'unit={r["unit"]:.4f} kW/m2 总面积={r["total_area"]:.0f} '
              f'meet={r["meet"]}')
        if r['meet'] and (best is None or r['unit'] > best[1]):
            best = (scheme, r['unit'], r)
    if best:
        s, u, r = best
        print(f'\n最优方案{ s}：unit={u:.4f}，N={r["N"]}，'
              f'P={r["power_kW"] / 1000:.4f} MW')
        print(f'A127: 61.8593 MW, 0.5307 kW/m2, 2846 面, 塔 (0,-79)')
        print(f'unit 偏差 = {100 * (u - 0.5307) / 0.5307:+.2f}%')
        with open(os.path.join(os.path.dirname(os.path.dirname(
                  os.path.abspath(__file__))), 'results', 'p3_summary.txt'),
                  'w', encoding='utf-8') as f:
            f.write(f'方案{s}\n')
            f.write(f'N={r["N"]}\n')
            f.write(f'power_MW={r["power_kW"] / 1000:.4f}\n')
            f.write(f'unit={u:.4f}\n')
            f.write(f'total_area={r["total_area"]:.1f}\n')
        print('已写入 results/p3_summary.txt')


if __name__ == '__main__':
    main()
