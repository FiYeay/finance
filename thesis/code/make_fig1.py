# -*- coding: utf-8 -*-
"""fig1 only —— 理论框架图（重绘）"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimSun']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10.5

fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.4); ax.axis('off')


def bx(x, y, w, h, txt, fs=11, bold=False):
    p = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                       boxstyle='round,pad=0.05,rounding_size=0.10',
                       fc='white', ec='black', lw=1.1)
    ax.add_patch(p)
    ax.text(x, y, txt, ha='center', va='center', fontsize=fs,
            fontweight='bold' if bold else 'normal')


def ar(x1, y1, x2, y2, ls='-'):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=12,
                                 lw=1.1, color='black', linestyle=ls, shrinkA=1, shrinkB=1))


bx(1.9, 3.30, 2.6, 0.85, 'ESG表现', 12, True)
bx(5.0, 4.80, 3.1, 0.85, '代理成本\n（大股东占款）', 10.5)
bx(8.2, 3.30, 2.7, 0.85, '企业风险承担', 12, True)
bx(5.0, 1.55, 2.9, 0.85, 'ESG评级分歧', 11)

ar(3.15, 3.62, 3.55, 4.48)
ax.text(3.18, 4.18, 'H2a', fontsize=9.5)
ar(6.45, 4.48, 6.95, 3.62)
ax.text(6.72, 4.18, 'H2b', fontsize=9.5)
ar(3.20, 3.30, 6.85, 3.30)
ax.text(5.0, 3.05, 'H1', fontsize=9.5)
ar(5.0, 1.98, 5.0, 3.02)
ax.text(5.18, 2.45, 'H3', fontsize=9.5)
ax.text(9.85, 0.25, '注：H1为直接效应，H2a、H2b为中介路径，H3为调节效应。',
        ha='right', fontsize=8.5)
plt.tight_layout()
plt.savefig(r'F:\12月27日\123\finance\thesis\output\fig1_framework.png', dpi=300,
            bbox_inches='tight', facecolor='white')
print('ok')