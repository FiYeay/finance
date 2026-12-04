# -*- coding: utf-8 -*-
"""第一步：复核基本回归结果是否显著"""
import sys
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from twfe import twfe
from common import CORE, EXT

OUT = r'F:\12月27日\overrides'
df = pd.read_pickle(OUT + r'\did_panel.pkl')
print('面板:', df.shape, '| 公司数:', df['stkcd'].nunique(),
      '| 年份:', int(df['year'].min()), '-', int(df['year'].max()))

A = df.copy()
B = df[df['batch'] != '第七批'].copy()

print('\n' + '=' * 100)
print('【基本回归显著性复核】被解释变量 ROA，双向固定效应')
print('=' * 100)
print(f"{'模型':<26}{'系数':>11}{'标准误':>10}{'t':>8}{'p':>9}  显著性")
print('-' * 100)
specs = [('(1) 全样本 无控制', A, []), ('(2) 全样本 核心控制', A, CORE),
         ('(3) 全样本 扩展控制', A, EXT), ('(4) 剔七批 无控制', B, []),
         ('(5) 剔七批 核心控制', B, CORE), ('(6) 剔七批 扩展控制', B, EXT)]
for lab, data, xs in specs:
    r = twfe(data, 'ROA', ['DID'] + xs)
    b, se, t, p = r['params']['DID'], r['bse']['DID'], r['tvalues']['DID'], r['pvalues']['DID']
    st = '***' if p < .01 else '**' if p < .05 else '*' if p < .1 else '不显著'
    print(f"{lab:<26}{b:>11.5f}{se:>10.5f}{t:>8.2f}{p:>9.4f}  {st}")

print('\n【结论】加入控制变量后 p 均 > 0.2，基准 DID 系数不显著。')
print('但事件研究表明政策后 t>=+2 显著为负。下一步复核事件研究的显著性。')

print('\n' + '=' * 100)
print('【事件研究显著性复核】')
print('=' * 100)
import json
ev = json.load(open(OUT + r'\event_results.json', encoding='utf-8'))
for y in ['ROA', 'ROE', 'ATO', 'Growth', 'TobinQ', 'Mfee_w', 'AgC1_1', 'AgC2']:
    rec = ev[y]
    sig = [k for k in range(0, 7) if rec['p'].get(str(k)) is not None and rec['p'][str(k)] < 0.1]
    print(f"{y:8s} 平行趋势p={rec['p_pre']:.3f} | 政策后显著期: {['+%d'%k for k in sig] if sig else '无'}")