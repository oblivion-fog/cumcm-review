# -*- coding: utf-8 -*-
"""
solve_calibrate.py
==================
用附件实验数据最小二乘标定一维热传导模型的参数 (a, A, B1, B2)，
对齐优秀论文 A147 的标定方法。

参数含义：
    a  : 炉前区域保持 25 ℃ 的长度（cm）
    A  : 焊接区域热扩散系数（m^2/s）
    B1 : 加热段表面换热参数（1/m）
    B2 : 冷却段表面换热参数（1/m）
"""
import numpy as np
from scipy.optimize import differential_evolution
import thermal_model as tm
import utils

EXP_SET = [175, 175, 175, 175, 175, 195, 235, 255, 255, 25, 25]
EXP_V = 70.0


def rmse_for_logp(logp):
    """输入 log 空间参数，返回模拟与附件的 RMSE。"""
    a = float(logp[0])
    A = 10.0 ** logp[1]
    B1 = 10.0 ** logp[2]
    B2 = 10.0 ** logp[3]
    t_exp, T_exp = utils.read_experiment()
    grid, Tc = tm.simulate(EXP_SET, EXP_V, A, B1, B2, a,
                           t_eval=t_exp, n_space=30, dt=0.2)
    Ts = np.interp(t_exp, grid, Tc)
    return float(np.sqrt(np.mean((Ts - T_exp) ** 2)))


def main():
    # 参数边界：a(cm), log10(A), log10(B1), log10(B2)
    bounds = [(0.5, 20.0), (-8.0, -4.5), (0.0, 3.0), (0.0, 3.0)]
    t_exp, T_exp = utils.read_experiment()
    print(f'附件数据点: {len(t_exp)}，t 范围 [{t_exp[0]}, {t_exp[-1]}]')

    res = differential_evolution(
        rmse_for_logp, bounds,
        seed=0, maxiter=25, popsize=10,
        tol=1e-5, polish=True, workers=1,
    )
    a = res.x[0]
    A = 10.0 ** res.x[1]
    B1 = 10.0 ** res.x[2]
    B2 = 10.0 ** res.x[3]
    rmse = rmse_for_logp(res.x)
    print(f'\n标定结果: a={a:.4f} cm, A={A:.4e} m^2/s, '
          f'B1={B1:.3f} 1/m, B2={B2:.3f} 1/m')
    print(f'RMSE = {rmse:.3f} ℃')

    # 输出曲线对比与峰值
    grid, Tc = tm.simulate(EXP_SET, EXP_V, A, B1, B2, a,
                           t_eval=t_exp, n_space=30, dt=0.2)
    Ts = np.interp(t_exp, grid, Tc)
    mae = float(np.mean(np.abs(Ts - T_exp)))
    print(f'MAE = {mae:.3f} ℃，模拟峰值 = {Ts.max():.2f} ℃ '
          f'@t={t_exp[np.argmax(Ts)]:.1f} s，实测峰值 = {T_exp.max():.2f} ℃')

    utils.plot_curve(grid, Tc, '标定：一维热传导模型 vs 附件实测 (v=70 cm/min)',
                     'calibration.png', exp=(t_exp, T_exp))
    with open(utils.RES_DIR + '/calibration_k.txt', 'w', encoding='utf-8') as f:
        f.write(f'a = {a:.4f} cm\n')
        f.write(f'A = {A:.4e} m^2/s\n')
        f.write(f'B1 = {B1:.3f} 1/m\n')
        f.write(f'B2 = {B2:.3f} 1/m\n')
        f.write(f'RMSE = {rmse:.3f} C\n')
        f.write(f'MAE = {mae:.3f} C\n')
    print('已写入 results/calibration_k.txt')


if __name__ == '__main__':
    main()
