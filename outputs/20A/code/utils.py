"""
utils.py
=========
数据读取、标定、误差评估与绘图工具（2020 国赛 A 题复现）
"""
import os
import numpy as np
import pandas as pd
import thermal_model as tm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# 中文字体（避免图上中文方块）
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei',
                                   'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# __file__ 位于 .../评述/outputs/20A/code/utils.py -> 上溯三级(delete last 3 parts)到 .../评述
_HERE = os.path.abspath(__file__)
_PARTS = _HERE.split(os.sep)
# parts: [... '评述', 'outputs', '20A', 'code', 'utils.py']
BASE = os.sep.join(_PARTS[:-4])   # 去掉 code / 20A / outputs / utils.py -> 到 '评述'
DATA_DIR = os.path.join(BASE, '20A', '2020年国赛A题- 炉温曲线')
EXP_XLSX = os.path.join(DATA_DIR, '附件.xlsx')
RESULT_CSV = os.path.join(DATA_DIR, 'result.csv')
FIG_DIR = os.path.join(BASE, 'outputs', '20A', 'figures')
RES_DIR = os.path.join(BASE, 'outputs', '20A', 'results')


def read_experiment():
    """读取附件.xlsx 实验炉温曲线。返回 (t, T) 数组，t 为进入炉后的绝对时间(s)。"""
    df = pd.read_excel(EXP_XLSX, sheet_name='Sheet1')
    t = df.iloc[:, 0].values.astype(float)
    T = df.iloc[:, 1].values.astype(float)
    return t, T


def compute_rmse(t_sim, T_sim, t_exp, T_exp):
    """将仿真插值到实验时间点，计算 RMSE(°C) 与 MAE。"""
    T_interp = np.interp(t_exp, t_sim, T_sim)
    rmse = float(np.sqrt(np.mean((T_interp - T_exp) ** 2)))
    mae = float(np.mean(np.abs(T_interp - T_exp)))
    return rmse, mae


def savefig(fig, name):
    os.makedirs(FIG_DIR, exist_ok=True)
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=130, bbox_inches='tight')
    plt.close(fig)
    return path


def plot_curve(t, T, title, name, exp=None, extra=None):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(t, T, '-', color='#c0392b', lw=1.8, label='仿真炉温曲线')
    if exp is not None:
        ax.plot(exp[0], exp[1], '--', color='#2c3e50', lw=1.0, label='实验实测')
    if extra is not None:
        for tt, TT, lab, c in extra:
            ax.plot(tt, TT, '-', color=c, lw=1.4, label=lab)
    # 制程界限参考线
    ax.axhline(217, color='gray', ls=':', lw=1)
    ax.axhline(240, color='gray', ls=':', lw=1)
    ax.axhline(250, color='gray', ls=':', lw=1)
    ax.set_xlabel('时间 t (s)')
    ax.set_ylabel('焊接区域中心温度 (°C)')
    ax.set_title(title)
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(alpha=0.3)
    return savefig(fig, name)


def plot_p1_curve(grid, Tc, te, Ts, results, name):
    """问题1炉温曲线图：标注四个特征点与峰值。"""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(te, Ts, '-', color='#c0392b', lw=1.8, label='焊接区域中心温度')
    ax.axhline(217, color='gray', ls=':', lw=1)
    ax.axhline(240, color='gray', ls=':', lw=1)
    ax.axhline(250, color='gray', ls=':', lw=1)
    # 特征点标注
    for name_i, v in results.items():
        if name_i == '峰值温度':
            continue
        x_cm = dict(zip(['小温区3中点', '小温区6中点', '小温区7中点', '小温区8结束处'],
                        [tm.zone_midpoint_x(3), tm.zone_midpoint_x(6),
                         tm.zone_midpoint_x(7), tm.ZONE_END[7]]))[name_i]
        t_i = x_cm / (78.0 / 60.0)
        ax.plot(t_i, v, 'o', color='#2471a3', ms=6)
        ax.annotate(f'{name_i}\n{v:.2f} ℃', (t_i, v),
                    textcoords='offset points', xytext=(8, -14), fontsize=8,
                    color='#2471a3')
    pk = results['峰值温度']
    ax.plot(te[np.argmax(Ts)], pk, '^', color='#e67e22', ms=9)
    ax.annotate(f'峰值 {pk:.2f} ℃', (te[np.argmax(Ts)], pk),
                textcoords='offset points', xytext=(10, 8), fontsize=9,
                color='#e67e22')
    ax.set_xlabel('时间 t (s)')
    ax.set_ylabel('焊接区域中心温度 (℃)')
    ax.set_title('问题1 炉温曲线（v=78 cm/min，温区 173/198/230/257）')
    ax.legend(loc='upper left', fontsize=9)
    ax.grid(alpha=0.3)
    return savefig(fig, name)


if __name__ == '__main__':
    t, T = read_experiment()
    print('experiment points:', len(t), 't in [%.1f, %.1f], T in [%.1f, %.1f]' %
          (t[0], t[-1], T.min(), T.max()))
