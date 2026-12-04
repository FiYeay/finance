# -*- coding: utf-8 -*-
"""Step 2: chart suite for regional urban income / consumption analysis.

Charts
 01 横向簇状柱形图  2023 年 31 省收入-支出对比（按区域排序）
 02 纵向簇状柱形图  四大区域 / 南北 人均收入与支出（2020 vs 2023）
 03 纵向簇状柱形图  四大区域分年度收入-支出分组柱形
 04 散点图+线性拟合  31 省收入-消费（2023），标注离群省份
 05 散点小多图     2020-2023 逐年收入-支出散点与回归线
 06 折线图         省际差异动态：CV / 基尼 / 极差比 / 泰尔（双轴）
 07 折线图         区域均值收入、支出轨迹 + 南北方
 08 折线图         洛伦兹曲线（2023）+ 2020 对比
 09 折线图         消费倾向（消费率）分布轨迹：均值/最高/最低/区间
 10 横向柱形图      2020->2023 收入与支出年均增速对比
 11 散点图         收入水平 vs 年均增速（收敛/发散检验）
 12 堆积柱形图      泰尔指数分解：组间 vs 组内
 13 散点图         收入-消费倾向：低消费倾向（"节俭/储蓄"）识别
 14 热量图式矩阵    （以散点+颜色替代行列矩阵）省际"收入-消费倾向"象限
"""
import json
import numpy as np
import pandas as pd
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import FuncFormatter
import matplotlib.patheffects as pe

warnings.filterwarnings("ignore")
for f in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
    fm.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": ["Microsoft YaHei"], "axes.unicode_minus": False,
    "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
    "axes.edgecolor": "#8a8a8a", "axes.linewidth": 0.8,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.7,
    "axes.axisbelow": True, "axes.titlesize": 13.5, "axes.labelsize": 11,
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "legend.fontsize": 9.5,
    "figure.facecolor": "white", "axes.facecolor": "white",
})

COL = {"东部": "#1f5fa9", "中部": "#e8833a", "西部": "#3f9c5a", "东北": "#b8446f",
       "北方": "#2f7fb8", "南方": "#d05a3c", "收入": "#1f5fa9", "支出": "#e8833a"}
SCALE = 0.60  # 图形按打印尺寸绘制：figsize 缩小、字号不变 -> 嵌入 A4 页面后文字相对更大


def fnote(fig, *args, **kwargs):
    """图内脚注已移至报告图注与正文，此处保留调用但不绘制（避免超出画布导致导出变形）。"""
    return None


def FS(w, h):
    """返回按打印缩放后的 figsize。"""
    return (w * SCALE, h * SCALE)


GREY = "#9aa0a6"
YEARS = [2020, 2021, 2022, 2023]
REGIONS = ["东部", "中部", "西部", "东北"]

S = json.load(open("analysis_summary.json", encoding="utf-8"))
df = pd.read_csv("data_clean.csv")
gr = pd.read_csv("province_metrics.csv", index_col=0)
agg = pd.read_csv("region_aggregates.csv")

ORDER = S["east"] + S["central"] + S["west"] + S["ne"]
M = pd.DataFrame(S["M"]).loc[ORDER]; M.columns = M.columns.astype(int)
C = pd.DataFrame(S["C"]).loc[ORDER]; C.columns = C.columns.astype(int)
Rt = pd.DataFrame(S["R"]).loc[ORDER]; Rt.columns = Rt.columns.astype(int)
G = pd.Series(S["groupmain"]).loc[ORDER]


def money(v):
    return f"{v:,.0f}"


def save(fig, name):
    path = "charts/" + name
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    print("saved", path)


def note(fig, text, y=-0.012):
    fnote(fig, 0.012, y, text, ha="left", va="top", fontsize=8.2, color="#5a5a5a", wrap=True)


def shade(fig, extra=False):
    pass


# ---------------------------------------------------------------- 01 横向簇状柱形
def chart01():
    x = np.arange(len(ORDER)); w = 0.4
    fig, ax = plt.subplots(figsize=FS(12.6, 10.4))
    fig.subplots_adjust(left=0.105, right=0.925, top=0.925, bottom=0.105)
    b1 = ax.barh(x - w / 2, M[2023], w, label="人均可支配收入", color=COL["收入"], edgecolor="white", lw=.5)
    b2 = ax.barh(x + w / 2, C[2023], w, label="人均消费支出", color=COL["支出"], edgecolor="white", lw=.5)
    ax.set_yticks(x); ax.set_yticklabels(ORDER, fontsize=9.6)
    ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.grid(axis="x")
    ax.set_xlabel("元 / 人")
    ax.set_xlim(0, 99500)
    for i, p in enumerate(ORDER):
        ax.text(M[2023][p] + 900, i - w / 2, money(M[2023][p]), va="center", fontsize=8.2, color="#16457a")
        ax.text(C[2023][p] + 900, i + w / 2, money(C[2023][p]), va="center", fontsize=8.2, color="#a4571f")
    # 区域分界线 + 区域名（置于绘图区右侧留白内，避免与柱端数字重叠）
    bounds = [0, len(S["east"]), len(S["east"]) + len(S["central"]),
              len(S["east"]) + len(S["central"]) + len(S["west"]), 31]
    for b in bounds[1:-1]:
        ax.axhline(b - .5, color="#555", lw=1.0, ls=(0, (4, 3)), zorder=0)
    names = ["东部 (10 省)", "中部 (6 省)", "西部 (12 省)", "东北 (3 省)"]
    for i, b in enumerate(bounds[:-1]):
        mid = (bounds[i] + bounds[i + 1] - 1) / 2
        ax.text(97600, mid, names[i], rotation=270, va="center", ha="center", fontsize=9.2,
                color=COL[REGIONS[i]], fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=.85))
        ax.axhspan(bounds[i] - .5, bounds[i + 1] - .5, color=COL[REGIONS[i]], alpha=0.045, zorder=0)
    ax.set_title("2023 年 31 个省份城镇居民人均可支配收入与人均消费支出\n（按四大区域分组、区域内按收入降序）",
                 fontsize=14, fontweight="bold", pad=12)
    ax.legend(loc="lower right", frameon=True, framealpha=.95, fontsize=9.5)
    ax.axvline(M[2023].mean(), color="#16457a", lw=1.0, ls="--", alpha=.55)
    ax.axvline(C[2023].mean(), color="#a4571f", lw=1.0, ls="--", alpha=.55)
    ax.text(M[2023].mean() + 600, 30.7, f"全国省均值 {money(M[2023].mean())}", fontsize=8.2, color="#16457a", va="bottom")
    ax.text(C[2023].mean() + 600, 30.7, f"{money(C[2023].mean())}", fontsize=8.2, color="#a4571f", va="bottom")
    fnote(fig, 0.012, 0.040, "数据来源：31 省（区、市）2023 年城镇居民人均可支配收入、人均消费支出。图中虚线为全国 31 省简单平均值。",
             fontsize=8.2, color="#5a5a5a")
    save(fig, "图01_横向簇状柱形_2023各省收入支出对比.png")


