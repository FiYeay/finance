# -*- coding: utf-8 -*-
"""机制渠道的稳健性：为显著渠道补做安慰剂与事件研究"""
import sys
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np, json
from twfe import twfe
from common import EXT

OUT = r'F:\12月27日\overrides'
df = pd.read_pickle(OUT + r'\did_panel_grp.pkl')
rng = np.random.default_rng(20241201)

CHAN = ['Lev', 'ATO', 'Employ', 'AgC1_2', 'Mfee_w', 'Growth']
base_data = df.dropna(subset=['ROA', 'DID'] + EXT).copy()
treat_cities = df.loc[df['batch'] != '控制组', '所属城市'].dropna().unique()
years_pool = [int(y) for y in sorted(df.loc[df['batch'] != '控制组', 'first_treat'].unique()) if y > 0]

print('=' * 100)
print('A. 显著渠道的安慰剂检验（随机处理年份 200 次）')
print('=' * 100)
for y in CHAN:
    xs = [x for x in EXT if x != y]
    d0 = base_data.dropna(subset=[y]).copy()
    real = twfe(d0, y, ['DID'] + xs)
    rb, rp = real['params']['DID'], real['pvalues']['DID']
    fb = []
    for it in range(200):
        d = d0.copy()
        fy = rng.choice(years_pool, size=len(treat_cities))
        mp = dict(zip(treat_cities, fy))
        ft = d['所属城市'].map(mp).fillna(0).astype(int)
        d['DID'] = ((ft > 0) & (d['year'] >= ft)).astype(int)
        try:
            rr = twfe(d, y, ['DID'] + xs)
            fb.append(rr['params']['DID'])
        except Exception:
            pass
    fb = np.array(fb)
    p_emp = (np.abs(fb) >= abs(rb)).mean()
    print(f"{y:8s} 真实={rb:+.5f}(p={rp:.4f}) | 安慰剂均值={fb.mean():+.5f} sd={fb.std():.5f} "
          f"| 经验p={p_emp:.3f} -> {'较可信' if p_emp<0.1 else '与随机分配不可区分'}")

print()
print('=' * 100)
print('B. 显著渠道的事件研究（检验其是否满足平行趋势）')
print('=' * 100)
for y in CHAN:
    xs = [x for x in EXT if x != y]
    ev = df[df['first_treat'] > 0]
    ct = df[df['batch'] == '控制组']
    d = pd.concat([ev, ct], ignore_index=True)
    d = d[d['event'].isna() | ((d['event'] >= -5) & (d['event'] <= 6))].copy()
    cols = []
    for k in range(-5, 7):
        if k == -1: continue
        c = f'E{k}'
        if k == -5: m = d['event'].notna() & (d['event'] <= -5)
        elif k == 6: m = d['event'].notna() & (d['event'] >= 6)
        else: m = d['event'] == k
        d[c] = m.astype(int); cols.append(c)
    r = twfe(d, y, cols + xs)
    pre = [c for c in cols if int(c[1:]) < 0]
    idx = [r['V_index'].index(c) for c in pre]
    Vp = r['V'][np.ix_(idx, idx)]
    bp = r['params'][pre].to_numpy()
    from scipy import stats
    F = float(bp @ np.linalg.solve(Vp, bp)) / len(pre)
    pv = stats.f.sf(F, len(pre), r['df_r'])
    post = [f'E{k}' for k in range(2, 7) if f'E{k}' in r['params'].index]
    print(f"{y:8s} 平行趋势F={F:6.2f} p={pv:.4f} {'✓' if pv>.1 else '✗未通过'} | "
          f"t=+2..+6: " + ', '.join(f"{r['params'][c]:+.4f}" for c in post))