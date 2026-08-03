# -*- coding: utf-8 -*-
"""
utils.py
2022 国赛 C 题「古代玻璃制品的成分分析与鉴别」——公共工具函数。
包含：数据读取、表单2采样点解析、有效性筛选、风化/无风化标注、CLR 变换、
     统一的绘图与结果保存辅助函数。

所有脚本均 import 本模块，保证数据口径一致。
"""
import os
import re
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 无界面后端，适合在服务器/批处理中出图
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 110

# ----------------------------------------------------------------------------
# 路径常量（相对本文件定位，保证从任意目录运行都可找到数据）
# ----------------------------------------------------------------------------
_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))  # outputs/22C 的上两级 -> 评述
# 数据文件位置（在「评述/22C/C题 ...」下）
DATA_DIR = r"C:\Users\miwus\Desktop\0学习资料\un study\2Math Model\lesson resource\评述\22C\C题 古代玻璃制品的成分析与鉴别"
XLSX = os.path.join(DATA_DIR, "附件.xlsx")

CODE_DIR = _HERE
RESULTS_DIR = os.path.join(_HERE, "..", "results")
FIGURES_DIR = os.path.join(_HERE, "..", "figures")
for _d in (RESULTS_DIR, FIGURES_DIR):
    os.makedirs(_d, exist_ok=True)

# ----------------------------------------------------------------------------
# 化学成分列名（表单2 / 表单3 共用）
# ----------------------------------------------------------------------------
CHEM_COLS = [
    "二氧化硅(SiO2)", "氧化钠(Na2O)", "氧化钾(K2O)", "氧化钙(CaO)", "氧化镁(MgO)",
    "氧化铝(Al2O3)", "氧化铁(Fe2O3)", "氧化铜(CuO)", "氧化铅(PbO)", "氧化钡(BaO)",
    "五氧化二磷(P2O5)", "氧化锶(SrO)", "氧化锡(SnO2)", "二氧化硫(SO2)",
]
# 短标签，用于绘图与表格
SHORT = {
    "二氧化硅(SiO2)": "SiO2", "氧化钠(Na2O)": "Na2O", "氧化钾(K2O)": "K2O",
    "氧化钙(CaO)": "CaO", "氧化镁(MgO)": "MgO", "氧化铝(Al2O3)": "Al2O3",
    "氧化铁(Fe2O3)": "Fe2O3", "氧化铜(CuO)": "CuO", "氧化铅(PbO)": "PbO",
    "氧化钡(BaO)": "BaO", "五氧化二磷(P2O5)": "P2O5", "氧化锶(SrO)": "SrO",
    "氧化锡(SnO2)": "SnO2", "二氧化硫(SO2)": "SO2",
}
# 稳定（难迁移）成分：风化过程中绝对量近似守恒，用于反演。
# 铅钡玻璃以 PbO、BaO 为稳定标记；高钾玻璃以 Al2O3、Fe2O3 等难熔氧化物为稳定标记。
STABLE = {
    "铅钡": ["氧化铅(PbO)", "氧化钡(BaO)"],
    "高钾": ["氧化铝(Al2O3)", "氧化铁(Fe2O3)"],
}

EPS = 0.01  # 未检出(NaN)的替代小量，用于 CLR 的 log 计算


# ----------------------------------------------------------------------------
# 数据读取与清洗
# ----------------------------------------------------------------------------
def load_raw():
    """读取三个表单，返回 (f1, f2_raw, f3)。"""
    f1 = pd.read_excel(XLSX, sheet_name="表单1")
    f2 = pd.read_excel(XLSX, sheet_name="表单2")
    f3 = pd.read_excel(XLSX, sheet_name="表单3")
    return f1, f2, f3


def parse_sample_id(point: str):
    """从「文物采样点」解析文物编号与采样点性质。
    例：'03部位1' -> (3, '部位1')；'08严重风化点' -> (8, '严重风化点')；
        '23未风化点' -> (23, '未风化点')；'01' -> (1, '主采样点')。
    """
    point = str(point).strip()
    m = re.match(r"^(\d+)(.*)$", point)
    if not m:
        return None, point
    aid = int(m.group(1))
    suffix = m.group(2)
    if suffix == "":
        suffix = "主采样点"
    return aid, suffix


