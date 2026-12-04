# ESG表现对企业风险承担的影响研究

> 本科毕业论文 · 实证金融 · 双向固定效应（Two-way Fixed Effects）
>
> **The Impact of ESG Performance on Corporate Risk-Taking: Evidence from Agency Costs and Rating Divergence**

本仓库包含论文全文（Word / PDF）、全部数据处理与计量代码、回归结果原始数值、图表，以及与 AI 助手的完整对话记录。

---

## 一、研究概要

| 项目 | 内容 |
|---|---|
| 样本 | 2009—2024 年中国 A 股非金融、非 ST 上市公司，37 992 个公司—年度观测（4 823 家公司） |
| 被解释变量 | 企业风险承担（Risk）＝ 三年期（t−2 至 t）ROA 的标准差 |
| 核心解释变量 | 华证 ESG 综合得分（季度均值年度化） |
| 识别策略 | 公司 + 年份双向固定效应，公司层面聚类稳健标准误；行业×年份联合固定效应；工具变量 2SLS |
| 工具变量 | 同行业—同年度其他公司 ESG 均值（剔除本公司），第一阶段 F = 263.2 |

### 核心结果

| 检验 | 核心系数 | t 值 | 结论 |
|---|---|---|---|
| 基准回归（公司+年份 FE） | −0.00044*** | −8.40 | ESG 显著降低风险承担 |
| 行业×年份 FE | −0.00044*** | −8.37 | 稳健 |
| 工具变量 2SLS | −0.00070** | −2.08 | 缓解内生性后仍显著 |
| 机制：ESG→大股东占款 | −0.00015*** | −3.88 | 第二类代理成本渠道成立 |
| 拓展：评级分歧→风险 | 0.00131*** | 4.34 | 分歧本身推高风险 |
| 拓展：ESG×评级分歧 | −0.00013** | −2.49 | 高分歧下 ESG 抑制作用更强 |
| E/S/G 分解 | G：−0.00050***；E：不显著 | −11.52 / 0.86 | 治理维度主导 |

经济意义：ESG 每提高一个标准差（4.71 分），企业风险承担相对样本均值下降约 **9.2%**。

---

## 二、目录结构

```
.
├── README.md                    本文件
├── DATA.md                      数据来源、匹配口径与可得性说明
├── requirements.txt             Python 依赖
├── conversation/
│   └── 对话记录.md               与 AI 助手的完整对话（用户需求、分析思路、工具调用）
├── code/
│   ├── s1_build.py              构建分析面板（ESG 年度化、风险承担、SA、缩尾）
│   ├── s2_test.py               候选模型筛选
│   ├── s3_test2.py              DID→ESG、E/S/G 分项检验
│   ├── s4_disagree.py           构造 ESG 评级分歧、调节效应与机制
│   ├── s5_full.py               下行风险、机制、异质性
│   ├── s6_robust.py             基准分列、工具变量、稳健性
│   ├── s7_check.py              评级相关性、Wind 样本、E/S/G
│   ├── s8_results.py            生成论文全部表格数值 → data/results.json
│   ├── s9_extra.py / s10_nonlin.py   补充检验
│   ├── twfe2.py                 双向固定效应估计（交替投影 + 聚类稳健标准误）
│   ├── tables.py                三线表排版工具（python-docx）
│   ├── build_thesis.py          生成论文 Word 全文
│   ├── make_figs.py / make_fig1.py   论文插图
│   ├── make_transcript.py       会话日志 → Markdown 对话记录
│   ├── unzstd.js                解压 DSH 会话日志（多帧 zstd）
│   └── update_and_pdf.ps1       调用 Word COM 更新目录/页码并导出 PDF
├── data/
│   └── results.json             全部回归结果原始数值（系数、t 值、p 值、N、R²）
└── output/
    ├── ESG表现对企业风险承担的影响研究_毕业论文.docx
    ├── ESG表现对企业风险承担的影响研究_毕业论文.pdf
    └── fig1~fig4 (*.png)        理论框架、年度趋势、分箱散点、E/S/G 系数图
```

---

## 三、复现步骤

```bash
python -m pip install -r requirements.txt

# 1) 构建面板（需自备原始数据，见 DATA.md）
python code/s1_build.py

# 2) 重新估计并导出全部表格数值
python code/s8_results.py

# 3) 生成插图
python code/make_figs.py && python code/make_fig1.py

# 4) 生成论文 Word
python code/build_thesis.py
```

估计器说明：`twfe2.py` 采用交替投影（alternating projections）对变量做公司与年份双向去均值，再以 OLS 估计斜率，
等价于 Stata `reghdfe`；标准误为公司在层面聚类稳健标准误，并做自由度调整。论文附录 A 有对应说明。

---

## 四、数据来源

- **华证 ESG 评级**：华证指数，季度频率，2009—2025，共 225 754 条；按“股票代码—年度”取四季度均值。
- **CNRDS ESG 评级**：中国研究数据服务平台，年度频率，共 57 997 条；用于构造评级分歧与稳健性检验。
- **公司财务与治理数据**：国泰安（CSMAR）/ 万得（Wind）整理的控制变量面板（剔除金融业、ST/PT，已缩尾）。

原始数据文件体积较大且涉及数据供应商授权，**未随仓库分发**；仓库仅保留可公开的代码、结果数值、图表与论文。
详见 [DATA.md](DATA.md)。

---

## 五、说明

- 论文中的表格均为三线表（系数 + 星号、括号内 t 值、固定效应行、观测数、组内 R²），可直接用于答辩或投稿模板。
- 论文目录与页码由 Word 域生成，若打开后目录未刷新，全选（Ctrl+A）后按 F9 更新即可。
- 代码中的中文路径按作者本地环境配置，迁移到其他机器时请修改 `BASE` 变量。
- 代码采用 MIT 协议；论文正文版权归作者所有，引用请注明出处。

---

## 六、引用

```bibtex
@thesis{esg_risk_taking_2026,
  title  = {ESG表现对企业风险承担的影响研究——基于代理成本与评级分歧的双重视角},
  author = {作者},
  school = {经济与管理学院},
  year   = {2026},
  type   = {本科毕业论文}
}
```