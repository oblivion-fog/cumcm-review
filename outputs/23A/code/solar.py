"""
solar.py
太阳位置模型与法向直接辐射 DNI 计算（对应题目附录公式）。

所有角度单位：内部用弧度，对外接口传入/返回亦为弧度（DNI 返回 kW/m^2）。
坐标约定（镜场坐标系）：x 东、y 北、z 上。
太阳位置由赤纬角 delta、时角 omega、当地纬度 phi 推出。

关键公式（题目附录）：
    sin(alpha_s) = cos(delta) cos(phi) cos(omega) + sin(delta) sin(phi)
    cos(gamma_s) = (sin(delta) - sin(alpha_s) sin(phi)) / (cos(alpha_s) cos(phi))
    omega  = pi/12 * (ST - 12)
    sin(delta) = sin(23.45deg) * sin(2*pi*D/365)      # D 为以春分(3/21)为第0天起算的天数
    DNI = G0 * [a + b * exp(-c / sin(alpha_s))]
    a = 0.4237 - 0.00821*(6-H)^2
    b = 0.5055 + 0.00595*(6.5-H)^2
    c = 0.2711 + 0.01858*(2.5-H)^2
其中 G0 = 1.366 kW/m^2，H 为海拔(km)。
"""

import numpy as np

# 每月 21 日对应的 D（以春分 3/21 为第 0 天；负值表示春分之前，等价取模 365）
# 1/21:-59  2/21:-28  3/21:0   4/21:31  5/21:61  6/21:92
# 7/21:122  8/21:153  9/21:184 10/21:214 11/21:245 12/21:275
# 等价于 mod 365 的正数：306,337,0,31,61,92,122,153,184,214,245,275
MONTH_DAYS = np.array([306, 337, 0, 31, 61, 92, 122, 153, 184, 214, 245, 275])
MONTH_NAMES = ['1月21日', '2月21日', '3月21日', '4月21日', '5月21日', '6月21日',
               '7月21日', '8月21日', '9月21日', '10月21日', '11月21日', '12月21日']
TIMES = np.array([9.0, 10.5, 12.0, 13.5, 15.0])  # 当地时间


def solar_angles(D, ST, phi_deg=39.4):
    """
    给定 D(以春分为0的天数) 与当地时间 ST(小时)，返回该时刻的太阳几何量。
    返回字典：
        sin_as, cos_as      太阳高度角正弦/余弦
        sin_rs, cos_rs      太阳方位角正弦/余弦
        L_s                 入射太阳光方向单位向量(由天空指向地面)
        DNI                  法向直接辐射 kW/m^2
        delta, omega        赤纬角、时角(rad)
    方位角符号约定（题目/多数论文）：清晨(ST<12)方位角在东方(sin_rs>0)，
    午后(ST>=12)在西方(sin_rs<0)；正午方位角=180°(正南)。
    """
    phi = np.deg2rad(phi_deg)
    delta = np.arcsin(np.sin(np.deg2rad(23.45)) * np.sin(2 * np.pi * D / 365.0))
    omega = np.pi / 12.0 * (ST - 12.0)

    sin_as = np.cos(delta) * np.cos(phi) * np.cos(omega) + np.sin(delta) * np.sin(phi)
    sin_as = min(max(sin_as, -1.0), 1.0)
    cos_as = np.sqrt(max(0.0, 1.0 - sin_as ** 2))  # 太阳在地平线以上时取正

    # 方位角余弦（防止数值越界）
    cos_rs = (np.sin(delta) - sin_as * np.sin(phi)) / (cos_as * np.cos(phi))
    cos_rs = min(max(cos_rs, -1.0), 1.0)
    # 正弦符号：上午朝东(+)，下午朝西(-)
    if ST < 12.0:
        sin_rs = np.sqrt(max(0.0, 1.0 - cos_rs ** 2))
    else:
        sin_rs = -np.sqrt(max(0.0, 1.0 - cos_rs ** 2))

    # 入射方向单位向量（指向地面，即光线传播方向）
    L_s = np.array([-cos_as * sin_rs, -cos_as * cos_rs, -sin_as], dtype=float)
    L_s = L_s / np.linalg.norm(L_s)

    # DNI（海拔 H 单位 km，题目场址 3000 m = 3 km）
    H = 3.0
    a = 0.4237 - 0.00821 * (6 - H) ** 2
    b = 0.5055 + 0.00595 * (6.5 - H) ** 2
    c = 0.2711 + 0.01858 * (2.5 - H) ** 2
    G0 = 1.366
    DNI = G0 * (a + b * np.exp(-c / max(sin_as, 1e-6)))

    return dict(sin_as=sin_as, cos_as=cos_as, sin_rs=sin_rs, cos_rs=cos_rs,
                L_s=L_s, DNI=DNI, delta=delta, omega=omega)


def monthly_DNI_table(phi_deg=39.4):
    """返回 12 月 × 5 时刻 的 DNI 矩阵 (kW/m^2) 以及对应 L_s 列表。"""
    DNI = np.zeros((12, 5))
    Ls = []
    for mi, D in enumerate(MONTH_DAYS):
        row = []
        for ti, ST in enumerate(TIMES):
            s = solar_angles(D, ST, phi_deg)
            DNI[mi, ti] = s['DNI']
            row.append(s['L_s'])
        Ls.append(row)
    return DNI, Ls
