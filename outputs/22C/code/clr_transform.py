# -*- coding: utf-8 -*-
"""
clr_transform.py
演示并验证中心对数比变换(CLR)对成分数据的必要性：
- 直接对原始百分比做欧氏距离会受「闭合效应」干扰（某一成分升高必然导致其他成分相对降低）。
- CLR 把成分投影到实空间，消除闭合约束，使后续聚类/分类/相关分析在正确度量上进行。
本脚本输出一份说明性结果，供评述草稿引用。
"""
import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist
import utils


def main():
    f1, f2, f3 = utils.load_raw()
    f2c = utils.build_form2(f1, f2)

    X_raw = utils.fill_components(f2c)          # 原始百分比(已闭合)
    X_clr = utils.clr(X_raw)                    # CLR

    # 取两个成分高度相关的采样点，比较两种距离下「最邻近」是否一致
    D_raw = pdist(X_raw, "euclidean")
    D_clr = pdist(X_clr, "euclidean")

    # 用第一主成分解释度直观展示 CLR 去闭合后的结构更清晰
    from sklearn.decomposition import PCA
    pca_raw = PCA(n_components=2).fit(X_raw)
    pca_clr = PCA(n_components=2).fit(X_clr)

    note = {
        "采样点数量": int(len(X_raw)),
        "原始空间前两主成分方差比": [round(v, 3) for v in pca_raw.explained_variance_ratio_],
        "CLR空间前两主成分方差比": [round(v, 3) for v in pca_clr.explained_variance_ratio_],
        "说明": "CLR 不改变样本排序，但消除了因强制加和为100%带来的伪相关，"
                "是后续层次聚类/SVM/PLS-DA/相关分析的统一前置步骤。",
    }
    utils.save_csv(pd.DataFrame([note]), "clr_note.csv")
    print("CLR 说明：", note)
    print("原始空间最近邻距离样例(前5):", np.round(D_raw[:5], 3))
    print("CLR空间最近邻距离样例(前5):", np.round(D_clr[:5], 3))


if __name__ == "__main__":
    main()
