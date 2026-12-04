# -*- coding: utf-8 -*-
"""Step 1: parse, clean and compute all metrics for the regional income/consumption analysis."""
import json
import numpy as np
import pandas as pd
import openpyxl

SRC = r"D:\分地区城镇居民人均可支配收入与消费支出.xlsx"

EAST = ["北京", "天津", "河北", "上海", "江苏", "浙江", "福建", "山东", "广东", "海南"]
CENTRAL = ["山西", "安徽", "江西", "河南", "湖北", "湖南"]
WEST = ["内蒙古", "广西", "重庆", "四川", "贵州", "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆"]
NORTHEAST = ["辽宁", "吉林", "黑龙江"]
GROUPMAIN = {}
for lst, g in ((EAST, "东部"), (CENTRAL, "中部"), (WEST, "西部"), (NORTHEAST, "东北")):
    for p in lst:
        GROUPMAIN[p] = g

NORTH = ["北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", "山东",
         "河南", "陕西", "甘肃", "青海", "宁夏", "新疆"]
SOUTH = ["上海", "江苏", "浙江", "安徽", "福建", "江西", "湖北", "湖南", "广东", "广西",
         "海南", "重庆", "四川", "贵州", "云南", "西藏"]
GROUPNS = {p: "北方" for p in NORTH}
GROUPNS.update({p: "南方" for p in SOUTH})
ORDER = EAST + CENTRAL + WEST + NORTHEAST

wb = openpyxl.load_workbook(SRC, data_only=True)
ws = wb["Sheet1"]
rows, cur = [], None
for r in range(4, ws.max_row + 1):
    prov = ws.cell(r, 1).value
    i, year, x, y = (ws.cell(r, c).value for c in range(2, 6))
    if prov is not None and str(prov).strip():
        cur = str(prov).strip()
    if cur is None or year is None:
        continue
    rows.append(dict(地区=cur, i=int(i), year=int(year), X=float(x), Y=float(y)))

df = pd.DataFrame(rows).sort_values(["i", "year"]).reset_index(drop=True)
df["区域"] = df["地区"].map(GROUPMAIN)
df["南北"] = df["地区"].map(GROUPNS)
assert df[["区域", "南北"]].notna().all().all()
assert len(df) == 124 and df["地区"].nunique() == 31 and sorted(df["year"].unique()) == [2020, 2021, 2022, 2023]

years = [2020, 2021, 2022, 2023]
M = df.pivot(index="地区", columns="year", values="X").loc[ORDER]
C = df.pivot(index="地区", columns="year", values="Y").loc[ORDER]
Rt = C / M


def theil_t(v):
    v = np.asarray(v, float); m = v.mean()
    return float(np.mean((v / m) * np.log(v / m)))


def describe(v):
    v = np.asarray(v, float)
    return dict(mean=float(v.mean()), median=float(np.median(v)), std=float(v.std(ddof=1)),
                min=float(v.min()), max=float(v.max()), cv=float(v.std(ddof=1) / v.mean()),
                max_min=float(v.max() / v.min()), theil=theil_t(v),
                p10=float(np.percentile(v, 10)), p90=float(np.percentile(v, 90)))


desc = {y: {"X": describe(M[y]), "Y": describe(C[y]), "R": describe(Rt[y])} for y in years}
desc_pp = {y: {"X": describe(M[y] * 100), "Y": describe(C[y] * 100)} for y in years}


def gini(v):
    v = np.sort(np.asarray(v, float)); n = len(v)
    cum = np.cumsum(v) / v.sum()
    return float(1 - 2 * np.trapezoid(np.r_[0.0, cum], dx=1.0 / n)), np.r_[0.0, cum]


gini_r, lorenz = {}, {}
for y in years:
    gx, cx = gini(M[y]); gy, cy = gini(C[y])
    gini_r[y] = dict(X=gx, Y=gy)
    lorenz[y] = dict(X=cx.tolist(), Y=cy.tolist())


