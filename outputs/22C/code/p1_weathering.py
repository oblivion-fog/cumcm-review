# -*- coding: utf-8 -*-
"""
p1_weathering.py  —— 问题1：风化与类型/纹饰/颜色的关系 + 风化前后成分规律 + 风化前成分反演

方法：
  (1) 卡方独立性检验：基于表单1(58件文物)判断「表面风化」是否与「类型/纹饰/颜色」独立。
      报告 chi2 统计量、p 值、Cramer's V；颜色类别多、样本少，单独提示小样本风险。
  (2) 风化前后化学成分统计规律：基于表单2有效采样点，按类型分组比较
      「无风化组」(文物登记无风化 + 风化文物的未风化点) 与 「风化组」(风化点及严重风化点)
      各成分均值，做 Welch t 检验与效应量(Cohen's d)，给出成分升降方向。
  (3) 风化前成分反演：双池(稳定/易迁)守恒模型。
      对每个风化采样点 w，按其类型取稳定组分集合 S：
          s_w = Σ_{i∈S} w_i ,  s0 = 同类型无风化组稳定组分均值
          稳定组原成分 o_i = w_i * (s0/s_w)
          易迁组原成分 o_j = w_j * ((1-s0)/(1-s_w))
      该式自动满足 Σo_i = 1，且稳定组浓度回落、易迁组回升，符合风化机理。
      以「反演结果到无风化组质心的距离是否小于原始风化点到该质心的距离」做合理性校验。
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency, ttest_ind
import utils


def cramers_v(confusion):
    chi2 = chi2_contingency(confusion)[0]
    n = confusion.sum().sum()
    r, k = confusion.shape
    return np.sqrt(chi2 / (n * (min(r, k) - 1)))


def chi_square_report(f1, col):
    ct = pd.crosstab(f1["表面风化"], f1[col])
    chi2, p, dof, _ = chi2_contingency(ct)
    v = cramers_v(ct.values)
    return {
        "变量": col, "chi2": round(chi2, 3), "p值": round(p, 4),
        "自由度": int(dof), "CramerV": round(v, 3),
        "结论": "不独立" if p < 0.05 else "独立(未拒绝)",
        "列联表": ct.to_dict(),
    }


def cohens_d(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    na, nb = len(a), len(b)
    sp = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    return (a.mean() - b.mean()) / sp if sp > 0 else 0.0


def two_pool_reconstruct(w, stable_idx, s0):
    """双池反演：w 为成分向量(和为1)，stable_idx 为稳定组分下标，s0 为无风化组稳定组分均值。"""
    s_w = w[stable_idx].sum()
    f_stable = s0 / s_w
    f_mobile = (1 - s0) / (1 - s_w)
    o = w.copy()
    o[stable_idx] = w[stable_idx] * f_stable
    mobile_idx = [i for i in range(len(w)) if i not in stable_idx]
    o[mobile_idx] = w[mobile_idx] * f_mobile
    return o / o.sum()


def main():
    f1, f2, f3 = utils.load_raw()
    f2c = utils.build_form2(f1, f2)

    # ---------------- (1) 卡方检验 ----------------
    reports = [chi_square_report(f1, c) for c in ["类型", "纹饰", "颜色"]]
    chi_df = pd.DataFrame([{ "变量":r["变量"], "chi2":r["chi2"], "p值":r["p值"],
                              "自由度":r["自由度"], "CramerV":r["CramerV"], "结论":r["结论"]}
                            for r in reports])
    utils.save_csv(chi_df, "p1_chi_square.csv")
    print("== 卡方检验 ==")
    print(chi_df.to_string(index=False))

    # ---------------- (2) 风化前后成分统计 ----------------
    chem = utils.fill_components(f2c)
    cols = utils.CHEM_COLS
    short = [utils.SHORT[c] for c in cols]
    stat_rows = []
    for typ in ["高钾", "铅钡"]:
        sub = f2c[f2c["type"] == typ]
        X = utils.fill_components(sub)
        wlab = sub["point_w"].values
        unweath = X[wlab == "无风化"]
        weath = X[wlab == "风化"]
        for i, c in enumerate(cols):
            if len(unweath) < 2 or len(weath) < 2:
                continue
            t, p = ttest_ind(weath[:, i], unweath[:, i], equal_var=False)
            d = cohens_d(weath[:, i], unweath[:, i])
            stat_rows.append({
                "类型": typ, "成分": short[i],
                "无风化均值": round(unweath[:, i].mean(), 2),
                "风化均值": round(weath[:, i].mean(), 2),
                "差值(风化-无风化)": round(weath[:, i].mean() - unweath[:, i].mean(), 2),
                "t值": round(t, 2), "p值": round(p, 4),
                "Cohen_d": round(d, 2),
                "方向": "风化富集" if weath[:, i].mean() > unweath[:, i].mean() else "风化流失",
            })
    stat_df = pd.DataFrame(stat_rows)
    utils.save_csv(stat_df, "p1_weathering_stats.csv")
    print("\n== 风化前后成分差异(显著 p<0.05 行) ==")
    print(stat_df[stat_df["p值"] < 0.05].to_string(index=False))

    # ---------------- (2b) 风化前后均值对比柱状图 ----------------
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for ax, typ in zip(axes, ["高钾", "铅钡"]):
        sub = f2c[f2c["type"] == typ]
        X = utils.fill_components(sub)
        wlab = sub["point_w"].values
        mu_u = X[wlab == "无风化"].mean(axis=0)
        mu_w = X[wlab == "风化"].mean(axis=0)
        xpos = np.arange(len(cols)); wbar = 0.4
        ax.bar(xpos - wbar/2, mu_u, wbar, label="无风化", color="#4C72B0")
        ax.bar(xpos + wbar/2, mu_w, wbar, label="风化", color="#DD8452")
        ax.set_xticks(xpos); ax.set_xticklabels(short, rotation=90)
        ax.set_title(f"{typ}玻璃 风化/无风化 成分均值(%)"); ax.legend()
    fig.tight_layout()
    utils.save_fig(fig, "p1_weathering_means.png")

    # ---------------- (3) 风化前成分反演 ----------------
    recon_rows = []
    for typ in ["高钾", "铅钡"]:
        sub = f2c[f2c["type"] == typ]
        X = utils.fill_components(sub)
        wlab = sub["point_w"].values
        stable_cols = utils.STABLE[typ]
        stable_idx = [cols.index(c) for c in stable_cols]
        # 无风化组稳定组分均值
        s0 = X[wlab == "无风化"][:, stable_idx].sum(axis=1).mean()
        # 无风化组质心(用于合理性校验)
        centroid_u = X[wlab == "无风化"].mean(axis=0)
        for j in range(len(sub)):
            if wlab[j] != "风化":
                continue
            w = X[j]
            o = two_pool_reconstruct(w, stable_idx, s0)
            d_before = np.linalg.norm(w - centroid_u)
            d_after = np.linalg.norm(o - centroid_u)
            row = {"类型": typ, "采样点": sub.iloc[j]["sample_id"]}
            for i, c in enumerate(cols):
                row[f"{short[i]}_风化实测"] = round(w[i], 2)
                row[f"{short[i]}_反演原貌"] = round(o[i], 2)
            row["到无风化质心距离_实测"] = round(d_before, 3)
            row["到无风化质心距离_反演"] = round(d_after, 3)
            row["反演后更接近无风化组"] = bool(d_after < d_before)
            recon_rows.append(row)
    recon_df = pd.DataFrame(recon_rows)
    utils.save_csv(recon_df, "p1_weathered_reconstruction.csv")
    n_imp = recon_df["反演后更接近无风化组"].sum()
    print(f"\n== 风化前反演：共 {len(recon_df)} 个风化点，"
          f"{n_imp} 个反演后比实测更接近无风化组质心 ==")

    # 反演效果示意（铅钡，取 SiO2 与 PbO）
    fig, ax = plt.subplots(figsize=(6.5, 5))
    pb = cols.index("氧化铅(PbO)"); si = cols.index("二氧化硅(SiO2)")
    for typ in ["铅钡", "高钾"]:
        sub = recon_df[recon_df["类型"] == typ]
        if sub.empty:
            continue
        w_si = sub[f"SiO2_风化实测"].values; w_pb = sub[f"PbO_风化实测"].values if "PbO_风化实测" in sub else np.zeros(len(sub))
        o_si = sub[f"SiO2_反演原貌"].values; o_pb = sub[f"PbO_反演原貌"].values if "PbO_反演原貌" in sub else np.zeros(len(sub))
        ax.scatter(w_si, w_pb, marker="x", label=f"{typ} 风化实测")
        ax.scatter(o_si, o_pb, marker="o", label=f"{typ} 反演原貌")
    ax.set_xlabel("SiO2 (%)"); ax.set_ylabel("PbO (%)")
    ax.set_title("风化前反演示意(铅钡：SiO2↓、PbO↑)")
    ax.legend(); fig.tight_layout()
    utils.save_fig(fig, "p1_reconstruction_scatter.png")

    return {"chi": chi_df, "stats": stat_df, "recon_n": len(recon_df),
            "recon_improved": int(n_imp)}


if __name__ == "__main__":
    main()
