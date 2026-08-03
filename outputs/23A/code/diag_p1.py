"""诊断 p1 各分量，定位与基准偏差来源。"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optics import (heliostat_normal, frame_from_normal, sample_points,
                    cosine_efficiency, atmospheric, shadow_blocking)
from utils import load_attachment, build_adjacency
from solar import solar_angles, MONTH_DAYS, TIMES

BASE = r'C:/Users/miwus/Desktop/0学习资料/un study/2Math Model/lesson resource/评述'
ATT = os.path.join(BASE, r'23A/2023 国赛A题（本科生题）/附件.xlsx')
xy = load_attachment(ATT)
N = xy.shape[0]
centers = np.zeros((N,3)); centers[:,:2]=xy; centers[:,2]=4.0
W=H=6.0; widths=np.full(N,W); heights=np.full(N,H)
tower=np.array([0.,0.,80.])
dHR=np.linalg.norm(centers-tower,axis=1)
at=atmospheric(dHR)

for adj in [15.0, 20.0, 25.0, 35.0]:
    pair=build_adjacency(centers,widths,adj)
    sb_all=[]; sh_all=[]; bl_all=[]; cos_all=[]
    for mi,D in enumerate(MONTH_DAYS):
        for ti,ST in enumerate(TIMES):
            s=solar_angles(D,ST); L_s=s['L_s']
            r_hat,_=heliostat_normal(centers,tower)
            nrm=r_hat-L_s; nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)
            cos=cosine_efficiency(nrm,L_s)
            sb,shr,blk=shadow_blocking(centers,nrm,widths,heights,L_s,pair,tower,R_tower=3.5,Gx=5,Gy=5,include_tower=True)
            sb_all.append(sb.mean()); sh_all.append(shr.mean()); bl_all.append(blk.mean()); cos_all.append(cos.mean())
    print(f'adj={adj:5.1f} 年均sb={np.mean(sb_all):.4f} (shadow={np.mean(sh_all):.4f}, block={np.mean(bl_all):.4f})  年均cos={np.mean(cos_all):.4f}  at均值={at.mean():.4f}')
    # 复合 η (含反射率0.92, trunc暂按1)
    eta=np.mean([np.mean(sb_all[i]*cos_all[i]*at*1.0*0.92) for i in range(len(sb_all))])
    print(f'        -> 若trunc=1, 年均η≈{eta:.4f}')
