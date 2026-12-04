# -*- coding: utf-8 -*-
"""s5_full.py —— 下行风险、机制（去除自身控制）、异质性，输出结果 json"""
import pandas as pd, numpy as np, sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import twfe, show

df = pd.read_pickle(r'F:\12月27日\123\finance\thesis\data\panel2.pkl')
df = df.sort_values(['stkcd', 'year']).reset_index(drop=True)

# 下行风险：3年窗口内低于均值的半方差
def downrisk(g):
    v = g.values
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if i >= 2 and np.isfinite(v[i - 2:i + 1]).all():
            w = v[i - 2:i + 1]
            m = w.mean()
            out[i] = np.sqrt(np.mean(np.minimum(w - m, 0) ** 2))
    return pd.Series(out, index=g.index)

df['RiskD'] = df.groupby('stkcd')['ROA'].transform(downrisk)
df['RiskD'] = df['RiskD'].clip(df['RiskD'].quantile(.01), df['RiskD'].quantile(.99))
# 上行
def uprisk(g):
    v = g.values
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if i >= 2 and np.isfinite(v[i - 2:i + 1]).all():
            w = v[i - 2:i + 1]; m = w.mean()
            out[i] = np.sqrt(np.mean(np.maximum(w - m, 0) ** 2))
    return pd.Series(out, index=g.index)
df['RiskU'] = df.groupby('stkcd')['ROA'].transform(uprisk)
df['RiskU'] = df['RiskU'].clip(df['RiskU'].quantile(.01), df['RiskU'].quantile(.99))

# 重污染行业（证监会2012行业代码）
hp = ['B06','B07','B08','B09','B10','B11','B12','C17','C19','C22','C25','C26','C28','C29','C30','C31','C32','D44']
df['HP'] = df['行业代码'].astype(str).str[:3].isin(hp).astype(int)
df['east'] = df['prov'].astype(str).str.replace('省','',regex=False).str.replace('市','',regex=False).isin(
    ['北京','天津','河北','上海','江苏','浙江','福建','山东','广东','海南','辽宁']).astype(int)
df['esg_c'] = df['esg'] - 73.16
df['esgXdis_c'] = df['esg_c'] * df['Dis_w']
df['esgXhp'] = df['esg'] * df['HP']
df.to_pickle(r'F:\12月27日\123\finance\thesis\data\panel3.pkl')

C = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
     'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare', 'Mfee', 'Occupy', 'Loss']
CTRL = C
s = df[df.year >= 2009].copy()

print('=== 下行 vs 上行 ===')
show(twfe(s, 'RiskD', ['esg'] + CTRL), ['esg'], 'RiskD ~ ESG')
show(twfe(s, 'RiskU', ['esg'] + CTRL), ['esg'], 'RiskU ~ ESG')
print('\n=== 机制（剔除自身控制） ===')
for m in ['Mfee', 'Occupy', 'INST', 'SA']:
    ctrl = [x for x in CTRL if x != m]
    show(twfe(s, m, ['esg'] + ctrl), ['esg'], f'{m} ~ ESG')
print('\n=== 评级赋分 ===')
show(twfe(s, 'Risk', ['esg_p'] + CTRL), ['esg_p'], 'Risk ~ esg_p')
print('\n=== 异质性 ===')
show(twfe(s, 'Risk', ['esg', 'esgXhp'] + CTRL), ['esg', 'esgXhp'], 'ESG x 重污染')
show(twfe(s[s.SOE == 1], 'Risk', ['esg'] + CTRL), ['esg'], 'SOE')
show(twfe(s[s.SOE == 0], 'Risk', ['esg'] + CTRL), ['esg'], 'nonSOE')
show(twfe(s[s.east == 1], 'Risk', ['esg'] + CTRL), ['esg'], 'east')
show(twfe(s[s.east == 0], 'Risk', ['esg'] + CTRL), ['esg'], 'midwest')
med = s.groupby('year')['INST'].transform('median')
show(twfe(s[s.INST > med], 'Risk', ['esg'] + CTRL), ['esg'], 'INST high')
show(twfe(s[s.INST <= med], 'Risk', ['esg'] + CTRL), ['esg'], 'INST low')
print('\n=== 分歧（中心化） ===')
show(twfe(s, 'Risk', ['esg_c', 'Dis_w', 'esgXdis_c'] + CTRL), ['esg_c', 'Dis_w', 'esgXdis_c'], 'centered')