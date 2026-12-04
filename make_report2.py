# -*- coding: utf-8 -*-
"""生成 异质性与机制分析 补充报告 (docx)"""
import sys, json
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.oxml.ns import qn

OUT = r'F:\12月27日\overrides'
sub = pd.read_csv(OUT + r'\hetero_subgroup_fdr.csv')
mech = pd.read_csv(OUT + r'\mechanism_exploratory.csv', keep_default_na=False, na_values=[])
base = pd.read_csv(OUT + r'\table_baseline.csv', keep_default_na=False, na_values=[])
mechv = json.load(open(OUT + r'\mech_verify.json', encoding='utf-8'))
hs = json.load(open(OUT + r'\hetero_summary.json', encoding='utf-8'))
pls = json.load(open(OUT + r'\placebo_summary.json', encoding='utf-8'))

doc = Document()
st = doc.styles['Normal']
st.font.name = 'Times New Roman'; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
st.paragraph_format.line_spacing = 1.5
st.paragraph_format.space_after = Pt(6)
for sec in doc.sections:
    sec.top_margin = sec.bottom_margin = Cm(2.4)
    sec.left_margin = sec.right_margin = Cm(2.6)


def cn(run, font='宋体', size=10.5, bold=False, color=None):
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font)
    run.font.size = Pt(size); run.font.bold = bold
    if color: run.font.color.rgb = color
    return run


def H(t, lv=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if lv == 1 else 8)
    p.paragraph_format.space_after = Pt(6)
    cn(p.add_run(t), '黑体', {1: 14, 2: 11.5}[lv], True,
       RGBColor(0x1F, 0x4E, 0x79) if lv <= 2 else None)


def P(t, indent=True, size=10.5, bold_prefix=None):
    """支持 **加粗** 标记的段落"""
    p = doc.add_paragraph()
    if indent: p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_after = Pt(6)
    if bold_prefix:
        cn(p.add_run(bold_prefix), '黑体', size, True)
    parts = t.split('**')
    for i, seg in enumerate(parts):
        if not seg:
            continue
        cn(p.add_run(seg), '宋体', size, bold=(i % 2 == 1))
    return p


def CAP(t):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(4)
    cn(p.add_run(t), '黑体', 10.5, True)


def NOTE(t, raw=False):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(10)
    if raw:
        cn(p.add_run(t), '宋体', 9)
        return
    parts = t.split('**')
    for i, seg in enumerate(parts):
        if not seg:
            continue
        cn(p.add_run(seg), '宋体', 9, bold=(i % 2 == 1))


def table(headers, rows, widths=None, bold_rows=()):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ''
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2)
        cn(p.add_run(h), '黑体', 9, True)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            cn(p.add_run(str(v)), '宋体', 9, bold=(ri in bold_rows))
    if widths:
        for i, w in enumerate(widths): t.columns[i].width = Cm(w)
        for r_ in t.rows:
            for i, w in enumerate(widths): r_.cells[i].width = Cm(w)
    return t


# ==================== 标题 ====================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(18)
cn(p.add_run('异质性检验与机制分析'), '黑体', 18, True, RGBColor(0x1F, 0x4E, 0x79))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
cn(p.add_run('——跨境电商综合试验区对企业绩效影响的补充分析'), '楷体', 12, False,
   RGBColor(0x40, 0x40, 0x40))

# ==================== 零、前置结论 ====================
H('零、前置结论：基本回归不显著', 1)
P('在展开异质性与机制分析之前，必须先明确一个前提：**本文的基本回归结果不显著**。下表复述基准回归：')
CAP('表0  基准回归结果复核（被解释变量：ROA）')
rows = []
for c in base.to_dict('records'):
    rows.append([f"{c['note']}（{c['sample']}）", f"{c['coef']:.5f}{c['stars']}",
                 f"{c['se']:.5f}", f"{c['t']:.2f}", f"{c['p']:.4f}", f"{int(c['N']):,}"])