# ---------------------------------------------------------------- 02 纵向簇状（区域，2020 vs 2023）
def chart02():
    grp = ["东部", "中部", "西部", "东北"]
    d20 = agg[(agg.scheme == "区域") & (agg.year == 2020)].set_index("group").loc[grp]
    d23 = agg[(agg.scheme == "区域") & (agg.year == 2023)].set_index("group").loc[grp]
    n20 = agg[(agg.scheme == "南北") & (agg.year == 2020)].set_index("group")
    n23 = agg[(agg.scheme == "南北") & (agg.year == 2023)].set_index("group")

    fig, axes = plt.subplots(1, 2, figsize=FS(13.6, 6.4), gridspec_kw=dict(width_ratios=[1.55, 1]))
    fig.subplots_adjust(left=0.075, right=0.985, top=0.80, bottom=0.16, wspace=0.22)

    ax = axes[0]
    x = np.arange(len(grp)); w = 0.2
    series = [("2020 收入", d20.X, "#a8c4e3", "-"), ("2020 支出", d20.Y, "#f2c49b", "-"),
              ("2023 收入", d23.X, COL["收入"], "-"), ("2023 支出", d23.Y, COL["支出"], "-")]
    for i, (lab, v, col, _) in enumerate(series):
        bars = ax.bar(x + (i - 1.5) * w, v.values, w, label=lab, color=col, edgecolor="white", lw=.6)
        for b_, val in zip(bars, v.values):
            ax.text(b_.get_x() + b_.get_width() / 2, val + 900, f"{val/1000:.1f}k", ha="center",
                    fontsize=8.4, color="#333")
    ax.set_xticks(x); ax.set_xticklabels([f"{g}\n(n={int(d23.loc[g,'n'])})" for g in grp], fontsize=11)
    ax.set_ylabel("元 / 人"); ax.grid(axis="x", visible=False)
    ax.set_ylim(0, 71000)

    for i, g in enumerate(grp):
        ax.axvspan(i - .47, i + .47, color=COL[g], alpha=.06, zorder=0)
        ax.text(i, 68500, ("东-西 71%" if g == "西部" else
                           f"东-{g} {d23.loc[g,'X']/d23.loc['东部','X']*100:.0f}%") if g != "东部" else "基准",
                ha="center", fontsize=8.4, color=COL[g] if g != "东部" else "#333",
                fontweight="bold" if g != "东部" else "normal")

    ax = axes[1]
    x = np.arange(2); w = 0.2
    ns = pd.concat([n20, n23])
    series2 = [("2020 收入", n20.loc[["北方", "南方"]].X, "#a8c4e3"),
               ("2020 支出", n20.loc[["北方", "南方"]].Y, "#f2c49b"),
               ("2023 收入", n23.loc[["北方", "南方"]].X, COL["收入"]),
               ("2023 支出", n23.loc[["北方", "南方"]].Y, COL["支出"])]
    for i, (lab, v, col) in enumerate(series2):
        bars = ax.bar(x + (i - 1.5) * w, v.values, w, label=lab, color=col, edgecolor="white", lw=.6)
        for b_, val in zip(bars, v.values):
            ax.text(b_.get_x() + b_.get_width() / 2, val + 900, f"{val/1000:.1f}k", ha="center", fontsize=8.4, color="#333")
    ax.set_xticks(x); ax.set_xticklabels([f"北方\n(n=15)", f"南方\n(n=16)"], fontsize=11)
    ax.grid(axis="x", visible=False); ax.set_ylim(0, 71000)

    ax.axvspan(-.47, .47, color=COL["北方"], alpha=.05, zorder=0)
    ax.axvspan(.53, 1.47, color=COL["南方"], alpha=.05, zorder=0)
    diff = n23.loc["南方", "X"] - n23.loc["北方", "X"]
    ax.text(.5, 66800, f"2023 年南方高于北方\n{diff:,.0f} 元", ha="center", fontsize=9,
            color="#8a3b22", fontweight="bold", va="top")
    h1, l1 = axes[0].get_legend_handles_labels()
    fig.legend(h1, l1, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 0.885), frameon=False, fontsize=10.5)
    fig.suptitle("区域与南北维度：收入-支出规模差异（左：四大区域；右：南北）", fontsize=14.5, fontweight="bold", y=0.985)
    fnote(fig, 0.07, 0.025, "注：区域数值为各省简单算术平均；标注为 2023 年该区域收入相当于东部水平的比例。",
             fontsize=8.4, color="#5a5a5a")
    save(fig, "图02_纵向簇状柱形_四大区域与南北_收入支出.png")


