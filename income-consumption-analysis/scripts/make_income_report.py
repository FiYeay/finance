# -*- coding: utf-8 -*-
"""Step 3: build the Word analysis report embedding all charts."""
import json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

S = json.load(open("analysis_summary.json", encoding="utf-8"))
YEARS = [2020, 2021, 2022, 2023]
D = S["desc"]; R = S["R"]; M = S["M"]; C = S["C"]; GR = S["gr"]

NAVY = RGBColor(0x1F, 0x36, 0x5D)
ACCENT = RGBColor(0x1F, 0x5F, 0xA9)
GREY = RGBColor(0x59, 0x59, 0x59)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.0)
sec.top_margin = Cm(2.4); sec.bottom_margin = Cm(2.2)


def set_cjk(run, name="Microsoft YaHei"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


base = doc.styles["Normal"]
base.font.name = "Microsoft YaHei"
base.font.size = Pt(10.5)
base._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
base.paragraph_format.line_spacing = 1.55
base.paragraph_format.space_after = Pt(6)


def para(text, size=10.5, bold=False, color=None, align=None, space_after=6, space_before=0,
         indent=True, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = 1.55
    if align is not None:
        p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Pt(21)
    r = p.add_run(text)
    r.font.size = Pt(size); r.bold = bold; r.italic = italic
    if color is not None:
        r.font.color.rgb = color
    set_cjk(r)
    return p


def h1(text, num=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16); p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.3
    r = p.add_run((f"{num}  " if num else "") + text)
    r.font.size = Pt(14.5); r.bold = True; r.font.color.rgb = NAVY
    set_cjk(r)
    # bottom border
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "4"); bottom.set(qn("w:color"), "1F5FA9")
    pbdr.append(bottom); pPr.append(pbdr)
    return p


def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11); p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.35
    r = p.add_run(text)
    r.font.size = Pt(11.5); r.bold = True; r.font.color.rgb = ACCENT
    set_cjk(r)
    return p


def bullet(text, size=10.5):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Cm(0.85)
    r = p.add_run(text); r.font.size = Pt(size); set_cjk(r)
    return p


def add_figure(path, caption, width_cm=16.6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(path, width=Cm(width_cm))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(10)
    r = cp.add_run(caption)
    r.font.size = Pt(9); r.font.color.rgb = GREY; set_cjk(r)


def add_table(header, rows, widths=None, caption=None, font_size=9):
    if caption:
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.space_before = Pt(6); cp.paragraph_format.space_after = Pt(3)
        r = cp.add_run(caption); r.font.size = Pt(9); r.bold = True
        r.font.color.rgb = NAVY; set_cjk(r)
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = ""
        pp = hdr[i].paragraphs[0]
        pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pp.paragraph_format.space_after = Pt(1)
        pp.paragraph_format.line_spacing = 1.15
        rr = pp.add_run(h); rr.bold = True; rr.font.size = Pt(font_size)
        rr.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); set_cjk(rr)
        shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), "1F5FA9")
        hdr[i]._tc.get_or_add_tcPr().append(shd)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            pp = cells[i].paragraphs[0]
            pp.alignment = WD_ALIGN_PARAGRAPH.CENTER if i > 0 else WD_ALIGN_PARAGRAPH.LEFT
            pp.paragraph_format.space_after = Pt(1)
            pp.paragraph_format.line_spacing = 1.15
            rr = pp.add_run(str(v)); rr.font.size = Pt(font_size); set_cjk(rr)
            if ri % 2 == 1:
                shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), "EFF4FA")
                cells[i]._tc.get_or_add_tcPr().append(shd)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(8)
    return t


def callout(title, body, fill="EAF3FB"):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    cell.width = Cm(15.6)
    cell.text = ""
    p1 = cell.paragraphs[0]
    p1.paragraph_format.space_before = Pt(5); p1.paragraph_format.space_after = Pt(2)
    p1.paragraph_format.line_spacing = 1.35
    r1 = p1.add_run(title); r1.bold = True; r1.font.size = Pt(10.5)
    r1.font.color.rgb = NAVY; set_cjk(r1)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(5); p2.paragraph_format.line_spacing = 1.5
    r2 = p2.add_run(body); r2.font.size = Pt(10); set_cjk(r2)
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), fill); tcPr.append(shd)
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "bottom", "right"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), "C9DCEF"); borders.append(e)
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single"); left.set(qn("w:sz"), "18")
    left.set(qn("w:color"), "1F5FA9"); borders.append(left)
    tcPr.append(borders)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def f0(v):  # money no decimals
    return f"{v:,.0f}"


