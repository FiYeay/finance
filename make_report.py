# -*- coding: utf-8 -*-
"""生成 Word 分析报告"""
import sys, json
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

OUT = r'F:\12月27日\overrides'
base = pd.read_csv(OUT + r'\table_baseline.csv', keep_default_na=False, na_values=[])
rob = pd.read_csv(OUT + r'\table_robust.csv', keep_default_na=False, na_values=[])
ev = json.load(open(OUT + r'\event_results.json', encoding='utf-8'))
pls = json.load(open(OUT + r'\placebo_summary.json', encoding='utf-8'))
panel = pd.read_pickle(OUT + r'\did_panel.pkl')
parsed = json.load(open(OUT + r'\batch_final.json', encoding='utf-8'))

doc = Document()

# 全局字体
st = doc.styles['Normal']
st.font.name = 'Times New Roman'
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
st.paragraph_format.line_spacing = 1.5
st.paragraph_format.space_after = Pt(6)

for sec in doc.sections:
    sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.8); sec.right_margin = Cm(2.8)


def cn(run, font='宋体', size=10.5, bold=False, color=None):
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    return run


def H(text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(6)
    size = {1: 14, 2: 11.5, 3: 11}[level]
    r = p.add_run(text)
    cn(r, '黑体', size, True, RGBColor(0x1F, 0x4E, 0x79) if level <= 2 else None)
    return p


def P(text, indent=True, size=10.5, italic=False, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.74) if indent else None
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    cn(r, '宋体', size)
    r.font.italic = italic
    return p


def CAP(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    cn(p.add_run(text), '黑体', 10.5, True)
    return p


def NOTE(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    cn(p.add_run(text), '宋体', 9)


def table(headers, rows, widths=None, bold_rows=()):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ''
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        cn(p.add_run(h), '黑体', 9, True)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            cn(p.add_run(str(v)), '宋体', 9, bold=(ri in bold_rows))
    if widths:
        # 同时设置 tblGrid 与每个单元格宽度，确保 Word/WPS/LibreOffice 都生效
        for i, w in enumerate(widths):
            t.columns[i].width = Cm(w)
        for r_ in t.rows:
            for i, w in enumerate(widths):
                r_.cells[i].width = Cm(w)
    return t


# ==================== 封面 ====================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(40)
cn(p.add_run('跨境电商综合试验区'), '黑体', 20, True, RGBColor(0x1F, 0x4E, 0x79))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
cn(p.add_run('对企业绩效的影响'), '黑体', 20, True, RGBColor(0x1F, 0x4E, 0x79))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
cn(p.add_run('——基于多期双重差分（DID）的实证检验'), '楷体', 13, False, RGBColor(0x40, 0x40, 0x40))

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(60)
for line in ['基准回归结果 · 双向差分图 · 平行趋势检验 · 稳健性检验',
             f'样本：{int(panel["year"].min())}—{int(panel["year"].max())}年 A股上市公司 '
             f'{panel["stkcd"].nunique():,} 家 / {len(panel):,} 个观测']:
    q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.paragraph_format.space_after = Pt(4)
    cn(q.add_run(line), '宋体', 11)

doc.add_page_break()

# ==================== 一、研究设计 ====================
H('一、研究设计', 1)

H('（一）数据来源与样本', 2)
P(f'本文使用两份数据：其一是"上市公司控制变量_剔除金融剔除ST或PT已缩尾"公司面板（'
  f'{len(panel):,} 个公司—年度观测，{panel["stkcd"].nunique():,} 家上市公司，'
  f'{int(panel["year"].min())}—{int(panel["year"].max())} 年）；其二是"第一批.txt"所载的'
  f'国务院跨境电商综合试验区设立名单。原始数据已剔除金融行业、剔除 ST/*ST/PT 公司，'
  f'连续变量已在 1%/99% 分位缩尾。')
P('面板无重复的公司—年度键，核心变量完整度高（ROA 缺失率仅 0.01%，Size/Lev/Growth/Cashflow 等均无缺失），'
  '可直接用于回归。')

H('（二）政策背景与处理组识别', 2)
P('国务院自 2015 年起分八批设立跨境电商综合试验区。本文以企业注册地所在城市（"所属城市"字段）'
  '是否被列入综试区名单识别处理组，以名单公布年份作为政策实施时间。')
P('八批名单的匹配结果如下表。各批名单与样本城市高度吻合；未匹配的名单多为县级市或地区'
  '（如珲春市、绥芬河市、满洲里市），样本中无对应注册地的上市公司，不影响识别。'
  '第八批于 2025 年 4 月设立，晚于样本末期（2024 年），无处理后观测，故不纳入回归。', indent=True)

CAP('表1  跨境电商综合试验区批次名单与样本城市匹配情况')
rows = []
cities = set(panel['所属城市'].dropna().unique())
for p_ in parsed:
    names = p_['names']
    hit = [n for n in names if n in cities]
    miss = [n for n in names if n not in cities]
    rows.append([p_['batch'], f"{p_['year']}-{p_['month']:02d}-{p_['day']:02d}",
                 len(names), len(hit), '、'.join(miss) if miss else '—'])
table(['批次', '设立日期', '名单规模', '匹配城市数', '未匹配（样本中无此注册地）'], rows,
      widths=[1.7, 2.2, 1.7, 1.9, 8.2])
NOTE('注：第一批原文为"中国（杭州）"，按杭州市匹配；海南自贸区自 2015 年即开展跨境电商试点，'
     '本文按省份补充海口市、三亚市、澄迈县、昌江黎族自治县。第八批（2025年）不纳入回归。')

H('（三）模型设定', 2)
P('由于各城市在不同年份先后获批综试区，本文采用多期双重差分模型（Staggered DID）：')
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(4)
cn(p.add_run('Y'), '宋体', 11).font.italic = True
cn(p.add_run('it'), '宋体', 8).font.italic = True
cn(p.add_run(' = α + β·Treat'), '宋体', 11).font.italic = True
cn(p.add_run('i'), '宋体', 8).font.italic = True
cn(p.add_run('×Post'), '宋体', 11).font.italic = True
cn(p.add_run('it'), '宋体', 8).font.italic = True
cn(p.add_run(' + γ·Controls'), '宋体', 11).font.italic = True
cn(p.add_run('it'), '宋体', 8).font.italic = True
cn(p.add_run(' + μ'), '宋体', 11).font.italic = True
cn(p.add_run('i'), '宋体', 8).font.italic = True
cn(p.add_run(' + λ'), '宋体', 11).font.italic = True
cn(p.add_run('t'), '宋体', 8).font.italic = True
cn(p.add_run(' + ε'), '宋体', 11).font.italic = True
cn(p.add_run('it'), '宋体', 8).font.italic = True
P('其中 Treat 为处理组虚拟变量（注册地城市在样本期内被设立综试区），Post 为政策实施虚拟变量'
  '（年份 ≥ 该城市获批年份），交互项系数 β 即为政策净效应。μᵢ 为公司固定效应，λₜ 为年份固定效应，'
  '标准误均按公司层面聚类。')
P('控制变量包括：企业规模（Size）、资产负债率（Lev）、营收增长率（Growth）、现金流比率（Cashflow）、'
  '董事会规模（Board）、独立董事比例（Indep）、两职合一（Dual）、第一大股东持股（Top1）、'
  '股权制衡度（Balance1）、托宾Q（TobinQ）、固定资产占比（FIXED）、总资产周转率（ATO）、'
  '机构持股比例（INST）、管理层持股（Mshare）、四大审计（Big4）。')
P('需要说明的两点变量处理：（1）SOE（股权性质）在样本内对每家公司全年份恒定不变'
  '（5,249 家公司全部 100% 恒定），会被公司固定效应完全吸收，故不作为控制变量；'
  '（2）ListAge/FirmAge（上市/成立年限）与年份固定效应高度共线，同样未纳入。', indent=True)

# ==================== 二、基准回归 ====================
H('二、基准回归结果', 1)
P('下表报告以总资产收益率（ROA）为被解释变量的基准回归结果。第 (1)—(3) 列为全样本，'
  '(4)—(6) 列剔除 2022 年第七批城市（保证政策后期仍有干净控制组）。')
P('可以看到：在不加控制变量时（列 1、4），DID 系数显著为负（-0.00536、-0.00495，均在 1% 水平显著）；'
  '但加入企业特征控制变量后（列 2、3、5、6），系数缩小至 -0.0013 ~ -0.0016，且不再显著（p > 0.2）。'
  '这说明不加控制变量的负效应有相当一部分由"处理组城市的企业规模、盈利能力等特征差异"所解释，'
  '而非政策本身。', indent=True)

CAP('表2  基准回归结果（被解释变量：ROA）')
cols = base.to_dict('records')
rows = [['DID（Treat×Post）'] + [f"{c['coef']:.5f}{c['stars']}" for c in cols],
        [''] + [f"({c['se']:.5f})" for c in cols],
        ['t 值'] + [f"{c['t']:.2f}" for c in cols],
        ['p 值'] + [f"{c['p']:.4f}" for c in cols],
        ['控制变量'] + ['否' if c['note'] == '无控制变量' else '是' for c in cols],
        ['公司固定效应'] + ['是'] * len(cols),
        ['年份固定效应'] + ['是'] * len(cols),
        ['样本'] + [c['sample'] for c in cols],
        ['观测值 N'] + [f"{int(c['N']):,}" for c in cols],
        ['公司数'] + [f"{int(c['n_firms']):,}" for c in cols],
        ['组内 R²'] + [f"{c['r2w']:.3f}" for c in cols]]
table([''] + [f'({i+1})' for i in range(len(cols))], rows, widths=[3.4] + [2.2] * len(cols), bold_rows=(0,))
NOTE('注：括号内为公司层面聚类稳健标准误；***、**、* 分别表示在 1%、5%、10% 水平显著。'
     '全样本 N=59,241；剔除第七批后 N=57,062（无控制变量时）。')

P('全样本中处理组城市多达 153 个、占观测数约 85%，控制组（116 个城市）在 2022 年后相对单薄，'
  '这会使后期年份的对照组偏少。第 (4)—(6) 列剔除第七批城市后结论一致，说明结果并不由单一批次的'
  '控制组结构驱动。', indent=True)

# ==================== 三、双向差分图 ====================
doc.add_page_break()
H('三、双向差分图（事件研究：平行趋势与动态效应）', 1)
P('双向差分图（event study plot）是检验 DID 有效性的核心图形：以政策前一年（t = -1）为基准期，'
  '将政策前后各期虚拟变量与处理组交互后回归，逐期估计相对效应。若政策前各期系数不显著异于 0，'
  '则说明满足平行趋势假设；政策后各期系数刻画政策的动态效应。')

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
p.add_run().add_picture(OUT + r'\图1_双向差分图_ROA.png', width=Cm(15.5))
CAP('图1  跨境电商综试区对企业 ROA 的动态效应（双向差分图）')
NOTE('注：圆点为各事件期的 DID 系数估计值，阴影为 95% 置信区间（公司层面聚类标准误），'
     '绿色方点为基准期 t = -1，红色虚线为政策实施年份。')

P('图 1 显示：政策前 5 期（t = -5 至 t = -2）的系数均在 0 附近小幅波动，'
  f'联合检验 F = {ev["ROA"]["F"]:.2f}、p = {ev["ROA"]["p_pre"]:.3f}，'
  '无法拒绝"政策前各期系数同时为零"的原假设，平行趋势假设成立。')
P('政策实施当年（t = 0）与次年（t = +1）效应为 -0.00137、-0.00093，均不显著；'
  '自 t = +2 起系数转为显著为负（-0.00398，5% 水平），并逐年加深至 t = +6 的 -0.00952'
  '（1% 水平显著）。这表明综试区的抑制作用存在 2 年左右的滞后，并随政策深入逐年累积。'
  '以 t = +6 计，ROA 相对下降约 0.95 个百分点，相当于样本 ROA 均值（3.76%）的约 25%，'
  '经济意义不容忽视。')

# 图2 单独一页横向排版，保证 8 个子图可读
from docx.enum.section import WD_ORIENT, WD_SECTION
sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
sec2.orientation = WD_ORIENT.LANDSCAPE
sec2.page_width, sec2.page_height = Cm(29.7), Cm(21.0)
sec2.top_margin = sec2.bottom_margin = Cm(1.6)
sec2.left_margin = sec2.right_margin = Cm(1.6)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(OUT + r'\图2_多指标双向差分图.png', width=Cm(26))
CAP('图2  跨境电商综试区对多个企业绩效指标的动态效应')
NOTE('注：各子图标题下报告了政策前系数联合为零的 F 检验与 p 值；绿色/红色底色表示是否通过平行趋势检验。')

# 恢复纵向
sec3 = doc.add_section(WD_SECTION.NEW_PAGE)
sec3.orientation = WD_ORIENT.PORTRAIT
sec3.page_width, sec3.page_height = Cm(21.0), Cm(29.7)
sec3.top_margin = sec3.bottom_margin = Cm(2.5)
sec3.left_margin = sec3.right_margin = Cm(2.8)

P('图 2 将同一方法应用于多个绩效指标：')
P('（1）ROE 与 ROA 方向一致，政策后显著下降（t = +5 为 -0.01524，1% 水平显著）；', indent=False)
P('（2）总资产周转率（ATO）同样显著下降（t = +6 为 -0.06642），说明企业经营效率下滑；', indent=False)
P('（3）管理费用率与第一类代理成本（经营费用率）显著上升（t = +5 分别为 -0.099、-0.216，'
  '因子为正说明费用率上升），指向政策后企业运营成本与代理成本上升；', indent=False)
P('（4）第二类代理成本（大股东占款）与营收增长率无显著变化；', indent=False)
P('（5）托宾Q 未通过平行趋势检验（F = 3.86，p = 0.004），其估计结果不宜采用。', indent=False)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
p.add_run().add_picture(OUT + r'\图3_经典DID均值轨迹.png', width=Cm(15))
CAP('图3  处理组与控制组 ROA 均值轨迹（以第六批 2022 年设立的 23 个城市为例）')
NOTE('注：该图为直观展示，采用均值轨迹而非回归估计，故未控制企业特征。')

P('图 3 以第六批为例直观展示：政策前（2012—2021）两组 ROA 均值走势高度同步（交替领先、'
  '无系统性差异），2022 年政策实施后两组同步下行、且处理组下行略快，与回归结论方向一致。'
  '值得注意的是 2022 年后两组均大幅下滑，这主要是新冠疫情后的宏观冲击所致，'
  '也正是本文必须使用双重差分（而非简单前后比较）的原因。')

# ==================== 四、稳健性 ====================
doc.add_page_break()
H('四、稳健性检验', 1)

H('（一）平行趋势检验', 2)
P('如前所述，ROA、ROE、ATO、Growth、管理费用率、第一类与第二类代理成本的政策前系数联合检验'
  ' p 值均大于 0.1，满足平行趋势假设；仅托宾Q 未通过（p = 0.004），已在结果中排除。')

H('（二）安慰剂检验', 2)
P(f'为排除遗漏变量与随机因素干扰，本文随机抽取与真实处理组数量相同的城市作为"伪处理组"，'
  f'并随机分配真实批次年份，重复估计 500 次。结果：安慰剂系数均值为 {pls["mean"]:.5f}'
  f'（接近 0）、标准差为 {pls["sd"]:.5f}；真实系数 {pls["actual"]:.5f} 落于安慰剂分布中央，'
  f'经验 p 值为 {pls["p_emp"]:.3f}。这说明基准回归中 ROA 的系数不显著并非由随机因素造成，'
  f'也与该系数本身的方向与量级相符。', indent=True)

H('（三）子样本与设定检验', 2)
CAP('表3  稳健性检验结果（被解释变量：ROA）')
rows = [[r_['test'], f"{r_['coef']:.5f}{r_['stars']}", f"{r_['se']:.5f}",
         f"{r_['t']:.2f}", f"{r_['p']:.4f}", f"{int(r_['N']):,}"] for r_ in rob.to_dict('records')]
table(['检验项目', 'DID 系数', '标准误', 't 值', 'p 值', '观测值'], rows,
      widths=[6.6, 2.6, 2.2, 1.8, 1.8, 2.2])
NOTE('注：除"单批次"外，均使用扩展控制变量；"聚类到城市层面"将标准误聚类至城市。')

P('表 3 的要点：')
P('（1）聚类层级：将标准误聚类到城市层面（424 个城市）后，系数与显著性基本不变，'
  '说明结果对聚类层级不敏感；', indent=False)
P('（2）时段：2010—2024 年子样本系数显著为负（-0.00204，10% 水平），而 2015—2019 年疫情前'
  '子样本系数仅为 -0.00073 且不显著；', indent=False)
P('（3）单批次：第三批（2018 年，22 个城市）效应显著为负（-0.00657，1% 水平），其余单批次多为'
  '负但不显著，样本量较小（1 万观测左右）是主要原因；', indent=False)
P('（4）剔除第七批城市后结论不变。', indent=False)

P('一个重要提示：2015—2019 年（疫情前）的子样本中政策效应不显著，而包含疫情期的样本显著为负，'
  '意味着本文观察到的负效应在很大程度上与 2020 年后的宏观环境（疫情冲击、国际物流受阻、'
  '跨境电商监管收紧）交互产生，而非单纯的综试区政策效果。', indent=True)

# ==================== 五、结论 ====================
H('五、主要结论与建议', 1)
P('第一，平行趋势假设成立。政策前 5 期 ROA 系数均不显著（F = 1.59，p = 0.173），'
  '处理组与控制组在政策前具有良好的可比性。')
P('第二，政策效应存在 2 年左右的滞后。政策当年与次年 ROA 系数不显著，自 t = +2 起显著转负，'
  '并逐年累积加深至 t = +6 的 -0.00952。')
P('第三，影响渠道指向"效率下滑 + 成本上升"。ATO 显著下降、管理费用率与第一类代理成本显著上升、'
  'ROE 与 ROA 同步下滑，而第二类代理成本与营收增长无显著变化。这提示综试区在推动企业"上平台、'
  '转贸易"的过程中，短期内可能因合规成本、仓储物流投入、平台运营费用上升而挤压利润。')
P('第四，基准线性 DID 系数不显著。在控制企业特征后，平均处理效应仅为 -0.0013 ~ -0.0016（p > 0.2），'
  '安慰剂检验也显示该系数落在随机分布中央。因此不宜简单宣称"综试区降低了企业盈利能力"，'
  '更稳妥的表述是"综试区对 ROA 的动态效应呈先滞后、后累积的负向特征，且集中于特定批次与特定年份"。')

P('基于上述结果，建议：')
P('（1）在论文表述上，应以事件研究的动态效应为主要证据，而非简单报告单一 DID 系数；'
  '同时应明确说明 2022 年后疫情期间该负效应的宏观背景。', indent=False)
P('（2）建议进一步做异质性分析：按企业规模、所有制（SOE，虽被固定效应吸收但可分组）、'
  '行业属性（是否制造业、是否出口导向）、区域（东部/中部/西部）分组检验，'
  '以识别政策效应的主要来源。', indent=False)
P('（3）建议补充更稳健的估计量（如 Callaway-Sant\'Anna、Sun-Abraham、Borusyak 等），'
  '以处理多期 DID 中"已处理组被用作控制组"带来的偏误。', indent=False)
P('（4）如有企业层面的跨境电商相关指标（如海外收入占比、平台交易额），应作为机制变量进行中介分析。',
  indent=False)

# ==================== 附录 ====================
doc.add_page_break()
H('附录：数据处理与复现说明', 1)
H('（一）处理时点构建', 2)
P('按"所属城市"匹配名单城市，取最早获批年份作为首次处理年份；若城市被多次纳入，'
  '以首次为准（如海口市 2015、2018 两次，取 2015）。海南自贸区下属县市按 2015 年处理。')
H('（二）控制组定义', 2)
P('"控制组"指样本期内从未被设立综试区的城市（116 个），包括开曼群岛、香港特别行政区等注册地。'
  '处理组与控制组的判别基于注册地，可能与实际经营地存在偏差，这是本数据的固有局限。')
H('（三）软件与脚本', 2)
P('分析使用 Python 3.12（pandas / numpy / scipy / matplotlib / python-docx / openpyxl）完成。'
  '双向固定效应通过交替投影（iterative demeaning）剔除公司与年份效应，'
  '等价于 LSDV 估计；标准误为公司层面聚类稳健标准误，自由度按 G-1 校正。')
P('工作目录中的脚本：build_panel.py（面板构建）、twfe.py（固定效应估计器）、'
  'main_analysis.py（基准回归+事件研究+稳健性+安慰剂）、make_plots.py（绘图）、'
  'make_xlsx.py（结果表）、make_report.py（本报告）。')

doc.save(OUT + r'\分析报告.docx')
print('saved 分析报告.docx')