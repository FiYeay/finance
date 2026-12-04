# -*- coding: utf-8 -*-
"""s1_build.py —— 构建分析面板
输出: thesis/data/panel.pkl
"""
import pandas as pd, numpy as np, os

BASE = r'F:\12月27日\123\finance\thesis'
DID = r'D:\cxdownload\上市公司_控制变量_含综试区DID.dta'

d = pd.read_stata(DID, convert_categoricals=False)
d = d.rename(columns={'省份': 'prov', '所属城市': 'city', '并入地级市年份': 'merger_year'})
d['stkcd'] = d['stkcd'].astype(int)
d['year'] = d['year'].astype(int)
print('base', d.shape)

# ---------- ESG 年度化 ----------
e = pd.read_pickle(os.path.join(BASE, 'data', 'esg_q.pkl'))
e['stkcd'] = e['stkcd'].astype(int)
e['year'] = e['year'].astype(int)
e['quarter'] = e['评级月份'].map({3: 1, 6: 2, 9: 3, 12: 4})
# 评级月份实际为 1/4/7/10
e['quarter'] = e['评级月份'].map({1: 1, 4: 2, 7: 3, 10: 4})
esg_y = e.groupby(['stkcd', 'year']).agg(
    esg=('esg', 'mean'),
    esg_q4=('esg', lambda s: s.iloc[-1]),
    esg_p=('综合评级赋分', 'mean'),
    e_score=('E得分', 'mean'),
    s_score=('S得分', 'mean'),
    g_score=('G得分', 'mean'),
    nq=('esg', 'size')).reset_index()
print('esg annual', esg_y.shape, esg_y['nq'].value_counts().to_dict())

df = d.merge(esg_y, on=['stkcd', 'year'], how='left')
print('after esg merge', df.shape, 'matched', df['esg'].notna().sum())

# ---------- 风险承担 ----------
df = df.sort_values(['stkcd', 'year']).reset_index(drop=True)
g = df.groupby('stkcd')['ROA']
df['ROA_l1'] = g.shift(1)
df['ROA_l2'] = g.shift(2)
df['year_l1'] = df.groupby('stkcd')['year'].shift(1)
df['year_l2'] = df.groupby('stkcd')['year'].shift(2)
ok = (df['year'] - df['year_l1'] == 1) & (df['year_l1'] - df['year_l2'] == 1)
df['ROA_l1'] = np.where(ok, df['ROA_l1'], np.nan)
df['ROA_l2'] = np.where(ok, df['ROA_l2'], np.nan)
df['Risk'] = df[['ROA', 'ROA_l1', 'ROA_l2']].std(axis=1, ddof=0)
df['Risk'] = np.where(df[['ROA', 'ROA_l1', 'ROA_l2']].notna().sum(axis=1) == 3, df['Risk'], np.nan)
# 行业调整
df['ind'] = df['Industry'].astype(str).str[0]
med = df.groupby(['ind', 'year'])['ROA'].transform('median')
df['ROA_adj'] = df['ROA'] - med
df['Risk_adj'] = df[['ROA_adj']].rolling(3).std(ddof=0)  # placeholder, replaced below
tmp = df[['ROA_adj']].copy()
tmp['stkcd'] = df['stkcd']
df['Risk_adj'] = tmp.groupby('stkcd')['ROA_adj'].transform(lambda s: s.rolling(3, min_periods=3).std(ddof=0))
# 仅保留连续三年
df.loc[~ok, 'Risk_adj'] = np.nan

# ---------- 融资约束 SA ----------
df['Age'] = np.exp(df['ListAge']) - 1
df['Age'] = df['Age'].clip(lower=0)
df['SA'] = -0.737 * df['Size'] + 0.043 * df['Size'] ** 2 - 0.040 * df['Age']

# ---------- 缩尾 ----------
def wins(s, lo=0.01, hi=0.99):
    a, b = s.quantile(lo), s.quantile(hi)
    return s.clip(a, b)
for v in ['Risk', 'Risk_adj', 'SA', 'esg', 'esg_q4']:
    df[v] = wins(df[v])

df.to_pickle(os.path.join(BASE, 'data', 'panel.pkl'))
print('saved', df.shape)
print(df[['Risk', 'Risk_adj', 'SA', 'esg', 'DID_ct', 'Size', 'Lev']].describe().T.to_string())
print('nonmissing by year (esg, Risk):')
print(df.groupby('year').agg(n=('stkcd', 'size'), esg=('esg', 'count'), risk=('Risk', 'count')).to_string())