def build_form2(f1, f2):
    """解析表单2：补全文物编号、类型、表面风化，按采样点判定风化状态，并做有效性筛选。

    返回字段：
        aid            文物编号
        suffix         采样点后缀
        type           类型(高钾/铅钡)
        artifact_w     该文物在表单1登记的「表面风化」(无风化/风化)
        point_w        该采样点实际风化属性：
                          - 含'未风化点' -> '无风化'(代表未风化原貌)
                          - 含'严重风化点' -> '风化'(强风化)
                          - 其余 -> 取 artifact_w
        valid          累加和是否落在[85,105]
        sum_components 由14个成分列重算的累加和
    """
    f1_idx = f1.set_index("文物编号")
    rows = []
    comp_sum = f2[CHEM_COLS].sum(axis=1)
    for idx, r in f2.iterrows():
        aid, suffix = parse_sample_id(r["文物采样点"])
        if aid is None or aid not in f1_idx.index:
            # 无法对应文物，直接跳过
            continue
        info = f1_idx.loc[aid]
        art_w = info["表面风化"]
        if "未风化点" in suffix:
            pw = "无风化"
        elif "严重风化点" in suffix:
            pw = "风化"
        else:
            pw = art_w
        provided_sum = r.get("Unnamed: 15", np.nan)
        valid = (85 <= provided_sum <= 105) if pd.notna(provided_sum) else (85 <= comp_sum[idx] <= 105)
        rows.append({
            "aid": aid,
            "suffix": suffix,
            "sample_id": r["文物采样点"],
            "type": info["类型"],
            "纹饰": info["纹饰"],
            "颜色": info["颜色"],
            "artifact_w": art_w,
            "point_w": pw,
            "provided_sum": provided_sum,
            "comp_sum": comp_sum[idx],
            "valid": bool(valid),
        })
    meta = pd.DataFrame(rows)
    # 合并化学成分
    chem = f2[CHEM_COLS].copy()
    chem.index = meta.index
    out = pd.concat([meta, chem], axis=1)
    out = out[out["valid"]].reset_index(drop=True)
    return out


def fill_components(df):
    """未检出(NaN)按 EPS 替代，并归一化到 100%（成分数据闭合）。返回成分矩阵(np)。"""
    X = df[CHEM_COLS].copy()
    X = X.fillna(EPS)
    X = X.clip(lower=EPS)
    # 归一化（含 EPS 后仍是成分向量）
    Xn = X.div(X.sum(axis=1), axis=0)
    return Xn.values


# ----------------------------------------------------------------------------
# CLR 中心对数比变换
# ----------------------------------------------------------------------------
def clr(X):
    """X: (n, d) 成分比例矩阵（行和为1，元素>0）。返回 CLR 矩阵 (n, d)。"""
    X = np.asarray(X, dtype=float)
    g = np.exp(np.mean(np.log(X), axis=1))  # 几何平均
    return np.log(X / g[:, None])


def clr_df(df):
    """对 DataFrame 直接做 CLR，返回带短列名的 DataFrame。"""
    X = fill_components(df)
    C = clr(X)
    cols = [SHORT[c] for c in CHEM_COLS]
    return pd.DataFrame(C, columns=cols, index=df.index)


# ----------------------------------------------------------------------------
# 结果保存辅助
# ----------------------------------------------------------------------------
def save_csv(df, name):
    path = os.path.join(RESULTS_DIR, name)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def save_xlsx(df, name, sheet="sheet1"):
    path = os.path.join(RESULTS_DIR, name)
    with pd.ExcelWriter(path, engine="openpyxl") as w:
        df.to_excel(w, sheet_name=sheet, index=False)
    return path


def save_fig(fig, name):
    path = os.path.join(FIGURES_DIR, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def log(msg):
    print(f"[utils] {msg}")


def two_pool_reconstruct(w, stable_idx, s0):
    """双池(稳定/易迁)守恒模型反演风化前成分。
    w: 成分向量(行和为1)；stable_idx: 稳定组分下标；s0: 同类型无风化组稳定组分均值。
    返回原貌成分向量(行和为1)：稳定组浓度回落、易迁组回升。"""
    w = np.asarray(w, dtype=float)
    s_w = w[stable_idx].sum()
    f_stable = s0 / s_w
    f_mobile = (1 - s0) / (1 - s_w)
    o = w.copy()
    o[stable_idx] = w[stable_idx] * f_stable
    mobile_idx = [i for i in range(len(w)) if i not in stable_idx]
    o[mobile_idx] = w[mobile_idx] * f_mobile
    return o / o.sum()


if __name__ == "__main__":
    f1, f2, f3 = load_raw()
    f2c = build_form2(f1, f2)
    print("表单1:", f1.shape, "表单2有效采样点:", f2c.shape, "表单3:", f3.shape)
    print("类型分布(表单1):\n", f1["类型"].value_counts())
    print("采样点风化属性:\n", f2c["point_w"].value_counts())
    print("每类采样点数量:\n", f2c.groupby(["type", "point_w"]).size())
