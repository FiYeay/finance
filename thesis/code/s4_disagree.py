# -*- coding: utf-8 -*-
"""s4_disagree.py —— 构造 ESG 评级分歧（华证 vs CNRDS），并检验其调节效应与机制"""
import pandas as pd, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import twfe, show

CN = r'F:\12月27日\123\finance\ESG合集\ESG合集\CNRDS ESG\上市公司ESG评级CNRDS.dta'
c = pd.read_stata(CN, convert_categoricals=False)
c = c.rename(columns={'股票代码': 'stkcd', '会计年度': 'year', 'ESG得分': 'esg_cn'})
c['stkcd'] = c['stkcd'].astype(int); c['year'] = c['year'].astype(int)
print('CNRDS years'); print(c.groupby('year').size().to_string())
print(c['esg_cn'].describe())

df = pd.read_pickle(r'F:\12月27日\123\finance\thesis\data\panel.pkl')
df = df.merge(c[['stkcd', 'year', 'esg_cn']], on=['stkcd', 'year'], how='left')
print('merged cn', df['esg_cn'].notna().sum())

# 年内标准化后取分歧（两评级机构标准化得分之差的绝对值/sqrt2 = 标准差）
def zyear(s, yr):
    m = s.groupby(yr).transform('mean'); sd = s.groupby(yr).transform('std')
    return (s - m) / sd
df['z_hz'] = zyear(df['esg'], df['year'])
df['z_cn'] = zyear(df['esg_cn'], df['year'])
df['Dis'] = (df['z_hz'] - df['z_cn']).abs() / np.sqrt(2)
print(df['Dis'].describe())
df['Dis_w'] = df['Dis'].clip(df['Dis'].quantile(.01), df['Dis'].quantile(.99))
df['esgXdis'] = df['esg'] * df['Dis_w']

df.to_pickle(r'F:\12月27日\123\finance\thesis\data\panel2.pkl')

CTRL = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
        'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare', 'Mfee', 'Occupy', 'Loss']
s = df[df.year >= 2009].copy()
print('\n=== 调节效应 ===')
show(twfe(s, 'Risk', ['esg', 'Dis_w', 'esgXdis'] + CTRL), ['esg', 'Dis_w', 'esgXdis'], 'Risk ~ ESG + Dis + ESGxDis')
show(twfe(s, 'Risk', ['esg', 'esgXdis'] + CTRL), ['esg', 'esgXdis'], 'Risk ~ ESG + ESGxDis')
show(twfe(s, 'Risk', ['Dis_w'] + CTRL), ['Dis_w'], 'Risk ~ Dis')
print('\n=== 机制候选 ===')
for m in ['Mfee', 'Occupy', 'INST', 'Lev', 'TobinQ', 'SA']:
    show(twfe(s, m, ['esg'] + CTRL), ['esg'], f'{m} ~ ESG')
print('\n=== 替换核心解释变量 ===')
show(twfe(s, 'Risk', ['esg_cn'] + CTRL), ['esg_cn'], 'Risk ~ CNRDS')