# ============================================================ 封面
p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(90)
r = p.add_run("中国分地区城镇居民收入与消费差异研究")
r.font.size = Pt(24); r.bold = True; r.font.color.rgb = NAVY; set_cjk(r)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
r = p.add_run("——基于 31 个省（区、市）2020—2023 年面板数据的可视化分析")
r.font.size = Pt(12.5); r.font.color.rgb = ACCENT; set_cjk(r)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(40)
r = p.add_run("地区差异 · 发展均衡性 · 消费能力与收入关系")
r.font.size = Pt(11.5); r.font.color.rgb = GREY; set_cjk(r)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(150)
r = p.add_run("数据范围：31 个省（区、市）× 4 年（2020—2023），共 124 个观测值")
r.font.size = Pt(9.5); r.font.color.rgb = GREY; set_cjk(r)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("指标：城镇居民人均可支配收入（X）、人均消费支出（Y）")
r.font.size = Pt(9.5); r.font.color.rgb = GREY; set_cjk(r)

doc.add_page_break()

# ============================================================ 一、摘要
h1("核心结论摘要", "一")

para("本报告基于 31 个省（区、市）2020—2023 年城镇居民人均可支配收入与人均消费支出数据，"
     "从地区差异、发展均衡性、消费能力与收入关系三个层面展开可视化分析，得到五项核心判断。")

h2("1. 收入水平呈“东部断层、中西部平台、东北垫底”的三级格局")
para("2023 年 31 省城镇居民人均可支配收入省均值为 %s 元。上海（%s 元）、北京（%s 元）构成第一梯队，"
     "分别为全国省均值的 %.2f 倍和 %.2f 倍；浙江、江苏、广东、福建、天津构成第二梯队（5.5—7.5 万元）；"
     "中西部及东北大部分省份集中在 3.6—5.2 万元区间，形成明显的“中西部平台”。最高省（上海）与最低省（黑龙江，%s 元）"
     "相差 %.2f 倍，绝对差达 %s 元。"
     % (f0(float(S["desc"]["2023"]["X"]["mean"])), f0(M["2023"]["上海"]), f0(M["2023"]["北京"]),
        M["2023"]["上海"] / float(S["desc"]["2023"]["X"]["mean"]),
        M["2023"]["北京"] / float(S["desc"]["2023"]["X"]["mean"]),
        f0(M["2023"]["黑龙江"]),
        float(S["desc"]["2023"]["X"]["max_min"]),
        f0(M["2023"]["上海"] - M["2023"]["黑龙江"])))

h2("2. 省际差距四年“高位平台化”，未出现收敛")
para("收入的变异系数由 2020 年 %.2f%% 微升至 2023 年 %.2f%%，泰尔指数由 %.4f 升至 %.4f，基尼系数由 %.4f 升至 %.4f；"
     "消费差距扩大更为明显，变异系数由 %.2f%% 升至 %.2f%%，基尼系数由 %.4f 升至 %.4f。四项指标一致表明："
     "2020—2023 年省际差距不但没有收窄，反而略有扩大。"
     % (D["2020"]["X"]["cv"] * 100, D["2023"]["X"]["cv"] * 100,
        D["2020"]["X"]["theil"], D["2023"]["X"]["theil"],
        S["gini"]["2020"]["X"], S["gini"]["2023"]["X"],
        D["2020"]["Y"]["cv"] * 100, D["2023"]["Y"]["cv"] * 100,
        S["gini"]["2020"]["Y"], S["gini"]["2023"]["Y"]))

h2("3. 差距的主体是“东 vs 中西部”，而非“南 vs 北”")
para("泰尔指数分解显示，四大区域“组间”差异解释了收入总差异的约一半（2023 年 51%，贡献 0.0154），"
     "而南北划分的组间部分仅 0.0020（约 6.7%）。差距的主体仍是“东 vs 中西部”，"
     "但南北差距正在快速扩大：南方高于北方的收入差由 2020 年 4,648 元扩大至 2023 年 6,342 元（+36%），"
     "同期“东部−西部”收入差由 15,771 元扩大至 18,436 元（+17%）——南北差距的扩大速度约为东西差距的两倍，"
     "值得作为新的观察维度。")

h2("4. 收入对消费具有强解释力，边际消费倾向稳定在 0.53—0.57")
para("2023 年截面回归为：消费 = 3,235 + 0.571 × 收入（R² = 0.947，t = 22.7）。即收入每增加 1 万元，"
     "消费约增加 5,709 元；收入水平可解释省际消费差异的 94.7%。四年间斜率由 0.526 稳步升至 0.571，"
     "对数弹性稳定在 0.88—0.94 之间，说明“收入决定消费”的结构高度稳定且边际消费倾向略有抬升。")

