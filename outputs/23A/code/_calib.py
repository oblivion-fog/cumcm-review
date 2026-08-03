import numpy as np, time, importlib, design
importlib.reload(design)
import design as D
t0 = time.time()
for ty in [0, 40, 79]:
    tower = np.array([0.0, float(ty), 80.0])
    r = D.evaluate_config(tower, 6.0, 4.0, time_list=D.COARSE_TIMES, Gx=3, Gy=3, refine=False)
    print('tower=(0,%d) N=%d area=%.0f P=%.1f MW unit=%.4f meet=%s  (%.1fs)' %
          (ty, r['N'], r['total_area'], r['power_kW']/1000.0, r['unit'], r['meet'], time.time()-t0), flush=True)
print('coarse times count =', len(D.COARSE_TIMES))