# ---------------------------------------------------------------- 03 纵向簇状（四大区域 × 4 年）
def chart03():
    fig, axes = plt.subplots(2, 2, figsize=FS(13.4, 9.0), sharey=True)
    fig.subplots_adjust(left=0.075, right=0.985, top=0.845, bottom=0.115, hspace=0.46, wspace=0.10)
    for k, (ax, g) in enumerate(zip(axes.ravel(), REGIONS)):
        sub = agg[(agg.scheme == "区域") & (agg.group == g)].set_index("year").loc[YEARS]
        x = np.arange(4); w = .38
        b1 = ax.bar(x - w / 2, sub.X, w, label="收入", color=COL[g], edgecolor="white", lw=.6)
        b2 = ax.bar(x + w / 2, sub.Y, w, label="消费", color=COL[g], alpha=.42, edgecolor="white", lw=.6)
        for b_, val in zip(b1, sub.X):
            ax.text(b_.get_x() + w / 2, val + 900, f"{val/1000:.1f}", ha="center", fontsize=8.4, color="#222")
        for b_, val in zip(b2, sub.Y):
            ax.text(b_.get_x() + w / 2, val + 900, f"{val/1000:.1f}", ha="center", fontsize=8.4, color="#444")
        ax.set_xticks(x); ax.set_xticklabels([f"{y}年" for y in YEARS])
        ax.set_title(f"{g}地区（{int(sub.n.iloc[0])} 省）", fontsize=12.5, fontweight="bold",
                     color=COL[g], pad=8)
        ax.set_ylim(0, 79000); ax.grid(axis="x", visible=False)
        if k == 0:
            ax.legend(loc="upper left", frameon=False, fontsize=9.5, ncol=2)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/1000:.0f}k"))
        ax.axhline(0, color="#999", lw=.8)
    for ax in axes[:, 0]:
        ax.set_ylabel("元 / 人")
    fig.suptitle("四大区域分年度人均可支配收入与消费支出（深色=收入，浅色=消费，单位：千元）",
                 fontsize=14.5, fontweight="bold", y=0.965)
    fnote(fig, 0.065, 0.028, "注：柱顶数字单位为千元；2022 年消费在各区域普遍回落，2023 年显著反弹。",
             fontsize=8.4, color="#5a5a5a")
    save(fig, "图03_纵向簇状柱形_四大区域分年度.png")


# ---------------------------------------------------------------- 04 散点 + 拟合（2023）
def chart04():
    x = M[2023].values; y = C[2023].values
    reg = S["regs"]["2023"]
    fig, ax = plt.subplots(figsize=FS(12.0, 8.8))
    fig.subplots_adjust(left=0.085, right=0.975, top=0.905, bottom=0.135)
    for g in REGIONS:
        m = (G == g).values
        ax.scatter(x[m], y[m], s=95, color=COL[g], edgecolor="white", lw=1.1, label=g, zorder=3, alpha=.92)
    ax.scatter([], [], s=0, label=f"拟合：消费 = {reg['a']:,.0f} + {reg['b']:.3f} × 收入  (R²={reg['r2']:.3f})", color="none")
    xs = np.linspace(33000, 94000, 100)
    ax.plot(xs, reg["a"] + reg["b"] * xs, color="#c62828", lw=2.0, zorder=2, label="_nolegend_")
    # 均值参考线
    ax.axvline(M[2023].mean(), color=GREY, lw=1, ls="--"); ax.axhline(C[2023].mean(), color=GREY, lw=1, ls="--")
    ax.text(M[2023].mean() - 700, 55600, f"收入省均值\n{money(M[2023].mean())}", fontsize=8, color="#666",
            va="top", ha="right")
    ax.text(93300, C[2023].mean() + 450, f"支出省均值 {money(C[2023].mean())}", fontsize=8, color="#666", ha="right")
    # 手工偏移，避免密集区重叠
    offs = {"北京": (10, 8), "上海": (10, 8), "浙江": (10, 8), "江苏": (10, 8), "天津": (-12, 9),
            "广东": (10, 8), "福建": (10, -14), "山东": (10, -14), "河南": (-10, -16), "四川": (10, 8),
            "湖北": (10, 8), "安徽": (-12, 9), "湖南": (10, 8), "辽宁": (-12, 9), "黑龙江": (10, -14),
            "甘肃": (-12, 8), "青海": (10, 8), "吉林": (-12, 9), "新疆": (10, -15), "宁夏": (10, 8),
            "山西": (-12, -16), "陕西": (10, 8), "河北": (-12, 9), "内蒙古": (10, 10), "重庆": (10, 8),
            "广西": (-12, -16), "贵州": (10, -15), "江西": (10, 8), "海南": (10, 8), "云南": (10, 8),
            "西藏": (10, 8)}
    for i, p in enumerate(ORDER):
        dx, dy = offs.get(p, (8, 6))
        ax.annotate(p, (x[i], y[i]), textcoords="offset points", xytext=(dx, dy), fontsize=9.0,
                    ha="right" if dx < 0 else "left", va="center",
                    color=COL[G.iloc[i]], fontweight="bold",
                    path_effects=[pe.withStroke(linewidth=2.6, foreground="white")])
    # 两个特殊省说明（放在空白处，不穿越图形）
    ax.annotate("甘肃：收入最低、消费相对偏高\n消费率 67.9%，储蓄空间最小",
                xy=(M[2023]["甘肃"], C[2023]["甘肃"]), xytext=(34500, 33800), fontsize=8.6, color="#5a4a1a",
                arrowprops=dict(arrowstyle="->", color="#b59a3a", lw=1, connectionstyle="arc3,rad=-0.25"),
                ha="left", va="center",
                bbox=dict(boxstyle="round,pad=0.35", fc="#fffbe6", ec="#e0cf8a", lw=.8))
    ax.annotate("北京：收入最高但消费率最低（57.4%），\n储蓄意愿强、消费潜力未释放",
                xy=(M[2023]["北京"], C[2023]["北京"]), xytext=(63500, 50500), fontsize=8.6, color="#1d3f66",
                arrowprops=dict(arrowstyle="->", color="#4a7fb5", lw=1, connectionstyle="arc3,rad=0.22"),
                ha="left", va="center",
                bbox=dict(boxstyle="round,pad=0.35", fc="#eaf3fb", ec="#a9c8e6", lw=.8))
    ax.set_xlabel("城镇居民人均可支配收入（元）"); ax.set_ylabel("城镇居民人均消费支出（元）")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/10000:.2g}万"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/10000:.2g}万"))
    ax.set_xlim(32000, 94000); ax.set_ylim(22800, 57500)
    ax.legend(loc="lower right", frameon=True, framealpha=.95, fontsize=9.5)
    ax.set_title("收入与消费的强线性关系：31 省散点图（2023 年）", fontsize=14.5, fontweight="bold", pad=14)
    fnote(fig, 0.085, 0.035,
             f"含义：横轴每增加 1 万元收入，消费约增加 {reg['b']*10000:,.0f} 元；截距 {reg['a']:,.0f} 元可视为"
             f"与收入无关的“刚性基本消费”。收入能解释消费省际差异的 {reg['r2']*100:.1f}%。",
             fontsize=9, color="#333")
    save(fig, "图04_散点图_收入与消费_2023.png")


