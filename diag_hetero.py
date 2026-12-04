# -*- coding: utf-8 -*-
"""诊断：分组交互项系数偏大的来源
关键疑虑：交互项 DID×G 在双向固定效应下，若 G 分组与控制组/处理组的
基期水平差异过大，交互项会吸收"政策冲击前的组间水平差"的逐年变化，
导致系数被放大，而非真实的处理效应异质性。
"""
import sys
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from twfe import twfe
from common import EXT

df = pd.read_pickle(r'F:\12月27日\overrides\did_panel_grp.pkl')

print('=' * 100)
print('诊断1：各分组在处理组/控制组中的占比（若严重失衡，交互项会混入水平差）')
print('=' * 100)
for g in ['big_firm', 'soe_grp', 'is_manu', 'is_east', 'old_listed', 'high_top1', 'high_inst', 'big4_grp']:
    tab = df.groupby(['batch'])[g].mean()
    tr = df[df['batch'] != '控制组'][g].mean()
    ct = df[df['batch'] == '控制组'][g].mean()
    print(f"{g:12s} 处理组均值={tr:.3f} 控制组均值={ct:.3f} 差值={tr-ct:+.3f}")

print()
print('=' * 100)
print('诊断2：基准 DID 系数 vs 各组交互项系数（尺度对比）')
print('=' * 100)
base = twfe(df, 'ROA', ['DID'] + EXT)
print(f"基准 DID 系数 = {base['params']['DID']:+.5f}")

print()
print('=' * 100)
print('诊断3：交互项的正确设定——应同时纳入 DID、G 与 DID×G')
print('        但 G 若不随年份变化会被公司固定效应吸收；此处检查 G 是否被吸收')
print('=' * 100)
for g in ['big_firm', 'soe_grp', 'is_manu']:
    d = df.dropna(subset=['ROA', 'DID'] + EXT).copy()
    d['DG'] = d['DID'] * d[g]
    r = twfe(d, 'ROA', ['DID', 'DG', g] + EXT)
    print(f"{g:12s} dropped={r['dropped']}")

print()
print('=' * 100)
print('诊断4：G 的时间不变性检验（是否被公司固定效应吸收）')
print('=' * 100)
for g in ['big_firm', 'soe_grp', 'is_manu', 'is_east', 'old_listed', 'high_top1', 'high_inst', 'big4_grp']:
    nun = df.groupby('stkcd')[g].nunique()
    print(f"{g:12s} 公司内唯一值数: 1={int((nun==1).sum())}, >1={int((nun>1).sum())}, 缺失={int(df[g].isna().sum())}")