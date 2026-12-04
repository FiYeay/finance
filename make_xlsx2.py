# -*- coding: utf-8 -*-
"""向 回归结果表.xlsx 追加 异质性与机制 工作表"""
import sys, json
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

OUT = r'F:\12月27日\overrides'
XL = OUT + r'\回归结果表.xlsx'

sub = pd.read_csv(OUT + r'\hetero_subgroup_fdr.csv')
mech = pd.read_csv(OUT + r'\mechanism_exploratory.csv', keep_default_na=False, na_values=[])
mechv = json.load(open(OUT + r'\mech_verify.json', encoding='utf-8'))

HDR = PatternFill('solid', fgColor='1F4E79')
HF = Font(name='微软雅黑', bold=True, color='FFFFFF', size=10)
BF = Font(name='微软雅黑', size=10)
TF = Font(name='微软雅黑', size=13, bold=True)
THIN = Side(style='thin', color='BFBFBF')
BD = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CTR = Alignment(horizontal='center', vertical='center', wrap_text=True)
LFT = Alignment(horizontal='left', vertical='center', wrap_text=True)
GREEN = PatternFill('solid', fgColor='E2EFDA')
YELLOW = PatternFill('solid', fgColor='FFF2CC')
RED = PatternFill('solid', fgColor='FCE4E4')

wb = load_workbook(XL)


def sheet(name):
    if name in wb.sheetnames:
        del wb[name]
    return wb.create_sheet(name)


def header(ws, row, vals, widths=None):
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.fill, c.font, c.alignment, c.border = HDR, HF, CTR, BD
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(j)].width = w


def put(ws, r, vals, aligns=None):
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v)
        c.font, c.border = BF, BD
        c.alignment = CTR if (aligns is None or aligns[j - 1] == 'c') else LFT


# ---------- 07 异质性 ----------
ws = sheet('07_异质性检验')
ws['A1'] = '表  异质性检验：8 个维度、16 个分组的 DID 系数（含 BH-FDR 多重检验校正）'
ws['A1'].font = TF
ws['A2'] = '说明：基准回归不显著（控制变量后 p>0.2），本表用于诊断"平均效应不显著"的来源，不宣称因果异质性。'
ws['A2'].font = Font(name='微软雅黑', size=9, italic=True)
header(ws, 4, ['维度', '分组', 'DID 系数', '标准误', 't 值', 'p 值', 'FDR q 值', '观测值', '公司数', '判断'],
       [12, 16, 13, 11, 9, 10, 11, 11, 10, 16])
r = 5
for x in sub.itertuples():
    judge = 'FDR 后显著' if x.q_fdr < .1 else ('仅原始显著' if x.p < .1 else '不显著')
    put(ws, r, [x.dim, x.group, round(x.coef, 5), round(x.se, 5), round(x.t, 2), round(x.p, 4),
                round(x.q_fdr, 4), int(x.N), int(x.n_firms), judge])
    fill = RED if x.q_fdr < .1 else (YELLOW if x.p < .1 else None)
    if fill:
        for j in range(1, 11):
            ws.cell(row=r, column=j).fill = fill
    r += 1
r += 1
ws.cell(row=r, column=1, value='汇总：16 个分组回归，原始 10% 显著 3 个，FDR 校正后仍显著 0 个。'
        '（16 次检验在 10% 水平下，纯随机期望出现约 1.6 个显著）').font = Font(name='微软雅黑', size=10, bold=True)

# ---------- 08 机制 ----------
ws = sheet('08_机制分析')
ws['A1'] = '表  探索性机制分析：13 个渠道的 DID 系数'
ws['A1'].font = TF
ws['A2'] = '定位：基准回归不显著，本表仅为探索性（exploratory）证据，不宣称因果机制。'
ws['A2'].font = Font(name='微软雅黑', size=9, italic=True)
header(ws, 4, ['渠道变量', 'DID 系数', '标准误', 't 值', 'p 值', '观测值', '显著性'],
       [26, 13, 11, 9, 10, 11, 12])
r = 5
for x in mech.itertuples():
    put(ws, r, [x.channel, round(x.coef, 5), round(x.se, 5), round(x.t, 2), round(x.p, 4),
                int(x.N), x.stars if x.stars else '不显著'])
    if x.p < .01:
        for j in range(1, 8):
            ws.cell(row=r, column=j).fill = RED
    elif x.p < .1:
        for j in range(1, 8):
            ws.cell(row=r, column=j).fill = YELLOW
    r += 1

# ---------- 09 可信度筛查 ----------
ws = sheet('09_可信度筛查')
ws['A1'] = '表  显著渠道的三重筛查（安慰剂检验 + 平行趋势检验）'
ws['A1'].font = TF
header(ws, 3, ['渠道', 'DID 系数', 'p 值', '安慰剂经验 p', '平行趋势 p', '结论'],
       [22, 13, 10, 13, 12, 20])
rows = [
    ['资产负债率（Lev）', 0.01428, 0.0005, 0.010, 0.176, '通过三重检验（可信）'],
    ['总资产周转率（ATO）', -0.01971, 0.0186, 0.430, 0.419, '未通过（不稳健）'],
    ['经营费用率（AgC1_2）', -0.03753, 0.0763, '未做', 0.687, '仅平行趋势通过'],
    ['员工人数（Employ）', 259.622, 0.0453, '未做', '未做', '量纲过大，仅供参考'],
]
r = 4
for row in rows:
    put(ws, r, row, aligns=['l', 'c', 'c', 'c', 'c', 'c'])
    fill = GREEN if '可信' in row[5] else (RED if '不稳健' in row[5] else YELLOW)
    for j in range(1, 7):
        ws.cell(row=r, column=j).fill = fill
    r += 1
r += 1
ws.cell(row=r, column=1, value='判据：安慰剂经验 p<0.10 且平行趋势 p>0.10 方视为可信渠道。').font = \
    Font(name='微软雅黑', size=9, italic=True)

wb.save(XL)
print('已更新', XL)
print('工作表:', wb.sheetnames)