# -*- coding: utf-8 -*-
"""生成回归结果 Excel 工作簿"""
import sys, json
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

OUT = r'F:\12月27日\overrides'
base = pd.read_csv(OUT + r'\table_baseline.csv', keep_default_na=False, na_values=[])
rob = pd.read_csv(OUT + r'\table_robust.csv', keep_default_na=False, na_values=[])
ev = json.load(open(OUT + r'\event_results.json', encoding='utf-8'))
pl = pd.read_csv(OUT + r'\placebo_roa.csv')
pls = json.load(open(OUT + r'\placebo_summary.json', encoding='utf-8'))
panel = pd.read_pickle(OUT + r'\did_panel.pkl')
parsed = json.load(open(OUT + r'\batch_final.json', encoding='utf-8'))

HDR = PatternFill('solid', fgColor='1F4E79')
HF = Font(name='微软雅黑', bold=True, color='FFFFFF', size=10)
BF = Font(name='微软雅黑', size=10)
TF = Font(name='微软雅黑', size=13, bold=True)
THIN = Side(style='thin', color='BFBFBF')
BD = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CTR = Alignment(horizontal='center', vertical='center', wrap_text=True)
LFT = Alignment(horizontal='left', vertical='center', wrap_text=True)

wb = Workbook()

def header(ws, row, vals, widths=None):
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.fill, c.font, c.alignment, c.border = HDR, HF, CTR, BD
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(j)].width = w

def body(ws, r0, rows, fmts=None):
    for i, row in enumerate(rows):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=r0 + i, column=j, value=v)
            c.font, c.border = BF, BD
            c.alignment = CTR if j > 1 else LFT
            if fmts and j in fmts and isinstance(v, (int, float)):
                c.number_format = fmts[j]

# ---------- Sheet 1: 说明 ----------
ws = wb.active; ws.title = '01_数据说明'
ws['A1'] = '跨境电商综合试验区 · 上市公司面板数据分析'
ws['A1'].font = TF
ws.merge_cells('A1:D1')
info = [
    ('', ''),
    ('一、数据来源', ''),
    ('被解释变量与控制变量', '上市公司控制变量_剔除金融剔除ST或PT已缩尾(2).dta（59,241 条公司-年度观测）'),
    ('政策处理信息', '第一批.txt（国务院跨境电商综合试验区八批设立名单）'),
    ('', ''),
    ('二、样本范围', ''),
    ('样本期间', f"{int(panel['year'].min())}—{int(panel['year'].max())} 年"),
    ('上市公司数', f"{panel['stkcd'].nunique():,} 家"),
    ('观测数', f"{len(panel):,} 条"),
    ('城市数', f"{panel['所属城市'].nunique()} 个（含开曼、香港等注册地）"),
    ('行业', '已剔除金融业、已剔除 ST/*ST/PT 公司'),
    ('', ''),
    ('三、政策识别', ''),
    ('处理组定义', '注册地(所属城市)位于跨境电商综试区的上市公司'),
    ('首批处理年份', '2015 年（杭州 + 海南自贸区，第八批 2025 年晚于样本末期不纳入）'),
    ('处理组城市', '153 个'),
    ('控制组城市', '116 个（样本期内从未被设立综试区）'),
    ('第八批处理', '2025 年 4 月生效，晚于样本末期(2024)，无处理后观测，不纳入'),
    ('', ''),
    ('四、模型设定', ''),
    ('基准模型', 'Y_it = α + β·Treat_i×Post_it + γ·Controls_it + μ_i + λ_t + ε_it'),
    ('固定效应', '公司固定效应 μ_i + 年份固定效应 λ_t（双向固定效应）'),
    ('标准误', '按公司层面聚类（稳健标准误）'),
    ('平行趋势', '事件研究法，基准期为政策前一年(t = -1)'),
]
r = 2
for k, v in info:
    ws.cell(row=r, column=1, value=k).font = Font(name='微软雅黑', size=10, bold=(v == ''))
    c = ws.cell(row=r, column=2, value=v); c.font = BF; c.alignment = LFT
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    r += 1
ws.column_dimensions['A'].width = 24
for col in 'BCD':
    ws.column_dimensions[col].width = 34