h2("5. 消费倾向（消费率）比收入水平稳定得多，但省际“消费意愿”存在系统性差异")
para("2023 年 31 省消费率介于 %.1f%%（西藏）至 %.1f%%（吉林）之间，省均 %.1f%%，变异系数仅 %.2f%%。"
     "北京（57.4%%）、上海（61.4%%）等高收入省份消费率显著低于均值，呈“高收入—低消费率”特征；"
     "吉林（71.1%%）、黑龙江（70.9%%）、湖北（70.0%%）等则相反，边际消费倾向更高、增收更能转化为消费。"
     % (float(R["2023"]["西藏"]), float(R["2023"]["吉林"]), float(D["2023"]["R"]["mean"]) * 100,
        D["2023"]["R"]["cv"] * 100))

callout("一句话总结",
        "省际收入与消费差距主要由“东部—中西部”的地理—经济结构决定，四年间未现收敛；"
        "收入几乎线性地决定消费（R²≈0.95），因此缩小消费差距的根本路径仍是缩小收入差距；"
        "而高收入省份偏低的消费率意味着，若能在社保、房价、预期等方面降低预防性储蓄动机，"
        "这些地区仍存在可观的消费释放空间。")

doc.add_page_break()

# ============================================================ 二、数据与方法
h1("数据、口径与分析方法", "二")

h2("2.1 数据来源与结构")
para("原始数据为《分地区城镇居民人均可支配收入与消费支出》面板，覆盖 31 个省（区、市），时间跨度 2020—2023 年，"
     "每个省份每年一组观测，共 124 条记录。变量包括：省份名称、省份编号（i = 1—31）、年份（year）、"
     "城镇居民人均可支配收入（X，元/人）、城镇居民人均消费支出（Y，元/人）。")
para("数据完整性检查：31 个省份 × 4 年 = 124 条记录，无缺失值；收入与消费均为正数，"
     "消费率（Y/X）全部落在 54.3%—72.8% 的合理区间，未发现异常值或需剔除的样本。")

h2("2.2 区域划分口径")
para("报告采用两套分组口径交叉验证：一是国家统计局的四大区域划分（东部 10 省、中部 6 省、西部 12 省、东北 3 省）；"
     "二是以秦岭—淮河为界的南北划分（北方 15 省、南方 16 省）。区域指标均为各省的简单算术平均（等权），"
     "由于缺少人口权重数据，未做人口加权，这一点在解读绝对水平时需要注意。")

add_table(
    ["区域", "包含省（区、市）", "省份数"],
    [["东部", "北京、天津、河北、上海、江苏、浙江、福建、山东、广东、海南", "10"],
     ["中部", "山西、安徽、江西、河南、湖北、湖南", "6"],
     ["西部", "内蒙古、广西、重庆、四川、贵州、云南、西藏、陕西、甘肃、青海、宁夏、新疆", "12"],
     ["东北", "辽宁、吉林、黑龙江", "3"],
     ["北方", "北京、天津、河北、山西、内蒙古、辽宁、吉林、黑龙江、山东、河南、陕西、甘肃、青海、宁夏、新疆", "15"],
     ["南方", "上海、江苏、浙江、安徽、福建、江西、湖北、湖南、广东、广西、海南、重庆、四川、贵州、云南、西藏", "16"]],
    widths=[1.6, 12.4, 1.6], caption="表 1  区域划分口径", font_size=8.5)

h2("2.3 分析方法")
para("报告综合使用描述统计、差异度量与回归分析三类方法，并全部以图表呈现：")
bullet("差异度量：变异系数（CV）、极差倍数（max/min）、基尼系数、泰尔指数；其中泰尔指数可分解为组间与组内两部分。")
bullet("消费能力刻画：消费率（Y/X）衡量相对消费意愿；边际消费倾向（MPC = ΔY/ΔX）与截面回归斜率衡量增量消费转化能力。")
bullet("关系建模：逐年截面 OLS 回归（消费对收入）、对数—对数弹性模型、含年份固定效应的混合面板回归。")
bullet("收敛检验：以 2020 年水平对 2020—2023 年均增速做回归，检验是否存在绝对 β 收敛。")

callout("关于基尼系数的说明",
        "本报告的基尼系数以 31 个省份为观测单元、按人均值等权计算，刻画的是“省际差距”，"
        "其数值（0.11—0.12）显著低于通常所说的居民个人收入基尼系数（约 0.46—0.47），二者口径不同，不可直接比较。"
        "该指标的意义在于观察省际差距的时间趋势，而非绝对水平。", fill="FFF8E7")