# ---------------------------------------------------------------- 05 散点小多图（逐年）
def chart05():
    fig, axes = plt.subplots(2, 2, figsize=FS(12.6, 9.4))
    fig.subplots_adjust(left=0.075, right=0.975, top=0.87, bottom=0.10, hspace=0.30, wspace=0.13)
    for ax, yr in zip(axes.ravel(), YEARS):
        x = M[yr].values; y = C[yr].values; r = S["regs"][str(yr)]
        for g in REGIONS:
            m = (G == g).values
            ax.scatter(x[m], y[m], s=42, color=COL[g], edgecolor="white", lw=.7, alpha=.9)
        xs = np.linspace(30000, 92000, 50)
        ax.plot(xs, r["a"] + r["b"] * xs, color="#c62828", lw=1.8)
        ax.text(.03, .955, f"{yr} 年", transform=ax.transAxes, fontsize=12.5, fontweight="bold", va="top")
        ax.text(.03, .855, f"斜率 β = {r['b']:.3f}\nR² = {r['r2']:.3f}\n对数弹性 = {r['loglog_b']:.3f}",
                transform=ax.transAxes, fontsize=9, va="top", color="#333",
                bbox=dict(boxstyle="round,pad=.3", fc="white", ec="#ddd"))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/10000:.2g}万"))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/10000:.2g}万"))
        ax.set_xlim(29000, 93000); ax.set_ylim(19000, 58000)
    for ax in axes[:, 0]:
        ax.set_ylabel("人均消费支出（元）")
    for ax in axes[1, :]:
        ax.set_xlabel("人均可支配收入（元）")
    h = [plt.Line2D([], [], marker="o", ls="", color=COL[g], label=g) for g in REGIONS]
    fig.legend(handles=h, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.925), fontsize=10)
    fig.suptitle("逐年收入-消费散点图：拟合斜率由 2020 年 0.526 升至 2023 年 0.571",
                 fontsize=14.5, fontweight="bold", y=0.965)
    fnote(fig, 0.075, 0.028, "含义：每个省的“边际消费增量”被时间逐步抬高——收入每增加 1 万元，"
             "可多带来约 5,300→5,700 元消费，且拟合优度始终 >0.93，说明“收入决定消费”的结构稳定。",
             fontsize=9, color="#333")
    save(fig, "图05_散点小多图_逐年收入消费关系.png")


# ---------------------------------------------------------------- 06 折线：差异度动态
def chart06():
    d = S["desc"]
    cvX = [d[str(y)]["X"]["cv"] * 100 for y in YEARS]
    cvY = [d[str(y)]["Y"]["cv"] * 100 for y in YEARS]
    gX = [S["gini"][str(y)]["X"] for y in YEARS]
    gY = [S["gini"][str(y)]["Y"] for y in YEARS]
    mrX = [d[str(y)]["X"]["max_min"] for y in YEARS]
    mrY = [d[str(y)]["Y"]["max_min"] for y in YEARS]
    tX = [d[str(y)]["X"]["theil"] * 1000 for y in YEARS]
    tY = [d[str(y)]["Y"]["theil"] * 1000 for y in YEARS]

    fig, axes = plt.subplots(2, 2, figsize=FS(12.6, 9.0))
    fig.subplots_adjust(left=0.10, right=0.975, top=0.865, bottom=0.115, hspace=0.40, wspace=0.28)

    def lineplot(ax, title, series, ylabel, fmt="{:.2f}"):
        for lab, v, col, mk in series:
            ax.plot(YEARS, v, marker=mk, color=col, lw=2.3, ms=7, label=lab,
                    markeredgecolor="white", markeredgewidth=1)
            for xx, yy in zip(YEARS, v):
                ax.annotate(fmt.format(yy), (xx, yy), textcoords="offset points", xytext=(0, 10),
                            ha="center", fontsize=8.6, color=col)
        ax.set_title(title, fontsize=12.5, fontweight="bold")
        ax.set_ylabel(ylabel); ax.set_xticks(YEARS); ax.grid(axis="x", visible=False)
        ax.legend(frameon=False, fontsize=9.5, loc="best")
        ax.margins(y=.26)

    lineplot(axes[0, 0], "① 变异系数 CV（%）——省际相对差距",
             [("收入", cvX, COL["收入"], "o"), ("消费", cvY, COL["支出"], "s")], "%")
    lineplot(axes[0, 1], "② 极差倍数（最高省 / 最低省）",
             [("收入", mrX, COL["收入"], "o"), ("消费", mrY, COL["支出"], "s")], "倍")
    lineplot(axes[1, 0], "③ 省际基尼系数",
             [("收入", gX, COL["收入"], "o"), ("消费", gY, COL["支出"], "s")], "基尼系数", "{:.4f}")
    lineplot(axes[1, 1], "④ 泰尔指数（×1000）",
             [("收入", tX, COL["收入"], "o"), ("消费", tY, COL["支出"], "s")], "泰尔×1000")

    fig.suptitle("地区发展均衡性：四大差距指标的四年动态", fontsize=15, fontweight="bold", y=0.975)
    fnote(fig, 0.055, 0.032,
             "结论：收入差距四年基本“高位平台化”（CV 26.3%→26.6%，泰尔指数 29.4→30.2，基尼 0.1209→0.1247），"
             "消费差距则明显扩大（CV 23.2%→24.5%，极差倍数 2.21→2.25，基尼 0.1131→0.1177）。"
             "即“富裕省份消费扩张更快”，差距收敛尚未出现。",
             fontsize=9.2, color="#333")
    save(fig, "图06_折线图_地区差距动态_四指标.png")


