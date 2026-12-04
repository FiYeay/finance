# -*- coding: utf-8 -*-
"""异质性与机制分析图"""
import sys, json
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 300

OUT = r'F:\12月27日\overrides'
sub = pd.read_csv(OUT + r'\hetero_subgroup_fdr.csv')
mech = pd.read_csv(OUT + r'\mechanism_exploratory.csv', keep_default_na=False, na_values=[])

# ============ 图4：异质性森林图 ============
fig, ax = plt.subplots(figsize=(9.6, 7.8))
dims = sub['dim'].unique()
ypos, labels, colors = [], [], []
y = 0
ticks, ticklabels = [], []
for dim in dims:
    y += 0.6
    g = sub[sub['dim'] == dim]
    for r in g.itertuples():
        ypos.append(y); labels.append(r.group)
        q = float(r.q_fdr); p = float(r.p)
        colors.append('#c00000' if q < .1 else ('#e08a00' if p < .1 else '#7f8c8d'))
        y += 1
    ticks.append(y - 1.0); ticklabels.append(dim)
    y += 0.4

for (yp, r, c) in zip(ypos, sub.itertuples(), colors):
    lo, hi = r.coef - 1.96 * r.se, r.coef + 1.96 * r.se
    ax.plot([lo, hi], [yp, yp], color=c, lw=1.5, alpha=.85)
    ax.plot(r.coef, yp, 'o', color=c, ms=7, mfc='white', mew=1.8, zorder=4)
ax.axvline(0, color='black', lw=1.0, ls='-')
ax.axvline(-0.00151, color='#1f4e79', lw=1.2, ls='--', alpha=.75)
ax.set_yticks(ypos); ax.set_yticklabels(labels, fontsize=9)
ax.tick_params(axis='y', pad=6)
# 维度名称放在最左侧独立区域（数据坐标之外，clip_on=False）
for t, lab in zip(ticks, ticklabels):
    ax.text(-0.0305, t, lab, fontsize=10, fontweight='bold', va='center', ha='left',
            color='#1f4e79', clip_on=False,
            bbox=dict(boxstyle='round,pad=0.32', fc='#eef3f8', ec='#b8cfe0', lw=.7))
ax.set_xlabel('DID 系数估计值（95% 置信区间）', fontsize=10.5, labelpad=8)
ax.set_xlim(-0.0135, 0.0105)
ax.grid(axis='x', ls=':', color='#cccccc', lw=.7)
ax.set_axisbelow(True)
for s in ['top', 'right', 'left']:
    ax.spines[s].set_visible(False)
ax.tick_params(axis='y', length=0)
ax.set_ylim(min(ypos) - 0.9, max(ypos) + 1.1)
ax.annotate('基准 DID = -0.0015', xy=(-0.00151, max(ypos) + 0.75), fontsize=8.5,
            color='#1f4e79', ha='center', va='center')
ax.set_title('图4  异质性检验：8 个维度、16 个分组的 DID 系数\n（FDR 多重检验校正后均不显著）',
             fontsize=11.5, pad=14)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker='o', color='#e08a00', ls='', mfc='white', mew=1.8, ms=7,
                          label='原始 p<0.10（FDR 后不显著）'),
                   Line2D([], [], marker='o', color='#7f8c8d', ls='', mfc='white', mew=1.8, ms=7,
                          label='p≥0.10')],
          loc='lower right', fontsize=9, framealpha=.93)
fig.subplots_adjust(left=0.40)
fig.savefig(OUT + r'\图4_异质性森林图.png', bbox_inches='tight', facecolor='white')
plt.close(fig)
print('saved 图4')

# ============ 图5：机制渠道对比 ============
# 剔除量纲差异过大的员工人数(百人级)与资产/营业收入，保证同图可比
m = mech[~mech['var'].isin(['Employ', 'Cap2'])].copy()
m = m.sort_values('p')
fig, ax = plt.subplots(figsize=(9.4, 6.4))
labels, vals, los, his, cols = [], [], [], [], []
for r in m.itertuples():
    labels.append(r.channel)
    vals.append(r.coef); los.append(r.coef - 1.96 * r.se); his.append(r.coef + 1.96 * r.se)
    if r.p < .01: cols.append('#c00000')
    elif r.p < .05: cols.append('#e07b00')
    elif r.p < .1: cols.append('#d4a017')
    else: cols.append('#9aa5aa')
ypos = np.arange(len(labels))
for i, c in enumerate(cols):
    ax.plot([los[i], his[i]], [i, i], color=c, lw=1.7, alpha=.85)
    ax.plot(vals[i], i, 'o', color=c, ms=7.5, mfc='white', mew=1.9, zorder=4)
    ax.annotate(f"{vals[i]:+.4f}", xy=(his[i], i), xytext=(4, 0), textcoords='offset points',
                fontsize=7.6, color=c, va='center')
ax.axvline(0, color='black', lw=1.0)
ax.set_yticks(ypos); ax.set_yticklabels(labels, fontsize=9.2)
ax.tick_params(axis='y', length=0)
ax.set_xlabel('DID 系数估计值（95% 置信区间）', fontsize=10.5, labelpad=8)
ax.grid(axis='x', ls=':', color='#cccccc', lw=.7)
ax.set_axisbelow(True)
for s in ['top', 'right', 'left']:
    ax.spines[s].set_visible(False)
ax.set_xlim(min(los) - 0.02, max(his) + 0.05)
ax.set_title('图5  探索性机制分析：各渠道的 DID 系数\n（已剔除量纲差异过大的员工人数与资产/营收比）',
             fontsize=11.5, pad=13)
ax.legend(handles=[
    Line2D([], [], marker='o', color='#c00000', ls='', mfc='white', mew=1.8, ms=7, label='p<0.01'),
    Line2D([], [], marker='o', color='#e07b00', ls='', mfc='white', mew=1.8, ms=7, label='p<0.05'),
    Line2D([], [], marker='o', color='#d4a017', ls='', mfc='white', mew=1.8, ms=7, label='p<0.10'),
    Line2D([], [], marker='o', color='#9aa5aa', ls='', mfc='white', mew=1.8, ms=7, label='p≥0.10')],
    loc='lower right', fontsize=9, framealpha=.93)
fig.tight_layout()
fig.savefig(OUT + r'\图5_机制渠道对比.png', bbox_inches='tight', facecolor='white')
plt.close(fig)
print('saved 图5')