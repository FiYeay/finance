# -*- coding: utf-8 -*-
"""跨境电商综合试验区 多期DID 面板构建"""
import pyreadstat, pandas as pd, numpy as np, json, sys
sys.stdout.reconfigure(encoding='utf-8')

DTA = r"D:\cxdownload\上市公司 控制变量_剔除金融剔除ST或PT已缩尾(2).dta"
OUT = r"F:\12月27日\overrides"

df, _ = pyreadstat.read_dta(DTA)
parsed = json.load(open(OUT + r"\batch_final.json", encoding="utf-8"))
cities = set(df['所属城市'].dropna().unique())

# ---------- 1. 处理时点 ----------
treat_city = {}
batch_of = {}
for p in parsed:
    if p['batch'] == '第八批':
        continue                      # 政策生效晚于样本末期(2024)，无处理后观测
    for n in p['names']:
        if n in cities:
            if p['year'] < treat_city.get(n, 9999):
                treat_city[n] = p['year']; batch_of[n] = p['batch']
# 海南自贸区(2015)下属县市
for n in ['海口市', '三亚市', '澄迈县', '昌江黎族自治县']:
    if n in cities and n not in treat_city:
        treat_city[n] = 2015; batch_of[n] = '第一批(海南自贸区)'

df['first_treat'] = df['所属城市'].map(treat_city).fillna(0).astype(int)
df['batch'] = df['所属城市'].map(batch_of).fillna('控制组')

# ---------- 2. 核心变量 ----------
df['Post'] = (df['first_treat'] > 0) & (df['year'] >= df['first_treat'])
df['Post'] = df['Post'].astype(int)
df['DID'] = df['Post']                        # 交互项 Treat×Post（已吸收于Post，因为控制组Post恒为0）

# 事件时间
df['event'] = np.where(df['first_treat'] > 0, df['year'] - df['first_treat'], np.nan)
df['event_w'] = df['event'].clip(-5, 6)

# 缩尾(对Mfee这类未处理变量的稳健性处理)
for v in ['Mfee']:
    lo, hi = df[v].quantile(.01), df[v].quantile(.99)
    df[v + '_w'] = df[v].clip(lo, hi)

# 统一标识
df['firm'] = df['stkcd'].astype('category').cat.codes

TREAT_YEARS = [2015, 2016, 2018, 2019, 2020, 2022]

# ---------- 3. 两类基准样本已在此处仅标记，具体在回归脚本中筛选 ----------
# A: 全样本(存量控制组，控制组=从未被处理城市)
# B: 剔除2022年(第七批)处理城市，使尾部仍有干净控制组

CONTROLS_CORE = ['Size', 'Lev', 'Growth', 'Cashflow', 'Board', 'Indep', 'Dual',
                 'Top1', 'TobinQ', 'INV', 'FIXED', 'ATO']
# 注: SOE(股权性质) 在样本内每家公司在所有年份恒定不变(N=5249 全部 nunique==1),
#     会被公司固定效应完全吸收, 故不作为控制变量; ListAge/FirmAge 与年份高度共线, 亦不纳入。
CONTROLS_EXT = ['Size', 'Lev', 'Growth', 'Cashflow', 'Board', 'Indep', 'Dual',
                'Top1', 'Balance1', 'TobinQ', 'FIXED', 'ATO',
                'INST', 'Mshare', 'Big4']

df['emp_ratio'] = np.log1p(df['Employ'].clip(lower=0))
df['pay'] = df['Pay']

df.to_pickle(OUT + r"\did_panel.pkl")

print("面板已保存:", df.shape)
print("\n=== 批次 × 年 观测矩阵(处理后/前) ===")
g = df[df['first_treat'] > 0].groupby(['batch', 'year']).size().unstack(fill_value=0)
print(g.to_string())
print("\n=== 样本B(剔除第七批)各年 处理组/控制组 ===")
d = df[df['batch'] != '第七批']
print(d.pivot_table(index='year', columns=d['Post'], values='stkcd', aggfunc='size', fill_value=0).to_string())
print("\n处理组城市数:", df.loc[df['first_treat'] > 0, '所属城市'].nunique(),
      "| 控制组城市数:", df.loc[(df['first_treat'] == 0) & df['所属城市'].notna() & (~df['所属城市'].isin(['开曼群岛', '香港特别行政区'])), '所属城市'].nunique() - df.loc[df['first_treat'] > 0, '所属城市'].nunique())