# ---------------------------------------------------------------- 08 洛伦兹曲线
def chart08():
    fig, axes = plt.subplots(1, 2, figsize=FS(12.2, 5.8))
    fig.subplots_adjust(left=0.07, right=0.98, top=0.82, bottom=0.18, wspace=0.2)
    names = {"X": "人均可支配收入", "Y": "人均消费支出"}
    for ax, k in zip(axes, ("X", "Y")):
        ax.plot([0, 1], [0, 1], color=GREY, lw=1.2, ls="--", label="绝对平均线")
        for yr, ls, lw in ((2020, "-", 2.2), (2023, "-", 2.6)):
            cum = S["lorenz"][str(yr)][k]
            xs = np.linspace(0, 1, len(cum))
            ax.plot(xs, cum, ls=ls, lw=lw, color=COL["收入"] if k == "X" else COL["支出"],
                    alpha=.65 if yr == 2020 else 1.0, marker="o" if yr == 2023 else None,
                    ms=3.4, label=f"{yr} 年（基尼 {S['gini'][str(yr)][k]:.4f}）")
        ax.fill_between([0, 1], [0, 1], [0, 0], color=GREY, alpha=.06)
        ax.set_title(f"{names[k]}的洛伦兹曲线（31 省等权）", fontsize=12, fontweight="bold")
        ax.set_xlabel("省份累计占比（按人均值升序）"); ax.set_ylabel("累计值占比")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v*100:.0f}%"))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v*100:.0f}%"))
        ax.legend(frameon=False, fontsize=9, loc="upper left")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    fig.suptitle("省际差距的洛伦兹曲线：曲线越向下弯曲，分布越不均衡", fontsize=14.5, fontweight="bold", y=0.955)
    fnote(fig, 0.07, 0.04,
             "解读：收入曲线 2023 年较 2020 年略微下移（基尼 0.1209→0.1247，+0.0038），消费曲线下移更明显"
             "（0.1131→0.1177，+0.0046）。注意此处为 31 省等权省际差距，数值低于个人收入基尼系数，不可与之直接比较。",
             fontsize=9, color="#333")
    save(fig, "图08_折线图_洛伦兹曲线.png")


# ---------------------------------------------------------------- 09 消费倾向轨迹
def chart09():
    fig, ax = plt.subplots(figsize=FS(11.6, 6.4))
    fig, ax = plt.subplots(figsize=FS(10.6, 6.2))
    fig.subplots_adjust(left=0.09, right=0.75, top=0.87, bottom=0.15)
    hi = Rt.idxmax(axis=0); lo = Rt.idxmin(axis=0)
    ax.fill_between(YEARS, Rt.min(axis=0), Rt.max(axis=0), color=COL["支出"], alpha=.13, label="省际区间（最高–最低）")
    ax.plot(YEARS, Rt.mean(axis=0), marker="o", lw=2.8, color="#333", ms=8, markeredgecolor="white",
            label="31 省均值")
    ax.plot(YEARS, Rt.median(axis=0), marker="D", lw=1.4, ls="--", color=GREY, ms=5, label="中位数")
    ax.plot(YEARS, Rt.loc["北京"], marker="^", lw=1.8, color="#1d7a8c", ms=7, label="北京（收入最高）")
    ax.plot(YEARS, Rt.loc["上海"], marker="v", lw=1.8, color="#2e5aa8", ms=7, label="上海（收入第 2）")
    ax.plot(YEARS, Rt.loc["甘肃"], marker="s", lw=1.8, color="#a33", ms=6.5, label="甘肃（收入最低）")
    for yr in YEARS:
        ax.annotate(f"{hi[yr]} {Rt[yr].max():.1f}%", (yr, Rt[yr].max()), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=8.4, color="#a4571f")
        ax.annotate(f"{lo[yr]} {Rt[yr].min():.1f}%", (yr, Rt[yr].min()), textcoords="offset points",
                    xytext=(0, -16), ha="center", fontsize=8.4, color="#555")
    ax.set_xticks(YEARS); ax.set_xticklabels([f"{y} 年" for y in YEARS], fontsize=10.5)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.0f}%"))
    ax.set_yticks([55, 60, 65, 70])
    ax.set_ylabel("消费率 = 人均消费支出 / 人均可支配收入")
    ax.set_title("消费倾向（消费率）的省际分布与动态", fontsize=14, fontweight="bold", pad=10)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=9.2)
    ax.set_xlim(2019.7, 2023.3); ax.set_ylim(53.0, 74.5)
    fnote(fig, 0.08, 0.03,
             "解读：省际消费率高度集中（2023 年 55.6%–71.1%，区间宽度 15.5 个百分点，变异系数仅 6.1%），"
             "说明“相对消费意愿”比“收入绝对水平”稳定得多；2022 年全体下移、2023 年反弹，其中内蒙古（+8.5pp）、贵州（+7.7pp）、"
             "湖北（+7.7pp）的消费率上升最快，青海（−5.7pp）、西藏（−5.0pp）下降最多。",
             fontsize=9, color="#333")
    save(fig, "图09_折线图_消费率分布轨迹.png")


