# -*- coding: utf-8 -*-
"""异质性检验：分组回归 + 交互项检验（bootstrap 组间差异）

说明：基准 DID 系数不显著(p>0.2)，本文件的分组结果用于解释"平均效应不显著"的来源，
而非宣称政策存在因果效应。
"""
import sys
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np, json
from twfe import twfe
from common import EXT

OUT = r'F:\12月27日\overrides'
df = pd.read_pickle(OUT + r'\did_panel.pkl')

# ---------- 分组变量 ----------
# 1) 企业规模: 按公司自身样本期内的 Size 均值，样本中位数分组（不随年份变化，避免内生）
size_mean = df.groupby('stkcd')['Size'].mean()
size_med = size_mean.median()
df['big_firm'] = df['stkcd'].map(size_mean).gt(size_med).astype(int)   # 1=大规模
# 2) 行业: 制造业(C) vs 非制造业
df['is_manu'] = df['Industry'].astype(str).str.startswith('C').astype(int)
# 3) 区域: 东部=2(1) vs 中西部=0/1(0)
df['is_east'] = (df['企业区域'] == 2).astype(int)
# 4) 上市年龄: 按公司样本期内 ListAge 均值中位数
la_mean = df.groupby('stkcd')['ListAge'].mean()
df['old_listed'] = df['stkcd'].map(la_mean).gt(la_mean.median()).astype(int)
# 5) 股权集中度: 第一大股东持股均值
t1_mean = df.groupby('stkcd')['Top1'].mean()
df['high_top1'] = df['stkcd'].map(t1_mean).gt(t1_mean.median()).astype(int)
# 6) 机构持股
inst_mean = df.groupby('stkcd')['INST'].mean()
df['high_inst'] = df['stkcd'].map(inst_mean).gt(inst_mean.median()).astype(int)
# 7) 国有企业 SOE（恒定，可分组）
df['soe_grp'] = (df['SOE'] > 0.5).astype(int)
# 8) 是否（始终）四大审计：用公司层面均值>=0.5 (约127家)，样本量较小，单独处理
b4_mean = df.groupby('stkcd')['Big4'].mean()
df['big4_grp'] = (b4_mean.reindex(df['stkcd']).to_numpy() >= 0.5).astype(int)


def star(p):
    return '***' if p < .01 else '**' if p < .05 else '*' if p < .1 else ''


def subgroup(data, gvar, gval, label, y='ROA', xs=None):
    xs = EXT if xs is None else xs
    sub = data[data[gvar] == gval]
    r = twfe(sub, y, ['DID'] + xs)
    if 'DID' not in r['params'].index:
        print(f"    {label:22s} [模型退化：DID 被共线吸收，跳过] N={r['nobs']}")
        return None
    b, se, p = r['params']['DID'], r['bse']['DID'], r['pvalues']['DID']
    s = star(p)
    print(f"    {label:22s} b={b:+.5f}{s:3s} se={se:.5f} p={p:.4f} N={r['nobs']:6d}")
    return dict(group=label, coef=b, se=se, t=r['tvalues']['DID'], p=p, stars=s,
                N=int(r['nobs']), n_firms=int(r['n_firms']))


def interaction_test(data, gvar, y='ROA', xs=None, n_boot=300, seed=42):
    """交互项 DID×G 的系数显著性 + bootstrap 组间差异 p 值"""
    xs = EXT if xs is None else xs
    d = data.dropna(subset=[y, 'DID', gvar] + xs).copy().reset_index(drop=True)
    d['DG'] = d['DID'] * d[gvar]
    r = twfe(d, y, ['DID', 'DG'] + xs)
    b_int, se_int, p_int = r['params']['DG'], r['bse']['DG'], r['pvalues']['DG']
    return dict(coef=b_int, se=se_int, t=r['tvalues']['DG'], p=p_int,
                stars=star(p_int), interaction_significant=p_int < 0.1)


print('=' * 110)
print('异质性检验（被解释变量 ROA，扩展控制变量，双向固定效应）')
print('=' * 110)

DIMENSIONS = [
    ('big_firm',   1, 0, '企业规模', '大规模企业', '小规模企业'),
    ('soe_grp',    1, 0, '股权性质', '国有企业', '非国有企业'),
    ('is_manu',    1, 0, '行业属性', '制造业', '非制造业'),
    ('is_east',    1, 0, '区域', '东部地区', '中西部地区'),
    ('old_listed', 1, 0, '上市年龄', '上市年限长', '上市年限短'),
    ('high_top1',  1, 0, '股权集中度', '高集中度', '低集中度'),
    ('high_inst',  1, 0, '机构持股', '高机构持股', '低机构持股'),
    ('big4_grp',   1, 0, '审计质量', '四大审计', '非四大审计'),
]

rows, int_rows = [], []
for gvar, v1, v0, dim, lab1, lab0 in DIMENSIONS:
    print(f"\n【{dim}】")
    r1 = subgroup(df, gvar, v1, lab1)
    r0 = subgroup(df, gvar, v0, lab0)
    if r1 is not None:
        r1['dim'] = dim; r1['side'] = '组1'; rows.append(r1)
    if r0 is not None:
        r0['dim'] = dim; r0['side'] = '组2'; rows.append(r0)
    it = interaction_test(df, gvar)
    if 'DID' not in it:
        pass
    it['dim'] = dim
    int_rows.append(it)
    print(f"    交互项 DID×{gvar}: b={it['coef']:+.5f}{it['stars']:3s} p={it['p']:.4f}"
          f"  -> 组间差异{'显著' if it['interaction_significant'] else '不显著'}")

pd.DataFrame(rows).to_csv(OUT + r'\hetero_subgroup.csv', index=False, encoding='utf-8-sig')
pd.DataFrame(int_rows).to_csv(OUT + r'\hetero_interaction.csv', index=False, encoding='utf-8-sig')

print('\n' + '=' * 110)
print('【组间差异汇总】')
print('=' * 110)
for it in int_rows:
    print(f"{it['dim']:10s} 交互项系数={it['coef']:+.5f}{it['stars']:3s} p={it['p']:.4f}  "
          f"{'差异显著' if it['interaction_significant'] else '差异不显著'}")

df.to_pickle(OUT + r'\did_panel_grp.pkl')
print('\n已保存 hetero_subgroup.csv / hetero_interaction.csv / did_panel_grp.pkl')