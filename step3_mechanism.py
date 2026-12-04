# -*- coding: utf-8 -*-
"""探索性机制分析
前提说明：基准 DID 系数不显著(p>0.2)，因此以下结果仅作"探索性"报告，
        用于描述政策后各中介变量的关联变化，不构成因果机制的证明。
"""
import sys
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from twfe import twfe
from common import EXT

OUT = r'F:\12月27日\overrides'
df = pd.read_pickle(OUT + r'\did_panel_grp.pkl')


def star(p):
    return '***' if p < .01 else '**' if p < .05 else '*' if p < .1 else ''


def run(y, xs=None, label=None):
    xs = EXT if xs is None else xs
    xs = [x for x in xs if x != y]
    r = twfe(df, y, ['DID'] + xs)
    if 'DID' not in r['params'].index:
        print(f"{label or y:20s} [退化]")
        return None
    b, se, p = r['params']['DID'], r['bse']['DID'], r['pvalues']['DID']
    print(f"{label or y:20s} b={b:+.5f}{star(p):3s} se={se:.5f} t={r['tvalues']['DID']:+6.2f} "
          f"p={p:.4f} N={r['nobs']:6d}")
    return dict(channel=label or y, var=y, coef=b, se=se, t=r['tvalues']['DID'], p=p,
                stars=star(p), N=int(r['nobs']))


print('=' * 105)
print('探索性机制分析（被解释变量=各渠道变量，DID 系数，扩展控制）')
print('注意：基准 ROA 的 DID 系数不显著(p=0.22)，以下仅为关联性描述')
print('=' * 105)

rows = []
print('\n【渠道一：经营效率】')
rows.append(run('ATO', label='总资产周转率 ATO'))
rows.append(run('Cap2', label='资产/营业收入'))

print('\n【渠道二：成本费用】')
rows.append(run('Mfee_w', label='管理费用率'))
rows.append(run('AgC1_2', label='经营费用率(第一类代理成本)'))

print('\n【渠道三：代理成本】')
rows.append(run('AgC1_1', label='管理费用率(代理成本1)'))
rows.append(run('Occupy', label='大股东占款'))

print('\n【渠道四：创新/成长】')
rows.append(run('Growth', label='营收增长率'))
rows.append(run('Cashflow', label='现金流比率'))

print('\n【渠道五：投资与规模】')
rows.append(run('FIXED', label='固定资产占比'))
rows.append(run('INV', label='存货占比'))
rows.append(run('TobinQ', label='托宾Q'))
rows.append(run('Employ', label='员工人数'))

print('\n【渠道六：杠杆】')
rows.append(run('Lev', label='资产负债率'))

res = pd.DataFrame([r for r in rows if r])
res.to_csv(OUT + r'\mechanism_exploratory.csv', index=False, encoding='utf-8-sig')

print('\n' + '=' * 105)
print('机制路径小结：按显著性排序')
print('=' * 105)
sig = res[res['p'] < 0.1].sort_values('p')
if len(sig):
    print(sig[['channel', 'coef', 'se', 'p', 'stars']].to_string(index=False))
else:
    print('无渠道达到 10% 显著水平')
print(f"\n共检验 {len(res)} 个渠道，{len(sig)} 个在 10% 水平显著")
print('已保存 mechanism_exploratory.csv')