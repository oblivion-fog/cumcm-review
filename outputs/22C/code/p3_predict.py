# -*- coding: utf-8 -*-
"""
p3_predict.py —— 问题3：表单3未知文物(A1~A8)类型判别及敏感性分析

方法：
  训练集 = 表单2已标注采样点(CLR特征, 标签=高钾/铅钡)。
  用三种分类器交叉验证评估：
    - SVM(RBF)            对应优秀论文 C1 的 SVM；
    - 决策树              对应 C2/C3 的决策树；
    - PLS-DA(偏最小二乘判别) 对应 C3 的 PLS-DA。
  对表单3逐件判别；其中 A2/A5/A6/A7 为风化样品，先用 p1 的双池模型反演风化前成分再判别，
  与「直接判别」对照，检验风化是否导致误判。
  敏感性分析：
    (a) 对 CLR 特征加 ±5% 高斯扰动，重判 A1~A8，统计翻转件数；
    (b) 三分类器结论一致性。
"""
import numpy as np
import pandas as pd
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.cross_decomposition import PLSRegression
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import utils


def pls_da(n_comp=2):
    """极简 PLS-DA：PLSRegression 对 0/1 目标回归后阈值 0.5 判别。"""
    return PLSRegression(n_components=n_comp, scale=False)


def main():
    f1, f2, f3 = utils.load_raw()
    f2c = utils.build_form2(f1, f2)

    # 训练集 CLR
    Xtr = utils.clr_df(f2c).values
    ytr = f2c["type"].values
    y01 = (ytr == "铅钡").astype(int)

    # 交叉验证准确率
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
    models = {
        "SVM(RBF)": make_pipeline(StandardScaler(), SVC(kernel="rbf", C=1.0, gamma="scale")),
        "决策树": DecisionTreeClassifier(max_depth=4, random_state=0),
        "PLS-DA": "pls",
    }
    cv_acc = {}
    for name, m in models.items():
        if name == "PLS-DA":
            accs = []
            for tr, te in cv.split(Xtr, y01):
                pls = pls_da(2)
                pls.fit(Xtr[tr], y01[tr])
                p = pls.predict(Xtr[te]).ravel()
                accs.append(np.mean((p >= 0.5) == y01[te]))
            cv_acc[name] = float(np.mean(accs))
        else:
            cv_acc[name] = float(cross_val_score(m, Xtr, y01, cv=cv, scoring="accuracy").mean())
    print("== 交叉验证准确率 ==")
    for k, v in cv_acc.items():
        print(f"  {k}: {v:.3f}")

    # 全量训练最终模型
    svm = make_pipeline(StandardScaler(), SVC(kernel="rbf", C=1.0, gamma="scale")).fit(Xtr, y01)
    tree = DecisionTreeClassifier(max_depth=4, random_state=0).fit(Xtr, y01)
    pls = pls_da(2).fit(Xtr, y01)

    # ---- 表单3 判别 ----
    cols = utils.CHEM_COLS
    f3x = f3.copy()
    X3_raw = utils.fill_components(f3x)
    C3_raw = utils.clr(X3_raw)

    def predict_set(C):
        p_svm = svm.predict(C)
        p_tree = tree.predict(C)
        p_pls = (pls.predict(C).ravel() >= 0.5).astype(int)
        return p_svm, p_tree, p_pls

    p_svm, p_tree, p_pls = predict_set(C3_raw)
    raw_pred = pd.DataFrame({
        "文物": f3x["文物编号"], "表面风化": f3x["表面风化"],
        "SVM": np.where(p_svm == 1, "铅钡", "高钾"),
        "决策树": np.where(p_tree == 1, "铅钡", "高钾"),
        "PLS-DA": np.where(p_pls == 1, "铅钡", "高钾"),
    })

    # 风化样品反演后再判别
    recon_pred = raw_pred.copy()
    weath_mask = f3x["表面风化"].values == "风化"
    for j in np.where(weath_mask)[0]:
        w = X3_raw[j]
        rec_by_type = {}
        for typ, stable_cols in utils.STABLE.items():
            # 用该类型无风化组稳定组分均值 s0
            sub = f2c[(f2c["type"] == typ) & (f2c["point_w"] == "无风化")]
            Xs = utils.fill_components(sub)
            s_idx = [cols.index(c) for c in stable_cols]
            s0 = Xs[:, s_idx].sum(axis=1).mean()
            o = utils.two_pool_reconstruct(w, s_idx, s0)
            Co = utils.clr(o[None, :])[0]
            vs = svm.predict(Co[None, :])[0]
            vt = tree.predict(Co[None, :])[0]
            vp = (pls.predict(Co[None, :]).ravel() >= 0.5).astype(int)[0]
            vote = (np.mean([vs, vt, vp]) >= 0.5)
            rec_by_type[typ] = "铅钡" if vote else "高钾"
        # 两种假设下反演判别一致则用该结论；否则保留直接判别
        if len(set(rec_by_type.values())) == 1:
            final = list(rec_by_type.values())[0]
            raw_pred.loc[j, "反演后一致"] = True
        else:
            final = raw_pred.loc[j, "SVM"]
            raw_pred.loc[j, "反演后一致"] = False
        recon_pred.loc[j, "SVM"] = final
        recon_pred.loc[j, "决策树"] = final
        recon_pred.loc[j, "PLS-DA"] = final
    utils.save_csv(raw_pred, "p3_predict_raw.csv")
    utils.save_csv(recon_pred, "p3_predict_final.csv")
    print("\n== 表单3 直接判别 ==")
    print(raw_pred.to_string(index=False))

    # ---- 敏感性：特征 ±5% 扰动 ----
    rng = np.random.default_rng(0)
    flips = {name: 0 for name in ["SVM", "决策树", "PLS-DA"]}
    n_rep = 200
    base = raw_pred[["SVM", "决策树", "PLS-DA"]].values
    for _ in range(n_rep):
        Cnoise = C3_raw * (1 + rng.normal(0, 0.05, C3_raw.shape))
        ps, pt, pp = predict_set(Cnoise)
        cur = np.array([np.where(ps == 1, "铅钡", "高钾"),
                        np.where(pt == 1, "铅钡", "高钾"),
                        np.where(pp == 1, "铅钡", "高钾")]).T
        for ci, name in enumerate(["SVM", "决策树", "PLS-DA"]):
            flips[name] += int(np.sum(cur[:, ci] != base[:, ci]))
    sens = pd.DataFrame([{"分类器": k, "200次扰动中A1~A8翻转总次数": v,
                          "单件平均翻转概率": round(v / (8 * n_rep), 3)} for k, v in flips.items()])
    utils.save_csv(sens, "p3_sensitivity.csv")
    print("\n== 敏感性(±5%扰动) ==")
    print(sens.to_string(index=False))

    # 判别依据：支持向量/树的特征重要性(取 SVM 权重近似用决策树特征重要性)
    imp = tree.feature_importances_
    imp_df = pd.DataFrame({"成分(CLR)": utils.clr_df(f2c).columns, "决策树重要性": np.round(imp, 3)})
    imp_df = imp_df.sort_values("决策树重要性", ascending=False)
    utils.save_csv(imp_df, "p3_feature_importance.csv")

    return {"cv_acc": cv_acc, "raw_pred": raw_pred, "sens": sens, "feature_imp": imp_df}


if __name__ == "__main__":
    main()
