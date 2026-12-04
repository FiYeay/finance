# -*- coding: utf-8 -*-
"""异质性与机制 最终汇总（含多重检验 FDR 校正）"""
import sys, json
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from twfe import twfe
from common import EXT

OUT = r'F:\12月27日\overrides'
df = pd.read_pickle(OUT + r'\did_panel_grp.pkl')
mech = json.load(open(OUT + r'\mech_verify.json', encoding='utf-8'))

def bh_fdr(p):
    """Benjamini-Hochberg FDR 校正"""
    p = np.asarray(p, float); n = len(p)
    order = np.argsort(p); ranked = p[order]
    q = ranked * n / (np.arange(n) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(n); out[order] = np.clip(q, 0, 1)
    return out

sub = pd.read_csv(OUT + r'\hetero_subgroup.csv')
sub['q_fdr'] = bh_fdr(sub['p'].values)
sub['sig_raw'] = (sub['p'] < .1).astype(int)
sub['sig_fdr'] = (sub['q_fdr'] < .1).astype(int)
sub.to_csv(OUT + r'\hetero_subgroup_fdr.csv', index=False, encoding='utf-8-sig')

print('=' * 108)
print('异质性检验结果（子样本回归，含 BH-FDR 多重检验校正）')
print('=' * 108)
print(f"{'维度':<10}{'分组':<16}{'系数':>11}{'标准误':>10}{'p值':>9}{'FDR q值':>10}  判断")
print('-' * 108)
for r in sub.itertuples():
    judge = 'FDR后仍显著' if r.q_fdr < .1 else ('仅原始显著' if r.p < .1 else '不显著')
    print(f"{r.dim:<10}{r.group:<16}{r.coef:>+11.5f}{r.se:>10.5f}{r.p:>9.4f}{r.q_fdr:>10.4f}  {judge}")

n_raw = int((sub['p'] < .1).sum()); n_fdr = int((sub['q_fdr'] < .1).sum())
print(f"\n共 {len(sub)} 个分组回归；原始 10% 显著 {n_raw} 个；FDR 校正后仍显著 {n_fdr} 个")
print(f"（16 次检验在 10% 水平下，纯随机也能期望出现约 1.6 个显著）")

print()
print('=' * 108)
print('机制渠道可信度（DID 系数 + 安慰剂 + 平行趋势 三重检验）')
print('=' * 108)
print(f"{'渠道':<10}{'DID系数':>11}{'p值':>9}{'安慰剂经验p':>12}{'平行趋势p':>11}  判断")
print('-' * 108)
for y in ['Lev', 'ATO']:
    v = mech[y]
    ok = v['p_emp'] < .1 and v.get('p_pre', 1) > .1
    print(f"{y:<10}{v['real']:>+11.5f}{v['p']:>9.4f}{v['p_emp']:>12.3f}{v.get('p_pre', float('nan')):>11.3f}  "
          f"{'通过三重检验' if ok else '未通过（不稳健）'}")
v = mech.get('AgC1_2', {})
if v:
    print(f"{'AgC1_2':<10}{-0.03753:>+11.5f}{0.0763:>9.4f}{'未做':>12}{v.get('p_pre', float('nan')):>11.3f}  仅平行趋势通过")

print()
print('=' * 108)
print('结论')
print('=' * 108)
print(f"""1. 基本回归不显著：加入控制变量后 DID 系数 -0.0013~-0.0016，p=0.21~0.32，安慰剂经验 p=0.68。
2. 异质性：16 个分组回归中原始显著 {n_raw} 个，FDR 校正后 {n_fdr} 个；
   唯一方向稳定的是「大规模企业」(b=-0.00234, p=0.0965) 与「上市年限长」(b=-0.00238, p=0.0802)，
   但均在 10% 边缘且经 FDR 后不再显著。整体应表述为"未发现稳健的异质性"。
3. 机制：13 个渠道中 4 个原始显著，但只有资产负债率(Lev) 通过安慰剂+平行趋势双重检验
   (b=+0.01428, p=0.0005, 安慰剂经验 p=0.010, 平行趋势 p=0.176)；
   总资产周转率(ATO) 的安慰剂经验 p=0.430，与随机分配不可区分，不稳健。""")

json.dump({'n_raw': n_raw, 'n_fdr': n_fdr, 'n_groups': len(sub)},
          open(OUT + r'\hetero_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n已保存 hetero_subgroup_fdr.csv / hetero_summary.json')