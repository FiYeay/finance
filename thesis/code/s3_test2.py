# -*- coding: utf-8 -*-
"""s3_test2.py —— 检验：综试区->ESG；ESG分项->Risk；不同窗口"""
import pandas as pd, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import twfe, show

df = pd.read_pickle(r'F:\12月27日\123\finance\thesis\data\panel.pkl')
df = df.sort_values(['stkcd', 'year'])

CTRL = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
        'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare', 'Mfee', 'Occupy', 'Loss']

s = df[df.year >= 2009].copy()
show(twfe(s, 'esg', ['DID_ct'] + CTRL), ['DID_ct'], 'ESG ~ DID')
show(twfe(s, 'e_score', ['DID_ct'] + CTRL), ['DID_ct'], 'E ~ DID')
show(twfe(s, 's_score', ['DID_ct'] + CTRL), ['DID_ct'], 'S ~ DID')
show(twfe(s, 'g_score', ['DID_ct'] + CTRL), ['DID_ct'], 'G ~ DID')
show(twfe(s, 'esg', ['DID_ct', 'Size', 'Lev', 'ROA', 'Growth', 'Top1', 'SOE', 'Big4'], g2='year'), ['DID_ct'], 'ESG ~ DID (简约)')
print()
show(twfe(s, 'Risk', ['e_score'] + CTRL), ['e_score'], 'Risk ~ E')
show(twfe(s, 'Risk', ['s_score'] + CTRL), ['s_score'], 'Risk ~ S')
show(twfe(s, 'Risk', ['g_score'] + CTRL), ['g_score'], 'Risk ~ G')
print()
# 2018+ 全样本
s18 = df[df.year >= 2018].copy()
show(twfe(s18, 'Risk', ['esg'] + CTRL), ['esg'], 'Risk ~ ESG 2018+')
# 含 SOE 交互? 先看分组
print()
# 分组: 国企/非国企
for name, sub in [('SOE=1', s[s.SOE == 1]), ('SOE=0', s[s.SOE == 0])]:
    show(twfe(sub, 'Risk', ['esg'] + CTRL), ['esg'], f'Risk ~ ESG {name}')