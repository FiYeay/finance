# -*- coding: utf-8 -*-
"""机制渠道事件研究（只针对 Lev / ATO / AgC1_2，快速验证平行趋势）"""
import sys, json
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from scipy import stats
from twfe import twfe
from common import EXT

OUT = r'F:\12月27日\overrides'
df = pd.read_pickle(OUT + r'\did_panel_grp.pkl')

# 已有的安慰剂结果
try:
    prev = json.load(open(OUT + r'\mech_verify.json', encoding='utf-8'))
except Exception:
    prev = {}
prev.setdefault('Lev', {}).update({'real': 0.014278, 'p': 0.0005, 'plac_mean': 0.00644,
                                   'plac_sd': 0.00328, 'p_emp': 0.010})
prev.setdefault('ATO', {}).update({'real': -0.019713, 'p': 0.0186, 'plac_mean': -0.01857,
                                   'plac_sd': 0.00621, 'p_emp': 0.430})

print('=' * 100)
print('机制渠道事件研究（平行趋势检验 + 动态效应）')
print('=' * 100)
for y in ['Lev', 'ATO', 'AgC1_2']:
    xs = [x for x in EXT if x != y]
    d = pd.concat([df[df['first_treat'] > 0], df[df['batch'] == '控制组']], ignore_index=True)
    d = d[d['event'].isna() | ((d['event'] >= -5) & (d['event'] <= 6))].copy()
    cols = []
    for k in range(-5, 7):
        if k == -1:
            continue
        m = (d['event'].notna() & (d['event'] <= -5)) if k == -5 else \
            (d['event'].notna() & (d['event'] >= 6)) if k == 6 else (d['event'] == k)
        d[f'E{k}'] = m.astype(int); cols.append(f'E{k}')
    r = twfe(d, y, cols + xs)
    pre = [c for c in cols if int(c[1:]) < 0]
    idx = [r['V_index'].index(c) for c in pre]
    bp = r['params'][pre].to_numpy()
    F = float(bp @ np.linalg.solve(r['V'][np.ix_(idx, idx)], bp)) / len(pre)
    pv = float(stats.f.sf(F, len(pre), r['df_r']))
    coefs = {k: float(r['params'][f'E{k}']) for k in range(-5, 7) if k != -1}
    print(f"{y:8s} 平行趋势F={F:6.2f} p={pv:.4f} {'✓通过' if pv > .1 else '✗未通过'}")
    print('        ' + ' '.join(f"{k:+d}:{coefs[k]:+.4f}" for k in sorted(coefs)))
    prev.setdefault(y, {}).update({'F': F, 'p_pre': pv, 'event': coefs})

json.dump(prev, open(OUT + r'\mech_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n已保存 mech_verify.json')

# 汇总
print()
print('=' * 100)
print('机制渠道可信度汇总')
print('=' * 100)
for y, v in prev.items():
    if 'p_emp' in v:
        print(f"{y:8s} DID系数={v['real']:+.5f} (p={v['p']:.4f}) | 安慰剂经验p={v['p_emp']:.3f} "
              f"| 平行趋势p={v.get('p_pre', float('nan')):.3f} "
              f"-> {'可信渠道' if v['p_emp'] < .1 and v.get('p_pre', 0) > .1 else '不稳健'}")