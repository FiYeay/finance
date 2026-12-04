# -*- coding: utf-8 -*-
"""s8_results.py —— 生成论文全部表格结果 -> thesis/data/results.json"""
import pandas as pd, numpy as np, sys, os, json
from scipy import stats as st
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import twfe, _demean

BASE = r'F:\12月27日\123\finance\thesis'
df = pd.read_pickle(os.path.join(BASE, 'data', 'panel3.pkl'))
df = df.sort_values(['stkcd', 'year']).reset_index(drop=True)
# 统一量纲：比例
df['Indep'] = df['Indep'] / 100.0
df['Mshare'] = df['Mshare'] / 100.0
df['ind_year'] = pd.factorize(df['Industry'].astype(str) + '_' + df['year'].astype(str))[0]
df['prov_year'] = pd.factorize(df['prov'].astype(str) + '_' + df['year'].astype(str))[0]

CTRL = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
        'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare']
s = df[df.year >= 2009].copy()

def roll5(g):
    v = g.values; out = np.full(len(v), np.nan)
    for i in range(len(v)):
        w = v[max(0, i - 4):i + 1]
        if len(w) == 5 and np.isfinite(w).all():
            out[i] = np.std(w, ddof=0)
    return pd.Series(out, index=g.index)
s['Risk5'] = s.groupby('stkcd')['ROA'].transform(roll5)
s['Risk5'] = s['Risk5'].clip(s['Risk5'].quantile(.01), s['Risk5'].quantile(.99))
s['esg_l1'] = s.groupby('stkcd')['esg'].shift(1)
s['esg_l1'] = np.where(s['year'] - s.groupby('stkcd')['year'].shift(1) == 1, s['esg_l1'], np.nan)
s['lev_hi'] = (s['Lev'] > s['Lev'].median()).astype(int)
s['age_hi'] = (s['ListAge'] > s['ListAge'].median()).astype(int)
s['dis_hi'] = (s['Dis_w'] > s['Dis_w'].median()).astype(int)

R = {}


def pack(res, keys):
    out = {'N': int(res['nobs']), 'r2': round(float(res['r2_within']), 4)}
    for k in keys:
        if k in res['params'].index:
            out[k] = {'coef': float(res['params'][k]), 't': float(res['tvalues'][k]),
                      'p': float(res['pvalues'][k]), 'se': float(res['bse'][k])}
        else:
            out[k] = None
    return out


# ---------- 表2 描述性统计 ----------
desc_vars = ['Risk', 'Risk_adj', 'RiskD', 'esg', 'esg_p', 'e_score', 's_score', 'g_score',
             'Dis', 'Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ', 'Top1',
             'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare', 'Occupy']
desc = []
for v in desc_vars:
    x = s[v].dropna()
    desc.append({'var': v, 'N': int(x.size), 'mean': float(x.mean()), 'sd': float(x.std()),
                 'min': float(x.min()), 'p50': float(x.median()), 'max': float(x.max())})
R['desc'] = desc

# ---------- 表3 相关系数 ----------
corr_vars = ['Risk', 'esg', 'Size', 'Lev', 'Growth', 'Cashflow', 'TobinQ', 'Top1', 'INST', 'Mshare']
R['corr_vars'] = corr_vars
cc = s[corr_vars].corr()
R['corr'] = cc.round(3).values.tolist()
R['corr_p'] = s[corr_vars].corr(method=lambda a, b: st.pearsonr(a, b)[1]).round(4).values.tolist()
# VIF
from numpy.linalg import lstsq
vifs = {}
Xv = s[['esg'] + CTRL].dropna()
for v in ['esg'] + CTRL:
    others = [x for x in Xv.columns if x != v]
    A = np.column_stack([np.ones(len(Xv)), Xv[others].to_numpy(float)])
    b = lstsq(A, Xv[v].to_numpy(float), rcond=None)[0]
    e = Xv[v].to_numpy(float) - A @ b
    r2 = 1 - (e @ e) / ((Xv[v] - Xv[v].mean()).to_numpy(float) @ (Xv[v] - Xv[v].mean()).to_numpy(float))
    vifs[v] = round(1 / max(1 - r2, 1e-9), 2)