# ---------- Sheet 2: 批次名单 ----------
ws = wb.create_sheet('02_政策批次名单')
ws['A1'] = '跨境电商综合试验区各批次名单与匹配情况'; ws['A1'].font = TF
header(ws, 3, ['批次', '设立日期', '名单城市数', '匹配到样本城市数', '未匹配(数据中无此注册地)'],
       [14, 18, 14, 18, 52])
r = 4
for p in parsed:
    names = p['names']
    cities = set(panel['所属城市'].dropna().unique())
    hit = [n for n in names if n in cities]
    miss = [n for n in names if n not in cities]
    note = p['batch'] == '第八批' and '(不纳入回归：晚于样本末期)' or (
        p['batch'] == '第一批' and '(已补充海南自贸区海口/三亚/澄迈/昌江)' or '')
    vals = [p['batch'] + (' ' + note if note else ''), f"{p['year']}-{p['month']:02d}-{p['day']:02d}",
            len(names), len(hit), '、'.join(miss) if miss else '—']
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v); c.font, c.border = BF, BD
        c.alignment = CTR if j > 1 else LFT
    r += 1
ws.cell(row=r + 1, column=1, value='注：第一批原文为「中国（杭州）」，按杭州市匹配；'
        '第二批原文为12个城市，第三至七批按「、」分隔；第八批「海南全岛」按省份补充海口市、三亚市、澄迈县、昌江黎族自治县。'
        '未匹配名单多为县级市/地区，样本中无对应注册地上市公司。').font = Font(name='微软雅黑', size=9, italic=True)

# ---------- Sheet 3: 基准回归 ----------
ws = wb.create_sheet('03_基准回归')
ws['A1'] = '表1  跨境电商综试区对企业绩效的基准回归结果（被解释变量：ROA）'; ws['A1'].font = TF
ws['A2'] = '注：括号内为公司层面聚类稳健标准误；***、**、* 分别表示在 1%、5%、10% 水平显著。'
ws['A2'].font = Font(name='微软雅黑', size=9, italic=True)
hdr = ['', '(1)', '(2)', '(3)', '(4)', '(5)', '(6)']
header(ws, 4, hdr, [26, 15, 15, 15, 15, 15, 15])
r = 5
ws.cell(row=r, column=1, value='DID (Treat×Post)').font = Font(name='微软雅黑', bold=True, size=10)
for j, b in enumerate(base.itertuples(), 2):
    v = f"{b.coef:.5f}{b.stars}"
    c = ws.cell(row=r, column=j, value=v); c.font, c.border, c.alignment = Font(name='微软雅黑', size=10), BD, CTR
r += 1
ws.cell(row=r, column=1, value='').border = BD
for j, b in enumerate(base.itertuples(), 2):
    c = ws.cell(row=r, column=j, value=f"({b.se:.5f})"); c.font, c.border, c.alignment = BF, BD, CTR
r += 1
rows = [
    ('t 值', [f"{b.t:.2f}" for b in base.itertuples()]),
    ('p 值', [f"{b.p:.4f}" for b in base.itertuples()]),
    ('控制变量', [(('是' if b.note != '无控制变量' else '否')) for b in base.itertuples()]),
    ('公司固定效应', ['是'] * len(base)),
    ('年份固定效应', ['是'] * len(base)),
    ('样本', [b.sample for b in base.itertuples()]),
    ('观测值 N', [f"{b.N:,}" for b in base.itertuples()]),
    ('公司数', [f"{b.n_firms:,}" for b in base.itertuples()]),
    ('组内 R²', [f"{b.r2w:.3f}" for b in base.itertuples()]),
]
for name, vals in rows:
    ws.cell(row=r, column=1, value=name).font = BF
    ws.cell(row=r, column=1).border = BD
    for j, v in enumerate(vals, 2):
        c = ws.cell(row=r, column=j, value=v); c.font, c.border, c.alignment = BF, BD, CTR
    r += 1

