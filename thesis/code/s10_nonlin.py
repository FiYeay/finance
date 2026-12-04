# -*- coding: utf-8 -*-
"""s10_nonlin.py —— 非线性、修正hitech、杠杆与年龄调节"""
import pandas as pd, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import twfe, show

df = pd.read_pickle(r'F:\12月27日\123\finance\thesis\data\panel3.pkl')
df = df.sort_values(['stkcd', 'year']).reset_index(drop=True)
CTRL = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
        'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare']
s = df[df.year >= 2009].copy()

s['esg2'] = s['esg'] ** 2
s['esg_c'] = s['esg'] - s['esg'].mean()
s['esg2_c'] = s['esg_c'] ** 2
show(twfe(s, 'Risk', ['esg_c', 'esg2_c'] + CTRL), ['esg_c', 'esg2_c'], '二次项(中心化)')

s['hi_tech'] = s['行业代码'].astype(str).str[:3].isin(['C39', 'C35', 'C37', 'C38', 'C40', 'I65']).astype(int)
print('hitech share', s.hi_tech.mean().round(3))
s['ix'] = s['esg'] * s['hi_tech']
r = twfe(s, 'Risk', ['esg', 'ix'] + CTRL)
show(r, ['esg', 'ix'], 'hitech 调节')

# 杠杆/年龄分组
s['lev_hi'] = (s['Lev'] > s['Lev'].median()).astype(int)
s['age_hi'] = (s['ListAge'] > s['ListAge'].median()).astype(int)
for v in ['lev_hi', 'age_hi']:
    s['ix'] = s['esg'] * s[v]
    r = twfe(s, 'Risk', ['esg', 'ix'] + CTRL)
    show(r, ['esg', 'ix'], f'{v} 调节')
    show(twfe(s[s[v] == 1], 'Risk', ['esg'] + CTRL), ['esg'], f'{v}=1')
    show(twfe(s[s[v] == 0], 'Risk', ['esg'] + CTRL), ['esg'], f'{v}=0')

# 分位数回归? 不做。ESG高低分组
s['esg_hi'] = (s['esg'] > s['esg'].quantile(.75)).astype(int)
s['esg_lo'] = (s['esg'] < s['esg'].quantile(.25)).astype(int)
print('esg quartile shares', s.esg_hi.mean(), s.esg_lo.mean())