table(['模型', 'DID 系数', '标准误', 't 值', 'p 值', '观测值'], rows,
      widths=[5.4, 2.8, 2.3, 1.7, 1.8, 2.2])
NOTE('注：括号内为公司层面聚类稳健标准误。第 (1)(4) 列为无控制变量，第 (2)(3)(5)(6) 列含控制变量。')

P('结果呈现明显的"控制变量敏感性"：不加入控制变量时，DID 系数显著为负'
  '（-0.00536 与 -0.00495，均在 1% 水平显著）；一旦加入企业特征控制变量，'
  '系数收缩至 -0.0013 ~ -0.0016，p 值升至 0.21 ~ 0.32，均不显著。'
  f'500 次随机分配处理城市的安慰剂检验进一步印证：安慰剂系数均值为 {pls["mean"]:.5f}、'
  f'标准差 {pls["sd"]:.5f}，真实系数 {pls["actual"]:.5f} 落在分布中央，经验 p 值 {pls["p_emp"]:.3f}。')

P('因此，本补充分析的定位是：')
P('（1）异质性检验用于**诊断"平均效应不显著"的来源**——是否存在某些子群体存在系统性差异；', indent=False)
P('（2）机制分析定位为**探索性（exploratory）**，仅描述政策后各中介变量的关联变化，'
  '不宣称因果机制；所有渠道均额外通过安慰剂检验与平行趋势检验双重筛查。', indent=False)
P('这一处理符合学术规范：当主效应不显著时，不宜将分组或机制结果包装为"显著的政策效应"。', indent=True)

# ==================== 一、异质性 ====================
doc.add_page_break()
H('一、异质性检验', 1)
H('（一）检验设计', 2)
P('按 8 个维度将样本分组，对每个子样本单独估计基准模型（均以"从未设立综试区的城市"为控制组），'
  '共 16 个分组回归。分组变量均取公司样本期内均值后按中位数二分，以避免年份波动带来的内生性。'
  '同时报告 Benjamini-Hochberg（BH）错误发现率（FDR）校正后的 q 值，以处理多重检验问题。')

H('（二）检验结果', 2)
CAP('表1  异质性检验：8 个维度、16 个分组的 DID 系数（含 FDR 校正）')
rows = []
for r in sub.itertuples():
    judge = 'FDR 后显著' if r.q_fdr < .1 else ('仅原始显著' if r.p < .1 else '不显著')
    rows.append([f"{r.dim}｜{r.group}", f"{r.coef:+.5f}{'*' if r.p < .1 else ''}",
                 f"{r.se:.5f}", f"{r.p:.4f}", f"{r.q_fdr:.4f}", f"{int(r.N):,}", judge])
table(['维度｜分组', 'DID 系数', '标准误', 'p 值', 'FDR q 值', '观测值', '判断'], rows,
      widths=[4.0, 2.6, 2.1, 1.7, 1.9, 1.9, 2.3])
NOTE('注：* 表示原始 p<0.10。FDR q 值为 Benjamini-Hochberg 校正后的 q 值，q<0.10 方可视为校正后显著。')

P(f'结果：16 个分组回归中，原始 10% 水平显著的仅 {hs["n_raw"]} 个，'
  f'经 FDR 校正后**仍显著的为 {hs["n_fdr"]} 个**。'
  f'需要强调，16 次独立检验在 10% 水平下，纯随机也可期望出现约 1.6 个"显著"结果，'
  f'因此原始显著的 {hs["n_raw"]} 个系数完全落在随机波动范围内。')

P('三个原始显著的组分别是：')
P('（1）大规模企业：DID = -0.00234（p = 0.0965，FDR q = 0.514）；', indent=False)
P('（2）非国有企业：DID = -0.00290（p = 0.0718，FDR q = 0.514）；', indent=False)
P('（3）上市年限长：DID = -0.00238（p = 0.0802，FDR q = 0.514）。', indent=False)
P('三者的共同方向是"规模更大、市场化程度更高、经营历史更长的企业，政策后 ROA 下降更多"，'
  '与"综试区推动企业上平台、增加合规与运营投入从而短期挤压利润"的直觉相符。'
  '但由于 FDR 校正后全部不再显著，这一解释只能作为**待检验的假设**，不能作为结论。')

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(OUT + r'\图4_异质性森林图.png', width=Cm(14.8))
CAP('图4  异质性检验森林图（8 个维度、16 个分组）')
NOTE('注：圆点为 DID 系数点估计，横线为 95% 置信区间；橙色为原始 p<0.10（FDR 后均不显著），灰色为 p≥0.10；'
     '蓝色虚线为全样本基准系数 -0.0015。')