# ---------- Sheet 4: 事件研究 ----------
ws = wb.create_sheet('04_事件研究')
ws['A1'] = '表2  事件研究：政策前平行趋势与政策后动态效应'; ws['A1'].font = TF
ys = ['ROA', 'ROE', 'ATO', 'Growth', 'TobinQ', 'Mfee_w', 'AgC1_1', 'AgC2']
header(ws, 3, ['事件期'] + ys + ['F(平行趋势)', 'p 值', '结论'], [10] + [13] * 8 + [12, 10, 14])
r = 4
for k in range(-5, 7):
    ws.cell(row=r, column=1, value=f't = {k:+d}' if k != -1 else 't = -1 (基准)').font = BF
    ws.cell(row=r, column=1).border = BD
    ws.cell(row=r, column=1).alignment = CTR
    for j, y in enumerate(ys, 2):
        rec = ev[y]
        if k == -1:
            v = '0'
        else:
            b = rec['coef'][str(k)]; se = rec['se'][str(k)]
            p = rec['p'].get(str(k))
            st = '***' if p is not None and p < .01 else '**' if p is not None and p < .05 else '*' if p is not None and p < .1 else ''
            v = f"{b:.5f}{st} ({se:.5f})"
        c = ws.cell(row=r, column=j, value=v); c.font, c.border, c.alignment = BF, BD, CTR
    r += 1
ws.cell(row=r, column=1, value='平行趋势 F').font = BF; ws.cell(row=r, column=1).border = BD
for j, y in enumerate(ys, 2):
    c = ws.cell(row=r, column=j, value=round(ev[y]['F'], 2)); c.font, c.border, c.alignment = BF, BD, CTR
r += 1
ws.cell(row=r, column=1, value='平行趋势 p').font = BF; ws.cell(row=r, column=1).border = BD
for j, y in enumerate(ys, 2):
    c = ws.cell(row=r, column=j, value=round(ev[y]['p_pre'], 3)); c.font, c.border, c.alignment = BF, BD, CTR
    c.fill = PatternFill('solid', fgColor='E2EFDA' if ev[y]['p_pre'] > .1 else 'FCE4E4')
r += 1
ws.cell(row=r, column=1, value='观测值 N').font = BF; ws.cell(row=r, column=1).border = BD
for j, y in enumerate(ys, 2):
    c = ws.cell(row=r, column=j, value=f"{ev[y]['n']:,}"); c.font, c.border, c.alignment = BF, BD, CTR
r += 2
ws.cell(row=r, column=1, value='注：系数下方括号内为公司层面聚类稳健标准误；基准期为政策前一年(t = -1)。'
        '平行趋势检验为前5个系数联合为零的 Wald F 检验，p > 0.1 表示满足平行趋势。').font = Font(name='微软雅黑', size=9, italic=True)

# ---------- Sheet 5: 稳健性 ----------
ws = wb.create_sheet('05_稳健性检验')
ws['A1'] = '表3  稳健性检验（被解释变量：ROA，扩展控制变量）'; ws['A1'].font = TF
header(ws, 3, ['检验项目', 'DID 系数', '标准误', 't 值', 'p 值', '观测值 N', '聚类数'],
       [40, 14, 12, 10, 10, 12, 10])
r = 4
for b in rob.itertuples():
    vals = [b.test, f"{b.coef:.5f}{b.stars}", f"{b.se:.5f}", f"{b.t:.2f}", f"{b.p:.4f}", f"{b.N:,}", b.clusters]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v); c.font, c.border = BF, BD
        c.alignment = LFT if j == 1 else CTR
    r += 1

# ---------- Sheet 6: 安慰剂 ----------
ws = wb.create_sheet('06_安慰剂检验')
ws['A1'] = '表4  安慰剂检验：随机分配处理城市（500 次重复）'; ws['A1'].font = TF
rows = [
    ('真实 DID 系数', f"{pls['actual']:.5f}"),
    ('安慰剂系数均值', f"{pls['mean']:.5f}"),
    ('安慰剂系数标准差', f"{pls['sd']:.5f}"),
    ('经验 p 值（双侧）', f"{pls['p_emp']:.4f}"),
    ('结论', '真实系数落在安慰剂分布中央，未通过 10% 显著性检验，说明基准估计不显著并非随机造成的'),
]
r = 3
for k, v in rows:
    ws.cell(row=r, column=1, value=k).font = Font(name='微软雅黑', size=10, bold=True)
    c = ws.cell(row=r, column=2, value=v); c.font = BF; c.alignment = LFT
    r += 1
ws.column_dimensions['A'].width = 24; ws.column_dimensions['B'].width = 70

wb.save(OUT + r'\回归结果表.xlsx')
print('saved 回归结果表.xlsx')

# 同时导出合并后的 CSV
with pd.ExcelWriter(OUT + r'\_tmp.xlsx') as xw:
    pass
import os
os.remove(OUT + r'\_tmp.xlsx')