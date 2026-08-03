# 基于成分数据分析的玻璃制品分析与分类

## 摘 要

玻璃是人类最早批发明的人造材料之一，古代玻璃除少数天然玻璃外，其余均为人造玻璃。虽外观相似，但化学成分不同。研究玻璃制品的化学成分及鉴别对古代玻璃文物的保护具有重要意义。本文从成分数据分析视角出发，对玻璃的化学成分进行分析，并对不同类型的玻璃进行分类及预测。

首先对附件表单中数据进行预处理。表单1数据按照众数以及热卡填充进行缺失值插补。由于玻璃制品的化学成分属于成分数据，但因检测手段等原因可能导致其成分比例的累加和非100%，另外很多成分检测不到或为0值。假设这种情况是由于仪器精度首先或四舍五入得到的。因此，选用乘法替换法对表单2和3中空白处及0值进行插补，最后得到的玻璃化学成分数据为成分数据。

对于问题1，首先基于 spearman 相关系数以及卡方检验分析玻璃文物表面风化与类型、纹饰、颜色的关系，结果均表明玻璃文物表面风化与玻璃类型有关，与纹饰、颜色无关。其次，根据成分数据的 Aitchison 几何结构，在单形空间分别计算每种玻璃风化与无风化的化学成分均值，结果表明高钾玻璃风化后二氧化硅占比增加较大，氧化钾显著减少，氧化钠、氧化铝、氧化铜、氧化钡占比均有所上升；铝钡玻璃风化后二氧化硅占比降低，氧化铅、氧化钾升高，五氧化二磷降低。最后，以玻璃的化学成分为响应变量，纹饰、类型、颜色与表面风化为自变量，构建 Dirichlet 回归模型，进而根据该模型预测风化点风化前的化学成分含量，具体结果见支撑材料。

对于问题2，首先分析高钾玻璃与铅钡玻璃的分类规律，基于问题1结果，选择表面风化、化学成分为分类特征，以玻璃类型为类别。由于化学成分为成分数据，因此对化学成分做对称对数比率(clr)变换。采用决策树建立分类模型，以氧化铝为特征进行两类玻璃分类，若氧化铝值大于1.5则为铅钡玻璃，反之为高钾玻璃。同时建立偏最小二乘判别分析(PLS-DA)，通过不同特征的投影重要性，得到对分类有影响的特征分别为氧化铝、氧化钾、氧化钡和氧化锶。两种方法得到结果一致。其次，采用kmeans聚类分析分别对两种类型的玻璃进行聚类，确定最优聚类个数都为3，然后基于PLS-DA对每种玻璃选择合适的化学成分，结果为高钾玻璃以氧化钾、二氧化硅、氧化钙、氧化锡和氧化钡为分类特征分为三类，铝钡玻璃以五氧化二磷、氧化铜、氧化钠和氧化铁为分类特征分为三类。

对于问题3，依据问题2构建模型对未知类别的玻璃进行划分。方法一是基于决策树模型，选择氧化铝成分值对未知玻璃进行划分。方法二是对表单3数据做clr变换，选择氧化铝、氧化钾、氧化钡和氧化锶成分为自变量，玻璃类型为因变量，建立偏最小二乘回归(PLS)，通过交叉验证法选择主成分个数为3，通过预测值确定玻璃类型。两种方法得到的结果一致，A1、A6、A7为高钾玻璃，A2、A3、A4、A5、A8为铝钡玻璃。进一步结合问题2中两类玻璃的亚类划分特征，基于PLS得到A1、A6、A7都是高钾玻璃的同一亚类，A2和A4是铝钡玻璃的同一亚类，A3和A8是铝钡玻璃的同一亚类，A5是铝钡玻璃的另一亚类。

对于问题4，首先分别对每种类型玻璃的化学成分计算相关系数，观察和分析相关性热力图。然后对两类玻璃化学成分之间的相关系数进行配对 Wilcoxon 检验，结果为两类玻璃化学成分之间的相关关系无显著差异。

关键词：成分数据；决策树；偏最小二乘判别分析；聚类分析；相关分析

## 一、问题重述

玻璃的发展历史悠久，在中国经历了从舶来品到自主生产的过程，虽外观相似，但化学成分不同 $ ^{[1,2]} $。玻璃主要化学成分为二氧化硅，因其添加的助熔剂不同，两者成分比例不同，其可分为铅钡玻璃（助熔剂主要为铅矿石）与高钾玻璃（助熔剂主要为草木灰等含钾量较高的物质）。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//1612eb90-8ca4-41e8-8257-7dad199d422a/markdown_1/imgs/img_in_image_box_409_385_807_567.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A34Z%2F-1%2F%2Fa2a798bf70c50e66739f4c9fd8ddd4e3e6233a7ecbe4854e0a8aeb6da9b2c973" alt="Image" width="33%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图1：玻璃制作过程</div> </div>


同时，因古代玻璃极易受埋藏环境的影响产生风化，导致其内外部元素进行交换，成分比例发生变化，影响其类别判断。现有已完成分类的一批铅钡玻璃与高钾玻璃制品的相关数据，其中附件表单1给出了文物的基本信息，表单2给出了已分类玻璃文物的化学成分比例，表单3给出了未分类玻璃文物的化学成分比例。

本文基以上信息建立数学模型解决以下问题：

问题1：（1）分析玻璃文物表面风化情况与玻璃类型、纹饰、颜色是否有关；（2）以玻璃类型为基础，分析铅钡玻璃表面有风化与无风化的化学成分的统计规律与高钾玻璃表面有风化与无风化的化学成分的统计规律；（3）根据附件表单2数据中风化点的检测数据，预测风化点未风化前的化学成分含量。

问题2：（1）根据表单1中玻璃的基本信息与表单2中玻璃检测点所含化学成分分析玻璃如何进行分类；（2）已完成分类的两种玻璃依据合适的化学成分再分别进行更进一步的分类；（3）分析分类的合理性与敏感性。

问题3：（1）分析附件表单3中未知玻璃类型的化学成分，依据问题2中得出的分类规律对其类型进行鉴别；（2）分析分类结果的敏感性。

问题 4：（1）分析两种类型的玻璃文物样品化学成分之间的关联关系；（2）比较两种类型的化学成分之间关联关系的差异性。

## 二、问题分析

在回答问题之前首先对附件表单中数据进行预处理。表单1数据按照众数以及热卡填充进行缺失值插补。表单2和3中空白处及0值，选用乘法替换法进行插补，然后将化学成分数据转化为成分数据 $ ^{[3,4]} $。

### 2.1 问题1

首先基于 spearman 相关系数以及卡方检验分析玻璃文物表面风化与类型、纹饰、颜色的关系。其次，根据成分数据的 Aitchison 几何结构，在单形空间分别计算每种玻璃风化与无风化的化学成分均值，再通过环形图进行比较分析。最后，以文物的化学成分为

响应变量，纹饰、类型、颜色与表面风化为自变量，构建 Dirichlet 回归模型，进而根据该模型预测风化点风化前的化学成分含量。

### 2.2 问题2

为研究高钾玻璃与铝钡玻璃的分类规律，基于问题1的结果，选择玻璃基本信息、化学成分为分类特征，以玻璃类型为类别。由于化学成分为成分数据，因此对化学成分做对称对数比率(clr)变换。分别采用决策树和偏最小二乘判别分析进行分类，选择对于分类重要的特征。对每种每种类型的玻璃的亚类划分，采用kmeans聚类分析分别对两种类型的玻璃进行聚类分析，然后基于偏最小二乘判别分析对每种玻璃选择合适的化学成分。

### 2.3 问题 3

依据问题2构建的模型对未知类别的玻璃文物进行类别划分。方法一是基于决策树模型，选择筛选的特征对未知玻璃进行划分。方法二是对表单3数据做clr变换，选择偏最小二乘判别分析筛选的特征为自变量，玻璃类型为因变量，建立偏最小二乘回归，通过交叉验证法确定主成分个数，通过预测值确定玻璃类型。

### 2.4 问题 4

对于每种玻璃类型，我们首先采用 Pearson 相关系数分析化学成分之间的相关关系，并将此相关性以热力图的形式进行数据可视化展示，进而通过配对 Wilcoxon 检验确定两类玻璃化学成分之间的相关关系有无显著差异。

## 三、模型假设

1. 假设化学成分指采样点处的化学成分。

2. 假设未检测到的化学成分的原因为仪器精度受限，故暂时将化学成分缺失值记为0，后续进行插补处理。

3. 假设检测到的化学成分 0 值是由于四舍五入得到的，后续进行插补处理。

## 四、符号说明

