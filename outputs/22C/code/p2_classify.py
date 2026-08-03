# -*- coding: utf-8 -*-
# Windows 11 已移除 wmic，joblib 探测物理核心数会报 WinError 2；
# 显式指定 loky 最大 CPU 数可绕过该探测（对结果无影响）。
import os
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

"""
p2_classify.py —— 问题2：高钾/铅钡玻璃的分类规律与亚类划分

方法：
  对每类玻璃，取全部有效采样点的 CLR 向量，做层次聚类(Ward 连接)：
    - 给出树状图；
    - 用轮廓系数(silhouette)在 k=2..6 上选优，确定亚类数；
    - 输出各亚类的样本量、与全类中心的成分差异(哪些组分区分亚类)；
    - 敏感性分析：(a) 改用 'average'/'complete' 连接；(b) 改用 KMeans；
      比较亚类划分的兰德指数(ARI)一致性，判断聚类稳定性。
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score
import utils


def best_k(C, kmax=6, method="ward", margin=0.03):
    """选 k：取轮廓系数最大者；若更粗的划分与最优仅差 <margin，优先选较小的 k
    （小样本下更稳健、可解释）。kmax 由调用方按样本量设定。"""
    ks, scs = [], []
    for k in range(2, kmax + 1):
        Z = linkage(C, method=method)
        labels = fcluster(Z, k, criterion="maxclust")
        if len(set(labels)) < 2:
            continue
        sc = silhouette_score(C, labels)
        ks.append(k); scs.append(sc)
    if not ks:
        return 2, {}
    best_sc = max(scs)
    candidates = [k for k, s in zip(ks, scs) if s >= best_sc - margin]
    best = min(candidates)
    return best, dict(zip(ks, scs))


def cluster_profile(C_df, labels, typ):
    """各亚类成分画像：用 CLR 均值还原为成分比例便于解读。"""
    rows = []
    for lab in sorted(set(labels)):
        idx = np.where(labels == lab)[0]
        clr_mean = C_df.values[idx].mean(axis=0)
        # CLR 反变换回成分比例
        g = np.exp(clr_mean.sum() / len(clr_mean))
        comp = np.exp(clr_mean) / (np.exp(clr_mean).sum())
        rows.append({"亚类": f"{typ}-{lab}", "样本数": len(idx),
                     **{c: round(v * 100, 2) for c, v in zip(C_df.columns, comp)}})
    return pd.DataFrame(rows)


def main():
    f1, f2, f3 = utils.load_raw()
    f2c = utils.build_form2(f1, f2)

    summary = {}
    for typ in ["高钾", "铅钡"]:
        sub = f2c[f2c["type"] == typ].reset_index(drop=True)
        C = utils.clr_df(sub)
        # 样本量感知的 k 上限：小样本不过度细分
        kmax = 3 if len(sub) < 25 else 6
        best, scurve = best_k(C.values, kmax=kmax, method="ward")
        Z = linkage(C.values, method="ward")
        labels = fcluster(Z, best, criterion="maxclust")

        # 树状图
        fig, ax = plt.subplots(figsize=(10, 5))
        dendrogram(Z, labels=sub["sample_id"].values, leaf_rotation=90, leaf_font_size=6, ax=ax)
        ax.axhline(y=Z[-(best-1), 2], color="r", ls="--", label=f"k={best}")
        ax.set_title(f"{typ}玻璃 层次聚类(CLR, Ward) 树状图"); ax.legend()
        fig.tight_layout(); utils.save_fig(fig, f"p2_dendro_{typ}.png")

        # 轮廓系数曲线
        fig, ax = plt.subplots(figsize=(5, 4))
        ax.plot(list(scurve.keys()), list(scurve.values()), "o-")
        ax.axvline(best, color="r", ls="--"); ax.set_xlabel("k"); ax.set_ylabel("silhouette")
        ax.set_title(f"{typ} 轮廓系数选 k={best}"); fig.tight_layout()
        utils.save_fig(fig, f"p2_silhouette_{typ}.png")

        prof = cluster_profile(C, labels, typ)
        utils.save_csv(prof, f"p2_subclass_profile_{typ}.csv")

        # 散点(前两个CLR主成分着色)
        from sklearn.decomposition import PCA
        pc = PCA(n_components=2).fit_transform(C.values)
        fig, ax = plt.subplots(figsize=(6, 5))
        for lab in sorted(set(labels)):
            m = labels == lab
            ax.scatter(pc[m, 0], pc[m, 1], label=f"亚类-{lab}", s=30)
        ax.set_xlabel("CLR-PC1"); ax.set_ylabel("CLR-PC2")
        ax.set_title(f"{typ}玻璃 亚类散点(k={best})"); ax.legend(fontsize=8)
        fig.tight_layout(); utils.save_fig(fig, f"p2_scatter_{typ}.png")

        # ---- 敏感性分析 ----
        # 不同连接方法 + KMeans 的 ARI 一致性
        base = labels
        variants = {}
        for m in ["average", "complete"]:
            Zv = linkage(C.values, method=m)
            lv = fcluster(Zv, best, criterion="maxclust")
            variants[f"hier_{m}"] = adjusted_rand_score(base, lv)
        for km in [best]:
            kv = KMeans(n_clusters=km, n_init=10, random_state=0).fit_predict(C.values)
            variants[f"kmeans_k{best}"] = adjusted_rand_score(base, kv)
        sens = pd.DataFrame([{"方法": k, "与Ward划分的ARI": round(v, 3)} for k, v in variants.items()])
        utils.save_csv(sens, f"p2_sensitivity_{typ}.csv")
        print(f"== {typ}：有效k={list(scurve.keys())}，最优亚类数 k={best}，"
              f"轮廓系数={scurve.get(best, float('nan')):.3f} ==")
        print(prof.to_string(index=False))
        print("敏感性(ARI vs Ward)：", variants)
        summary[typ] = {"k": int(best), "silhouette": round(float(scurve.get(best, float("nan"))), 3),
                        "n_samples": int(len(sub)), "subclass_sizes": prof["样本数"].tolist()}
    return summary


if __name__ == "__main__":
    main()