doc.add_page_break()

# ============================================================ 三、地区差异
h1("地区差异：收入与消费的空间格局", "三")

h2("3.1 横向对比：31 省的“收入—支出”双柱画像")
para("图 1 将 31 省按四大区域分组、组内按收入降序排列，蓝色为收入、橙色为消费。可以直观看到三个特征："
     "其一，柱长呈现明显的阶梯状衰减，从上海、北京（近 9 万元）一路降至黑龙江（3.65 万元），"
     "极差达 2.45 倍；其二，同一省份内消费柱（橙）与收入柱（蓝）的长度比高度一致，多数省份消费约为收入的 58%—68%，"
     "说明“消费随收入同步缩放”；其三，区域内部也存在显著分化——东部有上海、北京（约 9 万元），也有河北、海南（4.3 万元左右），"
     "东西部之间的重叠区间比想象中更宽。")

add_figure("charts/图01_横向簇状柱形_2023各省收入支出对比.png",
           "图 1  2023 年 31 省城镇居民人均可支配收入与消费支出（横向簇状柱形图）")

para("一个值得注意的细节是：西藏的收入排名（第 8 位，51,900 元）显著高于其经济发展水平的一般认知，"
     "这主要源于中央转移支付与特殊的工资政策；而其消费支出（28,858 元）仅排第 14 位，消费率 55.6% 为全国最低，"
     "呈现“高收入—低消费”的组合。相对地，甘肃收入垫底（39,833 元）但消费率高达 67.9%，"
     "意味着其居民在较低收入下已承担了较高的消费负担，储蓄缓冲空间最小。")

add_figure("charts/图16_横向柱形_2023收入排名.png",
           "图 2  2023 年 31 省人均可支配收入排名（横向柱形图，颜色区分区域）")

h2("3.2 纵向对比：区域维度的规模差异")
para("图 3 以纵向簇状柱形对比四大区域与南北两个维度在 2020 年与 2023 年的收入、支出水平。"
     "四大区域层面，东部 2023 年收入 6.25 万元，中部 4.48 万元、西部 4.41 万元、东北 4.00 万元；"
     "以东部为基准，中部为 72%、西部为 71%、东北仅 64%。中部与西部几乎完全重合，构成典型的“中西部平台”。"
     "南北层面，南方 2023 年收入 5.28 万元、北方 4.65 万元，南方高出 6,342 元。")

add_figure("charts/图02_纵向簇状柱形_四大区域与南北_收入支出.png",
           "图 3  四大区域与南北的收入—支出规模差异（2020 vs 2023，纵向簇状柱形图）")

para("值得强调的是，东北地区的“塌陷”不仅体现在水平上，也体现在结构上：其收入仅为东部的 64%，"
     "但消费率却高达 68.1%（四大区域中最高），说明在收入增长乏力的背景下，消费支出相对刚性，"
     "居民储蓄率被动压低。这与“低收入—高消费率”的典型特征一致，也意味着东北居民的收入增长对消费的边际拉动最强。")

h2("3.3 分年度演进：四大区域的四年轨迹")
para("图 4 将四大区域拆分到 4×2 个子图，深色柱为收入、浅色柱为消费。四条轨迹的共同特征是："
     "收入逐年单调上升，而消费在 2022 年普遍回落、2023 年反弹。其中东部消费由 2021 年 3.65 万元降至 2022 年 3.63 万元，"
     "2023 年反弹至 3.96 万元；东北由 2021 年 2.58 万元降至 2.42 万元，2023 年反弹至 2.72 万元。"
     "2022 年的回落反映了疫情对接触型消费的抑制，2023 年的反弹则体现了恢复性增长。")

add_figure("charts/图03_纵向簇状柱形_四大区域分年度.png",
           "图 4  四大区域分年度收入与消费（纵向簇状柱形图，单位：千元）")

para("一个容易被忽略的结构变化是：2023 年四大区域的消费均创四年新高，但消费率（消费/收入）呈现分化——"
     "东北由 2020 年 63.8% 升至 68.1%，东部由 60.7% 升至 63.3%，中部由 60.0% 升至 62.6%，西部由 63.3% 升至 63.4%。"
     "东北的消费率抬升最快，说明其消费恢复更多依靠“存量储蓄的释放”而非收入增长。")

doc.add_page_break()

# ============================================================ 四、消费能力与收入关系
h1("消费能力与收入的关系", "四")