<div style="text-align: center;"><div style="text-align: center;">表1：符号说明</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>符号</td><td style='text-align: center; word-wrap: break-word;'>含义</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>X</td><td style='text-align: center; word-wrap: break-word;'>数据集</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>c</td><td style='text-align: center; word-wrap: break-word;'>成分数据的常数和约束</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>e</td><td style='text-align: center; word-wrap: break-word;'>探测范围向量</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ e_{j} $</td><td style='text-align: center; word-wrap: break-word;'>成分数据集的第 j 个部分对应的探测范围</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ \delta_{ij} $</td><td style='text-align: center; word-wrap: break-word;'>一个小于  $ e_{j} $ 的数</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>D</td><td style='text-align: center; word-wrap: break-word;'>数据集分为 D 个部分</td></tr></table>

## 五、数据预处理

### 5.1 附件表单 1 数据预处理

本题附件表单 1 给出了玻璃文物编号、纹饰、类型、颜色、表面风化的基本信息，由于数据量较大且存在一定的缺失值，故对所给数据进行预处理弥补缺失值，防止因数据缺失对后续建模产生不利影响。

附件表单1中缺失值均为玻璃文物颜色，其中具有缺失值两个文物的其他信息均为“纹饰 A、表面风化、铅钡”，其他两个具有缺失值的文物的其他信息均为“纹饰 C、表面风化、铅钡”，按此分为两个类别分别进行填补。

在所给文物中，符合“纹饰 C、表面风化、铅锁”条件并已知颜色的共15件文物，颜色分布如下：

<div style="text-align: center;"><div style="text-align: center;">表2：颜色分布（1）</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>颜色</td><td style='text-align: center; word-wrap: break-word;'>蓝绿</td><td style='text-align: center; word-wrap: break-word;'>浅蓝</td><td style='text-align: center; word-wrap: break-word;'>浅绿</td><td style='text-align: center; word-wrap: break-word;'>深绿</td><td style='text-align: center; word-wrap: break-word;'>紫</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>对应文物编号</td><td style='text-align: center; word-wrap: break-word;'>56, 57</td><td style='text-align: center; word-wrap: break-word;'>11, 25, 43, 51, 52, 54</td><td style='text-align: center; word-wrap: break-word;'>41</td><td style='text-align: center; word-wrap: break-word;'>34, 36, 38, 39</td><td style='text-align: center; word-wrap: break-word;'>08, 26</td></tr></table>

因数据为定性数据，故采用热卡填充弥补缺失值。对15件文物及待填充的40，58号文物的化学成分进行比较，用成分相似的文物颜色进行填充。（一件文物在两个部位进行采样时取均值代表，在一个部位和严重分化点采样时按1：2的权重计算后进行代表，在一个部位和未分化点采样时将部位的化学成分作为代表）经比较可知：40号与39号成分相似，58号与11号成分相似，故将40号、58号文物颜色分别填充为深绿，浅蓝。

符合“纹饰 A、表面风化、铅钡”条件并已知颜色的共9件文物，颜色分布如下：

<div style="text-align: center;"><div style="text-align: center;">表3：颜色分布（2）</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>颜色</td><td style='text-align: center; word-wrap: break-word;'>黑</td><td style='text-align: center; word-wrap: break-word;'>蓝绿</td><td style='text-align: center; word-wrap: break-word;'>浅蓝</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>对应文物编号</td><td style='text-align: center; word-wrap: break-word;'>49, 50</td><td style='text-align: center; word-wrap: break-word;'>23</td><td style='text-align: center; word-wrap: break-word;'>02, 28, 29, 42, 44, 53</td></tr></table>

由附件表单2可知，9件文物中有6件文物在分析化学成分时采样点为未风化点，所得到的成分含量参考性较低，故对此采用众数进行填补，即19、48号文物颜色填充为浅蓝。

### 5.2 附件表单 2、3 数据预处理

#### 5.2.1 缺失值插补

因成分比例累加和介于85%—105%之间的数据视为有效数据，故将各成分比例累加，得到无效数据为“文物15号、文物17号”，将其从表单中去除。表单2和3中出现的空白为未检测到该成分。假设因仪器精度受限未检测到成分，所以不能单纯将缺失值插补为“0”，可看作近似零值。另外，表单2和3中有0值，假设是由于四舍五入得到，属于近似零值。采用如下乘法替换方法对近似零值进行插补，具体过程为：

#### 考虑成分数据集

 $$ X=\left[x_{ij}\right]_{n\times D}=\begin{pmatrix}x_{11}&x_{12}&\cdots&x_{1D}\\x_{21}&x_{22}&\cdots&x_{2D}\\\vdots&\vdots&\ddots&\vdots\\x_{n1}&x_{n2}&\cdots&x_{nD}\end{pmatrix} $$ 