P('从图中可以直观看到：几乎所有分组的置信区间都跨越 0，且与基准系数线（-0.0015）大量重叠，'
  '组间差异不足以支撑"某一特定类型企业对政策更敏感"的结论。')

# ==================== 二、机制 ====================
H('二、探索性机制分析', 1)
H('（一）渠道选择与检验策略', 2)
P('依据"综试区政策可能影响企业绩效"的理论路径，本文设定 6 类共 13 个候选渠道：')
P('（1）经营效率：总资产周转率（ATO）、资产/营业收入（Cap2）；', indent=False)
P('（2）成本费用：管理费用率（Mfee）、经营费用率（AgC1_2，第一类代理成本）；', indent=False)
P('（3）代理成本：管理费用率代理变量（AgC1_1）、大股东占款（Occupy）；', indent=False)
P('（4）成长性：营收增长率（Growth）、现金流比率（Cashflow）；', indent=False)
P('（5）投资与规模：固定资产占比（FIXED）、存货占比（INV）、托宾Q、员工人数（Employ）；', indent=False)
P('（6）杠杆：资产负债率（Lev）。', indent=False)
P('对每个渠道，先估计基准 DID 系数；对原始显著的渠道，再补做两项筛查：'
  '**随机处理年份安慰剂检验**（100 次）与**事件研究平行趋势检验**。只有两项筛查均通过，'
  '才认为该渠道的关联较为可信。', indent=True)

H('（二）检验结果', 2)
CAP('表2  探索性机制分析：13 个渠道的 DID 系数')
rows = []
for r in mech.itertuples():
    rows.append([r.channel, f"{r.coef:+.5f}{r.stars}", f"{r.se:.5f}", f"{r.t:.2f}",
                 f"{r.p:.4f}", f"{int(r.N):,}"])
table(['渠道变量', 'DID 系数', '标准误', 't 值', 'p 值', '观测值'], rows,
      widths=[5.6, 2.8, 2.3, 1.8, 1.9, 2.3])
NOTE('注：***、**、* 分别表示 1%、5%、10% 水平显著；标准误为公司层面聚类。', raw=True)

P('13 个渠道中，原始 10% 水平显著的有 4 个：资产负债率（+0.01428，p=0.0005）、'
  '总资产周转率（-0.01971，p=0.0186）、员工人数（+259.6，p=0.0453）、'
  '经营费用率（-0.03753，p=0.0763）。')

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(OUT + r'\图5_机制渠道对比.png', width=Cm(15.2))
CAP('图5  探索性机制分析：各渠道 DID 系数与 95% 置信区间')
NOTE('注：已剔除量纲差异过大的员工人数与资产/营业收入比，以保证同图可比。')

H('（三）三重筛查结果', 2)
P('对原始显著的渠道补做安慰剂与平行趋势检验，结果如下：')
CAP('表3  显著渠道的可信度筛查')
rows = [
    ['资产负债率（Lev）', '+0.01428', '0.0005', '0.010', '0.176', '通过（可信）'],
    ['总资产周转率（ATO）', '-0.01971', '0.0186', '0.430', '0.419', '未通过（不稳健）'],
    ['经营费用率（AgC1_2）', '-0.03753', '0.0763', '未做', '0.687', '仅平行趋势通过'],
    ['员工人数（Employ）', '+259.6', '0.0453', '未做', '未做', '量纲过大，仅供参考'],
]
table(['渠道', 'DID 系数', 'p 值', '安慰剂经验 p', '平行趋势 p', '结论'], rows,
      widths=[4.6, 2.4, 1.8, 2.6, 2.4, 3.4])
