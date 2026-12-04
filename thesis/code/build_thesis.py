# -*- coding: utf-8 -*-
"""build_thesis.py —— 生成毕业论文 Word 文档（v2：修正表格布局/公式/插图）"""
import json, os, sys, re
sys.path.insert(0, os.path.dirname(__file__))
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from tables import (set_run_font, add_three_line_table, add_figure,
                    coef_str, t_str, star)

BASE = r'F:\12月27日\123\finance\thesis'
OUT = os.path.join(BASE, 'output')
R = json.load(open(os.path.join(BASE, 'data', 'results.json'), encoding='utf-8'))
doc = Document()

# ============================ 页面与样式 ============================
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.54)
sec.bottom_margin = Cm(2.54)
sec.left_margin = Cm(3.0)
sec.right_margin = Cm(2.6)

normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(12)
normal._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)


def body(text, indent=True, align='justify', size=12, before=0, after=0, spacing=1.5, cn='宋体'):
    p = doc.add_paragraph()
    p.alignment = {'justify': WD_ALIGN_PARAGRAPH.JUSTIFY, 'center': WD_ALIGN_PARAGRAPH.CENTER,
                   'left': WD_ALIGN_PARAGRAPH.LEFT}[align]
    pf = p.paragraph_format
    pf.first_line_indent = Pt(24) if indent else Pt(0)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    r = p.add_run(text)
    set_run_font(r, cn=cn, size=size)
    return p