# ---------------------------------------------------------------- 10 横向柱：增速
def chart10():
    d = gr.sort_values("收入年均增速", ascending=True)
    y = np.arange(len(d)); w = .4
    fig, ax = plt.subplots(figsize=FS(11.4, 9.6))
    fig.subplots_adjust(left=0.11, right=0.985, top=0.91, bottom=0.10)
    ax.barh(y - w / 2, d["收入年均增速"] * 100, w, color=COL["收入"], label="收入年均增速", edgecolor="white", lw=.5)
    ax.barh(y + w / 2, d["支出年均增速"] * 100, w, color=COL["支出"], label="消费年均增速", edgecolor="white", lw=.5)
    for i, (p, r) in enumerate(d.iterrows()):
        ax.text(r["收入年均增速"] * 100 + .12, i - w / 2, f"{r['收入年均增速']*100:.1f}", va="center", fontsize=8.2, color="#16457a")
        ax.text(r["支出年均增速"] * 100 + .12, i + w / 2, f"{r['支出年均增速']*100:.1f}", va="center", fontsize=8.2, color="#a4571f")
        ax.text(-0.35, i, "", va="center")
    ax.set_yticks(y); ax.set_yticklabels(d.index)
    for lbl, p in zip(ax.get_yticklabels(), d.index):
        lbl.set_color(COL[G[p]])
    ax.axvline(d["收入年均增速"].mean() * 100, color="#16457a", ls="--", lw=1, alpha=.6)
    ax.axvline(d["支出年均增速"].mean() * 100, color="#a4571f", ls="--", lw=1, alpha=.6)
    ax.set_xlabel("年均复合增速（% ，2020→2023）")
    ax.set_xlim(0, 13)
    ax.grid(axis="y", visible=False)
    ax.set_title("2020→2023 年 31 省收入与消费的年均增速对比\n（蓝=收入，橙=消费；虚线为全国省均值）",
                 fontsize=13.5, fontweight="bold", pad=11)
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.995), frameon=True, framealpha=.95)
    fnote(fig, 0.11, 0.028,
             "关键点：31 省中有 22 省消费增速高于收入增速；西藏以 8.0% 的收入增速领跑，吉林仅 3.9%；"
             "湖北（11.2%）、内蒙古（10.5%）、贵州（10.4%）消费恢复最快，青海（1.4%）、甘肃（3.2%）、山东（3.5%）最慢。",
             fontsize=8.8, color="#333")
    save(fig, "图10_横向柱形_收入与消费年均增速.png")


# ---------------------------------------------------------------- 11 收敛检验散点
def chart11():
    fig, axes = plt.subplots(1, 2, figsize=FS(12.8, 6.2))
    fig.subplots_adjust(left=0.075, right=0.98, top=0.80, bottom=0.19, wspace=0.24)
    LAB = {"收入": {"西藏": (8, 2), "湖北": (8, 2), "吉林": (-8, -4), "青海": (8, -2), 
                   "上海": (8, -10), "甘肃": (-8, 4), "江苏": (8, 2), "安徽": (8, 2), "浙江": (8, 2)},
           "支出": {"西藏": (8, 2), "湖北": (8, 2), "吉林": (-8, 4), "青海": (8, -2), "北京": (8, 2),
                   "上海": (-8, 7), "甘肃": (8, -2), "贵州": (8, -10), "浙江": (8, 2)}}
    for ax, k, tab in ((axes[0], "收入", gr["收入年均增速"]), (axes[1], "支出", gr["支出年均增速"])):
        lvl = (M[2020] if k == "收入" else C[2020])
        for g in REGIONS:
            m = (G == g)
            ax.scatter(lvl[m] / 10000, tab[m] * 100, s=75, color=COL[g], edgecolor="white", lw=1,
                       label=g, zorder=3, alpha=.92)
        b = np.polyfit(lvl.values / 10000, tab.values * 100, 1)
        xs = np.linspace(lvl.min() / 10000, lvl.max() / 10000, 50)
        ax.plot(xs, np.polyval(b, xs), color="#c62828", lw=1.9, ls="-", zorder=2)
        c = S["conv"][k]
        for p, (dx, dy) in LAB[k].items():
            ax.annotate(p, (lvl[p] / 10000, tab[p] * 100), textcoords="offset points", xytext=(dx, dy),
                        fontsize=8.6, color=COL[G[p]], fontweight="bold", ha="left" if dx > 0 else "right",
                        va="center", path_effects=[pe.withStroke(linewidth=2.6, foreground="white")])
        ax.set_title(f"{k}：2020 年水平 vs 2020→2023 年均增速", fontsize=12, fontweight="bold")
        ax.set_xlabel(f"2020 年人均{k}（万元）"); ax.set_ylabel("2020→2023 年均复合增速（%）")
        ax.text(.03, .96, f"相关系数 r = {c['r']:.3f}（几乎无关）\n回归斜率 = {b[0]:+.2f} 个百分点/万元",
                transform=ax.transAxes, fontsize=9, color="#333", va="top",
                bbox=dict(boxstyle="round,pad=.32", fc="white", ec="#ddd"))
        ax.margins(x=.07, y=.20)
        ax.grid(axis="x", visible=False)
    axes[0].legend(frameon=True, framealpha=.95, loc="lower right", fontsize=9)
    axes[1].legend(frameon=True, framealpha=.95, loc="lower right", fontsize=9)
    fig.suptitle("收敛检验：低水平省份是否“追赶”更快？——答案是“未能系统性收敛”",
                 fontsize=14.5, fontweight="bold", y=0.965)
    fnote(fig, 0.075, 0.032,
             "解读：2020 年水平与后续增速几乎不相关（收入 r=0.117、消费 r=0.040），回归线近乎水平，说明不存在明显的绝对 β 收敛；"
             "除西藏（转移支付驱动）和湖北（2020 低基数修复）外，多数中西部省份增速仅略高于东部，差距收窄速度极慢。",
             fontsize=9, color="#333")
    save(fig, "图11_散点图_收敛检验.png")


