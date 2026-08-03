# -*- coding: utf-8 -*-
"""
p4_correlation.py —— 问题4：不同类别化学成分间的关联关系及类别间差异

方法：
  (1) 对每类玻璃的 CLR 数据计算成分间 Pearson 相关矩阵，绘制热图；
  (2) 计算「铅钡 − 高钾」相关矩阵之差，定位关联结构差异最大的成分对；
  (3) 关联网络：以 |r| ≥ 阈值的边连成分节点，分别绘制两类网络并叠加对比，
      直观显示铅钡以 PbO/BaO 为核心、高钾以 K2O/SiO2 为核心的差异；
  (4) 灰色关联分析(对应论文 C2)：以各类「标志助熔剂」(铅钡→PbO，高钾→K2O)
      为参考序列，计算各成分对它的灰色关联度并排序，量化关联强弱。
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import utils


def grey_relational(ref, comp, rho=0.5):
    """参考序列 ref 与比较序列 comp(均为等长数组) 的灰色关联度。"""
    ref = np.asarray(ref, float); comp = np.asarray(comp, float)
    d = np.abs(ref - comp)
    mm, mx = d.min(), d.max()
    if mx - mm < 1e-12:
        return 1.0
    xi = (mm + rho * mx) / (d + rho * mx)
    return xi.mean()


def main():
    f1, f2, f3 = utils.load_raw()
    f2c = utils.build_form2(f1, f2)
    comps = utils.clr_df(f2c).columns.tolist()

    corr = {}
    for typ in ["高钾", "铅钡"]:
        sub = f2c[f2c["type"] == typ]
        C = utils.clr_df(sub)
        R = np.corrcoef(C.values, rowvar=False)
        corr[typ] = pd.DataFrame(R, index=comps, columns=comps)
        utils.save_csv(corr[typ].round(3), f"p4_corr_{typ}.csv")
        # 热图
        fig, ax = plt.subplots(figsize=(8, 6.5))
        im = ax.imshow(R, cmap="RdBu_r", vmin=-1, vmax=1)
        ax.set_xticks(range(len(comps))); ax.set_xticklabels(comps, rotation=90, fontsize=7)
        ax.set_yticks(range(len(comps))); ax.set_yticklabels(comps, fontsize=7)
        fig.colorbar(im, ax=ax, fraction=0.046)
        ax.set_title(f"{typ}玻璃 成分间相关矩阵(CLR)")
        fig.tight_layout(); utils.save_fig(fig, f"p4_corr_heatmap_{typ}.png")

    # 差异矩阵
    diff = corr["铅钡"] - corr["高钾"]
    utils.save_csv(diff.round(3), "p4_corr_difference.csv")
    fig, ax = plt.subplots(figsize=(8, 6.5))
    im = ax.imshow(diff.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(comps))); ax.set_xticklabels(comps, rotation=90, fontsize=7)
    ax.set_yticks(range(len(comps))); ax.set_yticklabels(comps, fontsize=7)
    fig.colorbar(im, ax=ax, fraction=0.046)
    ax.set_title("相关矩阵差异 (铅钡 − 高钾)")
    fig.tight_layout(); utils.save_fig(fig, "p4_corr_difference.png")

    # 网络对比
    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    for ax, typ in zip(axes, ["高钾", "铅钡"]):
        R = corr[typ].values
        # 环形布局
        ang = np.linspace(0, 2 * np.pi, len(comps), endpoint=False)
        pos = {i: (np.cos(ang[i]), np.sin(ang[i])) for i in range(len(comps))}
        thr = 0.6
        for i in range(len(comps)):
            for j in range(i + 1, len(comps)):
                r = R[i, j]
                if abs(r) >= thr:
                    x = [pos[i][0], pos[j][0]]; y = [pos[i][1], pos[j][1]]
                    ax.plot(x, y, color=("red" if r > 0 else "blue"),
                            alpha=0.5, lw=1.2 + abs(r))
        for i, c in enumerate(comps):
            ax.scatter(*pos[i], s=120, color="#2c3e50", zorder=5)
            ax.text(pos[i][0] * 1.18, pos[i][1] * 1.18, c, fontsize=7,
                    ha="center", va="center")
        ax.set_title(f"{typ} 关联网络 (|r|≥0.6)")
        ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5); ax.axis("off")
    fig.tight_layout(); utils.save_fig(fig, "p4_network_compare.png")

    # 灰色关联度
    gra_rows = []
    for typ, ref_comp in [("高钾", "K2O"), ("铅钡", "PbO")]:
        sub = f2c[f2c["type"] == typ]
        C = utils.clr_df(sub)
        ref = C[ref_comp].values
        for c in comps:
            g = grey_relational(ref, C[c].values)
            gra_rows.append({"类型": typ, "参考序列": ref_comp,
                             "成分": c, "灰色关联度": round(g, 4)})
    gra = pd.DataFrame(gra_rows)
    gra = gra.sort_values(["类型", "灰色关联度"], ascending=[True, False])
    utils.save_csv(gra, "p4_grey_relational.csv")
    print("== 灰色关联度(按类型，前5) ==")
    print(gra.groupby("类型").head(5).to_string(index=False))

    # 关联结构差异最大的成分对(top5)
    diff_abs = diff.abs()
    pairs = []
    for i in range(len(comps)):
        for j in range(i + 1, len(comps)):
            pairs.append((comps[i], comps[j], round(diff_abs.values[i, j], 3),
                          round(diff.values[i, j], 3)))
    pairs_df = pd.DataFrame(pairs, columns=["成分A", "成分B", "差异绝对值", "铅钡减高钾"])
    pairs_df = pairs_df.sort_values("差异绝对值", ascending=False).head(8)
    utils.save_csv(pairs_df, "p4_corr_diff_top.csv")
    print("\n== 关联结构差异最大的成分对 ==")
    print(pairs_df.to_string(index=False))

    return {"corr_diff_top": pairs_df, "grey": gra}


if __name__ == "__main__":
    main()