h2("4.1 散点图：收入几乎线性地决定消费")
para("图 5 为 2023 年 31 省的“收入—消费”散点图。散点高度紧密地围绕拟合线分布，"
     "拟合方程为 消费 = 3,235 + 0.571 × 收入，R² = 0.947，斜率的 t 值达 22.7，统计上极为显著。"
     "这一结果的三个含义是：")
bullet("截距 3,235 元可理解为与收入水平无关的“刚性基本消费”，即在极端情况下收入归零时仍需维持的基本支出。")
bullet("斜率 0.571 即边际消费倾向：收入每增加 1 万元，消费平均增加 5,710 元，其余 4,290 元转化为储蓄或其他用途。")
bullet("R² = 0.947 意味着省际消费差异的 94.7% 可由收入水平解释，仅 5.3% 由消费偏好、物价、人口结构等非收入因素造成。")

add_figure("charts/图04_散点图_收入与消费_2023.png",
           "图 5  2023 年 31 省收入与消费散点图及线性拟合（散点图）")

para("偏离拟合线的省份恰好揭示了“非收入因素”的作用方向。位于拟合线上方（消费高于同收入水平应有值）的是甘肃、"
     "黑龙江、吉林、贵州等，这些省份消费率偏高、储蓄空间小；位于拟合线下方的是北京、上海、浙江、江苏等，"
     "这些省份收入高但消费率低，呈现明显的“高储蓄”特征。北京的收入比上海低 827 元，但消费却低 4,022 元，"
     "消费率相差 4.0 个百分点，说明两个一线城市的消费文化存在实质差异。")

h2("4.2 逐年对比：边际消费倾向的抬升")
para("图 6 将 2020—2023 年拆成四张小图。四条拟合线的斜率分别为 0.526、0.565、0.550、0.571，呈波动上行趋势；"
     "R² 始终保持在 0.933 以上，对数弹性稳定在 0.88—0.94。这说明“收入决定消费”的结构四年间非常稳定，"
     "而边际消费倾向的抬升（+0.045）表明居民在新增收入中用于消费的比例有所提高。")

add_figure("charts/图05_散点小多图_逐年收入消费关系.png",
           "图 6  2020—2023 年逐年收入—消费散点与拟合线（散点小多图）")

add_table(
    ["年份", "截距 a（元）", "斜率 b（MPC）", "标准误", "t 值", "R²", "对数弹性"],
    [[str(y), f"{S['regs'][str(y)]['a']:,.0f}", f"{S['regs'][str(y)]['b']:.3f}",
      f"{S['regs'][str(y)]['se_b']:.4f}", f"{S['regs'][str(y)]['t']:.1f}",
      f"{S['regs'][str(y)]['r2']:.3f}", f"{S['regs'][str(y)]['loglog_b']:.3f}"] for y in YEARS],
    widths=[1.5, 2.6, 2.6, 2.0, 1.8, 1.8, 2.4], caption="表 2  逐年截面回归结果：消费 = a + b × 收入", font_size=9)

para("混合面板回归（含年份固定效应）进一步给出收入弹性 0.908（标准误 0.025，R² = 0.928），"
     "即收入每提高 1%，消费平均提高约 0.91%，消费增长略慢于收入增长，符合“边际消费倾向递减”的一般规律，"
     "也解释了为何高收入省份的消费率反而更低。")

h2("4.3 四象限：收入水平与消费倾向的组合")
para("图 7 以 2023 年收入为横轴、消费率为纵轴，以两者均值为界划分四个象限。散点整体呈弱负相关（r = −0.32，"
     "拟合斜率 −0.94 个百分点/万元），即收入越高的省份消费率倾向越低。四个象限对应四类政策空间：")

add_figure("charts/图13_散点图_收入与消费倾向象限.png",
           "图 7  收入水平与消费倾向的四象限分布（散点图）")

bullet("右下（高收入 + 低消费率）：北京（57.4%）、上海（61.4%）、浙江（63.7%）、江苏（64.0%）。"
       "这类地区收入高但储蓄意愿强，消费潜力最大，但释放依赖社保完善与预期改善。")
bullet("左上（相对低收入 + 高消费率）：吉林（71.1%）、黑龙江（70.9%）、湖北（70.0%）。"
       "这类地区边际消费倾向高，收入每增加一元转化为消费的比例最高，增收政策的效果最直接。")
bullet("右上（高收入 + 高消费率）：天津（67.9%）、福建（67.1%）、广东（66.3%）。消费与收入同步活跃。")
bullet("左下（低收入 + 低消费率）：西藏（55.6%）、山东（58.7%）、安徽（58.8%）。消费意愿与能力同时受限。")

