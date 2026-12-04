# -*- coding: utf-8 -*-
"""探查：华证ESG覆盖、DID变量分布、控制变量可用性"""
import pandas as pd, numpy as np, json, sys

ESG = r'F:\12月27日\123\finance\ESG合集\ESG合集\华证ESG\华证ESG季度.xlsx'
DID = r'D:\cxdownload\上市公司_控制变量_含综试区DID.dta'
out = {}

e = pd.read_excel(ESG)
e.columns = [str(c) for c in e.columns]
# 定位列
cols = e.columns.tolist()
print('ESG columns:', [c for c in cols])
e = e.rename(columns={cols[1]: 'stkcd', cols[2]: 'year'})
for cand in cols:
    if '综合得分' in cand:
        e = e.rename(columns={cand: 'esg'})
for cand in cols:
    if cand.endswith('评级') and '综合' in cand:
        e = e.rename(columns={cand: 'rating'})
print('esg col?', 'esg' in e.columns, 'rating' in e.columns)
print(e[['stkcd', 'year']].groupby('year').size().to_string())
out['esg_years'] = e.groupby('year').size().to_dict()
print(e['esg'].describe())
print(e.head())
e.to_pickle(r'F:\12月27日\123\finance\thesis\data\esg_q.pkl')

d = pd.read_stata(DID, convert_categoricals=False)
print(d.shape)
print([c for c in d.columns][:15])
print(d[['Treat_c', 'Post_ct', 'DID_ct', 'policy_year', 'batch']].describe().to_string())
print(d.groupby('batch').size())
print(d[['Treat_c', 'Post_ct', 'DID_ct']].sum())