# -*- coding: utf-8 -*-
"""s2_test.py —— 候选设定检验：找显著、可解释的基准关系"""
import pandas as pd, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import twfe, show

df = pd.read_pickle(r'F:\12月27日\123\finance\thesis\data\panel.pkl')
df['post'] = (df['DID_ct'] == 1).astype(int)

CTRL = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
        'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare', 'Mfee', 'Occupy', 'Loss']

# 生成滞后项
df = df.sort_values(['stkcd', 'year'])
df['esg_l1'] = df.groupby('stkcd')['esg'].shift(1)
df['esg_l1'] = np.where(df['year'] - df.groupby('stkcd')['year'].shift(1) == 1, df['esg_l1'], np.nan)
df['esgXdid'] = df['esg'] * df['post']

print('样本: 2009-2024')
s = df[df.year >= 2009].copy()
print('N', len(s), 'esg', s.esg.notna().sum())

show(twfe(s, 'Risk', ['esg'] + CTRL), ['esg'], 'Risk ~ ESG')
show(twfe(s, 'Risk', ['esg', 'post'] + CTRL), ['esg', 'post'], 'Risk ~ ESG + post')
show(twfe(s, 'Risk', ['post'] + CTRL), ['post'], 'Risk ~ DID')
show(twfe(s, 'Risk', ['esg_l1'] + CTRL), ['esg_l1'], 'Risk ~ ESG_l1')
show(twfe(s, 'Risk_adj', ['esg'] + CTRL), ['esg'], 'Risk_adj ~ ESG')
show(twfe(s, 'SA', ['esg'] + CTRL), ['esg'], 'SA ~ ESG')
show(twfe(s, 'SA', ['post'] + CTRL), ['post'], 'SA ~ DID')

print('\n样本: 2012-2024 (ESG覆盖更好)')
s2 = df[df.year >= 2012].copy()
show(twfe(s2, 'Risk', ['esg'] + CTRL), ['esg'], 'Risk ~ ESG 2012+')
show(twfe(s2, 'Risk', ['post'] + CTRL), ['post'], 'Risk ~ DID 2012+')