h2("4.4 绝对额视角：增收最多的省份未必花得最多")
para("图 8 展示了 2020—2023 年各省人均收入增加额（实心柱）与消费增加额（空心柱），右侧数字为“新增支出/新增收入”。"
     "北京、上海四年间人均分别增收 13,048 元、13,040 元，但只把其中的 70%、77% 转化为消费；"
     "而黑龙江（102%）、内蒙古（114%）、贵州（106%）、湖北（104%）、吉林（123%）的比值超过 100%，"
     "意味着消费增量超过了收入增量，其差额来自储蓄的动用或转移性收入的支撑。")

add_figure("charts/图14_横向柱形_绝对增收与增支.png",
           "图 8  2020—2023 年人均收入增加额与消费增加额对比（横向柱形图）")

callout("这一发现的政策含义",
        "高收入省份的“边际消费转化率”系统性低于中西部（北京 70%、上海 77%，而内蒙古 114%、吉林 123%），"
        "意味着同样的收入增量，投放到中西部能产生更大的消费拉动。但由于绝对收入基数差异，"
        "东部的绝对消费增量仍然更大（北京 9,138 元 vs 吉林 5,051 元），因此省际消费差距继续扩大。")

doc.add_page_break()

# ============================================================ 五、发展均衡性
h1("发展均衡性：差距的测度与分解", "五")

h2("5.1 四项差距指标的动态")
para("图 9 用四个指标（变异系数、极差倍数、基尼系数、泰尔指数）刻画省际差距的时间趋势。四个指标给出的结论"
     "高度一致：收入差距在 2020—2023 年呈“高位平台化”，消费差距则明显扩大。")

add_figure("charts/图06_折线图_地区差距动态_四指标.png",
           "图 9  四大差距指标动态与区域轨迹（折线图组合）")

add_table(
    ["指标", "2020 年", "2023 年", "变化", "判读"],
    [["收入变异系数 CV", f"{D['2020']['X']['cv']*100:.2f}%", f"{D['2023']['X']['cv']*100:.2f}%",
      f"+{(D['2023']['X']['cv']-D['2020']['X']['cv'])*100:.2f}pp", "基本持平，略升"],
     ["消费变异系数 CV", f"{D['2020']['Y']['cv']*100:.2f}%", f"{D['2023']['Y']['cv']*100:.2f}%",
      f"+{(D['2023']['Y']['cv']-D['2020']['Y']['cv'])*100:.2f}pp", "明显扩大"],
     ["收入极差倍数", f"{D['2020']['X']['max_min']:.2f}", f"{D['2023']['X']['max_min']:.2f}",
      f"{D['2023']['X']['max_min']-D['2020']['X']['max_min']:+.3f}", "稳定在 2.4—2.5 倍"],
     ["消费极差倍数", f"{D['2020']['Y']['max_min']:.2f}", f"{D['2023']['Y']['max_min']:.2f}",
      f"{D['2023']['Y']['max_min']-D['2020']['Y']['max_min']:+.2f}", "由 2.21 升至 2.25"],
     ["收入基尼系数", f"{S['gini']['2020']['X']:.4f}", f"{S['gini']['2023']['X']:.4f}",
      f"{S['gini']['2023']['X']-S['gini']['2020']['X']:+.4f}", "小幅上升"],
     ["消费基尼系数", f"{S['gini']['2020']['Y']:.4f}", f"{S['gini']['2023']['Y']:.4f}",
      f"{S['gini']['2023']['Y']-S['gini']['2020']['Y']:+.4f}", "上升更快"],
     ["收入泰尔指数×1000", f"{D['2020']['X']['theil']*1000:.1f}", f"{D['2023']['X']['theil']*1000:.1f}",
      f"{D['2023']['X']['theil']*1000-D['2020']['X']['theil']*1000:+.1f}", "高位平台"],
     ["消费泰尔指数×1000", f"{D['2020']['Y']['theil']*1000:.1f}", f"{D['2023']['Y']['theil']*1000:.1f}",
      f"{D['2023']['Y']['theil']*1000-D['2020']['Y']['theil']*1000:+.1f}", "明显扩大"]],
    widths=[4.2, 2.2, 2.2, 2.2, 4.4], caption="表 3  省际差距指标的期初与期末对比", font_size=9)

