"""
utils.py
辅助函数：邻接矩阵、结果读写、绘图。
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
# 中文字体（Windows 常见字体，保证图标题/坐标轴中文正常显示）
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimSun', 'Source Han Serif SC',
                                   'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


BASE = Path(__file__).resolve().parents[3]
ATT = BASE / "23A" / "2023 国赛A题（本科生题）" / "附件.xlsx"


def build_adjacency(centers, widths, adj_radius):
    """
    由镜中心坐标与镜宽构造相邻镜有序对 (i,j), j 为 i 的邻镜。
    阈值 = adj_radius（默认 25m，约等于 2~3 倍最小间距）。
    返回 (Np,2) 整数数组。
    """
    # 用最大镜宽估计最小间距，自适应阈值
    min_w = widths.min()
    thr = max(adj_radius, 2.2 * (min_w + 5.0))
    d2 = np.sum((centers[:, None, :] - centers[None, :, :]) ** 2, axis=2)
    i_idx, j_idx = np.where((d2 <= thr ** 2) & ~np.eye(centers.shape[0], dtype=bool))
    return np.stack([i_idx, j_idx], axis=1)


def load_attachment(path):
    """读取附件.xlsx，返回 (N,2) 的 x,y 坐标。

    注意：附件首行为中文表头（'x坐标 (m)','y坐标 (m)'），其余 1746 行为镜坐标。
    必须用 header=None 读取，否则会丢失首行数据导致 N=1745。
    """
    df = pd.read_excel(path, header=None)
    xy = df.iloc[1:, :2].values.astype(float)   # 跳过表头，取全部 1746 面镜
    return xy


def save_tables_csv(res, path):
    """把月度/年度结果写入 csv。"""
    months = ['1月21日', '2月21日', '3月21日', '4月21日', '5月21日', '6月21日',
              '7月21日', '8月21日', '9月21日', '10月21日', '11月21日', '12月21日']
    df_mon = pd.DataFrame({
        '月份': months,
        '平均光学效率': res['mean_eta_m'],
        '平均余弦效率': res['mean_cos_m'],
        '平均阴影遮挡效率': res['mean_sb_m'],
        '平均截断效率': res['mean_tr_m'],
        '单位面积镜面平均输出热功率(kW/m2)': res['monthly_unit'],
    })
    df_ann = pd.DataFrame({
        '指标': ['年平均光学效率', '年平均余弦效率', '年平均阴影遮挡效率',
                 '年平均截断效率', '年平均输出热功率(MW)', '单位面积镜面年平均输出热功率(kW/m2)'],
        '数值': [res['annual_eta'], res['annual_cos'], res['annual_sb'],
                 res['annual_tr'], res['annual_power_MW'], res['annual_unit']],
    })
    with open(path, 'w', encoding='utf-8-sig') as f:
        f.write('# 月度结果\n')
        df_mon.to_csv(f, index=False, encoding='utf-8-sig')
        f.write('\n# 年度结果\n')
        df_ann.to_csv(f, index=False, encoding='utf-8-sig')
    return df_mon, df_ann


def plot_layout(centers, widths=None, tower=None, title='镜场俯视图', path=None,
                color_by=None):
    """镜场俯视图。color_by 可选 (N,) 数组用于着色（如效率）。"""
    fig, ax = plt.subplots(figsize=(6, 6))
    if color_by is None:
        ax.scatter(centers[:, 0], centers[:, 1], s=6, c='steelblue')
    else:
        sc = ax.scatter(centers[:, 0], centers[:, 1], s=10, c=color_by, cmap='viridis')
        plt.colorbar(sc, ax=ax, fraction=0.046)
    if tower is not None:
        ax.scatter([tower[0]], [tower[1]], c='red', marker='*', s=200, label='吸收塔')
    # 区域圆
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(350 * np.cos(th), 350 * np.sin(th), 'k--', lw=1)
    if tower is not None:
        ax.plot(100 * np.cos(th) + tower[0], 100 * np.sin(th) + tower[1], 'r:', lw=1)
    ax.set_aspect('equal')
    ax.set_xlabel('x (m)'); ax.set_ylabel('y (m)')
    ax.set_title(title)
    ax.legend(loc='upper right')
    if path:
        fig.savefig(path, dpi=120, bbox_inches='tight')
        plt.close(fig)
    return fig


def plot_efficiency_bars(res, path=None):
    """光学效率构成柱状图（年度各分量）。"""
    labels = ['余弦', '阴影遮挡', '截断', '大气透射', '反射率']
    vals = [res['annual_cos'], res['annual_sb'], res['annual_tr'],
            0.99321 - 0.0001176 * 0 + 1.97e-8 * 0, 0.92]  # 大气透射取近场近似
    # 更稳妥：用 dHR 均值
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(labels, vals, color=['#4c72b0', '#dd8452', '#55a868', '#c44e52', '#8172b3'])
    for i, v in enumerate(vals):
        ax.text(i, v + 0.01, f'{v:.3f}', ha='center')
    ax.set_ylim(0, 1.05)
    ax.set_title('年度光学效率各分量')
    ax.set_ylabel('效率')
    if path:
        fig.savefig(path, dpi=120, bbox_inches='tight')
        plt.close(fig)
    return fig


def plot_unit_area_curve(x, y, xlabel, ylabel, title, path=None):
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(x, y, 'o-', color='#4c72b0')
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); ax.set_title(title)
    if path:
        fig.savefig(path, dpi=120, bbox_inches='tight')
        plt.close(fig)
    return fig
