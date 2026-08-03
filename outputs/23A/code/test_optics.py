import numpy as np, time, sys
sys.path.insert(0, '.')
from optics import compute_field
from utils import load_attachment, build_adjacency

xy = load_attachment(r'C:/Users/miwus/Desktop/0学习资料/un study/2Math Model/lesson resource/评述/23A/2023 国赛A题（本科生题）/附件.xlsx')
xy = xy[:120]  # 小子集快速验证
centers = np.zeros((len(xy), 3))
centers[:, 0] = xy[:, 0]
centers[:, 1] = xy[:, 1]
centers[:, 2] = 4.0
widths = np.full(len(xy), 6.0)
heights = np.full(len(xy), 6.0)
tower = np.array([0.0, 0.0, 80.0])

t0 = time.time()
res = compute_field(centers, widths, heights, tower, Gx=3, Gy=3, sigma=9e-3,
                    trunc_K=9, adj_radius=25.0, include_tower=True, verbose=True)
print('=== 子集(前120镜)结果 ===')
print('年光学效率', round(res['annual_eta'], 4))
print('年余弦', round(res['annual_cos'], 4))
print('年阴影遮挡', round(res['annual_sb'], 4))
print('年截断', round(res['annual_tr'], 4))
print('年输出功率 MW', round(res['annual_power_MW'], 3))
print('单位面积 kW/m2', round(res['annual_unit'], 4))
print('用時', round(time.time()-t0, 1), 's')
print('monthly unit:', np.round(res['monthly_unit'], 4))