# ---------------------------------------------------------------- 12 泰尔分解堆积柱
def chart12():
    fig, axes = plt.subplots(1, 2, figsize=FS(12.6, 5.9), sharey=True)
    fig.subplots_adjust(left=0.075, right=0.975, top=0.795, bottom=0.185, wspace=0.08)
    for ax, key, title in ((axes[0], "X", "人均可支配收入"), (axes[1], "Y", "人均消费支出")):
        bet = [S["theil"][str(y)][key]["区域"]["between"] * 1000 for y in YEARS]
        wit = [S["theil"][str(y)][key]["区域"]["within"] * 1000 for y in YEARS]
        bn = [S["theil"][str(y)][key]["南北"]["between"] * 1000 for y in YEARS]
        tot = [S["theil"][str(y)][key]["区域"]["T"] * 1000 for y in YEARS]
        x = np.arange(4)
        ax.bar(x, bet, .52, color="#1f5fa9", label="四大区域 组间", edgecolor="white")
        ax.bar(x, wit, .52, bottom=bet, color="#9fc1e3", label="四大区域 组内", edgecolor="white")
        ax.plot(x, bn, marker="o", color="#c62828", lw=2, ms=7, label="南北 组间部分", zorder=5,
                markeredgecolor="white")
        for i in x:
            ax.text(i, tot[i] + .4, f"{tot[i]:.1f}", ha="center", fontsize=9, fontweight="bold", color="#222")
            ax.text(i, bet[i] / 2, f"{bet[i]/tot[i]*100:.0f}%", ha="center", va="center", fontsize=9, color="white")
        ax.set_xticks(x); ax.set_xticklabels([f"{y}年" for y in YEARS])
        ax.text(0.02, 0.965, title, transform=ax.transAxes, fontsize=11.5,
                fontweight="bold", va="top", ha="left")
        ax.grid(axis="x", visible=False)
        ax.set_ylim(0, 37)
    axes[0].set_ylabel("泰尔指数 × 1000")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.915),
               fontsize=10, handlelength=1.6)
    fig.suptitle("泰尔指数分解：区域间差异约占一半，南北差异仅为其 1/7 左右", fontsize=14.5, fontweight="bold", y=0.965)
    fnote(fig, 0.075, 0.035,
             "解读：2023 年收入泰尔指数 0.0302，其中四大区域“组间”贡献 0.0154（51%）、组内 49%；"
             "南北划分的组间部分仅 0.0020（约占 6.7%）。说明省际差距主要是“东 vs 中西部”的结构性差距，"
             "而非简单的南北分化；东西差距（约 1.4 万元）远大于南北差距（约 6,300 元）。",
             fontsize=9, color="#333")
    save(fig, "图12_堆积柱形_泰尔指数分解.png")


# ---------------------------------------------------------------- 13 收入 vs 消费倾向象限
def chart13():
    x = M[2023]; yv = Rt[2023]   # Rt 已为百分数
    reg = np.polyfit(x, yv, 1)
    fig, ax = plt.subplots(figsize=FS(11.6, 7.2))
    fig.subplots_adjust(left=0.085, right=0.975, top=0.90, bottom=0.14)
    for g in REGIONS:
        m = G == g
        ax.scatter(x[m], yv[m], s=110, color=COL[g], edgecolor="white", lw=1.2, label=g, zorder=3, alpha=.93)
    xs = np.linspace(35000, 92000, 60)
    ax.plot(xs, np.polyval(reg, xs), color="#c62828", lw=1.8, ls="-", zorder=2,
            label=f"拟合斜率 {reg[0]*1e4:+.2f} 个百分点 / 万元（弱负相关 r={np.corrcoef(x, yv)[0,1]:.2f}）")
    ax.axhline(yv.mean(), color=GREY, ls="--", lw=1)
    ax.axvline(x.mean(), color=GREY, ls="--", lw=1)
    for p in ORDER:
        ax.annotate(p, (x[p], yv[p]), textcoords="offset points", xytext=(6, 5), fontsize=8.8,
                    color=COL[G[p]], path_effects=[pe.withStroke(linewidth=2.4, foreground="white")])
    ax.text(36200, 55.0, "左下：低收入 + 低消费率\n（消费能力最弱）", fontsize=8.8, color="#666")
    ax.text(81000, 55.0, "右下：高收入 + 低消费率\n（高储蓄、消费潜力大）", fontsize=8.8, color="#666", ha="right")
    ax.text(36200, 73.4, "左上：低收入 + 高消费率\n（增收即可释放消费）", fontsize=8.8, color="#666")
    ax.text(81000, 73.4, "右上：高收入 + 高消费率", fontsize=8.8, color="#666", ha="right")
    ax.set_xlabel("2023 年人均可支配收入（元）"); ax.set_ylabel("2023 年消费率（%）")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/10000:.0f}万"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.0f}%"))
    ax.set_xlim(35000, 92500); ax.set_ylim(54.0, 74.5)
    ax.legend(loc="upper right", frameon=True, framealpha=.95, fontsize=9)
    ax.set_title("收入水平 vs 消费倾向：四个象限揭示不同省域的消费政策空间", fontsize=13.8, fontweight="bold", pad=10)
    fnote(fig, 0.085, 0.032,
             "解读：北京、上海、浙江、江苏处于“高收入-低消费率”象限（储蓄偏好强，消费潜力待释放）；"
             "吉林、黑龙江、湖北处于“相对低收入-高消费率”象限（边际消费倾向高，增收最能转化为消费）；"
             "广东、福建、重庆、四川消费率高于均值且收入居中，是“消费活跃型”样本。",
             fontsize=9, color="#333")
    save(fig, "图13_散点图_收入与消费倾向象限.png")


# ---------------------------------------------------------------- 14 人均增支 vs 消费增量弹性（绝对额视角）
def chart14():
    d = gr.sort_values("绝对增收")
    fig, ax = plt.subplots(figsize=FS(11.6, 9.8))
    fig.subplots_adjust(left=0.10, right=0.93, top=0.92, bottom=0.095)
    y = np.arange(len(d))
    ax.barh(y, d["绝对增收"], .66, color=[COL[G[p]] for p in d.index], label="收入增加额", edgecolor="white", lw=.5)
    ax.barh(y, d["绝对增支"], .32, color="white", edgecolor=[COL[G[p]] for p in d.index], lw=1.2, label="消费增加额", zorder=4)
    xmax = float(d["绝对增收"].max())
    for i, (p, r) in enumerate(d.iterrows()):
        ratio = r["绝对增支"] / r["绝对增收"] * 100
        far = max(r["绝对增收"], r["绝对增支"])
        ax.text(far + 220, i, f"{ratio:.0f}%", va="center", fontsize=7.8,
                color="#c62828" if ratio > 100 else "#333", fontweight="bold" if ratio > 100 else "normal")
    ax.set_yticks(y); ax.set_yticklabels(d.index)
    for lbl, p in zip(ax.get_yticklabels(), d.index):
        lbl.set_color(COL[G[p]])
    ax.set_xlabel("2020→2023 年人均绝对增加额（元）")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, xmax * 1.10)
    ax.set_title("绝对额视角：增收最多的省份未必花得最多\n（右侧数字 = 新增支出 / 新增收入，红色 >100% 表示动用储蓄）",
                 fontsize=13.2, fontweight="bold", pad=10)
    ax.legend(loc="lower right", frameon=True, framealpha=.95)
    fnote(fig, 0.10, 0.025,
             "解读：北京、上海人均均增收约 1.30 万元，但只把其中 66%、77% 用于消费；黑龙江、内蒙古、贵州、湖北把新增收入的"
             "102%、114%、106%、104% 转为消费（倒挂说明消费恢复快于收入、动用储蓄）。即高收入省份的“边际消费转化率”反而"
             "低于中西部，进一步放大了省际消费差距。",
             fontsize=8.8, color="#333")
    save(fig, "图14_横向柱形_绝对增收与增支.png")


