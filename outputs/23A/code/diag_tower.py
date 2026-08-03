"""单独测试塔影模型，定位 16.7% 异常损失的来源。"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import load_attachment
from solar import solar_angles, MONTH_DAYS, TIMES

BASE = r'C:/Users/miwus/Desktop/0学习资料/un study/2Math Model/lesson resource/评述'
ATT = os.path.join(BASE, r'23A/2023 国赛A题（本科生题）/附件.xlsx')
xy = load_attachment(ATT)
N=xy.shape[0]
centers=np.zeros((N,3)); centers[:,:2]=xy; centers[:,2]=4.0
tower=np.array([0.,0.,80.]); R=3.5

def tower_loss_for(L_s):
    # 与 optics.py 完全一致的塔影判断
    P=centers  # 用镜中心代替采样点做快速检查
    u_sh=-L_s
    fx=P[:,0]-tower[0]; fy=P[:,1]-tower[1]
    dx,dy,dz=u_sh[0],u_sh[1],u_sh[2]
    A=dx*dx+dy*dy
    B=2*(fx*dx+fy*dy)
    C=fx*fx+fy*fy-R*R
    disc=np.maximum(B*B-4*A*C,0.0)
    sq=np.sqrt(disc)
    t1=(-B-sq)/(2*A); t2=(-B+sq)/(2*A)
    z1=P[:,2]+t1*dz; z2=P[:,2]+t2*dz
    loss=((t1>0)&(z1>=0)&(z1<=84))|((t2>0)&(z2>=0)&(z2<=84))
    return loss.mean()

# 也测试：A127 的“二值-中心在塔影内”模型
def tower_shadow_region(L_s, tower, R, H_tower=84.0):
    """返回每面镜是否整镜被塔遮挡（中心落在塔影多边形内）。
    塔影：方向 = -u_sh（背离太阳）在水平面的投影；长度 = H_tower/tan(α_s)。"""
    u_sh=-L_s
    horiz=np.array([u_sh[0],u_sh[1]])
    hn=np.linalg.norm(horiz)
    if hn<1e-9:
        return np.zeros(len(centers),dtype=bool)
    dir_h=horiz/hn
    sin_as=-L_s[2]  # L_s 指向下, z分量为 -sin_as
    alpha=np.arcsin(max(min(sin_as,1),-1))
    shadow_len=H_tower/np.tan(alpha) if alpha>1e-3 else 1e9
    # 塔心到镜的向量在 dir_h 上的投影(沿影方向) 与垂直分量
    vec=centers[:,:2]-tower[:2]
    along=vec@dir_h
    perp=np.abs(vec@np.array([-dir_h[1],dir_h[0]]))
    in_shadow=(along>=0)&(along<=shadow_len)&(perp<=R)
    return in_shadow

for mi,D in enumerate(MONTH_DAYS):
    for ti,ST in enumerate(TIMES):
        s=solar_angles(D,ST); L_s=s['L_s']
        full=tower_loss_for(L_s)
        a127=tower_shadow_region(L_s,tower,R).mean()
        print(f'D={D:3d} ST={ST:5.1f} 旧塔影损失={full:.4f}  A127式(中心在影内)损失={a127:.4f}')