def theil_decomp(v, grp):
    v = np.asarray(v, float); grp = np.asarray(grp); m = v.mean()
    T = float(np.mean((v / m) * np.log(v / m)))
    within, parts = 0.0, {}
    for g in pd.unique(grp):
        s = grp == g; vg = v[s]; mg = vg.mean(); share = vg.sum() / v.sum()
        tg = float(np.mean((vg / mg) * np.log(vg / mg)))
        parts[g] = dict(n=int(s.sum()), share=float(share), theil=tg, between=float(share * np.log(mg / m)))
        within += float(share * tg)
    between = sum(p["between"] for p in parts.values())
    return dict(T=T, within=within, between=between, parts=parts)


theil = {}
for y in years:
    sub = df[df.year == y]
    theil[y] = {k: {"区域": theil_decomp(sub[k].values, sub["区域"].values),
                    "南北": theil_decomp(sub[k].values, sub["南北"].values)} for k in ("X", "Y")}

# 增长与消费倾向
gr = pd.DataFrame({"收入2020": M[2020], "收入2023": M[2023], "支出2020": C[2020], "支出2023": C[2023]})
gr["收入累计增长"] = gr["收入2023"] / gr["收入2020"] - 1
gr["支出累计增长"] = gr["支出2023"] / gr["支出2020"] - 1
gr["收入年均增速"] = (gr["收入2023"] / gr["收入2020"]) ** (1 / 3) - 1
gr["支出年均增速"] = (gr["支出2023"] / gr["支出2020"]) ** (1 / 3) - 1
gr["绝对增收"] = gr["收入2023"] - gr["收入2020"]
gr["绝对增支"] = gr["支出2023"] - gr["支出2020"]
for y in years:
    gr[f"消费倾向{y}"] = (Rt[y] * 100) if False else Rt[y] * 100
gr["消费倾向变化pp"] = gr["消费倾向2023"] - gr["消费倾向2020"]
gr["区域"] = [GROUPMAIN[p] for p in gr.index]
gr["南北"] = [GROUPNS[p] for p in gr.index]

# 区域均值
agg = []
for y in years:
    for gs, key in ((["东部", "中部", "西部", "东北"], "区域"), (["北方", "南方"], "南北")):
        for g in gs:
            sub = df[(df.year == y) & (df[key] == g)]
            agg.append(dict(year=y, scheme=key, group=g, n=len(sub), X=sub.X.mean(), Y=sub.Y.mean(),
                            R=sub.Y.sum() / sub.X.sum() * 100))
agg = pd.DataFrame(agg)

# 截面回归（每一年）：消费 = a + b × 收入
regs = {}
for y in years:
    x, c = M[y].values, C[y].values
    b, a = np.polyfit(x, c, 1)
    lb, la = np.polyfit(np.log(x), np.log(c), 1)
    r = float(np.corrcoef(x, c)[0, 1])
    res = c - (a + b * x)
    se_b = float(np.sqrt((res ** 2).sum() / (len(x) - 2) / ((x - x.mean()) ** 2).sum()))
    regs[y] = dict(a=float(a), b=float(b), se_b=se_b, t=float(b / se_b), r=r, r2=r ** 2,
                   loglog_b=float(lb), loglog_a=float(la))

# 四省回归：每省 2020-2023 年际变化（短面板，仅作参考）
prov_reg = {}
for p in M.index:
    x, c = M.loc[p].values, C.loc[p].values
    b, a = np.polyfit(x, c, 1)
    prov_reg[p] = dict(b=float(b), a=float(a), dY=float(c[-1] - c[0]), dX=float(x[-1] - x[0]))

# 混合面板对数回归（年份固定效应）
pool = df.copy(); pool["lnX"] = np.log(pool.X); pool["lnY"] = np.log(pool.Y)
Xd = np.column_stack([np.ones(len(pool)), pool.lnX] + [(pool.year == y).astype(float) for y in years[1:]])
yv = pool.lnY.values
coef, *_ = np.linalg.lstsq(Xd, yv, rcond=None)
resid = yv - Xd @ coef
s2 = float(resid @ resid / (len(yv) - Xd.shape[1]))
cov = s2 * np.linalg.inv(Xd.T @ Xd)
pooled = dict(elasticity=float(coef[1]), se=float(np.sqrt(cov[1, 1])),
              r2=float(1 - (resid @ resid) / ((yv - yv.mean()) ** 2).sum()))