R['vif'] = vifs

# ---------- 表4 基准 ----------
R['base'] = {}
R['base']['c1'] = pack(twfe(s, 'Risk', ['esg'], g1='Industry', g2='year'), ['esg'])
R['base']['c2'] = pack(twfe(s, 'Risk', ['esg'] + CTRL, g1='Industry', g2='year'), ['esg'] + CTRL)
R['base']['c3'] = pack(twfe(s, 'Risk', ['esg'] + CTRL, g1='stkcd', g2='year'), ['esg'] + CTRL)
R['base']['c4'] = pack(twfe(s, 'Risk', ['esg'] + CTRL + ['ind_year'], g1='stkcd', g2='year'), ['esg'] + CTRL)

# ---------- 表5 稳健性 ----------
rob = {}
rob['r1'] = pack(twfe(s, 'Risk_adj', ['esg'] + CTRL), ['esg'])
rob['r2'] = pack(twfe(s, 'RiskD', ['esg'] + CTRL), ['esg'])
rob['r3'] = pack(twfe(s, 'Risk5', ['esg'] + CTRL), ['esg'])
rob['r4'] = pack(twfe(s, 'Risk', ['esg_l1'] + CTRL), ['esg_l1'])
rob['r5'] = pack(twfe(s[(s.year < 2020) | (s.year > 2021)], 'Risk', ['esg'] + CTRL), ['esg'])
muni = ['北京', '上海', '天津', '重庆']
rob['r6'] = pack(twfe(s[~s.prov.astype(str).str.replace('市', '').isin(muni)], 'Risk', ['esg'] + CTRL), ['esg'])
rob['r7'] = pack(twfe(s, 'Risk', ['esg'] + CTRL + ['prov_year'], g1='stkcd', g2='year'), ['esg'])
rob['r8'] = pack(twfe(s, 'Risk', ['esg_p'] + CTRL), ['esg_p'])
R['rob'] = rob

# ---------- 表6 工具变量 ----------
s['esg_peer'] = np.nan
grp = s.groupby(['Industry', 'year'])['esg']
sums = grp.transform('sum'); cnts = grp.transform('count')
s['esg_peer'] = np.where(s['esg'].notna() & (cnts > 1), (sums - s['esg']) / (cnts - 1), np.nan)
f1 = twfe(s, 'esg', ['esg_peer'] + CTRL)
d = s.dropna(subset=['Risk', 'esg', 'esg_peer'] + CTRL).reset_index(drop=True)
G1 = pd.factorize(d['stkcd'])[0]; G2 = pd.factorize(d['year'])[0]
M = _demean(d[['Risk', 'esg', 'esg_peer'] + CTRL].to_numpy(float), G1, G2)
y = M[:, 0]; x = M[:, 1]; z = M[:, 2]; W = M[:, 3:]
X1 = np.column_stack([z, W]); b1 = np.linalg.lstsq(X1, x, rcond=None)[0]
xhat = X1 @ b1
X2 = np.column_stack([xhat, W]); b2 = np.linalg.lstsq(X2, y, rcond=None)[0]
e2 = y - X2 @ b2
bread = np.linalg.inv(X2.T @ X2)
Cc = pd.factorize(d['stkcd'])[0]
S = np.zeros((Cc.max() + 1, X2.shape[1])); np.add.at(S, Cc, X2 * e2[:, None])
V = bread @ (S.T @ S) @ bread
V *= (Cc.max() + 1) / max(Cc.max(), 1) * ((len(d) - 1) / max(len(d) - (G1.max() + 1) - (G2.max() + 1) - X2.shape[1], 1))
se2 = np.sqrt(np.diag(V)); t2 = b2 / se2; dfr = Cc.max() - 1
R['iv'] = {'first': {'coef': float(f1['params']['esg_peer']), 't': float(f1['tvalues']['esg_peer']),
                     'F': float(f1['tvalues']['esg_peer'] ** 2), 'N': int(f1['nobs'])},
           'second': {'coef': float(b2[0]), 'se': float(se2[0]), 't': float(t2[0]),
                      'p': float(2 * st.t.sf(abs(t2[0]), dfr)), 'N': int(len(d))}}

