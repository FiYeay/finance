# -*- coding: utf-8 -*-
import json
R = json.load(open(r'F:\12月27日\123\finance\thesis\data\results.json', encoding='utf-8'))


def f(o):
    if isinstance(o, dict) and 'coef' in o:
        return f"{o['coef']:.5f} (t={o['t']:.2f}, p={o['p']:.4f})"
    return str(o)


print('BASE')
for k, v in R['base'].items():
    d = {kk: f(vv) for kk, vv in v.items() if kk not in ('N', 'r2')}
    print(' ', k, d['esg'], 'N', v['N'], 'R2', v['r2'])
print('\nROB')
for k, v in R['rob'].items():
    kk = [x for x in v if x not in ('N', 'r2')][0]
    print(' ', k, kk, f(v[kk]), 'N', v['N'], 'R2', v['r2'])
print('\nIV', {k: {kk: round(vv, 4) if isinstance(vv, float) else vv for kk, vv in v.items()} for k, v in R['iv'].items()})
print('\nMECH')
for k, v in R['mech'].items():
    print(' ', k, {kk: f(vv) for kk, vv in v.items() if kk not in ('N', 'r2')}, 'N', v['N'], 'R2', v['r2'])
print('\nHET')
for k, v in R['het'].items():
    if 'coef' in v: print(' ', k, v)
    else: print(' ', k, f(v['esg']), 'N', v['N'], 'R2', v['r2'])
print('\nESG3')
for k, v in R['esg3'].items():
    print(' ', k, f(v[k]), 'N', v['N'], 'R2', v['r2'])
print('\nDIS')
for k, v in R['dis'].items():
    print(' ', k, {kk: f(vv) for kk, vv in v.items() if kk not in ('N', 'r2')}, 'N', v['N'], 'R2', v['r2'])
print('\nDESC')
for d in R['desc']:
    print(f"  {d['var']:9s} N={d['N']:6d} mean={d['mean']:10.4f} sd={d['sd']:9.4f} min={d['min']:10.4f} p50={d['p50']:9.4f} max={d['max']:10.4f}")
print('\nCORR varlist', R['corr_vars'])