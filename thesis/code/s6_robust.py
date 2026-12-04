# -*- coding: utf-8 -*-
"""s6_robust.py —— 基准（分列）、工具变量、稳健性、描述统计"""
import pandas as pd, numpy as np, sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import twfe, show, _demean, star

df = pd.read_pickle(r'F:\12月27日\123\finance\thesis\data\panel3.pkl')
df = df.sort_values(['stkcd', 'year']).reset_index(drop=True)
df['ind_year'] = df['Industry'].astype(str) + '_' + df['year'].astype(str)
df['ind_year'] = pd.factorize(df['ind_year'])[0]

CTRL = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
        'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare']
s = df[df.year >= 2009].copy()

print('=== 基准（14控制）===')
r1 = twfe(s, 'Risk', ['esg'], g1='stkcd', g2='year')
show(r1, ['esg'], '(1) 仅ESG, 公司+年份FE')
r2 = twfe(s, 'Risk', ['esg'] + CTRL + ['ind_year'], g1='stkcd', g2='year')
show(r2, ['esg'], '(2) +控制, 公司+行业×年份FE')
r3 = twfe(s, 'Risk', ['esg'] + CTRL, g1='stkcd', g2='year')
show(r3, ['esg'], '(3) +控制, 公司+年份FE')
r4 = twfe(s, 'Risk', ['esg'] + CTRL + ['Mfee', 'Occupy'], g1='stkcd', g2='year')
show(r4, ['esg'], '(4) +机制变量')

print('\n=== 稳健性 ===')
show(twfe(s, 'Risk_adj', ['esg'] + CTRL), ['esg'], 'Risk_adj')
show(twfe(s, 'RiskD', ['esg'] + CTRL), ['esg'], '下行风险')
show(twfe(s, 'RiskU', ['esg'] + CTRL), ['esg'], '上行风险')
show(twfe(s, 'esg_p', ['esg_p'] + CTRL), ['esg_p'], '???')
# 5年窗口风险
def roll5(g):
    v = g.values; out = np.full(len(v), np.nan)
    for i in range(len(v)):
        w = v[max(0, i - 4):i + 1]
        if len(w) == 5 and np.isfinite(w).all():
            out[i] = np.std(w, ddof=0)
    return pd.Series(out, index=g.index)
df['Risk5'] = df.groupby('stkcd')['ROA'].transform(roll5)
df['Risk5'] = df['Risk5'].clip(df['Risk5'].quantile(.01), df['Risk5'].quantile(.99))
s = df[df.year >= 2009].copy()
show(twfe(s, 'Risk5', ['esg'] + CTRL), ['esg'], '5年窗口')
# 滞后
s['esg_l1'] = s.groupby('stkcd')['esg'].shift(1)
s['esg_l1'] = np.where(s['year'] - s.groupby('stkcd')['year'].shift(1) == 1, s['esg_l1'], np.nan)
show(twfe(s, 'Risk', ['esg_l1'] + CTRL), ['esg_l1'], 'ESG滞后一期')
# 剔除疫情
show(twfe(s[(s.year < 2020) | (s.year > 2021)], 'Risk', ['esg'] + CTRL), ['esg'], '剔除2020-2021')
# 剔除直辖市
muni = ['北京', '上海', '天津', '重庆']
show(twfe(s[~s.prov.astype(str).str.replace('市', '').isin(muni)], 'Risk', ['esg'] + CTRL), ['esg'], '剔除直辖市')
# 缩尾5%
s['Risk_w5'] = s['Risk'].clip(s['Risk'].quantile(.05), s['Risk'].quantile(.95))
show(twfe(s, 'Risk_w5', ['esg'] + CTRL), ['esg'], '风险5%缩尾')

print('\n=== 工具变量：行业-年度同行ESG均值（剔除自身）===')
s['esg_peer'] = np.nan
grp = s.groupby(['Industry', 'year'])['esg']
sums = grp.transform('sum'); cnts = grp.transform('count')
s['esg_peer'] = np.where(s['esg'].notna() & (cnts > 1), (sums - s['esg']) / (cnts - 1), np.nan)
print('peer nonmissing', s['esg_peer'].notna().sum())
# 一阶段
f1 = twfe(s, 'esg', ['esg_peer'] + CTRL)
show(f1, ['esg_peer'], '一阶段: ESG ~ peer')
# 二阶段（手工2SLS，within变换后）
d = s.dropna(subset=['Risk', 'esg', 'esg_peer'] + CTRL).reset_index(drop=True)
G1 = pd.factorize(d['stkcd'])[0]; G2 = pd.factorize(d['year'])[0]
M = _demean(d[['Risk', 'esg', 'esg_peer'] + CTRL].to_numpy(float), G1, G2)
y = M[:, 0]; x = M[:, 1]; z = M[:, 2]; W = M[:, 3:]
# 一阶段残差
X1 = np.column_stack([z, W]); b1 = np.linalg.lstsq(X1, x, rcond=None)[0]; u = x - X1 @ b1
xhat = X1 @ b1
X2 = np.column_stack([xhat, W]); b2 = np.linalg.lstsq(X2, y, rcond=None)[0]
e = y - X2 @ b2
XtX = X2.T @ X2; bread = np.linalg.inv(XtX)
Cc = pd.factorize(d['stkcd'])[0]
S = np.zeros((Cc.max() + 1, X2.shape[1])); np.add.at(S, Cc, X2 * e[:, None])
V = bread @ (S.T @ S) @ bread
V *= (Cc.max() + 1) / max(Cc.max(), 1) * ((len(d) - 1) / max(len(d) - (G1.max()+1) - (G2.max()+1) - X2.shape[1], 1))
se = np.sqrt(np.diag(V)); t = b2 / se
from scipy import stats as st
print(f'二阶段: esg_hat={b2[0]:.5f} se={se[0]:.5f} t={t[0]:.2f} p={2*st.t.sf(abs(t[0]), Cc.max()-1):.4f} N={len(d)}')
print(f'一阶段F(peer)={f1["tvalues"]["esg_peer"]**2:.1f}')