para("一个值得注意的例外是 2022 年：消费的极差倍数由 2021 年 2.34 骤降至 2.22，变异系数却继续上升。"
     "这是因为 2022 年高消费省份（上海、北京）的消费降幅更大（上海由 5.13 万元降至 4.81 万元），"
     "拉低了极值比，但中位数以下省份的消费也普遍下滑，导致整体离散度反而增加。")

h2("5.2 洛伦兹曲线：差距的分布形态")
para("图 10 给出 2020 年与 2023 年收入和消费的洛伦兹曲线。两条曲线都紧贴绝对平均线，"
     "视觉上差异极小，这与基尼系数仅 0.12 左右的事实一致——省际差距远小于个人收入差距。"
     "但将 2020 年与 2023 年叠加后可以看到，2023 年的曲线（实线）比 2020 年（半透明线）略微向下弯曲，"
     "消费曲线的下移幅度又大于收入曲线，与前述指标结论互相印证。")

add_figure("charts/图08_折线图_洛伦兹曲线.png",
           "图 10  2020 年与 2023 年收入、消费的洛伦兹曲线（折线图）")

h2("5.3 泰尔指数分解：差距主要来自“组间”还是“组内”？")
para("泰尔指数的可加分解性使其能够回答“差距主要来自哪里”。图 11 显示，按四大区域分解时，"
     "组间差异贡献了收入总差异的 51%—52%、消费总差异的 54%—55%，组内差异贡献其余约一半。"
     "这一结果有两层含义：一方面，区域划分确实捕捉到了差距的主要结构性来源（“东 vs 中西部”）；"
     "另一方面，仍有近一半的差距来自区域内部——例如东部内部的上海（8.95 万元）与河北（4.36 万元）相差一倍以上。")

add_figure("charts/图12_堆积柱形_泰尔指数分解.png",
           "图 11  泰尔指数的区域分解：组间与组内贡献（堆积柱形图）")

para("作为对照，图 11 中的红色折线表示按“南北”划分的组间部分。该部分仅为 0.0020 左右，"
     "占总差异的 6.7%，远低于四大区域的组间贡献（0.0154）。这说明南北差异虽然真实存在且在扩大，"
     "但并不是省际差距的主体——“东西差距”仍是主要矛盾。")

h2("5.4 收敛检验：低水平省份追赶得更快吗？")
para("若存在绝对 β 收敛，则 2020 年收入较低的省份应有更高的后续增速，散点应呈明显负相关。"
     "图 12 的结果并非如此：收入水平与年均增速的相关系数仅 0.117，消费仅 0.040，回归线近乎水平，"
     "统计上不存在显著的收敛关系。")

add_figure("charts/图11_散点图_收敛检验.png",
           "图 12  收敛检验：2020 年水平与 2020—2023 年均增速（散点图）")

para("少数“追赶型”省份可用特殊因素解释：西藏收入年均增速 8.0% 居全国首位，主要源于中央转移支付与基础设施投资；"
     "湖北 7.0% 的高增速则与 2020 年疫情冲击造成的低基数有关（2020 年湖北消费率异常）。"
     "剔除这两个特例后，中西部省份的增速仅略高于东部，差距收窄的速度极慢，短期内难以看到实质性收敛。")

h2("5.5 增速结构：消费增长快于收入增长是普遍现象")
para("图 13 对比了各省 2020—2023 年收入与消费的年均复合增速。31 省中有 22 省的消费增速高于收入增速，"
     "这解释了为何消费率整体抬升。收入增速方面，西藏（8.0%）、湖北（7.0%）、安徽（6.4%）、浙江（6.2%）领先，"
     "吉林（3.9%）、辽宁（4.4%）、青海（4.4%）垫底；消费增速方面，湖北（11.2%）、内蒙古（10.5%）、贵州（10.4%）"
     "恢复最快，青海（1.4%）、甘肃（3.2%）、山东（3.5%）最慢。")

add_figure("charts/图10_横向柱形_收入与消费年均增速.png",
           "图 13  31 省收入与消费年均复合增速对比（横向柱形图）")

para("值得注意的是，山东与甘肃出现了“收入增长不慢、消费增长很慢”的组合（收入增速 5.7%/5.6%，"
     "消费增速仅 3.5%/3.2%），其消费率分别下降 3.8 和 4.9 个百分点，是四年间消费率下滑最多的省份之一。"
     "这与两省在此期间房价、教育等刚性支出预期变化有关，也提示单纯增收未必能自动转化为消费。")

