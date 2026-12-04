# finance

金融学实证研究代码与成果仓库。

## 项目一览

| 目录 | 项目 | 说明 |
|---|---|---|
| [`thesis/`](thesis/) | **ESG表现对企业风险承担的影响研究**（本科毕业论文） | 2009—2024 年 A 股上市公司，公司+年份双向固定效应，工具变量 2SLS；含论文全文（Word/PDF）、全部代码、回归结果、图表与完整对话记录 |
| `income-consumption-analysis/` | 分地区城镇居民收入与消费差异分析 | 省级面板描述性分析与报告 |
| `charts/`、`figs/` | 图形输出 | 各项目生成的图片 |

## ESG 论文核心结论

- 样本：37 992 个公司—年度观测（4 823 家公司），2009—2024；
- 基准：ESG 系数 −0.00044（t = −8.40），ESG 每提高 1 个标准差，企业风险承担相对均值下降约 **9.2%**；
- 稳健性 8 项全部显著；工具变量一阶段 F = 263.2，二阶段 −0.00070（p = 0.037）；
- 机制：ESG 通过抑制大股东占款（第二类代理成本）降低风险承担；
- 拓展：ESG 评级分歧本身推高风险，且高分歧情境下 ESG 的风险抑制作用更强；E/S/G 中治理维度主导。

论文全文与复现说明见 [`thesis/README.md`](thesis/README.md)。

## 环境

Python 3（pandas / numpy / scipy / matplotlib / python-docx），详见 [`thesis/requirements.txt`](thesis/requirements.txt)。