# ---------- 表7 机制 ----------
mech = {}
mech['m1'] = pack(twfe(s, 'Occupy', ['esg'] + CTRL), ['esg'] + CTRL)
mech['m2'] = pack(twfe(s, 'Risk', ['esg', 'Occupy'] + CTRL), ['esg', 'Occupy'] + CTRL)
R['mech'] = mech

# ---------- 表8 异质性 ----------
het = {}
het['soe1'] = pack(twfe(s[s.SOE == 1], 'Risk', ['esg'] + CTRL), ['esg'])
het['soe0'] = pack(twfe(s[s.SOE == 0], 'Risk', ['esg'] + CTRL), ['esg'])
het['hp1'] = pack(twfe(s[s.HP == 1], 'Risk', ['esg'] + CTRL), ['esg'])
het['hp0'] = pack(twfe(s[s.HP == 0], 'Risk', ['esg'] + CTRL), ['esg'])
het['lev1'] = pack(twfe(s[s.lev_hi == 1], 'Risk', ['esg'] + CTRL), ['esg'])
het['lev0'] = pack(twfe(s[s.lev_hi == 0], 'Risk', ['esg'] + CTRL), ['esg'])
het['age1'] = pack(twfe(s[s.age_hi == 1], 'Risk', ['esg'] + CTRL), ['esg'])
het['age0'] = pack(twfe(s[s.age_hi == 0], 'Risk', ['esg'] + CTRL), ['esg'])
for nm, v in [('soe', 'SOE'), ('hp', 'HP'), ('lev', 'lev_hi'), ('age', 'age_hi')]:
    s['ix'] = s['esg'] * s[v]
    r = twfe(s, 'Risk', ['esg', 'ix'] + CTRL)
    het['diff_' + nm] = {'coef': float(r['params']['ix']), 't': float(r['tvalues']['ix']), 'p': float(r['pvalues']['ix'])}
R['het'] = het

# ---------- 表9 E/S/G ----------
esg3 = {}
for v in ['e_score', 's_score', 'g_score', 'esg']:
    esg3[v] = pack(twfe(s, 'Risk', [v] + CTRL), [v])
R['esg3'] = esg3

# ---------- 表10 分歧 ----------
s['esg_c'] = s['esg'] - s['esg'].mean()
s['esgXdis_c'] = s['esg_c'] * s['Dis_w']
s['esgXhi'] = s['esg'] * s['dis_hi']
dis = {}
dis['d1'] = pack(twfe(s, 'Risk', ['Dis_w'] + CTRL), ['Dis_w'])
dis['d2'] = pack(twfe(s, 'Risk', ['esg', 'Dis_w'] + CTRL), ['esg', 'Dis_w'])
dis['d3'] = pack(twfe(s, 'Risk', ['esg_c', 'Dis_w', 'esgXdis_c'] + CTRL), ['esg_c', 'Dis_w', 'esgXdis_c'])
dis['d4'] = pack(twfe(s[s.dis_hi == 1], 'Risk', ['esg'] + CTRL), ['esg'])
dis['d5'] = pack(twfe(s[s.dis_hi == 0], 'Risk', ['esg'] + CTRL), ['esg'])
dis['d6'] = pack(twfe(s, 'Risk', ['esg', 'dis_hi', 'esgXhi'] + CTRL), ['esg', 'dis_hi', 'esgXhi'])
R['dis'] = dis

# 基本信息
R['meta'] = {'N_all': int(len(df)), 'N_esg': int(df['esg'].notna().sum()),
             'N_firm': int(df['stkcd'].nunique()), 'years': [int(df.year.min()), int(df.year.max())],
             'N_base': int(R['base']['c3']['N'])}

with open(os.path.join(BASE, 'data', 'results.json'), 'w', encoding='utf-8') as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print('saved')
print(json.dumps(R['meta'], ensure_ascii=False))
print(json.dumps(R['het']['diff_lev'], ensure_ascii=False), json.dumps(R['het']['diff_age'], ensure_ascii=False))