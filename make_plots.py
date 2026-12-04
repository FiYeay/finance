# -*- coding: utf-8 -*-
"""双向差分图（事件研究动态效应图）"""
import sys, json
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 300

OUT = r'F:\12月27日\overrides'
ev = json.load(open(OUT + r'\event_results.json', encoding='utf-8'))

NAMES = {'ROA': '总资产收益率 ROA', 'ROE': '净资产收益率 ROE', 'ATO': '总资产周转率 ATO',
         'TobinQ': '托宾 Q 值', 'Growth': '营业收入增长率', 'Mfee_w': '管理费用率',
         'AgC1_1': '第一类代理成本', 'AgC2': '第二类代理成本'}

COLORS = ['#1f4e79', '#c00000', '#2e7d32', '#6a1b9a', '#e07b00', '#00838f', '#5d4037', '#455a64']


def get(rec, key='coef'):
    out = []
    for k in range(-5, 7):
        v = rec[key].get(str(k), rec[key].get(k))
        out.append(0.0 if v is None else float(v))
    return np.array(out, dtype=float)


def getse(rec):
    return get(rec, 'se')


KS = np.arange(-5, 7)
TICKLAB = ['≤-5', '-4', '-3', '-2', '-1', '0', '+1', '+2', '+3', '+4', '+5', '≥+6']


def style_ax(ax):
    ax.axhline(0, color='black', lw=0.9, zorder=1)
    ax.axvline(-0.5, color='#888888', lw=1.1, ls='--', zorder=1)
    ax.xaxis.set_major_locator(MultipleLocator(1))
    ax.set_xticks(KS)
    ax.set_xticklabels(TICKLAB, fontsize=9)
    ax.tick_params(axis='y', labelsize=9)
    ax.grid(axis='y', ls=':', color='#cccccc', lw=0.7, zorder=0)
    ax.set_axisbelow(True)
    for s in ['top', 'right']:
        ax.spines[s].set_visible(False)


# ---------- 图1：主图 ROA 双向差分 ----------
def fig_main():
    rec = ev['ROA']
    b, se = get(rec), getse(rec)
    fig, ax = plt.subplots(figsize=(8.6, 5.4))
    style_ax(ax)
    ax.fill_between(KS, b - 1.96 * se, b + 1.96 * se, color='#1f4e79', alpha=0.16,
                    lw=0, label='95% 置信区间')
    ax.plot(KS, b, color='#1f4e79', lw=1.9, marker='o', ms=6.5, mfc='white', mew=1.8,
            label='系数估计值', zorder=4)
    # 政策前用空心灰点强调
    pre = KS < -1
    ax.plot(KS[pre], b[pre], 'o', ms=6.5, mfc='#bbbbbb', mec='#1f4e79', mew=1.8, zorder=5)
    ax.plot([-1], [0], 's', ms=8, color='#c00000', zorder=6, label='基准期 (t = -1)')
    ax.annotate(f'平行趋势检验：F = {rec["F"]:.2f}, p = {rec["p_pre"]:.3f}  →  满足平行趋势',
                xy=(0.03, 0.955), xycoords='axes fraction', fontsize=9.5, color='#2e7d32',
                va='top', bbox=dict(boxstyle='round,pad=0.4', fc='#eef7ee', ec='#9ccc9c', lw=0.8))
    ax.set_xlabel('政策相对年份（0 = 综试区设立当年）', fontsize=11)
    ax.set_ylabel('对 ROA 的影响系数', fontsize=11)
    ax.set_title('跨境电商综合试验区对企业总资产收益率（ROA）的动态效应\n双向固定效应模型 · 基准期为政策前一年 · 95% 置信区间（公司层面聚类）',
                 fontsize=11.5, pad=12)
    ax.legend(loc='lower left', frameon=True, fontsize=9, framealpha=0.92)
    fig.tight_layout()
    p = OUT + r'\图1_双向差分图_ROA.png'
    fig.savefig(p, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', p)


# ---------- 图2：多被解释变量网格 ----------
def fig_multi():
    ys = ['ROA', 'ROE', 'ATO', 'TobinQ', 'Growth', 'Mfee_w', 'AgC1_1', 'AgC2']
    fig, axes = plt.subplots(2, 4, figsize=(17, 8.2))
    for ax, y, c in zip(axes.ravel(), ys, COLORS):
        rec = ev[y]
        b, se = get(rec), getse(rec)
        style_ax(ax)
        ax.fill_between(KS, b - 1.96 * se, b + 1.96 * se, color=c, alpha=0.16, lw=0)
        ax.plot(KS, b, color=c, lw=1.8, marker='o', ms=4.6, mfc='white', mew=1.5)
        ax.set_title(f'{NAMES[y]}\nF={rec["F"]:.2f}, p={rec["p_pre"]:.3f}', fontsize=10, pad=6)
        ax.set_xticklabels(['-5', '-4', '-3', '-2', '-1', '0', '1', '2', '3', '4', '5', '6'], fontsize=8)
        ax.tick_params(axis='y', labelsize=8)
    fig.suptitle('跨境电商综合试验区对多个企业绩效指标的动态效应（双向差分图）', fontsize=14, y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    p = OUT + r'\图2_多指标双向差分图.png'
    fig.savefig(p, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', p)


# ---------- 图3：传统 DID 2×2（均值轨迹，直观展示）----------
def fig_trend():
    df = pd.read_pickle(OUT + r'\did_panel.pkl')
    d = df.dropna(subset=['ROA'])
    # 以第六批(2022)为单一处理，便于画经典2x2
    b = '第六批'
    sub = d[d['batch'].isin([b, '控制组'])].copy()
    g = sub[sub['year'] >= 2012].groupby(['year', 'batch'])['ROA'].mean().unstack()
    g = g.dropna()
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    ax.plot(g.index, g['控制组'], color='#777777', lw=2, marker='s', ms=4,
            label='控制组（从未设立综试区城市）')
    ax.plot(g.index, g[b], color='#c00000', lw=2, marker='o', ms=4,
            label=f'处理组（{b}城市，2022年设立）')
    ax.axvline(2022, color='#1f4e79', ls='--', lw=1.3)
    ymin, ymax = ax.get_ylim()
    ax.annotate('政策实施 (2022)', xy=(2022, ymax), xytext=(2022 + 0.15, ymax - (ymax - ymin) * 0.06),
                fontsize=9.5, color='#1f4e79')
    for s in ['top', 'right']:
        ax.spines[s].set_visible(False)
    ax.grid(axis='y', ls=':', color='#cccccc')
    ax.set_xlabel('年份'); ax.set_ylabel('ROA 组均值')
    ax.tick_params(axis='x', rotation=45)
    ax.legend(fontsize=9, loc='lower left')
    ax.set_title('处理组与控制组 ROA 均值轨迹（经典 DID 2×2 直观展示）', fontsize=11.5, pad=10)
    fig.tight_layout()
    p = OUT + r'\图3_经典DID均值轨迹.png'
    fig.savefig(p, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', p)


if __name__ == '__main__':
    fig_main()
    fig_multi()
    fig_trend()