# 收敛/发散检验：2020 年水平 vs 2020-23 年均增速
conv = {}
for k, tab in (("收入", gr["收入年均增速"]), ("支出", gr["支出年均增速"])):
    lvl = (M[2020] if k == "收入" else C[2020]).values
    b = np.polyfit(lvl, tab.values, 1)
    conv[k] = dict(r=float(np.corrcoef(lvl, tab.values)[0, 1]), b=float(b[0]))

# 省际"收入-消费"组合距离（标准化后欧氏距离，2023）
z = (M[2023] - M[2023].mean()) / M[2023].std()
z2 = (Rt[2023] - Rt[2023].mean()) / Rt[2023].std()
dist = np.sqrt((z.values[:, None] - z.values[None, :]) ** 2 + (z2.values[:, None] - z2.values[None, :]) ** 2)
dist_df = pd.DataFrame(dist, index=M.index, columns=M.index)
np.fill_diagonal(dist, np.nan)

# 排名变化（2020 vs 2023）
rank20 = M[2020].rank(ascending=False); rank23 = M[2023].rank(ascending=False)
rank_chg = (rank20 - rank23).astype(int)

df.to_csv("data_clean.csv", index=False, encoding="utf-8-sig")
gr.round(6).to_csv("province_metrics.csv", encoding="utf-8-sig")
agg.round(4).to_csv("region_aggregates.csv", index=False, encoding="utf-8-sig")

summary = dict(
    n_prov=31, years=years,
    M={y: M[y].round(1).to_dict() for y in years},
    C={y: C[y].round(1).to_dict() for y in years},
    R={y: (Rt[y] * 100).round(2).to_dict() for y in years},
    desc={y: desc[y] for y in years},
    desc_pp={y: desc_pp[y] for y in years},
    gini={y: gini_r[y] for y in years}, lorenz={y: lorenz[y] for y in years},
    theil=theil, agg=agg.round(4).to_dict(orient="records"),
    gr=gr.round(6).to_dict(orient="index"),
    regs=regs, prov_reg=prov_reg, pooled=pooled, conv=conv,
    rank_chg=rank_chg.to_dict(),
    groupmain=GROUPMAIN, groupns=GROUPNS,
    east=EAST, central=CENTRAL, west=WEST, ne=NORTHEAST,
)
with open("analysis_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=1, default=float)

# digest for report text
dig = {}
dig["theil_share"] = {y: {k: {s: (theil[y][k][s]["between"] / theil[y][k][s]["T"],
                              theil[y][k][s]["within"] / theil[y][k][s]["T"]) for s in ("区域", "南北")}
                           for k in ("X", "Y")} for y in years}
dig["agg"] = agg[agg.scheme == "区域"].pivot(index="group", columns="year", values=["X", "Y", "R"]).round(2).to_dict()
dig["ns"] = agg[agg.scheme == "南北"].pivot(index="group", columns="year", values=["X", "Y", "R"]).round(2).to_dict()
print(json.dumps({"desc": {str(y): {k: {kk: round(vv, 4) for kk, vv in desc[y][k].items()} for k in ("X", "Y", "R")} for y in years},
                  "gini": {str(y): gini_r[y] for y in years},
                  "theil_share": {str(y): dig["theil_share"][y] for y in years},
                  "regs": {str(y): {k: round(v, 4) for k, v in regs[y].items()} for y in years},
                  "pooled": pooled, "conv": conv}, ensure_ascii=False, indent=1))
print(agg[agg.scheme == "区域"].pivot(index="group", columns="year", values=["X", "Y", "R"]).round(1).to_string())
print(agg[agg.scheme == "南北"].pivot(index="group", columns="year", values=["X", "Y", "R"]).round(1).to_string())
print("rank change:", rank_chg[rank_chg != 0].sort_values().to_dict())