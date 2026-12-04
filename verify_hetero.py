# -*- coding: utf-8 -*-
"""验证：交互项 DID×G 的系数是否真实反映政策效应的组间差异
方法：以"从未被处理的城市"为纯控制组做安慰剂——将处理年份随机化，
      若交互项仍显著，则说明交互项捕捉的是组间趋势差异而非政策异质性。
"""
import sys
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from twfe import twfe
from common import EXT

df = pd.read_pickle(r'F:\12月27日\overrides\did_panel_grp.pkl')
rng = np.random.default_rng(20241201)

print('=' * 100)
print('验证A：交互项系数的安慰剂检验（随机打乱处理年份 200 次）')
print('=' * 100)
base_data = df.dropna(subset=['ROA', 'DID'] + EXT).copy()
treat_cities = df.loc[df['batch'] != '控制组', '所属城市'].dropna().unique()
years_pool = sorted(df.loc[df['batch'] != '控制组', 'first_treat'].unique())
years_pool = [int(y) for y in years_pool if y > 0]

for g in ['soe_grp', 'is_manu', 'is_east', 'old_listed', 'high_top1', 'high_inst', 'big_firm']:
    # 真实交互项
    d0 = base_data.copy()
    d0['DG'] = d0['DID'] * d0[g]
    r0 = twfe(d0, 'ROA', ['DID', 'DG'] + EXT)
    real_b = r0['params']['DG']; real_p = r0['pvalues']['DG']

    # 安慰剂：随机处理年份
    fc = df.groupby('所属城市')['first_treat'].first()
    fake_b = []
    for it in range(200):
        d = base_data.copy()
        fy = rng.choice(years_pool, size=len(treat_cities))
        mp = dict(zip(treat_cities, fy))
        ft = d['所属城市'].map(mp).fillna(0).astype(int)
        d['DID'] = ((ft > 0) & (d['year'] >= ft)).astype(int)
        d['DG'] = d['DID'] * d[g]
        try:
            rr = twfe(d, 'ROA', ['DID', 'DG'] + EXT)
            if 'DG' in rr['params'].index:
                fake_b.append(rr['params']['DG'])
        except Exception:
            pass
    fake_b = np.array(fake_b)
    p_emp = (np.abs(fake_b) >= abs(real_b)).mean() if len(fake_b) else np.nan
    print(f"{g:12s} 真实交互项={real_b:+.5f} (p={real_p:.4f}) | 安慰剂均值={fake_b.mean():+.5f} "
          f"sd={fake_b.std():.5f} | 经验p={p_emp:.3f}  -> {'真实效应' if p_emp<0.1 else '可能是组间趋势差异'}")

print()
print('=' * 100)
print('验证B：改用"组内是否设立了综试区"的纯控制组设计')
print('       仅保留控制组城市 + 该分组变量两个取值，比较处理组内部差异')
print('=' * 100)
# 更稳健的做法：在处理组内部比较（不依赖控制组）
for g in ['soe_grp', 'is_manu', 'is_east', 'old_listed', 'high_top1', 'high_inst', 'big_firm']:
    tv = df[df['batch'] != '控制组'].dropna(subset=['ROA', 'DID'] + EXT).copy()
    tv['DG'] = tv['DID'] * tv[g]
    r = twfe(tv, 'ROA', ['DID', 'DG'] + EXT)
    if 'DID' in r['params'].index and 'DG' in r['params'].index:
        print(f"{g:12s} 仅处理组内: DID={r['params']['DID']:+.5f}(p={r['pvalues']['DID']:.3f}) "
              f"DG={r['params']['DG']:+.5f}(p={r['pvalues']['DG']:.3f}) N={r['nobs']}")