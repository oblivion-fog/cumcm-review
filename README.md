# 全国大学生数学建模竞赛赛题复现与评述

这里整理了三道国赛题的建模思路、Python 复现代码和论文评述。只想阅读时，直接打开下表的评述草稿即可，无需安装依赖。

| 赛题与原始资料 | 复现重点 | 评述与结果 |
| --- | --- | --- |
| [2020 A · 炉温曲线](20A/) | 拟合传热参数，分析过炉速度和温区设定对炉温曲线的影响 | [评述草稿](outputs/20A/评述草稿_2020A炉温曲线.md) · [数值结果](outputs/20A/results/) · [图表](outputs/20A/figures/) |
| [2022 C · 古代玻璃](22C/) | 分析风化与成分的关系，分类并鉴别未知玻璃样品 | [评述草稿](outputs/22C/评述草稿_2022C古代玻璃.md) · [数值结果](outputs/22C/results/) · [图表](outputs/22C/figures/) |
| [2023 A · 定日镜场](23A/) | 估算光学效率与输出热功率，优化镜场布局 | [评述草稿](outputs/23A/评述草稿_2023A定日镜场.md) · [数值结果](outputs/23A/results/) · [图表](outputs/23A/figures/) |

[论文对照基准](outputs/BENCHMARK.md)记录了参考论文中的数值，并非脚本的预期输出。复现中的假设、偏差和局限见各题进度说明：[2020 A](outputs/20A/进度说明.md)、[2022 C](outputs/22C/进度说明.md)、[2023 A](outputs/23A/进度说明.md)。

## 跑一个例子：2020 A 第一问

在仓库根目录运行以下命令。建议使用 Python 3.10 或 3.11，并在独立副本中运行：求解脚本会覆盖仓库中已有的结果表和图表，包括题目目录里的 `result.csv` 或 `result2.xlsx`。

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell：.\.venv\Scripts\Activate.ps1
python -m pip install "numpy>=2,<2.3" scipy "pandas<3" openpyxl matplotlib scikit-learn
python outputs/20A/code/solve_p1.py
```

脚本用已标定的参数计算炉温曲线。查看 [p1_results.txt](outputs/20A/results/p1_results.txt) 中的四个特征点和峰值温度；当前记录的峰值约为 237.66 ℃。如果图表中文字显示为方框，请安装中文字体，并检查对应题目 `code/utils.py` 中的字体设置。

其他题目按问题编号运行，每个脚本单独启动：

- [2020 A 代码](outputs/20A/code/)：`solve_p1.py` 至 `solve_p4.py`，重新标定参数用 `solve_calibrate.py`。
- [2022 C 代码](outputs/22C/code/)：`p1_weathering.py`、`p2_classify.py`、`p3_predict.py`、`p4_correlation.py`。
- [2023 A 代码](outputs/23A/code/)：`solve_p1.py` 至 `solve_p3.py`。全镜场模拟耗时较长，可先运行 `python outputs/23A/code/test_optics.py` 检查小规模计算。

## 从评述草稿生成文档

在仓库根目录运行，以下示例会生成两份新文件，不会覆盖已收录的评述：

```bash
python -m pip install python-docx reportlab
python build_review_docx.py "outputs/20A/评述草稿_2020A炉温曲线.md" review.docx "2020 A 炉温曲线" A147
python md_to_pdf.py "outputs/20A/评述草稿_2020A炉温曲线.md" review.pdf
```

Word 脚本的最后一个参数是参考论文编号，封面保留待填写项。PDF 脚本直接排版 Markdown，不会转换 Word 封面。

如需重新提取题目和论文文本，安装 `pdfplumber` 和 `python-docx` 后运行 `python extract_texts.py`。结果位于各题的 `raw_texts/`，已有的论文文本会跳过。扫描版 PDF 可能没有可提取的文字，请对照原件阅读。
