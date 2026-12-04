# -*- coding: utf-8 -*-
import json
r = json.load(open(r'F:\12月27日\123\finance\thesis\data\results.json', encoding='utf-8'))


def fmt(o):
    if isinstance(o, dict) and 'coef' in o:
        return f"{o['coef']:.4f} ({o['t']:.2f}) p={o['p']:.3f}"
    return str(o)


for k, v in r['base'].items():
    print(k, {kk: fmt(vv) for kk, vv in v.items() if kk not in ('N', 'r2')}, 'N=', v['N'], 'R2=', v['r2'])
print()
for k, v in r['rob'].items():
    print(k, {kk: fmt(vv) for kk, vv in v.items() if kk not in ('N', 'r2')}, v['N'], v['r2'])
print('\nIV', r['iv'])
print()
for k, v in r['mech'].items():
    print(k, {kk: fmt(vv) for kk, vv in v.items() if kk not in ('N', 'r2')}, v['N'])
print()
for k, v in r['het'].items():
    print(k, v)
print()
for k, v in r['esg3'].items():
    print(k, fmt(v.get(k) or v.get('esg')))
print()
for k, v in r['dis'].items():
    print(k, {kk: fmt(vv) for kk, vv in v.items() if kk not in ('N', 'r2')}, v['N'])
print('\ndesc')
for d in r['desc']:
    print(d)