假定成分数据中有近似零值，近似零值是由于小于已知的探测范围观测不到而产生的，且不同成分数据相同部分对应的探测范围是相同的。记探测范围向量为  $ e = (e_1, e_2, \cdots, e_D)^\top $，其中  $ e_j $ 为成分数据集 X 的第 j 个部分对应的探测范围。后提出乘法简单替换法， $ x_u $ 替换后的数据为

 $$ x r_{i j}=\left\{\begin{aligned}\delta_{i j},&\quad x_{i j}=0\\ x_{i j}\left(1-\frac{\sum_{k|x_{i k w0}}\delta_{i k}}{c}\right),&\quad x_{i j}>0\end{aligned}\right. $$ 

其中  $ \delta_{ij} $ 为一个小于  $ e_{j} $ 的数，c 为成分数据的常数和约束，即

 $$ \sum_{j=1}^{D}x_{ij}=c $$ 

通过实验发现，当成分数据集中近似零值比例不高时， $ \delta_{ij} $ 等于探测范围的 65% 时可以最小化协方差阵的扭曲，即  $ \delta_{ij}=0.65e_{j} $。记附件表单 2、3 中空白处所在列的最小值为临界值，并将其乘以 0.65，得到插补值。（在此列出部分插补值，具体数据见支撑材料）

<div style="text-align: center;"><div style="text-align: center;">表4：表单2成分数据插补缺失值（部分）</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>文物采样点</td><td style='text-align: center; word-wrap: break-word;'>$ SiO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>$ Na_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>$ K_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>......</td><td style='text-align: center; word-wrap: break-word;'>$ SnO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>$ SO_{2} $</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>01</td><td style='text-align: center; word-wrap: break-word;'>69.3300</td><td style='text-align: center; word-wrap: break-word;'>0.5275</td><td style='text-align: center; word-wrap: break-word;'>9.9900</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1517</td><td style='text-align: center; word-wrap: break-word;'>0.3900</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>03 部位 1</td><td style='text-align: center; word-wrap: break-word;'>87.0500</td><td style='text-align: center; word-wrap: break-word;'>0.5287</td><td style='text-align: center; word-wrap: break-word;'>5.1900</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1520</td><td style='text-align: center; word-wrap: break-word;'>0.0727</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>03 部位 2</td><td style='text-align: center; word-wrap: break-word;'>61.7100</td><td style='text-align: center; word-wrap: break-word;'>0.5239</td><td style='text-align: center; word-wrap: break-word;'>12.3700</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1506</td><td style='text-align: center; word-wrap: break-word;'>0.0720</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>......</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td></tr><tr><td style='text-align: center; word-wrap: break-word;'>57</td><td style='text-align: center; word-wrap: break-word;'>25.4200</td><td style='text-align: center; word-wrap: break-word;'>0.5264</td><td style='text-align: center; word-wrap: break-word;'>0.0724</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1513</td><td style='text-align: center; word-wrap: break-word;'>0.0724</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>58</td><td style='text-align: center; word-wrap: break-word;'>30.3900</td><td style='text-align: center; word-wrap: break-word;'>0.5239</td><td style='text-align: center; word-wrap: break-word;'>0.3400</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1506</td><td style='text-align: center; word-wrap: break-word;'>0.0720</td></tr></table>

<div style="text-align: center;"><div style="text-align: center;">表5：表单3成分数据插补缺失值（部分）</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>文物编号</td><td style='text-align: center; word-wrap: break-word;'>表面风化</td><td style='text-align: center; word-wrap: break-word;'>$ SiO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>$ Na_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>$ K_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>......</td><td style='text-align: center; word-wrap: break-word;'>$ SnO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>$ SO_{2} $</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A1</td><td style='text-align: center; word-wrap: break-word;'>无风化</td><td style='text-align: center; word-wrap: break-word;'>78.4500</td><td style='text-align: center; word-wrap: break-word;'>0.5277</td><td style='text-align: center; word-wrap: break-word;'>0.0726</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1517</td><td style='text-align: center; word-wrap: break-word;'>0.5100</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A2</td><td style='text-align: center; word-wrap: break-word;'>风化</td><td style='text-align: center; word-wrap: break-word;'>37.7500</td><td style='text-align: center; word-wrap: break-word;'>0.5298</td><td style='text-align: center; word-wrap: break-word;'>0.0728</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1523</td><td style='text-align: center; word-wrap: break-word;'>0.0728</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A3</td><td style='text-align: center; word-wrap: break-word;'>无风化</td><td style='text-align: center; word-wrap: break-word;'>31.9500</td><td style='text-align: center; word-wrap: break-word;'>0.5239</td><td style='text-align: center; word-wrap: break-word;'>1.3600</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1506</td><td style='text-align: center; word-wrap: break-word;'>0.0720</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A4</td><td style='text-align: center; word-wrap: break-word;'>无风化</td><td style='text-align: center; word-wrap: break-word;'>35.4700</td><td style='text-align: center; word-wrap: break-word;'>0.5240</td><td style='text-align: center; word-wrap: break-word;'>0.7900</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1507</td><td style='text-align: center; word-wrap: break-word;'>0.0721</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A5</td><td style='text-align: center; word-wrap: break-word;'>风化</td><td style='text-align: center; word-wrap: break-word;'>64.2900</td><td style='text-align: center; word-wrap: break-word;'>1.2000</td><td style='text-align: center; word-wrap: break-word;'>0.3700</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.4900</td><td style='text-align: center; word-wrap: break-word;'>0.0716</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A6</td><td style='text-align: center; word-wrap: break-word;'>风化</td><td style='text-align: center; word-wrap: break-word;'>93.1700</td><td style='text-align: center; word-wrap: break-word;'>0.5278</td><td style='text-align: center; word-wrap: break-word;'>1.3500</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1517</td><td style='text-align: center; word-wrap: break-word;'>0.0726</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A7</td><td style='text-align: center; word-wrap: break-word;'>风化</td><td style='text-align: center; word-wrap: break-word;'>90.8300</td><td style='text-align: center; word-wrap: break-word;'>0.5281</td><td style='text-align: center; word-wrap: break-word;'>0.9800</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1518</td><td style='text-align: center; word-wrap: break-word;'>0.1100</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A8</td><td style='text-align: center; word-wrap: break-word;'>无风化</td><td style='text-align: center; word-wrap: break-word;'>51.1200</td><td style='text-align: center; word-wrap: break-word;'>0.5248</td><td style='text-align: center; word-wrap: break-word;'>0.2300</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1509</td><td style='text-align: center; word-wrap: break-word;'>2.2600</td></tr></table>

#### 5.2.2 成分数据处理

因成分数据相加需为100，可利用相对信息对数据进一步处理。相对信息指的是成分数据仅有的信息反映在成分间的比率中，每个成分的绝对数据是无关的，如果成分数据的每个成分乘以相同的正常数，则成分间的比率是不变的，因此成分数据可以看成是等价类，这个类里面的成分数据含有相同的信息，都可以通过适合的尺度因子表示为相同的比例向量。这可进行闭合运算：

 $$ C\left(x\right)=C\left(x_{1},x_{2},\cdots,x_{D}\right)^{T}=\left(\frac{k\cdot x_{1}}{\sum_{i=1}^{D}x_{i}},\frac{k\cdot x_{2}}{\sum_{i=1}^{D}x_{i}},\cdots,\frac{k\cdot x_{D}}{\sum_{i=1}^{D}x_{i}}\right)^{T} $$ 

闭合运算就是对初始向量乘以合适的尺度因子，使得闭合后的成分和为常数  $ k $（这里为100），对于任意的两个向量  $ x, y \in \mathbb{R}^D $，如果  $ C(x) = C(y) $，则  $ x $ 和  $ y $ 是成分等价的 $ ^{[3]} $。故将每个玻璃文物化学成分乘以相应计算出的因子得到最终数据。表单 2、3 数据处理结果见支撑材料。

## 六、模型建立与求解

### 6.1 问题1

#### 6.1.1 玻璃表面风化与纹饰、玻璃类型、颜色的相关性分析

鉴于以上分析，我们首先进行斯皮尔曼相关系数分析。在分析之前对定性数据进行虚拟变量处理，见表4。然后利用SPSS软件分别对纹饰、玻璃类型、颜色与文物表面风化进行spearman相关性检验，得到结果见表5至表7。结果表明纹饰与颜色对于玻璃表面是否风化无相关关系，玻璃类型对于玻璃表面是否风化存在相关关系。

<div style="text-align: center;"><div style="text-align: center;">表6：虚拟变量处理</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td colspan="2">纹饰</td><td colspan="2">颜色</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A</td><td style='text-align: center; word-wrap: break-word;'>1</td><td style='text-align: center; word-wrap: break-word;'>浅蓝</td><td style='text-align: center; word-wrap: break-word;'>1</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>B</td><td style='text-align: center; word-wrap: break-word;'>2</td><td style='text-align: center; word-wrap: break-word;'>深蓝</td><td style='text-align: center; word-wrap: break-word;'>2</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>C</td><td style='text-align: center; word-wrap: break-word;'>3</td><td style='text-align: center; word-wrap: break-word;'>蓝绿</td><td style='text-align: center; word-wrap: break-word;'>3</td></tr><tr><td colspan="2">类型</td><td style='text-align: center; word-wrap: break-word;'>浅绿</td><td style='text-align: center; word-wrap: break-word;'>4</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>铅钡</td><td style='text-align: center; word-wrap: break-word;'>1</td><td style='text-align: center; word-wrap: break-word;'>深绿</td><td style='text-align: center; word-wrap: break-word;'>5</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>高钾</td><td style='text-align: center; word-wrap: break-word;'>2</td><td style='text-align: center; word-wrap: break-word;'>绿</td><td style='text-align: center; word-wrap: break-word;'>6</td></tr><tr><td colspan="2">表面风化</td><td style='text-align: center; word-wrap: break-word;'>紫</td><td style='text-align: center; word-wrap: break-word;'>7</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>无风化</td><td style='text-align: center; word-wrap: break-word;'>0</td><td style='text-align: center; word-wrap: break-word;'>黑</td><td style='text-align: center; word-wrap: break-word;'>8</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>风化</td><td style='text-align: center; word-wrap: break-word;'>1</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td></tr></table>

<div style="text-align: center;"><div style="text-align: center;">表7：纹饰与表面风化相关性</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>纹饰</td><td style='text-align: center; word-wrap: break-word;'>表面风化</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>纹饰</td><td style='text-align: center; word-wrap: break-word;'>1.000</td><td style='text-align: center; word-wrap: break-word;'>0.080</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>表面风化</td><td style='text-align: center; word-wrap: break-word;'>0.080</td><td style='text-align: center; word-wrap: break-word;'>1.000</td></tr></table>

<div style="text-align: center;"><div style="text-align: center;">表8：玻璃类型与表面风化相关性</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>玻璃类型</td><td style='text-align: center; word-wrap: break-word;'>表面风化</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>玻璃类型</td><td style='text-align: center; word-wrap: break-word;'>1.000</td><td style='text-align: center; word-wrap: break-word;'>-0.301</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>表面风化</td><td style='text-align: center; word-wrap: break-word;'>-0.301</td><td style='text-align: center; word-wrap: break-word;'>1.000</td></tr></table>

<div style="text-align: center;"><div style="text-align: center;">表9：颜色与表面风化相关性</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>颜色</td><td style='text-align: center; word-wrap: break-word;'>表面风化</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>颜色</td><td style='text-align: center; word-wrap: break-word;'>1.000</td><td style='text-align: center; word-wrap: break-word;'>0.088</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>表面风化</td><td style='text-align: center; word-wrap: break-word;'>0.088</td><td style='text-align: center; word-wrap: break-word;'>1.000</td></tr></table>

其次，为保证结果的可信度，我们同时利用了卡方检验对数据进行了分析，在进行分析之前对数据进行了频数统计，见图2至图4：

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//3068d5b3-70fc-4163-bcc0-c15f44efbfd0/markdown_2/imgs/img_in_chart_box_404_623_790_824.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A37Z%2F-1%2F%2Fa4910bfce4c188afbaa8a14ab305adeb9351ec606ce07e0d480a04ad496333c9" alt="Image" width="32%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图2：纹饰</div> </div>


由图2可知，在无风化与风化两种情况下，纹饰类型A、B、C变化差异较小，故可初步推断表面风化与纹饰类型无关。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//3068d5b3-70fc-4163-bcc0-c15f44efbfd0/markdown_2/imgs/img_in_chart_box_403_978_768_1172.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A37Z%2F-1%2F%2Fcce86c1e7d800314798ce34b64b0357e362093fa0ca66dca044d8f8fad14a621" alt="Image" width="30%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图3：玻璃类型</div> </div>


由图3可知，风化与无风化相比，铅钡玻璃类型占比增加，高钾玻璃类型占比减少，且增加与减少幅度较大，故可初步推断表面风化与玻璃类型有关。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//3068d5b3-70fc-4163-bcc0-c15f44efbfd0/markdown_3/imgs/img_in_chart_box_358_189_819_477.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A37Z%2F-1%2F%2F3346b60d23f7ecc3fd542b959e41f22c4ace47c6c4a72cc6b5941aed2fc0310d" alt="Image" width="38%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图4：颜色</div> </div>


由图4可知，风化与无风化相比，各种颜色变化较小，故可初步推断表面风化与颜色无关。

为进一步验证推断是否合理，利用 SPSS 软件进行了卡方检验，结果见表 10。

<div style="text-align: center;"><div style="text-align: center;">表 10：卡方检验结果</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>系数</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>纹饰</td><td style='text-align: center; word-wrap: break-word;'>0.085</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>玻璃类型</td><td style='text-align: center; word-wrap: break-word;'>0.024</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>颜色</td><td style='text-align: center; word-wrap: break-word;'>0.325</td></tr></table>

因只有玻璃类型的系数小于0.05，故玻璃类型与文物表面风化有相关关系，纹饰与颜色的系数均大于0.05，故纹饰、颜色与文物表面风化无相关关系。

#### 6.1.2 不同类型玻璃表面有风化与无风化化学成分含量的统计规律分析

此问运用附件表单2处理后的成分数据进行分析。分别计算出属于铅钡玻璃的无风化与风化检测点数据均值、属于高钾玻璃的无风化与风化检测点数据均值。具体计算方法如下：

因成分数据为几何结构，故可进行扰动运算来类似实数空间上的加法运算。对于任意成分数据  $ x = (x_1, x_2, \cdots, x_D)^\top $， $ y = (y_1, y_2, \cdots, y_D)^\top \in S^D $，x 与 y 的扰动运算定义为：

 $$ x\oplus y=C\left(x_{1}y_{1},x_{2}y_{2},\cdots,x_{D}y_{D}\right)^{T}\in S^{D} $$ 

故可进一步计算均值。其可运用 R 语言进行成分数据均值计算，得到结果如下表：

<div style="text-align: center;"><div style="text-align: center;">表11：高钾玻璃、铅钡玻璃风化与无风化均值</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>$ SiO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>$ Na_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>$ K_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>......</td><td style='text-align: center; word-wrap: break-word;'>$ SnO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>$ SO_{2} $</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>高钾未风化</td><td style='text-align: center; word-wrap: break-word;'>74.9529</td><td style='text-align: center; word-wrap: break-word;'>0.8818</td><td style='text-align: center; word-wrap: break-word;'>7.2326</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.2110</td><td style='text-align: center; word-wrap: break-word;'>0.1234</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>高钾风化</td><td style='text-align: center; word-wrap: break-word;'>93.6615</td><td style='text-align: center; word-wrap: break-word;'>0.5268</td><td style='text-align: center; word-wrap: break-word;'>0.3579</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1515</td><td style='text-align: center; word-wrap: break-word;'>0.0724</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>铅钡未风化</td><td style='text-align: center; word-wrap: break-word;'>59.5046</td><td style='text-align: center; word-wrap: break-word;'>1.3090</td><td style='text-align: center; word-wrap: break-word;'>0.1851</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.1871</td><td style='text-align: center; word-wrap: break-word;'>0.0953</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>铅钡风化</td><td style='text-align: center; word-wrap: break-word;'>27.0317</td><td style='text-align: center; word-wrap: break-word;'>0.7432</td><td style='text-align: center; word-wrap: break-word;'>0.1502</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.2105</td><td style='text-align: center; word-wrap: break-word;'>0.1745</td></tr></table>

为更直观地观察化学成分变化，作出下图：

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//389393b0-5a7b-438e-a08e-9fdf7d172703/markdown_0/imgs/img_in_chart_box_358_229_830_579.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A33Z%2F-1%2F%2Fa8e302638383dbabffb68c5c95b457cdf85149b3f9b035b18c97bca8c6636a94" alt="Image" width="39%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图5：高钾玻璃风化前后化学成分对比，外圈为风化，内圈为无风化</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//389393b0-5a7b-438e-a08e-9fdf7d172703/markdown_0/imgs/img_in_chart_box_361_651_810_994.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A33Z%2F-1%2F%2F7ba788f9418817e04e01b4ffe83a1b450a014984bc6034071ed3f95ebd3f3776" alt="Image" width="37%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图 6：高钾玻璃风化前后化学对比（未含  $ SiO_{2} $），外圈为风化，内圈为无风化</div> </div>


对于高钾玻璃，因二氧化硅占比较大，图5不能很好地体现其他化学成分的变化，故将二氧化硅去掉，单独制作图6更好地体现其他化学成分占比变化。结合图5与图6进行分析，风化后二氧化硅占比增加较大，氧化钾显著减少，氧化钠、氧化铝、氧化铜、氧化钡占比均有所上升。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//389393b0-5a7b-438e-a08e-9fdf7d172703/markdown_1/imgs/img_in_image_box_465_196_717_435.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A35Z%2F-1%2F%2F2a090344257d9985e47d78bf7b7bafc32caf02e67e1670f6bc9b40edc0304ce6" alt="Image" width="21%" /></div>


SiO $ _{2} $ Na $ _{2} $O K $ _{2} $O CaO MgO Al $ _{2} $O $ _{3} $ Fe $ _{2} $O $ _{3} $

CuO PbO BaO P2O5 SrO SnO2 SO2

<div style="text-align: center;"><div style="text-align: center;">图7：铅钡玻璃分化前后元素对比，外圈为风化，内圈为无风化</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//389393b0-5a7b-438e-a08e-9fdf7d172703/markdown_1/imgs/img_in_chart_box_359_588_809_902.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A35Z%2F-1%2F%2Ffc15aa2680354181846372016b2376edd155225dd6b43840921dcb23503add40" alt="Image" width="37%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图8：铅钡玻璃风化前后元素对比（未含 $ SiO_{2} $），外圈为风化，内圈为无风化</div> </div>


图8：铅钡玻璃风化前后元素对比（未含SiO2），外圈为风化，内圈为无风化

对于铅钡玻璃，由图7可知，无风化与风化相比，二氧化硅占比降低，氧化铅的占比升高。同样由于二氧化硅占比较大影响其他化学成分变化的分析，将二氧化硅去除得到图8，可分析得出氧化钾，五氧化二磷变化程度较大，变化趋势分别为升高、降低。

#### 6.1.3 风化前化学成分预测

首先对附件表单1中的数据进行取虚拟变量处理，见上表4。将附件表单1中的变量作为自变量，附件表单2中的化学变量作为因变量，做Dirichlet回归。得到回归模型后，将自变量中的风化（1）替换为未风化（0），得到预测部分结果如下表（因预测结果数据量较大，故此处只写出了部分预测结果，所有预测结果见支撑材料）。

<div style="text-align: center;"><div style="text-align: center;">表12：预测风化前的化学成分含量（部分）</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>文物编号</td><td style='text-align: center; word-wrap: break-word;'>$ SiO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>$ Na_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>$ K_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>......</td><td style='text-align: center; word-wrap: break-word;'>$ SnO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>$ SO_{2} $</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>02</td><td style='text-align: center; word-wrap: break-word;'>32.812</td><td style='text-align: center; word-wrap: break-word;'>2.525</td><td style='text-align: center; word-wrap: break-word;'>1.359</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>1.016</td><td style='text-align: center; word-wrap: break-word;'>0.883</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>07</td><td style='text-align: center; word-wrap: break-word;'>72.503</td><td style='text-align: center; word-wrap: break-word;'>1.816</td><td style='text-align: center; word-wrap: break-word;'>2.830</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>0.944</td><td style='text-align: center; word-wrap: break-word;'>0.813</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>08</td><td style='text-align: center; word-wrap: break-word;'>46.822</td><td style='text-align: center; word-wrap: break-word;'>2.567</td><td style='text-align: center; word-wrap: break-word;'>1.677</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>1.234</td><td style='text-align: center; word-wrap: break-word;'>0.964</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>......</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td></tr><tr><td style='text-align: center; word-wrap: break-word;'>57</td><td style='text-align: center; word-wrap: break-word;'>43.538</td><td style='text-align: center; word-wrap: break-word;'>2.406</td><td style='text-align: center; word-wrap: break-word;'>1.253</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>1.099</td><td style='text-align: center; word-wrap: break-word;'>0.972</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>58</td><td style='text-align: center; word-wrap: break-word;'>41.464</td><td style='text-align: center; word-wrap: break-word;'>2.301</td><td style='text-align: center; word-wrap: break-word;'>1.070</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'>1.025</td><td style='text-align: center; word-wrap: break-word;'>0.963</td></tr></table>

### 6.2 问题 2

#### 6.2.1 玻璃的分类规律分析

在进行建模之前首先要对成分数据进行 cr 变换，对于任意成分数据  $ x = (x_1, x_2, \cdots, x_D)^T \in S^D $，cr 变换将  $ x \in S^D $ 变换为  $ \xi^D $ 上的系数，cr 系数为

 $$ c l r(x)=\left(\log\frac{x_{1}}{g_{m}(x)},1\log\frac{x_{2}}{g_{m}(x)},\cdots,1\log\frac{x_{D}}{g_{m}(x)}\right)^{T} $$ 

记  $ \mathrm{clr} $ 变换后数据为  $ clr(x) = \xi = (\xi_1, \xi_2, \cdots, \xi_D)^T $，则  $ \mathrm{clr} $ 逆变换为

 $$ x=c l r^{-1}(\xi)=C\left(\exp\left(\xi_{1}\right),\exp\left(\xi_{2}\right),\cdots,\exp\left(\xi_{D}\right)\right)^{T} $$ 

用转化后的成分数据建立分类模型，为使分类结果直观明了，使用决策树模型对其进行特征的选择与分类，进一步探究主要分类特征从而推断两种玻璃的分类规律。在此模型中，本题将附件表单1中的表面风化与附件表单2中各化学成分作为分类特征、将玻璃的类型作为类别构建决策树模型，且将67个样本划分为训练集与测试集两类，其中47个样本为训练集剩余则为测试集。最后采用R语言进行软件实现，结果如图9。再用测试集数据进行预测，正确率为100%。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//389393b0-5a7b-438e-a08e-9fdf7d172703/markdown_2/imgs/img_in_image_box_392_720_798_867.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A37Z%2F-1%2F%2Fb1f4dff31ff71e4bccfb16996fdd8720a2fb6e45d5f840b0083faff58ba01677" alt="Image" width="34%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图9：决策树结果</div> </div>


从该图中可知，最终以氧化铅（PbO）为特征进行两类玻璃分类，若氧化铅值大于1.5则为铅钡玻璃，反之为高钾玻璃。

下面采用偏最小二乘判别分析进行高钾玻璃和铅钡玻璃的分类。由于 clr 变换后数据求和为 0，以玻璃类型为分类变量，风化、二氧化硅(SiO₂)、氧化钠(Na₂O)、氧化钾(K₂O)、氧化钙(CaO)、氧化镁(MgO)、氧化铝(Al₂O₃)、氧化铁(Fe₂O₃)、氧化铜(CuO)、氧化铅(PbO)、氧化钡(BaO)、五氧化二磷(P₂O₅)、氧化锶(SrO)、氧化锡(SnO₂)、二氧化硫(SO₂)为特征变量，建立偏最小二乘判别分析。由图 10 可知，高钾玻璃和铅钡玻璃有明显的分离趋势。由图 11 可知，Q2 左侧交于 Y 轴负半轴，说明模型构建成功。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//389393b0-5a7b-438e-a08e-9fdf7d172703/markdown_3/imgs/img_in_chart_box_313_191_872_538.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A39Z%2F-1%2F%2F80f00bbad8fc57eea6ebdd82f35064721acc36180cae0dc577c9a762013ee322" alt="Image" width="46%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图 10：偏最小二乘判别分析结果</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//389393b0-5a7b-438e-a08e-9fdf7d172703/markdown_3/imgs/img_in_chart_box_316_604_872_953.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A39Z%2F-1%2F%2F15afbddfba00437db8cf3f8670308482ab05f0ba1d152c8f55dde0389ebc0193" alt="Image" width="46%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图 11：偏最小二乘判别分析模型验证</div> </div>


<div style="text-align: center;"><div style="text-align: center;">表13：偏最小二乘判别分析的不同特征的VIP值</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>变量</td><td style='text-align: center; word-wrap: break-word;'>VIP</td><td style='text-align: center; word-wrap: break-word;'>变量</td><td style='text-align: center; word-wrap: break-word;'>VIP</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>风化</td><td style='text-align: center; word-wrap: break-word;'>0.2098</td><td style='text-align: center; word-wrap: break-word;'>CuO</td><td style='text-align: center; word-wrap: break-word;'>0.5694</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ SiO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>0.8907</td><td style='text-align: center; word-wrap: break-word;'>PbO</td><td style='text-align: center; word-wrap: break-word;'>2.4614</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ Na_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>0.1203</td><td style='text-align: center; word-wrap: break-word;'>BaO</td><td style='text-align: center; word-wrap: break-word;'>1.3472</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ K_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>1.8000</td><td style='text-align: center; word-wrap: break-word;'>$ P_{2}O_{5} $</td><td style='text-align: center; word-wrap: break-word;'>0.1226</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>CaO</td><td style='text-align: center; word-wrap: break-word;'>0.5095</td><td style='text-align: center; word-wrap: break-word;'>SrO</td><td style='text-align: center; word-wrap: break-word;'>1.1113</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>MgO</td><td style='text-align: center; word-wrap: break-word;'>0.3871</td><td style='text-align: center; word-wrap: break-word;'>$ SnO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>0.3548</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ Al_{2}O_{3} $</td><td style='text-align: center; word-wrap: break-word;'>0.6157</td><td style='text-align: center; word-wrap: break-word;'>$ SO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>0.1247</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ Fe_{2}O_{3} $</td><td style='text-align: center; word-wrap: break-word;'>0.7284</td><td style='text-align: center; word-wrap: break-word;'></td><td style='text-align: center; word-wrap: break-word;'></td></tr></table>

计算不同变量的投影重要性（VIP），结果见表10。筛选VIP值大于1的特征，对于分类有影响的特征分别为PbO、K_{2}O、BaO和SrO。上面图表结果是在simca软件操作完成。

#### 6.2.2 亚类划分方法结果及敏感性分析

将两类玻璃分别进行更进一步亚类的划分，本次划分并不知亚类划分的结果故该批数据并未有明确的类型，因此该类问题为无监督学习问题没有已知的因变量，且需进行分类所以选择聚类分析模型。首先需要进行选择所分类别的个数，我们采用R语言中的fviz_nbclust函数进行判断，如图根据其间断点可知两种玻璃的亚分类最终均选取3类：

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//55fdc2fe-6343-4129-8b47-a4d484fa69e8/markdown_0/imgs/img_in_chart_box_168_469_527_810.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A33Z%2F-1%2F%2F4bfcb84e64fe609ace067d4caadd830e77f25a8d163c3d824ddb809e0ee49cf9" alt="Image" width="30%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图12：高钾分类个数确定</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//55fdc2fe-6343-4129-8b47-a4d484fa69e8/markdown_0/imgs/img_in_chart_box_666_470_1023_808.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A33Z%2F-1%2F%2F484a96144ad4f934fa16566e409fcb5d4882a238c5a30c8aa1a034a2276bbc9b" alt="Image" width="30%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图 13：铅钡分类个数确定</div> </div>


其次，在确定聚类个数的情况下用 K-means 进行聚类，结果如图：

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//55fdc2fe-6343-4129-8b47-a4d484fa69e8/markdown_0/imgs/img_in_chart_box_166_995_534_1309.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A34Z%2F-1%2F%2Fb5767a3a722c835fa98c4dc4fc25ceb43074b67de7640da001a1a7368d2edd5b" alt="Image" width="30%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图 14：高钾聚类情况</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//55fdc2fe-6343-4129-8b47-a4d484fa69e8/markdown_0/imgs/img_in_chart_box_662_994_1021_1299.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A34Z%2F-1%2F%2F83319d4affae57cfc9683810c4cc5758d5b9e56372f3a2e390f6c384571eac19" alt="Image" width="30%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图15：铅钡聚类情况</div> </div>


分析运行结果图可知铅钡玻璃可被明显的分为三类，故其亚分类包含三类：高钾玻璃三类划分并未有非常明显的类别，仅可粗略将其分为三类。

<div style="text-align: center;"><div style="text-align: center;">表 14：亚分类</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>玻璃类型</td><td style='text-align: center; word-wrap: break-word;'>亚分类</td><td style='text-align: center; word-wrap: break-word;'>文物编号</td></tr><tr><td rowspan="3">高钾玻璃</td><td style='text-align: center; word-wrap: break-word;'>1</td><td style='text-align: center; word-wrap: break-word;'>06 部位 1, 18</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>2</td><td style='text-align: center; word-wrap: break-word;'>21, 07, 09, 10, 12, 22, 27</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>3</td><td style='text-align: center; word-wrap: break-word;'>01, 03 部位 1, 03 部位 2, 04, 05, 06 部位 2, 13, 14, 16</td></tr><tr><td rowspan="3">铅钡玻璃</td><td style='text-align: center; word-wrap: break-word;'>1</td><td style='text-align: center; word-wrap: break-word;'>20, 37, 50 未风化点, 08, 08 严重风化, 11, 19, 26, 26 严重风化, 39, 40, 43 部位 2, 50, 51 部位 1, 52, 54, 54 严重风化, 56, 58</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>2</td><td style='text-align: center; word-wrap: break-word;'>28 未风化点, 29 未风化点, 30 部位 1, 30 部位 2, 31, 32, 35, 49 未风化点, 02, 41, 48, 49, 51 部位 2</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>3</td><td style='text-align: center; word-wrap: break-word;'>23 未风化点, 24, 25 未风化点, 33, 42 未风化点 1, 42 未风化点 2, 44 未风化点, 45, 46, 47, 53 未风化点, 55, 34, 36, 38, 43 部位 1, 57</td></tr></table>

在确定分类个数时，不同分类个数的选择会使得聚类出现不同的结果，故应对此模型的敏感性进行分析。因高钾玻璃并未有明显的分类效果，故尝试多个分类个数进行聚类从而选择出较优的聚类情况。

下面对每类玻璃的亚类划分选择合适的化学成分。

对于高钾玻璃，亚类划分为3类。由于其中一类只有两个文物玻璃，因此删除这一类文物，以其余类为分类变量，化学成分为特征，构建偏最小二乘判别分析，由图16可知，高钾玻璃的亚类有明显的分离趋势。由图17可知，Q2左侧交于Y轴负半轴，说明模型构建成功。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//55fdc2fe-6343-4129-8b47-a4d484fa69e8/markdown_1/imgs/img_in_chart_box_384_887_850_1173.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A35Z%2F-1%2F%2F05891b3d1d0aae88a386a6895d71e6c83ed1ef88aafd32be4b27248a4775f631" alt="Image" width="39%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图 16：高钾玻璃亚类偏最小二乘判别分析结果</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//55fdc2fe-6343-4129-8b47-a4d484fa69e8/markdown_2/imgs/img_in_chart_box_401_185_834_454.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A35Z%2F-1%2F%2Fe68ba1a07646b492f9a3ba0a83c08255a94de1745b4def21c5a8620fe3103bfb" alt="Image" width="36%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图 17：高钾玻璃亚类偏最小二乘判别分析模型验证</div> </div>


<div style="text-align: center;"><div style="text-align: center;">表15：高钾玻璃亚类偏最小二乘判别分析的不同特征的VIP值</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>变量</td><td style='text-align: center; word-wrap: break-word;'>VIP</td><td style='text-align: center; word-wrap: break-word;'>变量</td><td style='text-align: center; word-wrap: break-word;'>VIP</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ SiO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>1.5267</td><td style='text-align: center; word-wrap: break-word;'>CuO</td><td style='text-align: center; word-wrap: break-word;'>0.7509</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ Na_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>0.3815</td><td style='text-align: center; word-wrap: break-word;'>PbO</td><td style='text-align: center; word-wrap: break-word;'>0.2068</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ K_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>2.3016</td><td style='text-align: center; word-wrap: break-word;'>BaO</td><td style='text-align: center; word-wrap: break-word;'>1.2158</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>CaO</td><td style='text-align: center; word-wrap: break-word;'>1.3078</td><td style='text-align: center; word-wrap: break-word;'>$ P_{2}O_{5} $</td><td style='text-align: center; word-wrap: break-word;'>0.0160</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>MgO</td><td style='text-align: center; word-wrap: break-word;'>0.0216</td><td style='text-align: center; word-wrap: break-word;'>SrO</td><td style='text-align: center; word-wrap: break-word;'>0.4147</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ Al_{2}O_{3} $</td><td style='text-align: center; word-wrap: break-word;'>0.4654</td><td style='text-align: center; word-wrap: break-word;'>$ SnO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>1.2763</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ Fe_{2}O_{3} $</td><td style='text-align: center; word-wrap: break-word;'>0.5235</td><td style='text-align: center; word-wrap: break-word;'>$ SO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>0.3721</td></tr></table>

计算不同变量的投影重要性（VIP），结果见表15。筛选VIP值大于1的特征，对于高钾玻璃亚类分类有影响的特征分别为 $ K_{2}O $、 $ SiO_{2} $、CaO、 $ SnO_{2} $和BaO。上面图表结果是在simca软件操作完成。

对于铅钡玻璃，亚类划分为3类，以这3类为分类变量，化学成分为特征，构建偏最小二乘判别分析，由图18可知，铅钡玻璃的三类有明显的分离趋势。由图19可知，Q2左侧交于Y轴负半轴，说明模型构建成功。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//55fdc2fe-6343-4129-8b47-a4d484fa69e8/markdown_2/imgs/img_in_chart_box_365_1106_868_1414.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A35Z%2F-1%2F%2F9267687d481ca520a6c55b63eed222433886ead51b069ac8e51da0f226a31119" alt="Image" width="42%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图 18：铅钡玻璃亚类偏最小二乘判别分析结果</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//55fdc2fe-6343-4129-8b47-a4d484fa69e8/markdown_3/imgs/img_in_chart_box_365_176_871_492.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A36Z%2F-1%2F%2Ffea14434fa31d554cebfaf26ab3438e10a22340f2cdb96e008845ec2255fea7a" alt="Image" width="42%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图 19：铅钡玻璃亚类偏最小二乘判别分析模型验证</div> </div>


<div style="text-align: center;"><div style="text-align: center;">表 16：铅钡玻璃亚类偏最小二乘判别分析的不同特征的 VIP 值</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>变量</td><td style='text-align: center; word-wrap: break-word;'>VIP</td><td style='text-align: center; word-wrap: break-word;'>变量</td><td style='text-align: center; word-wrap: break-word;'>VIP</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ SiO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>0.9550</td><td style='text-align: center; word-wrap: break-word;'>CuO</td><td style='text-align: center; word-wrap: break-word;'>1.3711</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ Na_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>1.3046</td><td style='text-align: center; word-wrap: break-word;'>PbO</td><td style='text-align: center; word-wrap: break-word;'>0.2813</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ K_{2}O $</td><td style='text-align: center; word-wrap: break-word;'>0.5825</td><td style='text-align: center; word-wrap: break-word;'>BaO</td><td style='text-align: center; word-wrap: break-word;'>0.8605</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>CaO</td><td style='text-align: center; word-wrap: break-word;'>0.6696</td><td style='text-align: center; word-wrap: break-word;'>$ P_{2}O_{5} $</td><td style='text-align: center; word-wrap: break-word;'>2.0512</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>MgO</td><td style='text-align: center; word-wrap: break-word;'>0.7716</td><td style='text-align: center; word-wrap: break-word;'>SrO</td><td style='text-align: center; word-wrap: break-word;'>0.4435</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ Al_{2}O_{3} $</td><td style='text-align: center; word-wrap: break-word;'>0.8339</td><td style='text-align: center; word-wrap: break-word;'>$ SnO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>0.4663</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ Fe_{2}O_{3} $</td><td style='text-align: center; word-wrap: break-word;'>1.2119</td><td style='text-align: center; word-wrap: break-word;'>$ SO_{2} $</td><td style='text-align: center; word-wrap: break-word;'>0.7193</td></tr></table>

计算不同变量的投影重要性（VIP），结果见表16。筛选VIP值大于1的特征，对于铅钡玻璃亚类分类有影响的特征分别为 $ P_{2}O_{5} $、CuO、 $ Na_{2}O $和 $ Fe_{2}O_{3} $。上面图表结果是在simca软件操作完成。

### 6.3 问题3

方法一：对于表单3中未知玻璃类型的类别划分，基于问题2决策树的结果，以PbO为特征进行两类玻璃分类，若氧化铅值大于1.5则为铅钡玻璃，反之为高钾玻璃。结果为A1、A6、A7为高钾玻璃，A2、A3、A4、A5、A8为铅钡玻璃。

方法二：选取问题2对于高钾玻璃和铅钡玻璃筛选的特征PbO、 $ K_{2}O $、BaO和SrO，建立这四个特征与玻璃类型的偏最小二乘回归分析，其中因变量玻璃类型中高钾玻璃取值为1，铅钡玻璃取值为0。

基于 CV 交叉验证方法计算 RMSEP，使用所有主成分进行回归得到的结果如下图：

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//0a91e72d-bc82-4bea-b2e2-e06bbdbd0ee1/markdown_0/imgs/img_in_image_box_380_160_819_496.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A32Z%2F-1%2F%2Fb156ea24ce5d926d1bac0abdf91efdd8ad04aa876d1f8b4c7e0313f2a891ca24" alt="Image" width="36%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图20：所有主成分下偏最小二乘回归结果</div> </div>


从回归结果可以看出，主成分个数为3时，模型在经CV交叉验证后得到的RMSEP综合最小，同时3个主成分对各变量的累计贡献率已经达到93%，因此将偏最小二乘回归的主成分个数设定为3。

主成分个数确定后计算得到偏最小二乘回归系数如下图17，PbO、K_{2}O、BaO和SrO回归系数分别为0.0134、-0.1582、-0.0288、-0.0206。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//0a91e72d-bc82-4bea-b2e2-e06bbdbd0ee1/markdown_0/imgs/img_in_chart_box_401_718_815_1018.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A32Z%2F-1%2F%2Fb8fa4ca1f0207233890532155437797171a5d23dfd6fd679ddc38a7d99375f80" alt="Image" width="34%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图21：偏最小二乘回归系数</div> </div>


将表单3中PbO、 $ K_{2}O $、BaO和SrO化学成分数据带入偏最小二乘回归模型，预测得到不同文物的预测值，如果预测值接近1，则为高钾玻璃，预测值接近0，则为铅钡玻璃。预测结果见下表17。

<div style="text-align: center;"><div style="text-align: center;">表17：表单3未知玻璃文物的类型预测</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>文物编号</td><td style='text-align: center; word-wrap: break-word;'>预测值</td><td style='text-align: center; word-wrap: break-word;'>预测玻璃类型</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A1</td><td style='text-align: center; word-wrap: break-word;'>1.0408</td><td style='text-align: center; word-wrap: break-word;'>高钾</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A2</td><td style='text-align: center; word-wrap: break-word;'>0.0177</td><td style='text-align: center; word-wrap: break-word;'>铅钡</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A3</td><td style='text-align: center; word-wrap: break-word;'>0.0980</td><td style='text-align: center; word-wrap: break-word;'>铅钡</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A4</td><td style='text-align: center; word-wrap: break-word;'>0.1898</td><td style='text-align: center; word-wrap: break-word;'>铅钡</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A5</td><td style='text-align: center; word-wrap: break-word;'>0.2558</td><td style='text-align: center; word-wrap: break-word;'>铅钡</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A6</td><td style='text-align: center; word-wrap: break-word;'>0.9615</td><td style='text-align: center; word-wrap: break-word;'>高钾</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A7</td><td style='text-align: center; word-wrap: break-word;'>0.9631</td><td style='text-align: center; word-wrap: break-word;'>高钾</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>A8</td><td style='text-align: center; word-wrap: break-word;'>0.1122</td><td style='text-align: center; word-wrap: break-word;'>铅钡</td></tr></table>

通过上面分析，可以看出两种方法预测结果一致。

为了更进一步分析高钾玻璃与铅钡玻璃的亚类划分，基于问题2的亚类划分结果。对于高钾玻璃，以亚类3类为因变量，化学成分K_{2}O、SiO_{2}、CaO、SnO_{2}和BaO为自变量，建立偏最小二乘回归，通过交叉验证确定主成分个数为2，对表单3中A1，A6，A7文物进行预测，结果是A1，A6，A7都是高钾玻璃的同一亚类。

对于铅钡玻璃，以亚类3类为因变量，化学成分 $ P_{2}O_{5} $、CuO、 $ Na_{2}O $和 $ Fe_{2}O_{3} $为自变量，建立偏最小二乘回归，通过交叉验证确定主成分个数为2，对表单3中A2，A3，A4，A5，A8文物进行预测，结果是A2和A4是铅钡玻璃的同一亚类，A3和A8是铅钡玻璃的同一亚类，A5是铅钡玻璃的另一亚类。

### 6.4 问题 4

#### 6.4.1 相关性热力图分析

将玻璃按照高钾与铅钡玻璃进行分类讨论，因为题目中要求分析不同类别文物化学成分之间的关联关系，且因变量较多，热力图更可直观地体现两两化学成分之间的相关关系，根据颜色深浅比较相关关系的大小，故可分别制作高钾玻璃与铅钡玻璃的化学元素热力图，如下图所示：

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//0a91e72d-bc82-4bea-b2e2-e06bbdbd0ee1/markdown_1/imgs/img_in_chart_box_405_678_777_995.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A33Z%2F-1%2F%2Fa6846b31c626c31511237a532d2e6748bd35d8ca87b33444611f23b132a84716" alt="Image" width="31%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图22：高钾玻璃热力图</div> </div>


由高钾玻璃热力图可知，按照热力图上方从左到右元素顺序，每个元素与左右相邻元素相关性较强，SiO_{2} 与 BaO 关联性较强，其余两两成分之间关联性相对较弱。

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-16-online//0a91e72d-bc82-4bea-b2e2-e06bbdbd0ee1/markdown_1/imgs/img_in_image_box_338_1109_853_1445.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-08-03T09%3A51%3A33Z%2F-1%2F%2F5a5b2adb4f9377bb6822a71313ac88d71e8dca0601040554014ccb7813ec08f0" alt="Image" width="43%" /></div>


<div style="text-align: center;"><div style="text-align: center;">图23：铅钡玻璃热力图</div> </div>


由铅钡玻璃热力图可知，SnO_{2}、SiO_{2}、Na_{2}O、Fe_{2}O_{3}、K_{2}O、MgO、Al_{2}O_{3} 这七个成分两两之间均存在相关性（Fe_{2}O_{3} 和 Na_{2}O 之间除外）。CuO、BaO、SO_{2} 两两之间均存在较为强烈的相关性。

#### 6.4.2 差异性分析

为了比较不同类别之间的化学成分关联关系的差异性，由于热力图中相关系数是对称矩阵。因此仅选取高钾玻璃相关系数上三角矩阵与铅钡玻璃相关系数上三角矩阵。由于每个化学成分之间的相关关系是配对的，因此选取非参数配对样本 wilcoxon 检验，得到结果 p 值为 0.905。由于 p 值大于  $ \alpha $（0.05），因此不拒绝原假设，即两种玻璃类型的化学成分之间的关联关系没有显著差异。

## 七、模型检验及可靠性分析

### 7.1 针对问题一的检验

在进行问题1之前，首先对表单中数据进行预处理。对于玻璃的化学成分，近似零值插补后转换为成分数据，化学成分比例和为100%。数据预处理合理。对于问题1，考虑到成分数据的特殊结构，在成分数据单形空间上计算均值，选择适用于成分数据的Dirichlet回归模型，分析方法相比传统分析方法更加合理。

### 7.2 针对问题二的检验

对于问题2，选择两种方法分析高钾玻璃与铅钡玻璃的分类规律，两种方法结果一致，进一步验证了分类模型合理性。对每类玻璃亚类划分时，基于 kmeans 聚类分析确定了最优聚类个数，分析结果真实可靠。

### 7.3 针对问题三的检验

偏最小二乘回归方法基于交叉验证确定了最优主成分个数。基于两种方法对未知玻璃文物进行类别预测，结果一致。因此预测结果合理。

### 7.4 针对问题四的检验

## 八、模型评价与展望

采用 Pearson 相关系数分析化学成分之间的关联关系，基于 wilcoxon 检验比较两种类型玻璃化学成分之间关联关系的差异性。结果真实可靠。

### 8.1 模型的优点

本文优点是基于成分数据分析对玻璃化学成分进行分析，并对不同玻璃类型进行分类，具体体现在如下方面：

（1）在数据预处理阶段，采用乘法替换法对空白处及0值进行插补。

（2）结合成分数据的几何结构，计算不同文物化学成分的均值。

（3）采用 Dirichlet 回归模型对风化前的化学成分进行预测。

（4）对于不同玻璃类型的分类，考虑到成分数据求和为100%的约束，在模型构建前，首先对化学成分进行clr变换，使得成分数据变换为欧式空间上的普通数据。

（5）采用不同分类模型对玻璃类型进行分类，不同模型结果一致。

（6）对于每种方法，都对参数进行敏感性分析，选择最优参数。

### 8.2 模型的缺点

对于问题 4，不同玻璃类型的化学成分之间的关联关系，采用 Pearson 相关系数。但 Pearson 相关系数只能度量变量之间的线性相关关系，在使用之前未进行线性相关关系检验。

### 8.3 模型的展望

对于问题2，分析不同玻璃之间的分类规律时，由于两种类型玻璃样本量不是很接近，因此后续可以考虑不平衡样本分类模型，通过对训练集样本重采样或方法修正来进去分类。对于问题4，考虑其他相关系数方法来度量化学成分之间的关联关系，例如灰色关联分析，最大距离相关系数、互信息等。

## 九、参考文献

[1] 赵志强．新疆巴里坤石人子沟遗址群出土玻璃珠的成分体系与制作工艺研究[D]．西北大学，2016.

[2] 安家瑶．玻璃器史话[M]. 北京：社会科学文献出版社，2011：7-11.

[3] Pawlowsky-Glahn V, Buccianti A. Compositional Data Analysis: Theory and Applications [M]. Wiley, 2011.

[4] Pawlowsky-Glahn V, Egozcue J J, Tolosana-Delgado R. Modeling and Analysis of Compositional Data[M]. Wiley, 2015.

## 附录

#### 支撑材料：

## 1. 数据：

数据1：附件表单1数据插补缺失值.xlsx

数据2：附件表单2数据处理.xlsx

数据3：附件表单3数据处理.xlsx

数据4：风化点风化前化学成分预测数据.xlsx

数据5：决策树.xlsx

数据6：聚类.xlsx

数据7：热力图.xlsx

数据8：mydata.xlsx

## 2. 辅助资料：

Dirichlet回归结果.docx

3. 图：

高钾玻璃、铅钡玻璃风化与无风化均值.docx

图1：玻璃制作过程.docx

图2：纹饰.docx

图3：玻璃类型.docx

图4：颜色.docx

图5：高钾玻璃风化前后化学成分对比，外圈为风化，内圈为无风化.docx

图6：高钾玻璃风化前后化学对比（未含 $ SiO_{2} $），外圈为风化，内圈为无风化.docx

图7：铅钡玻璃分化前后元素对比，外圈为风化，内圈为无风化.docx

图8：铅钡玻璃风化前后元素对比（未含 $ SiO_{2} $），外圈为风化，内圈为无风化.docx

图9：决策树结果.docx

图10：偏最小二乘判别分析结果.docx

图11：偏最小二乘判别分析模型验证.docx

图12：高钾分类个数确定.docx

图13：铅钡分类个数确定.docx

图14：高钾聚类情况.docx

图15：铅钡聚类情况.docx

图16：高钾玻璃亚类偏最小二乘判别分析结果.docx

图17：高钾玻璃亚类偏最小二乘判别分析模型验证.docx

图18：铅钡玻璃亚类偏最小二乘判别分析结果.docx

图19：铅钡玻璃亚类偏最小二乘判别分析模型验证.docx

图20：所有主成分下偏最小二乘回归结果.docx

图21：偏最小二乘回归系数.docx

图22：高钾玻璃热力图.docx

图23：铅钡玻璃热力图.docx

## 4. 表：

表1：符号说明.docx

表2：颜色分布（1）.docx

表3：颜色分布（2）.docx

表4：表单2成分数据插补缺失值（部分）.docx

表5：表单3成分数据插补缺失值（部分）.docx

表6：虚拟变量处理.docx

表7：纹饰与表面风化相关性.docx

表8：玻璃类型与表面风化相关性.docx

表9：颜色与表面风化相关性.docx

表10：卡方检验结果.docx

表11：高钾玻璃、铅钡玻璃风化与无风化均值.docx

表12：预测风化前的化学成分含量（部分）.docx

表13：偏最小二乘判别分析的不同特征的VIP值.docx

表14：亚分类.docx

表15：高钾玻璃亚类偏最小二乘判别分析的不同特征的VIP值.docx

表16：铅钡玻璃亚类偏最小二乘判别分析的不同特征的VIP值.docx

表17：表单3未知玻璃文物的类型预测.docx

## 5. 代码：

1 附录一：数据处理及问题1代码.R
2 附录二：决策树代码.R
3 附录三：聚类分析代码.R
4 附录四：问题3代码.R
5 附录五：热力图代码.R
6 附录六：问题4检验代码.R

### 附录一 数据处理及问题1 代码

y <- read.table("C:\Users\86182\Desktop\data.txt", header = T, skipNull = T)
# 成分数据缺失值填补
library(zCompositions)
library(compositions)
library(DirichletReg)
y_bianhan <-
multRepl(y, label=0, dl=c(0, 0.8, 0.11, 0.21, 0.21, 0.017, 0.11, 0.11, 0.97, 0.07, 0.03, 0.23, 0.11))
write.csv(y_bianhan, file = "C:/Users/86182/Desktop/data.csv")
y3 <- read.table("C:\Users\86182\Desktop\data.txt", header = T, skipNull = T)
y3_bianhan <-
multRepl(y3, label=0, dl=c(0, 0.8, 0.11, 0.21, 0.21, 0.017, 0.11, 0.11, 0.97, 0.07, 0.03, 0.23, 0.11))
write.csv(y3_bianhan, file = "C:/Users/86182/Desktop/data.csv")
# 成分数据求均值及 clr 变换
gaojia <- y_bianhan[1:18,
mean(acomp(gaojia))
qianbei <- y_bianhan[19:67,
mean(acomp(qianbei))
x_gaojia0 <- mean(acomp(x_gaojia0))
x_gaojia1 <- mean(acomp(x_gaojia1))
x_qianbei0 <- mean(acomp(x_qianbei0))
x_qianbei1 <- mean(acomp(x_qianbei1))
cl <- clr(y_bianhan)
c2 <- clr(y3_bianhan)
write.csv(c2, file = "C:/Users/86182/Desktop/data.csv")
# dirichlet 回归
y_chuli <- read.table("C:\Users\86182\Desktop\data.txt", header = T, skipNull = T)
x <- read.table("C:\Users\86182\Desktop\data.txt", header = T, skipNull = T)
fenghuadata <- cbind(y_chuli, x)
fenghuadataSy <- DR_data(y_chuli, [1:14])
res1 <- DirichReg(y ~ emblazonry + class + color + weathering, fenghuadata)
summary(res1)
# 预测

x_yuce <- read.table("C:\Users\86182\Desktop\data.txt",header = T,skipNull = T)
x_pred <- predict(res1,x_yuce)
write.csv(x_pred,file = "C:/Users/86182/Desktop/data.csv")

### 附录二 决策树代码（R语言）

library(rpart)
library(tibble)
library(bitops)
library(rattle)
library(rpart.plot)
library(RColorBrewer)
mydata<-read.table("clipboard",header=T)
sub<-sample(1:67,47)
train<-mydata[sub,]
test<-mydata[-sub,]
model <- rpart(类型~.,data = train)
fancyRpartPlot(model)
x<-subset(test,select=-类型)
pred<-predict(model,x,type="class")
k<-test[,"类型"]
table(pred,k)

### 附录三 聚类分析代码（R语言）

library(NbClust)
library(factoextra)
library(ggplot2)
mydata<-read.table("clipboard",header=T)
head(mydata)
dim(mydata)
fviz_nbclust(mydata, kmeans, method = "wss")
kmeansO<-kmeans(mydata[,-14],centers=4)
print(kmeansO)
fit.km <- kmeans(mydata, 4, nstart=25)
fit.km$size
fit.km$centers
aggregate(mydata[-1], by=list(cluster=fit.km$cluster), mean)
library(cluster)
set.seed(1234)
fit.pam <- pam(mydata[-1], k=3, stand=TRUE)
fit.pam$medoids
clusplot(fit.pam, main="Bivariate Cluster Plot")

### 附录四 问题3 代码

mydata=read.table("clipboard", header = T, sep = 't')
mydata.pls <- plsr(group ~K2O+PbO+BaO+SrO,data=mydata,4,validation = "CV")
summary(mydata.pls)
mydata.pls <- plsr(group ~K2O+PbO+BaO+SrO,data=mydata,3,validation = "CV")
as.matrix(coef(mydata.pls))
as.matrix(mydata)[-,1] %* %as.matrix(coef(mydata.pls))
yuce=as.matrix(read.table("clipboard", header = F, sep = 't'))
predict(mydata.pls,yuce)

### 表单 3 高钾玻璃亚类划分
mydata=read.table("clipboard", header = T, sep = 't')
mydata.pls <- plsr(subgroup ~SiO2+K2O+CaO+BaO+SnO2,data=mydata,5,validation = "CV")
summary(mydata.pls)
mydata.pls <- plsr(subgroup ~SiO2+K2O+CaO+BaO+SnO2,data=mydata,2,validation = "CV")
yuce=as.matrix(read.table("clipboard", header = F, sep = 't'))
predict(mydata.pls,yuce)

### 表单 3 铅钡玻璃亚类划分
mydata=read.table("clipboard", header = T, sep = 't')
mydata.pls <- plsr(subgroup ~Na2O+Fe2O3+CuO+P2O5,data=mydata,4,validation = "CV")
summary(mydata.pls)
mydata.pls <- plsr(subgroup ~Na2O+Fe2O3+CuO+P2O5,data=mydata,2,validation = "CV")
yuce=as.matrix(read.table("clipboard", header = F, sep = 't'))
predict(mydata.pls,yuce)

### 附录五 热力图代码（R语言）

mydata<-read.table("clipboard",header=T)
library(corrplot)
cor<-cor(mydata)
corrplot(cor,method="square")
col2 <- colorRampPalette(c("#FFFFFF", "white", "#000000"), alpha = TRUE)
corrplot(cor, order="hclust", method="square")
  tl.col="black", tl.cex = 0.8)
corrplot(cor, order = "hclust", col = col2(100), method = "color")
  tl.col="black", tl.cex = 0.8, cl.pos = "r", cl.ratio = 0.2,
  insig = "blank", addgrid.col="white")

### 附录六 问题4检验代码

gaojia=as.matrix(read.table("clipboard", header = F, sep = 't'))
p1=cor(gaojia)
p1[!upper.tri(p1,diag=FALSE)]=0
x=as.matrix(as.vector(p1))
x[which(x!=0)]
qianbei=as.matrix(read.table("clipboard", header = F, sep = 't'))
p2=cor(qianbei)
p2[!upper.tri(p2,diag=FALSE)]=0
y=as.matrix(as.vector(p2))
y[which(y!=0)]
wilcox.test(x,y,paired = T)

