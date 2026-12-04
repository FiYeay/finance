# -*- coding: utf-8 -*-
"""make_figs.py —— 生成论文插图（300dpi，中文字体）"""
import pandas as pd, numpy as np, sys, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.font_manager as fm
sys.path.insert(0, os.path.dirname(__file__))
from twfe2 import _demean

BASE = r'F:\12月27日\123\finance\thesis'
OUT = os.path.join(BASE, 'output')
os.makedirs(OUT, exist_ok=True)
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimSun']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10.5

df = pd.read_pickle(os.path.join(BASE, 'data', 'panel3.pkl'))
CTRL = ['Size', 'Lev', 'Growth', 'Cashflow', 'ATO', 'FIXED', 'TobinQ',
        'Top1', 'Board', 'Indep', 'Dual', 'Big4', 'INST', 'Mshare']
s = df[df.year >= 2009].copy()

# ---------------- 图1 理论框架 ----------------
fig, ax = plt.subplots(figsize=(7.2, 3.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis('off')
box = dict(boxstyle='round,pad=0.35', fc='white', ec='black', lw=1.1)


def bx(x, y, w, h, txt, fs=10.5, bold=False):
    p = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.06,rounding_size=0.12',
                       fc='white', ec='black', lw=1.1)
    ax.add_patch(p)
    ax.text(x, y, txt, ha='center', va='center', fontsize=fs,
            fontweight='bold' if bold else 'normal')


def ar(x1, y1, x2, y2, txt='', style='-|>', ls='-', dy=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=12,
                                 lw=1.1, color='black', linestyle=ls, shrinkA=2, shrinkB=2))
    if txt:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, txt, ha='center', va='center', fontsize=9.5,
                bbox=dict(fc='white', ec='none', pad=0.5))


bx(1.75, 3.55, 2.5, 0.9, 'ESG表现', 12, True)
bx(5.0, 3.55, 2.6, 0.9, '代理成本\n（大股东占款）')
bx(8.35, 3.55, 2.4, 0.9, '企业风险承担', 12, True)
ar(3.1, 3.55, 3.6, 3.55, 'H1', dy=0.22)
ar(3.1, 3.35, 7.1, 3.35, '', ls=(0, (4, 3)))
ax.text(6.25, 3.12, 'H1 直接效应', ha='center', fontsize=9.5)
ar(4.6, 3.55, 6.35, 3.55, 'H2a', dy=0.2)
ar(6.35, 3.4, 7.2, 3.5, 'H2b', dy=-0.25)
bx(5.0, 1.55, 2.9, 0.85, 'ESG评级分歧', 11)
ar(5.0, 2.0, 5.0, 3.05, 'H3', dy=0.0)
ax.text(5.22, 2.55, '调节', fontsize=9.5)
ax.text(9.6, 0.45, '注：实线为直接路径，虚线为总效应路径。', ha='right', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig1_framework.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

# ---------------- 图2 年度趋势 ----------------
yr = s.groupby('year').agg(esg=('esg', 'mean'), risk=('Risk', 'mean')).reset_index()
fig, ax1 = plt.subplots(figsize=(6.6, 3.5))
ax1.plot(yr.year, yr.esg, marker='o', ms=4, lw=1.4, color='black', label='ESG均值（左轴）')
ax1.set_xlabel('年份'); ax1.set_ylabel('ESG综合得分均值')
ax2 = ax1.twinx()
ax2.plot(yr.year, yr.risk, marker='s', ms=4, lw=1.4, ls='--', color='0.45', label='风险承担均值（右轴）')
ax2.set_ylabel('企业风险承担均值')
h1, l1 = ax1.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc='upper left', frameon=False, fontsize=9)
ax1.spines['top'].set_visible(False); ax2.spines['top'].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig2_trend.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

# ---------------- 图3 分箱散点（吸收固定效应后） ----------------
d = s.dropna(subset=['Risk', 'esg'] + CTRL).reset_index(drop=True)
G1 = pd.factorize(d['stkcd'])[0]; G2 = pd.factorize(d['year'])[0]
cols = ['Risk', 'esg'] + CTRL
M = _demean(d[cols].to_numpy(float), G1, G2)
ry = M[:, 0]; rx = M[:, 1]
q = pd.qcut(pd.Series(rx), 20, labels=False)
bs = pd.DataFrame({'x': rx, 'y': ry, 'q': q}).groupby('q').mean()
fig, ax = plt.subplots(figsize=(5.6, 3.6))
ax.scatter(bs.x, bs.y, s=26, color='black', zorder=3)
z = np.polyfit(bs.x, bs.y, 1)
xx = np.linspace(bs.x.min(), bs.x.max(), 50)
ax.plot(xx, np.polyval(z, xx), color='0.4', lw=1.2, ls='--')
ax.axhline(0, color='0.8', lw=0.7); ax.axvline(0, color='0.8', lw=0.7)
ax.set_xlabel('ESG表现（已吸收公司与年份固定效应及控制变量）')
ax.set_ylabel('企业风险承担（同上）')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig3_binscatter.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

# ---------------- 图4 E/S/G 系数森林图 ----------------
import json
R = json.load(open(os.path.join(BASE, 'data', 'results.json'), encoding='utf-8'))
labels = ['E（环境）', 'S（社会）', 'G（治理）', 'ESG综合']
keys = ['e_score', 's_score', 'g_score', 'esg']
coefs = [R['esg3'][k][k]['coef'] for k in keys]
ses = [R['esg3'][k][k]['se'] for k in keys]
fig, ax = plt.subplots(figsize=(5.4, 3.2))
ypos = np.arange(len(keys))[::-1]
ax.errorbar(coefs, ypos, xerr=1.96 * np.array(ses), fmt='o', color='black', capsize=3, ms=5)
ax.axvline(0, color='0.6', lw=0.9, ls='--')
ax.set_yticks(ypos); ax.set_yticklabels(labels)
ax.set_xlabel('对风险承担的边际效应（95%置信区间）')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'fig4_esg3.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print('figs done')