h2("5.6 南北分化：一个正在强化的新维度")
para("图 14 以纵向簇状柱形逐年对比南北方收入与消费。南方在两项指标上均全面领先，且差距持续走阔："
     "收入差由 2020 年 4,648 元扩大至 2023 年 6,342 元（+36%），消费差由 2,489 元扩大至 4,015 元（+61%）。"
     "作为对照，同期“东部−西部”收入差由 15,771 元扩大至 18,436 元（+17%）。两处差距都在扩大，"
     "但南北差距的扩大速度约为东西差距的两倍——这提示“南北”正在成为一个与“东西”并列、且演化更快的新分化维度。")

add_figure("charts/图15_纵向簇状柱形_南北逐年对比.png",
           "图 14  南北方人均收入与支出逐年对比（纵向簇状柱形图）")

doc.add_page_break()

# ============================================================ 六、结论与建议
h1("结论与政策启示", "六")

h2("6.1 主要结论")
bullet("地区差异显著且呈三级格局：上海、北京（约 9 万元）—东部第二梯队（5.5—7.5 万元）—中西部与东北（3.6—5.2 万元）；"
       "最高与最低相差 2.45 倍，绝对差 5.3 万元。")
bullet("四年间未出现收敛：收入差距高位平台化（CV 26.3%→26.6%），消费差距明显扩大（CV 23.2%→24.5%）。")
bullet("差距主体是“东 vs 中西部”而非“南 vs 北”：四大区域组间贡献约 51%，南北组间仅约 6.7%；但南北差距扩大更快（+36% vs +17%）。")
bullet("收入几乎线性地决定消费：R² = 0.947，边际消费倾向 0.571 且四年间稳步抬升，对数弹性稳定在 0.91 左右。")
bullet("消费倾向比收入水平稳定：消费率集中在 55.6%—71.1%，变异系数仅 6.1%；高收入省份消费率系统性偏低。")
bullet("绝对额视角下，高收入省份的边际消费转化率反而更低（北京 70%、上海 77% vs 内蒙古 114%、吉林 123%），"
       "这是省际消费差距持续扩大的直接机制。")

h2("6.2 政策启示")
para("第一，缩小消费差距的根本在于缩小收入差距。由于收入可解释消费差异的 94.7%，任何试图绕开收入、"
     "仅靠刺激消费的政策都难以持续。对中西部与东北而言，提高收入水平（产业转移、就业结构升级、"
     "提高劳动报酬占比）是释放消费的前提。")
para("第二，对“高收入—低消费率”省份，重点在于降低预防性储蓄动机。北京、上海、浙江、江苏的消费率比同收入水平"
     "的应有值低 3—6 个百分点，其背后是房价、教育、养老等远期支出压力。完善社会保障、发展服务消费、"
     "稳定房价预期，比直接发放消费券更具长效性。")
para("第三，对“低收入—高消费率”省份，增收的边际效果最强。吉林、黑龙江、湖北的边际消费转化率超过 100%，"
     "意味着每增加 1 元收入几乎全部（甚至超额）转化为消费。在这些地区实施就业扶持、最低工资调整、"
     "转移支付等增收政策，其消费乘数效应最大。")
para("第四，警惕南北分化的加速。南方与北方的收入差四年扩大 36%、消费差扩大 61%，扩大速度约为东西差距（+17%）的两倍，"
     "尽管南北组间差异在泰尔分解中的占比仍小。需要在区域协调政策中，把“南北”作为一个与“东西”并列的观察维度。")

h2("6.3 研究局限")
bullet("样本为省级宏观人均数据，无法反映省内的城乡、群体内部分化；省际基尼系数不可与个人收入基尼系数直接比较。")
bullet("区域均值为简单算术平均，未按人口加权，人口大省与小省份权重相同，可能高估小省份的影响。")
bullet("时间跨度仅 4 年（2020—2023），恰好覆盖疫情冲击与恢复期，结论可能受短期波动影响，不宜直接外推为长期趋势。")
bullet("截面回归反映的是相关关系而非因果关系，收入与消费可能存在双向因果（消费也通过乘数效应影响收入）。")
bullet("南北划分采用秦岭—淮河口径，不同文献对个别省份（如安徽、江苏）的归属存在差异，可能影响南北对比的具体数值。")

# 尾注
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(20)
r = p.add_run("数据来源：《分地区城镇居民人均可支配收入与消费支出》（31 省 × 2020—2023 年）。"
              "全部图表由 Python（matplotlib）绘制，统计计算基于省级面板数据完成。")
r.font.size = Pt(8.5); r.font.color.rgb = GREY; set_cjk(r)

# 页脚页码
footer = sec.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run()
fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
run.font.size = Pt(9); run.font.color.rgb = GREY

doc.save("分地区城镇居民收入与消费差异分析报告.docx")
print("saved docx")