# ---------------------------------------------------------------- 15 南北纵向簇状（分年度）
def chart15():
    ns = agg[agg.scheme == "南北"].pivot(index="year", columns="group", values=["X", "Y", "R"]).loc[YEARS]
    fig, axes = plt.subplots(1, 2, figsize=FS(12.4, 5.8))
    fig.subplots_adjust(left=0.075, right=0.98, top=0.80, bottom=0.20, wspace=0.24)
    x = np.arange(4); w = 0.36
    for ax, val, title, unit in ((axes[0], "X", "① 南北方人均可支配收入", "元"),
                                 (axes[1], "Y", "② 南北方人均消费支出", "元")):
        b1 = ax.bar(x - w / 2, ns[val]["北方"], w, color=COL["北方"], label="北方（15 省）", edgecolor="white", lw=.6)
        b2 = ax.bar(x + w / 2, ns[val]["南方"], w, color=COL["南方"], label="南方（16 省）", edgecolor="white", lw=.6)
        for b_, v in list(zip(b1, ns[val]["北方"])) + list(zip(b2, ns[val]["南方"])):
            ax.text(b_.get_x() + w / 2, v + 600, f"{v/1000:.1f}", ha="center", fontsize=8.2, color="#333")
        ax.set_xticks(x); ax.set_xticklabels([f"{y}年" for y in YEARS])
        ax.set_title(title, fontsize=12.5, fontweight="bold")
        ax.set_ylabel(unit); ax.set_ylim(0, 72000); ax.grid(axis="x", visible=False)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/1000:.0f}k"))
        ax.legend(frameon=False, fontsize=9.5, loc="upper left")
    fig.suptitle("纵向簇状柱形：南北方人均收入与支出逐年对比（柱顶数字为千元）", fontsize=14.5,
                 fontweight="bold", y=0.955)
    _ew = agg[(agg.scheme == "区域") & (agg.group.isin(["东部", "西部"]))].pivot(index="year", columns="group", values="X")
    _ew20 = _ew.loc[2020, "东部"] - _ew.loc[2020, "西部"]; _ew23 = _ew.loc[2023, "东部"] - _ew.loc[2023, "西部"]
    fnote(fig, 0.075, 0.032,
             "解读：南方在收入与消费上均全面领先，且差距持续走阔——收入差由 2020 年的 4,648 元扩大到 2023 年的 6,342 元"
             f"（+36%），消费差由 2,489 元扩大到 4,015 元（+61%）。同期“东部−西部”收入差由 {_ew20:,.0f} 元扩大到 {_ew23:,.0f} 元"
             f"（+{(_ew23/_ew20-1)*100:.0f}%），两处差距都在扩大，但南北差距的扩大速度约为东西差距的两倍。",
             fontsize=9, color="#333")
    save(fig, "图15_纵向簇状柱形_南北逐年对比.png")


# ---------------------------------------------------------------- 16 横向柱：2023 收入排名
def chart16():
    d = M[2023].sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=FS(10.8, 9.0))
    fig.subplots_adjust(left=0.10, right=0.965, top=0.915, bottom=0.125)
    y = np.arange(len(d))
    bars = ax.barh(y, d.values, .72, color=[COL[G[p]] for p in d.index], edgecolor="white", lw=.5)
    mean = d.mean()
    ax.axvline(mean, color="#333", ls="--", lw=1.2, ymin=0, ymax=0.965)
    ax.text(mean + 500, -0.75, f"省均值 {mean:,.0f} 元", fontsize=9, color="#333")
    for i, (p, v) in enumerate(d.items()):
        ax.text(v + 500, i, f"{v:,.0f}", va="center", fontsize=8.2, color="#333", zorder=6,
                bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none"))
    ax.set_yticks(y); ax.set_yticklabels(d.index, fontsize=9.6)
    for lbl, p in zip(ax.get_yticklabels(), d.index):
        lbl.set_color(COL[G[p]])
    ax.set_xlabel("2023 年城镇居民人均可支配收入（元）")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 96000); ax.set_ylim(-1.9, len(d) - 0.3)
    hs = [plt.Rectangle((0, 0), 1, 1, color=COL[g]) for g in REGIONS]
    ax.legend(hs, REGIONS, loc="lower right", frameon=True, framealpha=.95, fontsize=9.5)
    ax.set_title("横向柱形：2023 年 31 省人均可支配收入排名\n（颜色区分四大区域）", fontsize=13.8,
                 fontweight="bold", pad=10)
    fnote(fig, 0.10, 0.022,
             "观察：前 6 名中 5 个来自东部（京、沪、浙、苏、津），后 6 名全部来自中西部与东北；"
             "北京、上海收入约为甘肃、黑龙江的 2.4–2.5 倍。",
             fontsize=8.8, color="#333")
    save(fig, "图16_横向柱形_2023收入排名.png")


for fn in (chart01, chart02, chart03, chart04, chart05, chart06, chart08, chart09, chart10,
           chart11, chart12, chart13, chart14, chart15, chart16):
    fn()
print("ALL DONE")