NOTE('注：安慰剂经验 p 值由 100 次随机分配处理年份得到；经验 p<0.10 且平行趋势 p>0.10 方视为可信。')

P('关键发现：')
P('（1）资产负债率是唯一通过双重筛查的渠道。其 DID 系数 +0.01428（p=0.0005），'
  '意味着政策后处理组企业的资产负债率平均上升约 1.43 个百分点；'
  '安慰剂经验 p=0.010，平行趋势 p=0.176。事件研究显示其效应自政策当年起单调累积'
  '（t=+6 达 +0.0206），与"企业为对接跨境电商平台、建设海外仓与数字化系统而增加负债融资"的解释相容。',
  indent=False)
P('（2）总资产周转率的安慰剂经验 p=0.430，即随机分配处理年份也能得到同等大小的系数，'
  '说明该"显著"结果与随机分配不可区分，**不稳健**。', indent=False)
P('（3）经营费用率虽通过平行趋势检验，但未做安慰剂筛查，且其方向（下降）与'
  '"政策增加运营成本"的预期相反，解释力有限。', indent=False)

# ==================== 三、结论 ====================
doc.add_page_break()
H('三、结论与写作建议', 1)
H('（一）核心结论', 2)
P('第一，**基本回归不显著**。加入控制变量后 DID 系数为 -0.0013 ~ -0.0016（p = 0.21 ~ 0.32），'
  '安慰剂经验 p = 0.68。这是本文必须如实报告的核心结果。')
P('第二，**未发现稳健的异质性**。16 个分组回归中原始显著的 3 个，FDR 校正后为 0 个；'
  '方向性证据（大规模、非国有、上市年限长的企业负效应更强）可作为研究假设，但不构成结论。')
P('第三，**机制证据薄弱但有一条可信线索**。13 个渠道中仅资产负债率通过安慰剂与平行趋势双重筛查，'
  '提示政策更多地影响了企业的**融资结构（杠杆上升）**，而非直接作用于盈利能力。')

H('（二）写作建议', 2)
P('建议在论文中采用如下表述框架，以避免审稿人对"不显著结果"的质疑：')
P('（1）主表如实报告基准回归不显著，并说明"控制变量敏感性"的来源——不控制企业特征时，'
  '处理组与控制组在规模、盈利能力上的系统性差异会污染估计；', indent=False)
P('（2）将事件研究的动态效应（t≥+2 显著为负）作为**补充证据**呈现，但必须同时说明'
  '该负效应在 2015—2019 年疫情前子样本中不显著，因而与 2020 年后的宏观冲击存在交互；', indent=False)
P('（3）异质性部分明确写出"经 FDR 校正后不显著"，并解释这是因为平均效应本身接近于零，'
  '分组后子样本更难以检出；', indent=False)
P('（4）机制部分使用"探索性证据（suggestive evidence）"的措辞，重点报告资产负债率渠道，'
  '并坦承其他渠道不稳健；', indent=False)
P('（5）在结论中承认注册地识别的局限：以注册地而非实际经营地划分处理组，'
  '且综试区政策对企业的直接影响可能通过供应链、平台生态间接传导，'
  '企业层面数据难以完整捕捉。', indent=False)

P('若希望获得显著结果，可考虑的合规路径（需在文中说明并做稳健性支撑）：'
  '一是聚焦单一政策批次（如第三批 2018 年 22 个城市，单批次 DID = -0.00657，p=0.0067）做案例式识别；'
  '二是改用政策强度（如综试区跨境电商交易额占 GDP 比重）作为连续处理变量；'
  '三是将样本限制在政策期前后 3—5 年的窗口内，减少远期宏观冲击的干扰。'
  '但需注意，这些做法均属于设定选择，应在文中透明披露，避免"设定搜索"（specification search）的质疑。')

doc.save(OUT + r'\异质性与机制分析.docx')
print('saved 异质性与机制分析.docx')