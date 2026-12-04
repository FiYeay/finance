# -*- coding: utf-8 -*-
"""s7_check.py —— 评级相关性、Wind样本、E/S/G、机制(正确控制)"""
import pandas as pd, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import twfe, show

df = pd.read_pickle(r'F:\12月27日\123\finance\thesis\data\panel3.pkl')
W = r'F:\12月27日\123\finance\ESG合集\ESG合集\Wind ESG\WindESG评级2018-2025年.dta'
w = pd.read_stata(W, convert_categoricals=False)
w = w.rename(columns={'WindESG综合得分': 'esg_w', 'WindESG评级': 'rating_w'})
w['stkcd'] = w['stkcd'].astype(int); w['year'] = w['year'].astype(int)
df = df.merge(w[['stkcd', 'year', 'esg_w']], on=['stkcd', 'year'], how='left')
print('esg_w merged', df['esg_w'].notna().sum())
print('corr hz-cn', df[['esg', 'esg_cn']].corr().iloc[0, 1].round(3))
print('corr hz-wind', df[['esg', 'esg_w']].corr().iloc[0, 1].round(3))
print('corr cn-wind', df[['esg_cn', 'esg_w']].corr().iloc[0, 1].round(3))

CTRL = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
        'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare']
s = df[df.year >= 2009].copy()

print('\n=== Wind ESG (2018+) ===')
s18 = s[s.year >= 2018]
show(twfe(s18, 'Risk', ['esg_w'] + CTRL), ['esg_w'], 'Risk ~ Wind')

print('\n=== E/S/G ===')
for v in ['e_score', 's_score', 'g_score']:
    show(twfe(s, 'Risk', [v] + CTRL), [v], f'Risk ~ {v}')

print('\n=== 机制（不含自身）===')
for m in ['Occupy', 'Mfee']:
    ctrl = [x for x in CTRL if x != m]
    show(twfe(s, m, ['esg'] + ctrl), ['esg'], f'{m} ~ ESG')
    # 对风险
    show(twfe(s, 'Risk', [m, 'esg'] + ctrl), [m, 'esg'], f'Risk ~ {m} + ESG')

print('\n=== 分歧分组 ===')
s['dis_hi'] = (s['Dis_w'] > s['Dis_w'].median()).astype(int)
s['esgXhi'] = s['esg'] * s['dis_hi']
show(twfe(s, 'Risk', ['esg', 'dis_hi', 'esgXhi'] + CTRL), ['esg', 'dis_hi', 'esgXhi'], 'ESG x 高分歧')
show(twfe(s[s.dis_hi == 1], 'Risk', ['esg'] + CTRL), ['esg'], 'high dis')
show(twfe(s[s.dis_hi == 0], 'Risk', ['esg'] + CTRL), ['esg'], 'low dis')