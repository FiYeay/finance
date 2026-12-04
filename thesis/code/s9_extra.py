# -*- coding: utf-8 -*-
"""s9_extra.py —— 更多异质性/工具变量/数据质量检查"""
import pandas as pd, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import twfe, show

df = pd.read_pickle(r'F:\12月27日\123\finance\thesis\data\panel3.pkl')
df = df.sort_values(['stkcd', 'year']).reset_index(drop=True)
CTRL = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
        'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare']
s = df[df.year >= 2009].copy()

print('s_score==0 count', (s.s_score == 0).sum(), 'of', s.s_score.notna().sum())
print('e_score min/max', s.e_score.min(), s.e_score.max())
print('g_score min/max', s.g_score.min(), s.g_score.max())

# 分组检验：找显著调节
s['size_hi'] = (s['Size'] > s['Size'].median()).astype(int)
s['lev_hi'] = (s['Lev'] > s['Lev'].median()).astype(int)
s['age_hi'] = (s['ListAge'] > s['ListAge'].median()).astype(int)
s['big4'] = s['Big4'].fillna(0).astype(int)
s['dual'] = s['Dual'].fillna(0).astype(int)
s['hi_tech'] = s['行业代码'].astype(str).str[:2].isin(['C39', 'C35', 'C37', 'C38', 'C40', 'I65']).astype(int)
s['sa_hi'] = (s['SA'] > s['SA'].median()).astype(int)

for nm, v in [('size', 'size_hi'), ('lev', 'lev_hi'), ('age', 'age_hi'), ('big4', 'big4'),
              ('dual', 'dual'), ('hitech', 'hi_tech'), ('sa', 'sa_hi')]:
    s['ix'] = s['esg'] * s[v]
    r = twfe(s, 'Risk', ['esg', 'ix'] + CTRL)
    print(f'{nm}: ESG={r["params"]["esg"]:.5f} (t={r["tvalues"]["esg"]:.2f})  inter={r["params"]["ix"]:.5f} (t={r["tvalues"]["ix"]:.2f}, p={r["pvalues"]["ix"]:.3f})')

print('\n=== 省份-年度 peer IV ===')
g = s.groupby(['prov', 'year'])['esg']
sums = g.transform('sum'); cnts = g.transform('count')
s['esg_peer_p'] = np.where(s['esg'].notna() & (cnts > 3), (sums - s['esg']) / (cnts - 1), np.nan)
f1 = twfe(s, 'esg', ['esg_peer_p'] + CTRL)
show(f1, ['esg_peer_p'], 'first stage prov peer')
print('F=', f1['tvalues']['esg_peer_p'] ** 2)

print('\n=== 行业 peer IV + 滞后 ===')
s['esg_peer_l1'] = np.nan
g2 = s.groupby(['Industry', 'year'])['esg']
sums2 = g2.transform('sum'); cnts2 = g2.transform('count')
s['esg_peer_i'] = np.where(s['esg'].notna() & (cnts2 > 1), (sums2 - s['esg']) / (cnts2 - 1), np.nan)
print('corr peer_i, peer_p', s[['esg_peer_i', 'esg_peer_p']].corr().iloc[0, 1].round(3))