def rich_body(text):
    """支持 _{xx} 下标标记的正文段落"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.first_line_indent = Pt(24)
    pf.line_spacing = 1.5
    for i, part in enumerate(re.split(r'_\{([^}]*)\}', text)):
        if not part:
            continue
        r = p.add_run(part)
        set_run_font(r, size=12)
        if i % 2 == 1:
            r.font.subscript = True
    return p


def heading(level, text, page_break=False):
    if page_break:
        doc.add_page_break()
    sizes = {1: 16, 2: 14, 3: 12}
    before = {1: 12, 2: 10, 3: 6}
    after = {1: 12, 2: 6, 3: 3}
    p = doc.add_paragraph(style='Heading %d' % level)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(before[level])
    pf.space_after = Pt(after[level])
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    pf.first_line_indent = Pt(0)
    r = p.add_run(text)
    set_run_font(r, cn='黑体', size=sizes[level], bold=(level >= 2))
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p


def add_toc():
    p = doc.add_paragraph()
    run = p.add_run()
    fld = OxmlElement('w:fldChar'); fld.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve')
    instr.text = r'TOC \o "1-3" \h \z \u'
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.text = '（目录将在打开文档后自动生成）'
    end = OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'), 'end')
    for el in (fld, instr, sep, t, end):
        run._r.append(el)


def add_page_number_footer(section):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld = OxmlElement('w:fldChar'); fld.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve')
    instr.text = 'PAGE'
    end = OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'), 'end')
    run._r.append(fld); run._r.append(instr); run._r.append(end)
    set_run_font(run, size=9)


def restart_numbering(section):
    sectPr = section._sectPr
    pg = OxmlElement('w:pgNumType')
    pg.set(qn('w:start'), '1')
    sectPr.append(pg)


def add_equation(text, num):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(6); pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    pf.tab_stops.add_tab_stop(Cm(7.6), WD_TAB_ALIGNMENT.CENTER)
    pf.tab_stops.add_tab_stop(Cm(15.4), WD_TAB_ALIGNMENT.RIGHT)
    p.add_run('\t')
    for i, part in enumerate(re.split(r'_\{([^}]*)\}', text)):
        if not part:
            continue
        r = p.add_run(part)
        set_run_font(r, size=12)
        r.italic = True
        if i % 2 == 1:
            r.font.subscript = True
    r2 = p.add_run('\t（%d）' % num)
    set_run_font(r2, size=11)


# ============================ 封面 ============================
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('本科毕业论文'); set_run_font(r, cn='黑体', size=26, bold=True)
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('ESG表现对企业风险承担的影响研究'); set_run_font(r, cn='黑体', size=22, bold=True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('——基于代理成本与评级分歧的双重视角'); set_run_font(r, cn='黑体', size=16, bold=True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('The Impact of ESG Performance on Corporate Risk-Taking:'); set_run_font(r, size=12)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Evidence from Agency Costs and Rating Divergence'); set_run_font(r, size=12)

for _ in range(4):
    doc.add_paragraph()

info = [('学    院', '经济与管理学院'), ('专    业', '金  融  学'), ('班    级', '（请填写）'),
        ('学    号', '（请填写）'), ('姓    名', '（请填写）'), ('指导教师', '（请填写）')]
t = doc.add_table(rows=len(info), cols=2)
t.alignment = 1
for i, (k, v) in enumerate(info):
    c0, c1 = t.rows[i].cells
    c0.width = Cm(4.0); c1.width = Cm(7.5)
    cell_txt0 = c0.paragraphs[0]; cell_txt0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r0 = cell_txt0.add_run(k + '：'); set_run_font(r0, size=13)
    cell_txt = c1.paragraphs[0]; cell_txt.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r1 = cell_txt.add_run(v); set_run_font(r1, size=13)
    r1.font.underline = True

for _ in range(4):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('2026年5月'); set_run_font(r, size=14)

# ============================ 摘要 ============================
new_sec = doc.add_section(WD_SECTION.NEW_PAGE)
add_page_number_footer(new_sec)
restart_numbering(new_sec)

heading(1, '摘    要')
body('在可持续发展理念深化与中国“双碳”目标推进的背景下，ESG表现能否发挥风险治理功能，是理论界与实务界共同关注的重要问题。'
     '本文以2009—2024年中国A股非金融、非ST上市公司为样本，以华证ESG评级为核心解释变量，以三年期资产收益率标准差刻画企业风险承担，'
     '采用公司—年份双向固定效应模型进行实证检验。研究发现：第一，ESG表现显著降低了企业风险承担，ESG每提高一个标准差，企业风险承担相对于样本均值下降约9.2%；'
     '该结论在替换被解释变量、变换风险计算窗口、滞后核心解释变量、剔除疫情冲击与直辖市样本、控制省份—年份联合固定效应以及替换ESG度量方式后依然成立，'
     '以行业—年度同行ESG均值作为工具变量的两阶段最小二乘估计也支持上述判断。第二，机制检验表明，ESG表现通过抑制大股东占款（第二类代理成本）降低企业风险承担。'
     '第三，异质性分析显示，ESG的风险抑制效应在高杠杆与上市时间较短的企业中更为明显。第四，拓展分析发现，ESG的风险治理效应主要由治理（G）维度驱动，环境（E）维度作用不显著；'
     '同时，ESG评级分歧本身显著提高企业风险承担，且在高分歧情境下ESG表现的风险抑制作用更强。本文为理解ESG的实体效应提供了新的经验证据，'
     '并为完善ESG信息披露与评级监管提供了政策启示。')
body('关键词：ESG表现；企业风险承担；代理成本；评级分歧；双向固定效应')

doc.add_page_break()
heading(1, 'Abstract')
body('Against the backdrop of deepening sustainable development and China’s carbon peaking and carbon neutrality goals, '
     'whether ESG performance can serve a risk-governance function is an important question for both academics and practitioners. '
     'Using a sample of Chinese A-share non-financial listed firms from 2009 to 2024, this paper measures ESG performance with the '
     'Huazheng ESG rating and corporate risk-taking with the standard deviation of ROA over a three-year window, and estimates a '
     'two-way fixed effects model with firm and year fixed effects. The results show that: First, ESG performance significantly reduces '
     'corporate risk-taking; a one-standard-deviation increase in ESG lowers risk-taking by about 9.2% relative to the sample mean, and '
     'this finding survives a battery of robustness checks, including alternative risk measures, alternative windows, lagged ESG, '
     'excluding the COVID-19 period and municipalities, province-by-year fixed effects, and alternative ESG measures. A two-stage '
     'least squares estimation instrumenting ESG with the industry-year peer average yields consistent results. Second, the mechanism '
     'test shows that ESG performance reduces risk-taking by curbing large-shareholder tunneling (the second type of agency cost). '
     'Third, the risk-reducing effect is stronger for highly leveraged firms and younger listed firms. Fourth, the effect is mainly '
     'driven by the governance (G) dimension, while the environmental (E) dimension is insignificant; moreover, ESG rating divergence '
     'itself increases risk-taking, and the risk-reducing effect of ESG is stronger when rating divergence is high. These findings '
     'provide new evidence on the real effects of ESG and policy implications for ESG disclosure and rating regulation.')
body('Key words: ESG performance; Corporate risk-taking; Agency cost; Rating divergence; Two-way fixed effects')

# ============================ 目录 ============================
doc.add_page_break()
heading(1, '目    录')
add_toc()

# ============================ 第1章 ============================
doc.add_page_break()
heading(1, '第1章  绪  论')
heading(2, '1.1  研究背景')
body('自2004年联合国全球契约组织提出“ESG”概念以来，环境（Environmental）、社会（Social）与治理（Governance）逐渐成为衡量企业可持续发展能力的核心框架。'
     '近年来，全球可持续投资规模持续扩张，主要经济体的监管机构相继强化ESG信息披露要求。中国于2020年明确提出碳达峰、碳中和目标，'
     '2022年证监会发布的《上市公司投资者关系管理工作指引》首次将ESG纳入投资者关系管理范畴，2024年沪深北三家证券交易所发布《上市公司可持续发展报告指引（试行）》，'
     '标志着我国ESG信息披露由自愿披露迈向“强制与自愿相结合”的新阶段。在此背景下，ESG表现是否以及如何影响企业的经营决策与风险特征，成为亟待回答的问题。')
body('企业风险承担是连接微观企业行为与宏观经济增长的关键变量。适度的风险承担意味着企业愿意投资于净现值为正但不确定性较高的创新项目，'
     '是技术进步与长期价值创造的重要源泉；然而，过度的风险承担则可能引发投资失败、财务困境乃至系统性风险。'
     '已有研究表明，公司治理、产权性质、管理者特征与外部制度环境均会显著影响企业风险承担水平，但关于企业社会责任与ESG表现这一非财务维度如何作用于风险承担，'
     '现有研究尚未形成一致结论。')
body('围绕ESG的风险治理功能，文献中存在两种相互竞争的逻辑。一种观点基于“保险假说”与利益相关者理论，认为良好的ESG表现能够积累声誉资本、'
     '增强利益相关者支持，在企业遭遇负面冲击时发挥缓冲作用，从而降低风险；同时，ESG实践往往伴随信息披露质量与治理水平的提升，有助于缓解信息不对称和代理问题。'
     '另一种观点则强调“资源挤占”与“漂绿”风险：过度投入ESG可能挤占研发与生产资源，管理层也可能借ESG之名谋取私利，反而加剧企业风险。'
     '两种逻辑并存，意味着ESG与风险承担之间的关系是一个有待细致识别的经验问题。')
body('与此同时，ESG评级本身存在显著的测量难题。不同评级机构在指标范围、度量方法与权重设定上差异明显，导致同一家企业在不同评级体系下得分悬殊。'
     '评级分歧不仅削弱了ESG信息的可比性，也增加了外部投资者识别企业真实ESG绩效的难度。那么，评级分歧究竟是加剧了企业风险，还是改变了ESG表现发挥风险治理作用的条件？'
     '这一问题的回答，既关乎ESG评级的有效性，也关乎ESG治理效应的边界。')
body('基于上述背景，本文利用2009—2024年中国A股上市公司数据，在双向固定效应框架下系统检验ESG表现对企业风险承担的影响，'
     '并从第二类代理成本与ESG评级分歧两个维度刻画其作用渠道与边界条件。')

heading(2, '1.2  研究意义')
body('理论意义主要体现在三个方面。其一，本文将ESG的经济后果研究从企业价值、融资约束、投资效率等维度拓展至风险承担，'
     '有助于更全面地理解ESG影响企业长期价值的微观机制。其二，本文识别出“ESG—抑制大股东占款—降低风险承担”的传导路径，'
     '将ESG治理效应与第二类代理成本理论相衔接，丰富了ESG作用渠道的研究。其三，本文将ESG评级分歧同时作为解释变量与调节变量，'
     '在测量误差与信息不确定性的视角下考察ESG治理效应的边界，为回应“ESG是否只是符号”的争论提供了新的经验证据。')
body('现实意义方面，对监管者而言，本文的结论支持进一步完善ESG信息披露制度、规范ESG评级市场，以降低评级分歧带来的信息摩擦；'
     '对企业而言，本文提示ESG实践并非单纯的合规成本，良好的ESG表现能够通过抑制代理问题、稳定风险水平而创造价值，但应避免“重披露、轻实质”的形式主义；'
     '对投资者而言，本文有助于其在使用ESG评级时识别评级分歧所蕴含的信息风险，并将ESG表现纳入风险管理框架。')

heading(2, '1.3  研究内容与方法')
body('本文共分为六章。第1章为绪论，介绍研究背景、研究意义、研究内容与可能的创新。第2章为文献综述与理论假说，'
     '梳理ESG经济后果、企业风险承担影响因素、ESG与风险承担以及评级分歧四个方面的文献，并据此提出研究假说。'
     '第3章为研究设计，说明样本选择、数据来源、变量定义与模型设定。第4章为实证结果与分析，包括描述性统计、相关性分析、基准回归、稳健性检验与内生性处理。'
     '第5章为进一步分析，从作用机制、异质性、ESG分项维度与评级分歧四个方面展开。第6章为研究结论与政策建议。')
body('研究方法上，本文以双向固定效应模型（Two-way Fixed Effects）为基本工具，同时控制公司个体效应与年份效应，'
     '以吸收不随时间变化的公司特征与共同宏观冲击，并在公司层面聚类稳健标准误。为缓解内生性，本文以行业—年度同行ESG均值作为工具变量进行两阶段最小二乘估计；'
     '为识别作用渠道，本文借鉴江艇（2022）的建议，重点检验核心解释变量对中介变量的影响并结合理论论证；'
     '为刻画边界条件，本文采用分组回归与交互项检验。')

heading(2, '1.4  可能的创新')
body('第一，研究视角上，本文将ESG评级分歧纳入“ESG—风险承担”分析框架，既考察评级分歧对企业风险承担的直接影响，'
     '又考察其对ESG治理效应的调节作用，从而将“ESG水平”与“ESG测量”两个层面的问题结合起来。')
body('第二，作用渠道上，本文从第二类代理成本切入，以其他应收款占比度量控股股东资金占用，识别出“ESG—抑制掏空—降低风险”的传导链条，'
     '为理解ESG的治理功能提供了更具体的微观证据。')
body('第三，研究证据上，本文将样本更新至2024年，并在基准回归中同时控制公司固定效应、年份固定效应以及行业×年份联合固定效应；'
     '进一步将ESG分解为E、S、G三个维度，发现风险治理效应主要由治理维度驱动，环境维度并不显著，这一发现对“ESG重环境、轻治理”的流行看法构成了有益补充。')

# ============================ 第2章 ============================
doc.add_page_break()
heading(1, '第2章  文献综述与理论假说')
heading(2, '2.1  文献综述')
heading(3, '2.1.1  ESG表现的经济后果')
body('关于ESG经济后果的研究大体沿着“融资—投资—价值—风险”四条线索展开。在融资层面，Sharfman和Fernando（2008）发现，'
     '环境风险管理水平较高的企业资本成本更低，其原因在于投资者对这类企业的风险评估更为乐观。在投资层面，高杰英等（2021）基于中国A股数据发现，'
     'ESG表现能够显著改善企业投资效率，既抑制过度投资，也缓解投资不足。在价值层面，王波和杨茂佳（2022）指出，ESG表现通过缓解融资约束、'
     '提升创新水平与企业声誉等渠道促进企业价值提升。在信息与风险层面，Kim等（2014）发现社会责任表现较好的企业股价崩盘风险更低，'
     '其机制在于社会责任降低了信息不对称与坏消息囤积的动机；晓芳等（2021）则从审计收费的角度提供了ESG评级具有信息含量的证据。')
body('总体来看，现有研究普遍支持ESG具有“实体效应”，但结论的稳健性仍受制于ESG度量方式、样本区间与内生性问题。'
     '尤其是，多数文献使用单一评级机构的综合得分，较少关注不同评级机构之间的分歧及其经济后果。')

heading(3, '2.1.2  企业风险承担的影响因素')
body('企业风险承担反映了企业在投资决策中对不确定性项目的选择倾向。John等（2008）从公司治理角度指出，'
     '治理水平较高的企业中管理者与股东的利益更趋一致，风险承担水平也更接近最优。Faccio等（2011）发现，'
     '大股东分散化程度较高的企业风险承担水平更高，说明控股股东的投资组合结构会影响企业的风险选择。'
     '在国内研究中，余明桂等（2013）发现管理者过度自信显著提高了企业风险承担，且这一效应在国有企业中相对较弱。'
     '此外，融资约束也是影响风险承担的重要因素：鞠晓生等（2013）指出，融资约束会抑制企业的创新投入与风险性活动，'
     '而Hadlock和Pierce（2010）提出的SA指数为度量融资约束提供了广泛应用的工具。')
body('上述文献表明，风险承担是企业内部治理与外部环境共同作用的结果，而ESG作为兼具治理属性与信号属性的制度安排，理应对其产生重要影响。')

heading(3, '2.1.3  ESG表现与企业风险承担')
body('直接考察ESG与风险承担关系的文献相对有限，且结论存在分歧。支持负向关系的研究主要依据“保险假说”：Godfrey（2005）认为，'
     '企业社会责任能够积累道德资本与声誉资本，在负面事件发生时发挥“类保险”作用，从而降低企业风险；'
     'Sharfman和Fernando（2008）从环境风险管理的角度提供了经验支持。Albuquerque等（2019）在理论模型中证明，'
     '社会责任投入提高了产品差异化程度与消费者忠诚度，降低了企业系统性风险，并给出了相应的经验证据。'
     '国内研究亦多发现ESG表现能够降低企业风险、提升风险承担效率，但对其作用渠道的检验仍不充分。')
body('相反的观点则认为，ESG投入具有明显的成本属性，可能挤占企业用于研发与生产的资源，且管理层可能借ESG之名进行“漂绿”，'
     '在缺乏有效监督的情形下反而加剧代理问题与经营风险。也有研究提示ESG与风险承担之间可能存在非线性关系。'
     '结论的分歧一方面源于样本与度量差异，另一方面也说明ESG发挥作用的条件尚未被充分识别。')

heading(3, '2.1.4  ESG评级分歧')
body('ESG评级分歧是指不同评级机构对同一企业ESG表现给出的评价存在系统性差异。Berg等（2022）将分歧的来源归纳为范围差异、'
     '度量差异与权重差异三类，并指出这些差异足以改变企业的评级排序。Christensen等（2022）发现，评级分歧与企业ESG披露水平、'
     '外部监督强度相关，且分歧会削弱ESG评级对投资者决策的参考价值。就经济后果而言，评级分歧被视为一种信息不确定性，'
     '可能提高企业的信息风险与融资成本，也可能改变市场对企业ESG行为的解读方式。')
body('然而，将评级分歧与企业风险承担直接联系起来的经验研究仍然较少，将评级分歧作为ESG治理效应边界条件的研究更为稀缺。'
     '这为本文提供了研究空间。')

heading(3, '2.1.5  文献述评')
body('综上所述，现有文献为本文奠定了坚实基础，但仍存在三点不足：其一，ESG影响企业风险承担的渠道识别不够细致，'
     '多数研究停留在“总效应”层面，对第二类代理成本这一具有中国情境特征的渠道关注不足；其二，ESG度量方式单一，'
     '鲜有研究考察评级分歧本身的风险后果；其三，对ESG治理效应发挥作用的情境条件缺乏系统检验。'
     '本文试图在上述三个方面作出边际贡献。')

heading(2, '2.2  理论分析与研究假说')
heading(3, '2.2.1  ESG表现与企业风险承担')
body('ESG表现可能通过三条路径降低企业风险承担。第一，声誉保险路径。良好的ESG表现有助于企业积累声誉资本与道德资本，'
     '在遭遇环境事故、产品质量危机或监管处罚等负面冲击时，利益相关者更可能给予谅解与支持，从而降低企业现金流的波动性（Godfrey，2005）。'
     '第二，信息与融资路径。ESG实践通常伴随更充分的信息披露，能够缓解企业与外部资金提供者之间的信息不对称，'
     '降低融资成本与融资约束，使企业在面临冲击时拥有更充裕的流动性缓冲（Sharfman and Fernando，2008）。'
     '第三，治理路径。ESG中的治理维度直接对应董事会的监督能力、信息披露质量与内部控制水平，良好的治理结构有助于抑制管理层的过度投资与机会主义行为，'
     '使企业风险承担水平更接近最优而非过度冒险。')
body('当然，也存在相反的力量。ESG投入需要耗费资源，短期内可能挤占研发与资本支出；在缺乏有效监督的情况下，管理层可能通过“漂绿”获取私利。'
     '但就整体而言，在中国ESG监管日益强化、利益相关者关注度不断提升的制度背景下，ESG的正向治理效应更可能占据主导。据此，本文提出：')
body('H1：在其他条件不变的情况下，ESG表现越好，企业风险承担水平越低。')

heading(3, '2.2.2  代理成本的作用渠道')
body('中国上市公司普遍存在股权集中度较高、控股股东与中小股东利益冲突突出的特征，第二类代理问题——控股股东通过资金占用、关联交易等方式“掏空”上市公司——'
     '是影响企业风险的重要来源。控股股东占款会直接侵蚀企业现金流，削弱企业应对不确定性的能力；同时，占款行为往往伴随不透明的信息披露与扭曲的投资决策，'
     '使企业面临更高的经营风险。')
body('ESG表现有望抑制上述掏空行为。一方面，ESG信息披露要求企业公开环境、社会与治理信息，提高了控股股东隐蔽占款的难度与成本；'
     '另一方面，ESG实践引入利益相关者监督，机构投资者、媒体与评级机构对企业治理状况的关注度上升，形成了对控股股东机会主义行为的外部约束。'
     '当占款行为受到抑制时，企业现金流更为稳定、投资决策更为审慎，风险承担水平随之下降。据此，本文提出：')
body('H2a：在其他条件不变的情况下，ESG表现越好，大股东资金占用程度越低。')
body('H2b：大股东资金占用程度越高，企业风险承担水平越高，即ESG表现通过抑制资金占用降低企业风险承担。')

heading(3, '2.2.3  ESG评级分歧的调节作用')
body('ESG评级分歧本质上是一种信息不确定性。当不同评级机构对同一企业的ESG表现给出差异较大的评价时，外部投资者难以准确判断企业ESG实践的真实水平，'
     'ESG评级的信号功能被削弱。此时，企业若仍保持较高的ESG得分，往往意味着其在ESG领域进行了更为实质性的投入，形成了难以模仿的承诺，'
     '这种承诺在信息不确定性较高的环境中更为稀缺，其声誉保险价值也更大。换言之，评级分歧越大，高ESG企业相对于低ESG企业的风险缓释优势越明显。')
body('另一方面，评级分歧也可能削弱ESG治理效应：当评级噪音较大时，企业可能通过选择性披露维持较高的评级，导致ESG得分与实际行为脱节，'
     'ESG的风险抑制作用因此减弱。两种力量的方向相反，但考虑到中国ESG评级市场尚处于发展初期，实质性ESG投入的企业在分歧环境中更容易被识别，'
     '本文倾向于认为正向调节占主导。据此，本文提出：')
body('H3：在其他条件不变的情况下，ESG评级分歧越大，ESG表现对企业风险承担的抑制作用越强。')

body('本文的理论分析框架如图1所示。')
add_figure(doc, os.path.join(OUT, 'fig1_framework.png'), 13.6, '图1  ESG表现影响企业风险承担的理论框架')

# ============================ 第3章 ============================
doc.add_page_break()
heading(1, '第3章  研究设计')
heading(2, '3.1  样本选择与数据来源')
body('本文以2009—2024年中国A股上市公司为初始样本，并进行如下处理：（1）剔除金融业上市公司；（2）剔除ST、*ST与PT公司；'
     '（3）剔除关键变量缺失的观测；（4）为消除极端值影响，对全部连续变量在1%和99%分位进行缩尾处理。'
     '最终得到包含37 992个公司—年度观测的非平衡面板数据，涉及4 823家上市公司。')
body('本文使用了两套关键数据。第一套是华证ESG评级数据。华证指数自2009年起按季度发布上市公司ESG评级，'
     '覆盖全部A股上市公司，共225 754条季度记录；本文按“股票代码—年度”将四个季度的综合得分取算术平均，得到年度ESG表现指标，'
     '并与控制变量数据匹配，匹配成功48 987个公司—年度观测。第二套是CNRDS ESG评级数据，该数据按年度发布，'
     '共57 997条记录，匹配成功52 614个观测，主要用于构造ESG评级分歧指标并进行稳健性检验。两套数据均可通过股票代码与年度'
     '与上市公司控制变量数据实现精确匹配。')
body('控制变量数据来自国泰安（CSMAR）与万得（Wind）数据库。为减轻异常值的影响，本文对所有连续变量进行了1%水平的双侧缩尾处理。')

heading(2, '3.2  变量定义')
body('（1）被解释变量：企业风险承担（Risk）。借鉴John等（2008）与余明桂等（2013）的做法，本文以企业三年期（t-2年至t年）'
     '资产收益率（ROA）的标准差度量风险承担水平，标准差越大表明企业盈余波动越剧烈、风险承担水平越高。'
     '在稳健性检验中，本文还采用经行业年度均值调整后的ROA标准差（Risk_adj）、下行风险（RiskD）以及五年期窗口（Risk5）作为替代度量。')
body('（2）核心解释变量：ESG表现（ESG）。采用华证ESG综合得分的年度均值度量，取值越大表示ESG表现越好。'
     '稳健性检验中使用华证ESG评级赋分（ESG_P，将C至AAA九档评级依次赋值1—9）替代。')
body('（3）中介变量：大股东资金占用（Occupy）。参考已有文献，以其他应收款占总资产的比例度量控股股东的掏空程度。')
body('（4）调节变量：ESG评级分歧（Dis）。本文将华证与CNRDS的ESG得分分别在年度内标准化，取两者标准化得分之差的绝对值除以根号2，'
     '作为两家评级机构评价分歧的度量；该值越大，表明评级分歧越严重。')
body('（5）控制变量。参考已有研究，本文控制以下变量：公司规模（Size）、资产负债率（Lev）、营业收入增长率（Growth）、'
     '经营现金流比率（Cashflow）、总资产周转率（ATO）、固定资产占比（FIXED）、托宾Q（TobinQ）、第一大股东持股比例（Top1）、'
     '董事会规模（Board）、独立董事比例（Indep）、两职合一（Dual）、四大审计（Big4）、机构投资者持股比例（INST）与管理层持股比例（Mshare）。'
     '变量定义详见表1。')

rows1 = [
    ['被解释变量', 'Risk', '企业风险承担', '三年期（t-2至t）ROA的标准差'],
    ['', 'Risk_adj', '行业调整风险承担', '经行业年度均值调整后的ROA三年期标准差'],
    ['', 'RiskD', '下行风险', '三年期窗口内低于均值的半标准差'],
    ['解释变量', 'ESG', 'ESG表现', '华证ESG综合得分年度均值'],
    ['', 'ESG_P', 'ESG评级赋分', '华证九档评级依次赋值1—9后的年度均值'],
    ['', 'E/S/G', 'ESG分项', '华证环境、社会、治理分项得分年度均值'],
    ['中介变量', 'Occupy', '大股东占款', '其他应收款/总资产'],
    ['调节变量', 'Dis', '评级分歧', '华证与CNRDS标准化得分之差的绝对值/√2'],
    ['控制变量', 'Size', '公司规模', '总资产的自然对数'],
    ['', 'Lev', '资产负债率', '总负债/总资产'],
    ['', 'Growth', '成长性', '营业收入增长率'],
    ['', 'Cashflow', '现金流比率', '经营活动现金流量净额/总资产'],
    ['', 'ATO', '总资产周转率', '营业收入/总资产'],
    ['', 'FIXED', '固定资产占比', '固定资产净额/总资产'],
    ['', 'TobinQ', '托宾Q', '公司市场价值/资产重置成本'],
    ['', 'Top1', '股权集中度', '第一大股东持股比例'],
    ['', 'Board', '董事会规模', '董事会人数的自然对数'],
    ['', 'Indep', '独立董事比例', '独立董事人数/董事会人数'],
    ['', 'Dual', '两职合一', '董事长兼任总经理取1，否则取0'],
    ['', 'Big4', '四大审计', '由国际四大审计取1，否则取0'],
    ['', 'INST', '机构持股', '机构投资者持股比例'],
    ['', 'Mshare', '管理层持股', '管理层持股比例'],
]
add_three_line_table(doc, ['变量类型', '符号', '变量名称', '度量方式'], rows1,
                     [2.0, 2.0, 3.4, 8.0], font=9, caption='表1  变量定义与度量方式',
                     aligns=['center', 'center', 'center', 'left'])
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6)
p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：华证ESG评级共九档，由低到高依次为C、CC、CCC、B、BB、BBB、A、AA、AAA。')
set_run_font(r, size=8.5)

heading(2, '3.3  模型设定')
body('为检验ESG表现对企业风险承担的影响，本文构建如下双向固定效应模型：')
add_equation('Risk_{it} = α_{0} + α_{1}ESG_{it} + Σβ_{k}Control_{it} + μ_{i} + λ_{t} + ε_{it}', 1)
rich_body('其中，i表示企业，t表示年份；Risk_{it}为企业风险承担；ESG_{it}为ESG表现；Control_{it}为控制变量集合；'
          'μ_{i}为公司固定效应，用以吸收不随时间变化的公司特征；λ_{t}为年份固定效应，用以吸收共同的宏观冲击；ε_{it}为随机扰动项。'
          '回归标准误在公司层面聚类，以处理同一公司不同年度观测之间的序列相关。系数α_{1}是本文关注的核心参数，若H1成立，则α_{1}应显著为负。')
body('为进一步缓解内生性，本文构建工具变量回归。以同行业、同年度其他上市公司ESG得分的均值（剔除本公司）作为ESG的工具变量：'
     '一方面，同行业企业的ESG实践会受到行业规范与监管压力的共同影响，与本公司ESG表现相关；另一方面，同行ESG均值难以直接影响本公司的风险承担决策，'
     '满足排他性约束的可能性较高。两阶段最小二乘估计的第一阶段与第二阶段模型分别为式（2）与式（3）：')
add_equation('ESG_{it} = γ_{0} + γ_{1}PeerESG_{it} + Σδ_{k}Control_{it} + μ_{i} + λ_{t} + ν_{it}', 2)
add_equation('Risk_{it} = φ_{0} + φ_{1}ESG_{it} + Σθ_{k}Control_{it} + μ_{i} + λ_{t} + ξ_{it}', 3)
body('在机制检验中，本文遵循江艇（2022）的建议，不以逐步回归法机械地判断中介效应，而是重点检验ESG表现对中介变量（大股东占款）的影响，'
     '并结合理论论证中介变量与被解释变量之间的逻辑关系。在调节效应检验中，本文在式（1）的基础上加入评级分歧及其与ESG的交互项。')

# ============================ 第4章 ============================
doc.add_page_break()
heading(1, '第4章  实证结果与分析')
heading(2, '4.1  描述性统计')
body('表2报告了主要变量的描述性统计结果。企业风险承担（Risk）的均值为0.0225，标准差为0.0246，最小值与最大值分别为0.0007与0.1312，'
     '表明不同上市公司之间的风险承担水平存在较大差异。ESG表现的均值为73.16，标准差为4.71，中位数为73.32，分布较为集中，'
     '这与华证评级得分整体偏高、区分度有限的特征相符。ESG评级分歧（Dis）的均值为0.771，标准差为0.584，最大值达到5.242，'
     '说明部分企业在不同评级机构之间的评价差异十分悬殊。大股东占款（Occupy）的均值为0.0138，即其他应收款平均占总资产的1.38%，'
     '但最大值达到0.2020，表明部分企业存在较为严重的资金占用问题。控制变量方面，公司规模（Size）的均值为22.17，'
     '资产负债率（Lev）的均值为0.415，第一大股东持股比例（Top1）的均值为0.339，机构投资者持股比例（INST）的均值为0.433，'
     '与既有文献的统计特征基本一致。')

desc_name = {'Risk': 'Risk', 'Risk_adj': 'Risk_adj', 'RiskD': 'RiskD', 'esg': 'ESG', 'esg_p': 'ESG_P',
             'e_score': 'E', 's_score': 'S', 'g_score': 'G', 'Dis': 'Dis', 'Size': 'Size', 'Lev': 'Lev',
             'Growth': 'Growth', 'Cashflow': 'Cashflow', 'ATO': 'ATO', 'FIXED': 'FIXED', 'TobinQ': 'TobinQ',
             'Top1': 'Top1', 'Board': 'Board', 'Indep': 'Indep', 'Dual': 'Dual', 'Big4': 'Big4',
             'INST': 'INST', 'Mshare': 'Mshare', 'Occupy': 'Occupy'}
rows2 = []
for dd in R['desc']:
    rows2.append([desc_name.get(dd['var'], dd['var']), f"{dd['N']:,}", f"{dd['mean']:.4f}",
                  f"{dd['sd']:.4f}", f"{dd['min']:.4f}", f"{dd['p50']:.4f}", f"{dd['max']:.4f}"])
add_three_line_table(doc, ['变量', '观测数', '均值', '标准差', '最小值', '中位数', '最大值'], rows2,
                     [3.4, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0], font=9, caption='表2  描述性统计')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6); p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：所有连续变量均在1%和99%分位进行了缩尾处理。')
set_run_font(r, size=8.5)
body('图2进一步报告了样本期内ESG表现与企业风险承担的年度均值变化。可以看出，样本期内华证ESG综合得分均值在72.4至73.9之间波动，'
     '2016年之后总体呈上升态势；企业风险承担均值则在2016年之后明显上升，并于2022年之后有所回落。二者在样本后期的走势呈现一定程度的反向变动，'
     '与H1的预期方向基本一致。')
add_figure(doc, os.path.join(OUT, 'fig2_trend.png'), 12.6, '图2  ESG表现与企业风险承担的年度均值变化')

heading(2, '4.2  相关性分析')
body('表3报告了主要变量之间的Pearson相关系数。企业风险承担与ESG表现的相关系数为-0.186，且在1%水平上显著，'
     '初步支持了H1，即ESG表现越好的企业风险承担水平越低。风险承担与公司规模、机构投资者持股、第一大股东持股比例等变量均显著负相关，'
     '与托宾Q显著正相关，与既有研究基本一致。各解释变量之间的相关系数绝对值最大为0.496（第一大股东持股与机构投资者持股），'
     '其余多数低于0.5；方差膨胀因子（VIF）检验显示，各变量的VIF最大值为2.95，远低于10的经验阈值，表明模型不存在严重的多重共线性问题。')

cv = ['Risk', 'esg', 'Size', 'Lev', 'Growth', 'TobinQ', 'Top1', 'INST']
cv_lab = ['Risk', 'ESG', 'Size', 'Lev', 'Growth', 'TobinQ', 'Top1', 'INST']
cvi = [R['corr_vars'].index(x) for x in cv]
rows3 = [['变量'] + cv_lab]
for i, v in enumerate(cv):
    row = [cv_lab[i]]
    for j in range(len(cv)):
        if j > i:
            row.append('')
        elif j == i:
            row.append('1.000')
        else:
            c = R['corr'][cvi[i]][cvi[j]]; pv = R['corr_p'][cvi[i]][cvi[j]]
            row.append(f'{c:.3f}{star(pv)}')
    rows3.append(row)
add_three_line_table(doc, rows3[0], rows3[1:], [2.6] + [1.6] * len(cv), font=8,
                     caption='表3  主要变量的相关系数', header_font=8)
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6); p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：***、**、*分别表示在1%、5%、10%的水平上显著；受篇幅所限，仅报告部分变量的相关系数。')
set_run_font(r, size=8.5)

heading(2, '4.3  基准回归结果')
body('表4报告了ESG表现影响企业风险承担的基准回归结果。其中，第（1）列仅控制行业固定效应与年份固定效应，第（2）列加入全部控制变量，'
     '第（3）列进一步引入公司固定效应，第（4）列在此基础上加入行业×年份联合固定效应。')

b = R['base']
ctrl_cn = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ', 'Top1', 'Board', 'Indep',
           'Dual', 'Big4', 'INST', 'Mshare']
rows4 = [['ESG', coef_str(b['c1']['esg']['coef'], b['c1']['esg']['p']),
          coef_str(b['c2']['esg']['coef'], b['c2']['esg']['p']),
          coef_str(b['c3']['esg']['coef'], b['c3']['esg']['p']),
          coef_str(b['c4']['esg']['coef'], b['c4']['esg']['p'])],
         ['', f"({b['c1']['esg']['t']:.2f})", f"({b['c2']['esg']['t']:.2f})",
          f"({b['c3']['esg']['t']:.2f})", f"({b['c4']['esg']['t']:.2f})"]]
for key in ctrl_cn:
    row = [key]
    row2 = ['']
    for cc in ['c1', 'c2', 'c3', 'c4']:
        if cc == 'c1':
            row.append(''); row2.append('')
        else:
            row.append(coef_str(b[cc][key]['coef'], b[cc][key]['p']) if b[cc].get(key) else '')
            row2.append(f"({b[cc][key]['t']:.2f})" if b[cc].get(key) else '')
    rows4.append(row); rows4.append(row2)
rows4.append({'span': 5, 'text': '固定效应', 'bold': True})
rows4.append(['行业固定效应', '是', '是', '否', '否'])
rows4.append(['公司固定效应', '否', '否', '是', '是'])
rows4.append(['年份固定效应', '是', '是', '是', '是'])
rows4.append(['行业×年份固定效应', '否', '否', '否', '是'])
rows4.append(['观测数', f"{b['c1']['N']:,}", f"{b['c2']['N']:,}", f"{b['c3']['N']:,}", f"{b['c4']['N']:,}"])
rows4.append(['组内R²', f"{b['c1']['r2']:.4f}", f"{b['c2']['r2']:.4f}", f"{b['c3']['r2']:.4f}", f"{b['c4']['r2']:.4f}"])
add_three_line_table(doc, ['变量', '（1）', '（2）', '（3）', '（4）'], rows4,
                     [3.6, 2.95, 2.95, 2.95, 2.95], font=8.5,
                     caption='表4  ESG表现与企业风险承担的基准回归结果')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8); p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：括号内为在公司层面聚类稳健标准误下对应的t值；***、**、*分别表示在1%、5%、10%的水平上显著。下表同。')
set_run_font(r, size=8.5)

body('由表4可知，第（1）列中ESG的系数为-0.0010，在1%水平上显著；第（2）列加入全部控制变量后，系数下降为-0.0007，依然在1%水平上显著；'
     '第（3）列进一步引入公司固定效应，ESG的系数为-0.0004（t=-8.40），显著性未发生改变；'
     '第（4）列加入行业×年份联合固定效应以吸收行业层面随时间变化的冲击，ESG的系数仍为-0.0004（t=-8.37）。'
     '上述结果表明，在逐步控制可观测特征与不可观测的个体、时间及行业—时间因素后，ESG表现与企业风险承担之间稳定存在显著的负向关系，H1得到支持。')
body('从经济意义看，以第（3）列为例，ESG得分每提高1分，企业风险承担下降约0.00044；ESG得分提高一个标准差（4.71分），'
     '风险承担下降约0.00207，相当于样本均值（0.0225）的9.2%。这一效应在经济学上是可观的，说明ESG表现不仅具有统计显著性，也具有实质性的经济含义。')
body('控制变量方面，公司规模（Size）的系数显著为负，表明大企业风险承担水平相对较低，这与大企业多元化程度高、现金流更稳定的特征相符；'
     '资产负债率（Lev）的系数显著为正，说明高杠杆企业面临更大的财务压力与盈余波动；成长性（Growth）与现金流（Cashflow）的系数显著为负，'
     '表明高成长、现金流充裕的企业风险承担水平较低；第一大股东持股比例（Top1）的系数显著为负，说明股权集中有助于抑制过度冒险；'
     '管理层持股（Mshare）的系数显著为负，表明管理层与股东利益的一致性有助于将风险控制在合理水平。上述结果与既有文献基本一致。')
add_figure(doc, os.path.join(OUT, 'fig3_binscatter.png'), 10.4, '图3  ESG表现与企业风险承担的分箱散点图')
body('图3为吸收公司与年份固定效应及控制变量后的分箱散点图。拟合线明显向右下方倾斜，直观地显示ESG表现与企业风险承担之间存在负向关系，'
     '与表4的回归结果相互印证。')

heading(2, '4.4  稳健性检验')
body('为确保基准结论的可靠性，本文从以下八个方面进行稳健性检验，结果见表5与表6。')
body('（1）替换被解释变量。采用经行业年度均值调整后的ROA标准差（Risk_adj）重新度量风险承担，ESG的系数为-0.0004（t=-8.54），依然在1%水平上显著。'
     '（2）下行风险。以三年期窗口内低于均值的半标准差（RiskD）度量风险承担，ESG的系数为-0.0004（t=-10.25），显著性有所提高，'
     '说明ESG表现对下行风险的抑制作用更为明显。（3）五年期窗口。将风险计算窗口延长至五年（Risk5），ESG的系数为-0.0005（t=-7.91），结论不变。'
     '（4）滞后核心解释变量。考虑到ESG影响可能存在时滞，采用滞后一期的ESG重新回归，系数为-0.0003（t=-5.89），'
     '不仅缓解了反向因果的担忧，也说明ESG的风险治理效应具有一定的持续性。')
body('（5）剔除疫情冲击。2020—2021年新冠疫情对上市公司经营与风险产生了外生冲击，剔除这两年样本后，ESG的系数为-0.0004（t=-7.24）。'
     '（6）剔除直辖市样本。北京、上海、天津、重庆四个直辖市在政策环境与市场化程度上具有特殊性，剔除后ESG的系数为-0.0005（t=-8.61），'
     '绝对值反而略有上升。（7）控制省份×年份联合固定效应。为排除地区层面随时间变化的政策与经济冲击的干扰，在模型中进一步加入省份×年份固定效应，'
     'ESG的系数仍为-0.0004（t=-8.40）。（8）替换核心解释变量。采用华证ESG评级赋分（ESG_P）替代综合得分，系数为-0.0020（t=-8.11），'
     '表明ESG评级每提高一个等级，企业风险承担下降约0.0020，结论保持稳健。')
body('综合来看，上述八项检验均支持ESG表现降低企业风险承担的结论，基准结果具有较好的稳健性。')

rb = R['rob']


def rob_table(doc, keys, labels, caption):
    rows = [['ESG'] + [coef_str(rb[k][v]['coef'], rb[k][v]['p']) for k, v in keys],
            [''] + [f"({rb[k][v]['t']:.2f})" for k, v in keys],
            ['控制变量', '是', '是', '是', '是'],
            ['公司/年份固定效应', '是', '是', '是', '是'],
            ['观测数'] + [f"{rb[k]['N']:,}" for k, v in keys],
            ['组内R²'] + [f"{rb[k]['r2']:.4f}" for k, v in keys]]
    add_three_line_table(doc, ['变量'] + labels, rows, [3.4, 3.0, 3.0, 3.0, 3.0], font=8.5, caption=caption)
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8); p.paragraph_format.line_spacing = 1.0
    r = p.add_run('注：括号内为t值；各列均控制全部控制变量与相应固定效应。')
    set_run_font(r, size=8.5)


rob_table(doc, [('r1', 'esg'), ('r2', 'esg'), ('r3', 'esg'), ('r4', 'esg_l1')],
          ['（1）Risk_adj', '（2）RiskD', '（3）Risk5', '（4）滞后一期'],
          '表5  稳健性检验（一）：替换被解释变量与风险窗口')
rob_table(doc, [('r5', 'esg'), ('r6', 'esg'), ('r7', 'esg'), ('r8', 'esg_p')],
          ['（1）剔除疫情', '（2）剔除直辖市', '（3）省份×年份FE', '（4）ESG_P'],
          '表6  稳健性检验（二）：剔除特殊样本与更换度量')

heading(2, '4.5  内生性处理')
body('尽管双向固定效应模型能够控制不随时间变化的遗漏变量，但ESG表现与企业风险承担之间仍可能存在反向因果：'
     '风险承担水平较低的企业可能更有能力和意愿投入ESG实践，从而高估ESG的风险抑制效应。此外，测量误差也可能导致估计系数向零偏误。'
     '为此，本文采用工具变量法进行处理，结果见表7。')
iv = R['iv']
body(f"第（1）列为第一阶段回归结果。工具变量（同行ESG均值）的系数为{iv['first']['coef']:.4f}，t值为{iv['first']['t']:.2f}，"
     f"第一阶段F值为{iv['first']['F']:.1f}，远高于10的经验阈值，表明不存在弱工具变量问题。"
     f"第（2）列为第二阶段回归结果，ESG的拟合值系数为{iv['second']['coef']:.4f}，t值为{iv['second']['t']:.2f}，"
     f"在5%水平上显著为负（p={iv['second']['p']:.3f}），与基准回归结论一致。")
body('工具变量的估计系数绝对值大于基准回归，可能的原因在于：基准回归中的ESG存在经典测量误差，导致系数向零衰减；'
     '工具变量法通过提取ESG中由行业共同规范驱动的外生变异，校正了测量误差带来的衰减偏误。需要说明的是，'
     '同行ESG均值可能通过行业共同冲击影响企业风险承担，尽管本文已控制年份固定效应与行业×年份固定效应以吸收此类冲击，'
     '但排他性约束仍难以完全验证，因此对工具变量结果应审慎解读。')

rows7 = [['同行ESG均值', f"{iv['first']['coef']:.4f}***", ''],
         ['', f"({iv['first']['t']:.2f})", ''],
         ['ESG（拟合值）', '', f"{iv['second']['coef']:.4f}**"],
         ['', '', f"({iv['second']['t']:.2f})"],
         ['控制变量', '是', '是'],
         ['公司/年份固定效应', '是', '是'],
         ['第一阶段F值', f"{iv['first']['F']:.1f}", ''],
         ['观测数', f"{iv['first']['N']:,}", f"{iv['second']['N']:,}"]]
add_three_line_table(doc, ['变量', '（1）第一阶段', '（2）第二阶段'], rows7,
                     [4.6, 5.2, 5.2], font=9, caption='表7  工具变量两阶段最小二乘回归结果')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8); p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：第（1）列被解释变量为ESG，第（2）列被解释变量为企业风险承担（Risk）；括号内为t值。')
set_run_font(r, size=8.5)

# ============================ 第5章 ============================
doc.add_page_break()
heading(1, '第5章  进一步分析')
heading(2, '5.1  作用机制：大股东占款')
body('前文结果表明ESG表现能够显著降低企业风险承担，但其作用渠道尚待识别。依据H2，本文检验ESG表现是否通过抑制大股东资金占用发挥作用，结果见表8。'
     '第（1）列以其他应收款占比（Occupy）为被解释变量，ESG的系数为-0.00015（t=-3.88），在1%水平上显著，说明ESG表现越好，控股股东的资金占用程度越低，H2a得到支持。'
     '第（2）列在基准模型中加入大股东占款，Occupy的系数为0.0789（t=6.97），在1%水平上显著为正，表明资金占用越严重，企业风险承担水平越高；'
     '同时ESG的系数为-0.00043（t=-8.22），较基准回归略有下降但仍高度显著。')
body('上述结果与H2b的逻辑一致：ESG表现通过提高信息透明度、引入利益相关者监督，抑制了控股股东通过其他应收款占用上市公司资金的行为；'
     '资金占用减少后，企业现金流更为稳定、投资决策更为审慎，风险承担水平随之下降。'
     '按照中介效应的计算，该渠道可解释的效应约占总效应的2.7%，占比虽然不高，但考虑到大股东占款仅是第二类代理成本的一种表现形式，'
     '这一结果仍具有重要的理论含义：ESG的治理功能并非停留在“口号”层面，而是能够作用于具体的利益侵占行为。'
     '同时也应看到，ESG降低风险承担的渠道可能是多元的，声誉保险、融资约束缓解等路径有待未来研究进一步识别。')

mech = R['mech']
rows8 = [['ESG', coef_str(mech['m1']['esg']['coef'], mech['m1']['esg']['p']),
          coef_str(mech['m2']['esg']['coef'], mech['m2']['esg']['p'])],
         ['', f"({mech['m1']['esg']['t']:.2f})", f"({mech['m2']['esg']['t']:.2f})"],
         ['Occupy', '', coef_str(mech['m2']['Occupy']['coef'], mech['m2']['Occupy']['p'])],
         ['', '', f"({mech['m2']['Occupy']['t']:.2f})"],
         ['控制变量', '是', '是'],
         ['公司/年份固定效应', '是', '是'],
         ['观测数', f"{mech['m1']['N']:,}", f"{mech['m2']['N']:,}"],
         ['组内R²', f"{mech['m1']['r2']:.4f}", f"{mech['m2']['r2']:.4f}"]]
add_three_line_table(doc, ['变量', '（1）Occupy', '（2）Risk'], rows8,
                     [4.6, 5.2, 5.2], font=9, caption='表8  ESG表现影响企业风险承担的机制检验')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8); p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：第（1）列被解释变量为大股东占款（Occupy），第（2）列被解释变量为企业风险承担（Risk）。')
set_run_font(r, size=8.5)

heading(2, '5.2  异质性分析')
body('ESG表现的风险治理效应可能因企业特征而异。本文从产权性质、行业属性、杠杆水平与上市年龄四个维度进行分组检验，结果见表9。')
het = R['het']
body(f"（1）产权性质。国有企业与非国有企业中ESG的系数分别为{het['soe1']['esg']['coef']:.5f}（t={het['soe1']['esg']['t']:.2f}）与"
     f"{het['soe0']['esg']['coef']:.5f}（t={het['soe0']['esg']['t']:.2f}），均在1%水平上显著；交互项检验的p值为{het['diff_soe']['p']:.3f}，"
     '组间差异不显著。这表明ESG的风险抑制作用在不同产权性质的企业中普遍存在。')
body(f"（2）行业属性。重污染行业与非重污染行业中ESG的系数分别为{het['hp1']['esg']['coef']:.5f}（t={het['hp1']['esg']['t']:.2f}）与"
     f"{het['hp0']['esg']['coef']:.5f}（t={het['hp0']['esg']['t']:.2f}），前者仅在5%水平上显著且绝对值明显更小，交互项检验的p值为{het['diff_hp']['p']:.3f}。"
     '虽然组间差异在统计上并不显著，但经济意义上重污染企业的ESG风险抑制效应更弱，可能的原因在于这类企业的ESG投入更多出于合规压力，'
     '“工具性”动机强于“价值性”动机。')
body(f"（3）杠杆水平。以资产负债率中位数为界，高杠杆组与低杠杆组中ESG的系数分别为{het['lev1']['esg']['coef']:.5f}（t={het['lev1']['esg']['t']:.2f}）与"
     f"{het['lev0']['esg']['coef']:.5f}（t={het['lev0']['esg']['t']:.2f}），交互项系数为{het['diff_lev']['coef']:.5f}（t={het['diff_lev']['t']:.2f}，p={het['diff_lev']['p']:.3f}），"
     '表明ESG的风险抑制效应在高杠杆企业中更强。高杠杆企业面临更大的财务风险与外部监督压力，ESG所带来的声誉保险与融资便利对其边际价值更高。')
body(f"（4）上市年龄。以上市年龄中位数为界，老企业与年轻企业中ESG的系数分别为{het['age1']['esg']['coef']:.5f}（t={het['age1']['esg']['t']:.2f}）与"
     f"{het['age0']['esg']['coef']:.5f}（t={het['age0']['esg']['t']:.2f}），交互项系数为{het['diff_age']['coef']:.5f}（t={het['diff_age']['t']:.2f}，p={het['diff_age']['p']:.3f}），"
     '说明ESG的风险治理效应在上市时间较短的企业中更强。年轻企业治理体系尚不完善、信息不对称程度更高，ESG实践所传递的信号价值更大。')

rows9a = [['', '国有', '非国有', '重污染', '非重污染'],
          ['ESG', coef_str(het['soe1']['esg']['coef'], het['soe1']['esg']['p']),
           coef_str(het['soe0']['esg']['coef'], het['soe0']['esg']['p']),
           coef_str(het['hp1']['esg']['coef'], het['hp1']['esg']['p']),
           coef_str(het['hp0']['esg']['coef'], het['hp0']['esg']['p'])],
          ['', f"({het['soe1']['esg']['t']:.2f})", f"({het['soe0']['esg']['t']:.2f})",
           f"({het['hp1']['esg']['t']:.2f})", f"({het['hp0']['esg']['t']:.2f})"],
          ['观测数', f"{het['soe1']['N']:,}", f"{het['soe0']['N']:,}", f"{het['hp1']['N']:,}", f"{het['hp0']['N']:,}"],
          ['组内R²', f"{het['soe1']['r2']:.4f}", f"{het['soe0']['r2']:.4f}", f"{het['hp1']['r2']:.4f}", f"{het['hp0']['r2']:.4f}"]]
add_three_line_table(doc, ['变量', '（1）', '（2）', '（3）', '（4）'], rows9a,
                     [3.4, 3.0, 3.0, 3.0, 3.0], font=8.5,
                     caption='表9  异质性分析结果（一）：产权性质与行业属性')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6); p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：各组回归均控制公司固定效应、年份固定效应与全部控制变量；括号内为t值。')
set_run_font(r, size=8.5)

rows9b = [['', '高杠杆', '低杠杆', '老企业', '年轻企业'],
          ['ESG', coef_str(het['lev1']['esg']['coef'], het['lev1']['esg']['p']),
           coef_str(het['lev0']['esg']['coef'], het['lev0']['esg']['p']),
           coef_str(het['age1']['esg']['coef'], het['age1']['esg']['p']),
           coef_str(het['age0']['esg']['coef'], het['age0']['esg']['p'])],
          ['', f"({het['lev1']['esg']['t']:.2f})", f"({het['lev0']['esg']['t']:.2f})",
           f"({het['age1']['esg']['t']:.2f})", f"({het['age0']['esg']['t']:.2f})"],
          ['观测数', f"{het['lev1']['N']:,}", f"{het['lev0']['N']:,}", f"{het['age1']['N']:,}", f"{het['age0']['N']:,}"],
          ['组内R²', f"{het['lev1']['r2']:.4f}", f"{het['lev0']['r2']:.4f}", f"{het['age1']['r2']:.4f}", f"{het['age0']['r2']:.4f}"]]
add_three_line_table(doc, ['变量', '（1）', '（2）', '（3）', '（4）'], rows9b,
                     [3.4, 3.0, 3.0, 3.0, 3.0], font=8.5,
                     caption='表9（续）  异质性分析结果（二）：杠杆水平与上市年龄')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8); p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：各组回归均控制公司固定效应、年份固定效应与全部控制变量；括号内为t值。')
set_run_font(r, size=8.5)

heading(2, '5.3  ESG分项维度的分解')
body('ESG综合得分是环境、社会与治理三个维度的加总，不同维度的经济含义与作用机理存在差异。为识别风险治理效应的来源，'
     '本文将ESG分解为E、S、G三个分项得分分别进行回归，结果见表10与图4。')
body('环境维度（E）的系数为0.00003（t=0.86），未通过显著性检验；社会维度（S）的系数为-0.00010（t=-3.55），在1%水平上显著；'
     '治理维度（G）的系数为-0.00050（t=-11.52），不仅显著性最高，绝对值也远大于其他两个维度。'
     '这一结果表明，ESG的风险治理效应主要由治理维度驱动：良好的治理结构直接约束了管理层的过度投资与机会主义行为，'
     '并通过提高信息披露质量缓解了信息不对称，因而对风险承担的抑制作用最为直接。相比之下，环境与社会维度更多体现为长期的声誉投资，'
     '其风险抑制作用需要通过较长的传导链条才能显现，在短期内的边际效应有限。')
body('上述发现具有一定的政策含义：一方面，它提示企业在ESG实践中不应片面追求环境维度的“显性”投入，而应重视治理结构的实质性改善；'
     '另一方面，它也说明以综合得分衡量ESG可能掩盖不同维度之间的差异，未来研究有必要在维度层面展开更细致的分析。')

e3 = R['esg3']
rows10 = [['ESG', coef_str(e3['esg']['esg']['coef'], e3['esg']['esg']['p']),
           coef_str(e3['e_score']['e_score']['coef'], e3['e_score']['e_score']['p']),
           coef_str(e3['s_score']['s_score']['coef'], e3['s_score']['s_score']['p']),
           coef_str(e3['g_score']['g_score']['coef'], e3['g_score']['g_score']['p'])],
          ['', f"({e3['esg']['esg']['t']:.2f})", f"({e3['e_score']['e_score']['t']:.2f})",
           f"({e3['s_score']['s_score']['t']:.2f})", f"({e3['g_score']['g_score']['t']:.2f})"],
          ['控制变量', '是', '是', '是', '是'],
          ['公司/年份固定效应', '是', '是', '是', '是'],
          ['观测数', f"{e3['esg']['N']:,}", f"{e3['e_score']['N']:,}", f"{e3['s_score']['N']:,}", f"{e3['g_score']['N']:,}"],
          ['组内R²', f"{e3['esg']['r2']:.4f}", f"{e3['e_score']['r2']:.4f}", f"{e3['s_score']['r2']:.4f}", f"{e3['g_score']['r2']:.4f}"]]
add_three_line_table(doc, ['变量', '（1）ESG综合', '（2）E维度', '（3）S维度', '（4）G维度'], rows10,
                     [3.6, 3.0, 3.0, 3.0, 3.0], font=8.5, caption='表10  ESG分项维度对风险承担的影响')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6); p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：各列被解释变量均为企业风险承担（Risk）；括号内为t值。')
set_run_font(r, size=8.5)
add_figure(doc, os.path.join(OUT, 'fig4_esg3.png'), 11.2, '图4  E、S、G分项及综合得分的估计系数与95%置信区间')

heading(2, '5.4  ESG评级分歧的风险后果与调节作用')
body('ESG评级分歧是否具有经济后果，是检验ESG评级有效性的重要问题。表11第（1）列显示，评级分歧（Dis）的系数为0.00131（t=4.34），'
     '在1%水平上显著为正，表明评级分歧越大，企业风险承担水平越高。这与信息不确定性的逻辑一致：当不同评级机构对同一企业的ESG表现莫衷一是时，'
     '外部投资者面临更高的信息风险，企业的融资环境与经营预期更不稳定，从而推高其风险承担水平。')

dis = R['dis']
rows11 = [['Dis', coef_str(dis['d1']['Dis_w']['coef'], dis['d1']['Dis_w']['p']),
           coef_str(dis['d2']['Dis_w']['coef'], dis['d2']['Dis_w']['p']),
           coef_str(dis['d3']['Dis_w']['coef'], dis['d3']['Dis_w']['p']), '', ''],
          ['', f"({dis['d1']['Dis_w']['t']:.2f})", f"({dis['d2']['Dis_w']['t']:.2f})",
           f"({dis['d3']['Dis_w']['t']:.2f})", '', ''],
          ['ESG', '', coef_str(dis['d2']['esg']['coef'], dis['d2']['esg']['p']),
           coef_str(dis['d3']['esg_c']['coef'], dis['d3']['esg_c']['p']),
           coef_str(dis['d4']['esg']['coef'], dis['d4']['esg']['p']),
           coef_str(dis['d5']['esg']['coef'], dis['d5']['esg']['p'])],
          ['', '', f"({dis['d2']['esg']['t']:.2f})", f"({dis['d3']['esg_c']['t']:.2f})",
           f"({dis['d4']['esg']['t']:.2f})", f"({dis['d5']['esg']['t']:.2f})"],
          ['ESG×Dis', '', '', coef_str(dis['d3']['esgXdis_c']['coef'], dis['d3']['esgXdis_c']['p']), '', ''],
          ['', '', '', f"({dis['d3']['esgXdis_c']['t']:.2f})", '', ''],
          ['控制变量', '是', '是', '是', '是', '是'],
          ['公司/年份固定效应', '是', '是', '是', '是', '是'],
          ['观测数', f"{dis['d1']['N']:,}", f"{dis['d2']['N']:,}", f"{dis['d3']['N']:,}",
           f"{dis['d4']['N']:,}", f"{dis['d5']['N']:,}"],
          ['组内R²', f"{dis['d1']['r2']:.4f}", f"{dis['d2']['r2']:.4f}", f"{dis['d3']['r2']:.4f}",
           f"{dis['d4']['r2']:.4f}", f"{dis['d5']['r2']:.4f}"]]
add_three_line_table(doc, ['变量', '（1）', '（2）', '（3）', '（4）高分歧', '（5）低分歧'], rows11,
                     [3.2, 2.4, 2.4, 2.4, 2.5, 2.5], font=8.5,
                     caption='表11  ESG评级分歧的风险后果与调节效应')
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8); p.paragraph_format.line_spacing = 1.0
r = p.add_run('注：被解释变量为企业风险承担（Risk）；第（3）列中ESG与交互项均经中心化处理；括号内为t值。')
set_run_font(r, size=8.5)

body('第（2）列同时纳入ESG与评级分歧，二者系数分别为-0.00043（t=-8.20）与0.00107（t=3.62），说明评级分歧的风险推升效应独立于ESG水平而存在。'
     '第（3）列进一步加入ESG（中心化）与评级分歧的交互项，交互项系数为-0.00013（t=-2.49），在5%水平上显著为负，'
     '表明评级分歧越大，ESG表现的风险抑制作用越强，H3得到支持。')
body('为进一步呈现调节效应的经济含义，本文按评级分歧的中位数将样本分为高分歧组与低分歧组。第（4）列高分歧组中ESG的系数为-0.00050（t=-7.04），'
     '第（5）列低分歧组中ESG的系数为-0.00031（t=-3.49），前者绝对值约为后者的1.6倍；以分组虚拟变量构造交互项的回归（第（6）列）显示，'
     '交互项系数为-0.00026（t=-3.73），组间差异显著。')
body('上述结果说明，ESG评级分歧并非单纯的市场噪音：一方面，分歧本身构成了企业风险的重要来源；另一方面，在评级分歧较大的环境中，'
     '高ESG企业的风险缓释优势更为突出。这可能是因为，当评级信息噪音较大时，企业若仍能获得较高的ESG评价，往往意味着其在ESG领域进行了实质性投入，'
     '形成了可信的承诺，因而其声誉保险功能在不确定性环境中更具价值。这一发现为理解ESG治理效应的边界条件提供了新的视角。')

# ============================ 第6章 ============================
doc.add_page_break()
heading(1, '第6章  研究结论与政策建议')
heading(2, '6.1  研究结论')
body('本文以2009—2024年中国A股非金融、非ST上市公司为样本，采用公司—年份双向固定效应模型，系统考察了ESG表现对企业风险承担的影响及其作用渠道与边界条件。主要结论如下：')
body('第一，ESG表现显著降低了企业风险承担。基准回归中ESG的系数为-0.0004（t=-8.40），ESG每提高一个标准差，企业风险承担相对于样本均值下降约9.2%。'
     '在替换被解释变量、变换风险计算窗口、滞后核心解释变量、剔除疫情冲击与直辖市样本、控制省份×年份联合固定效应以及替换ESG度量方式后，'
     '结论依然稳健；工具变量两阶段最小二乘估计也支持这一判断。')
body('第二，ESG表现通过抑制大股东资金占用降低了企业风险承担。机制检验显示，ESG表现显著降低其他应收款占比，而资金占用水平的提高会显著推高企业风险承担，'
     '表明“ESG—抑制掏空—降低风险”的传导链条成立。')
body('第三，异质性分析表明，ESG的风险抑制效应在高杠杆企业与上市时间较短的企业中更强，在国有企业与非国有企业、重污染与非重污染企业之间则不存在显著差异，'
     '说明ESG的风险治理功能具有一定的普遍性。')
body('第四，拓展分析发现，ESG的风险治理效应主要由治理（G）维度驱动，环境（E）维度并不显著，社会（S）维度作用有限；'
     '同时，ESG评级分歧本身会显著提高企业风险承担，且在高分歧情境下ESG表现的风险抑制作用更强。')

heading(2, '6.2  政策建议')
body('基于上述结论，本文提出以下建议。第一，完善ESG信息披露制度，提升披露的实质性。监管部门应在现有可持续发展报告指引的基础上，'
     '进一步细化环境、社会与治理关键绩效指标的披露要求，减少选择性披露与“漂绿”空间，使ESG信息真正反映企业的可持续经营能力。')
body('第二，规范ESG评级市场，降低评级分歧。评级机构应提高评级方法与数据的透明度，监管部门可推动建立评级机构的准入与监督机制，'
     '并对评级结果的稳定性提出要求，以减少评级分歧给市场带来的信息摩擦。')
body('第三，引导企业重视治理维度的ESG建设。本文发现ESG的风险治理效应主要来自治理维度，企业应将ESG实践与内部控制、董事会治理、'
     '信息披露等基础性制度建设相结合，避免将ESG简单等同于环保投入或公益捐赠。')
body('第四，投资者应将ESG评级分歧纳入风险管理框架。在使用ESG评级时，投资者不仅应关注评级水平，还应关注不同机构评级的一致性，'
     '对评级分歧较大的企业保持审慎，并结合企业实际的治理结构与信息披露质量进行综合判断。')

heading(2, '6.3  研究不足与展望')
body('本文仍存在以下不足。第一，ESG评级分歧的度量仅基于华证与CNRDS两家机构，未来可纳入更多评级机构（如Wind、MSCI、富时罗素等），'
     '构造更为稳健的分歧指标。第二，受数据可得性的限制，本文对企业风险承担的度量主要基于会计盈余波动，'
     '未来可结合股票收益波动、违约距离等市场指标进行交叉验证。第三，本文识别出的代理成本渠道仅能解释总效应的一小部分，'
     'ESG影响风险承担的其他渠道（如融资约束缓解、分析师关注、媒体监督等）仍有待进一步挖掘。'
     '第四，尽管本文采用工具变量法缓解内生性，但排他性约束难以完全检验，未来可利用外生政策冲击构造准自然实验，以更干净地识别因果关系。')

# ============================ 参考文献 ============================
doc.add_page_break()
heading(1, '参考文献')
refs = [
    '[1] ALBUQUERQUE R, KOSKINEN Y, ZHANG C. Corporate social responsibility and firm risk: Theory and empirical evidence[J]. Review of Financial Studies, 2019, 32(11): 4451-4494.',
    '[2] CHRISTENSEN D M, SERAFEIM G, SIKOCHI A. Why is corporate virtue in the eye of the beholder? The case of ESG ratings[J]. The Accounting Review, 2022, 97(1): 147-175.',
    '[3] BERG F, KÖLBEL J F, RIGOBON R. Aggregate confusion: The divergence of ESG ratings[J]. Review of Finance, 2022, 26(6): 1315-1344.',
    '[4] GODFREY P C. The relationship between corporate philanthropy and shareholder wealth: A risk management perspective[J]. Academy of Management Review, 2005, 30(4): 777-798.',
    '[5] SHARFMAN M P, FERNANDO C S. Environmental risk management and the cost of capital[J]. Strategic Management Journal, 2008, 29(6): 569-592.',
    '[6] KIM Y, LI H, LI S. Corporate social responsibility and stock price crash risk[J]. Journal of Banking & Finance, 2014, 43: 1-13.',
    '[7] JENSEN M C, MECKLING W H. Theory of the firm: Managerial behavior, agency costs and ownership structure[J]. Journal of Financial Economics, 1976, 3(4): 305-360.',
    '[8] JOHN K, LITOV L, YEUNG B. Corporate governance and risk-taking[J]. Journal of Finance, 2008, 63(4): 1679-1728.',
    '[9] FACCIO M, MARCHICA M T, MURA R. Large shareholder diversification and corporate risk-taking[J]. Review of Financial Studies, 2011, 24(11): 3601-3641.',
    '[10] HADLOCK C J, PIERCE J R. New evidence on measuring financial constraints: Moving beyond the KZ index[J]. Review of Financial Studies, 2010, 23(5): 1909-1940.',
    '[11] PORTER M E, KRAMER M R. Creating shared value[J]. Harvard Business Review, 2011, 89(1/2): 62-77.',
    '[12] BARON R M, KENNY D A. The moderator-mediator variable distinction in social psychological research: Conceptual, strategic, and statistical considerations[J]. Journal of Personality and Social Psychology, 1986, 51(6): 1173-1182.',
    '[13] 高杰英, 褚剑, 秦帅, 郑登津. ESG表现能改善企业投资效率吗?[J]. 证券市场导报, 2021(11): 24-34.',
    '[14] 王波, 杨茂佳. ESG表现对企业价值的影响机制研究——来自我国A股上市公司的经验证据[J]. 软科学, 2022, 36(6): 78-84.',
    '[15] 晓芳, 兰凤云, 施博, 侯方宇. 上市公司的ESG评级会影响审计收费吗?——基于ESG评级事件的准自然实验[J]. 审计研究, 2021(3): 41-50.',
    '[16] 江艇. 因果推断经验研究中的中介效应与调节效应[J]. 中国工业经济, 2022(5): 100-120.',
    '[17] 温忠麟, 张雷, 侯杰泰, 刘红云. 中介效应检验程序及其应用[J]. 心理学报, 2004, 36(5): 614-620.',
    '[18] 余明桂, 李文贵, 潘红波. 管理者过度自信与企业风险承担[J]. 金融研究, 2013(1): 149-163.',
    '[19] 鞠晓生, 卢荻, 虞义华. 融资约束、营运资本管理与企业创新可持续性[J]. 经济研究, 2013(1): 4-16.',
]
for ref in refs:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.left_indent = Pt(24)
    pf.space_before = Pt(1)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.4
    r = p.add_run(ref)
    set_run_font(r, size=10.5)

# ============================ 附录 ============================
doc.add_page_break()
heading(1, '附  录')
heading(2, '附录A  数据处理与估计程序说明')
body('本文的全部数据处理与回归估计通过Python 3完成，主要步骤与实现方式如下：')
body('（1）数据合并。以股票代码与年度为键，将华证ESG季度评级按年度取均值后与上市公司控制变量数据合并，匹配成功48 987个观测；'
     '再将CNRDS ESG年度评级按同一键合并，用于构造评级分歧指标。合并前后均进行重复值检查，确保“股票代码—年度”唯一。')
body('（2）风险承担变量的构造。按公司分组，利用连续三年（t-2、t-1、t）的ROA计算标准差，剔除年度不连续或存在缺失的观测，'
     '并对计算结果在1%和99%分位缩尾。')
body('（3）双向固定效应估计。采用交替投影法（alternating projections）对变量进行公司与年份双重去均值，'
     '再以普通最小二乘法估计斜率系数，该算法与Stata中reghdfe命令的估计结果等价；标准误采用公司层面聚类稳健标准误，'
     '自由度调整考虑固定效应个数。')
body('（4）工具变量估计。在双重去均值后的数据上进行两阶段最小二乘估计，第一阶段以同行ESG均值及控制变量拟合ESG，'
     '第二阶段以拟合值替代ESG进行回归；标准误同样采用公司层面聚类稳健标准误。')
body('（5）绘图。图1为作者根据理论分析绘制；图2至图4基于估计结果绘制，其中图3为吸收固定效应与控制变量后的分箱散点图。')

heading(2, '附录B  主要变量的分布特征')
body('为便于复核，本文对主要连续变量进行了1%和99%分位的双侧缩尾。缩尾后企业风险承担的均值为0.0225、标准差为0.0246，'
     'ESG表现的均值为73.16、标准差为4.71，大股东占款均值为0.0138。缩尾处理未改变变量的分布形态与相对排序，'
     '主要结论对缩尾比例的选择不敏感。')

# ============================ 致谢 ============================
doc.add_page_break()
heading(1, '致  谢')
body('时光荏苒，本科阶段的学习生活即将画上句号。在论文完成之际，谨向所有给予我帮助与支持的师长、同学和家人致以诚挚的谢意。')
body('首先，感谢我的指导教师。从论文选题、框架设计、数据处理到最终定稿，老师都倾注了大量心血，提出了许多富有建设性的意见。'
     '老师严谨的治学态度、扎实的学术功底与宽厚的待人方式，使我受益终身。')
body('其次，感谢经济与管理学院的各位老师。正是他们在课堂上的悉心传授，使我具备了开展实证研究所需的理论基础与方法工具。'
     '同时感谢在数据收集与整理过程中提供帮助的同学，与他们的讨论使我少走了许多弯路。')
body('最后，感谢我的家人。他们一如既往的理解与支持，是我能够安心完成学业的最大动力。')
body('由于本人学识有限，论文中难免存在疏漏与不足，恳请各位老师批评指正。')

# ============================ 保存 ============================
settings = doc.settings.element
uf = OxmlElement('w:updateFields')
uf.set(qn('w:val'), 'true')
settings.append(uf)

out_path = os.path.join(BASE, 'output', 'ESG表现对企业风险承担的影响研究_毕业论文.docx')
doc.save(out_path)
print('saved', out_path)
