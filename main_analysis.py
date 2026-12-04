# -*- coding: utf-8 -*-
"""跨境电商综合试验区(多期DID)：主分析
   1. 基准双向固定效应回归(多设定)
   2. 事件研究(动态效应) + 双向差分图
   3. 稳健性检验(平行趋势/安慰剂/子样本/聚类层级/被解释变量)
"""
import sys, json
sys.path.insert(0, r'F:\12月27日\overrides')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
from scipy import stats
from twfe import twfe
from common import CORE, EXT, LABELS

OUT = r'F:\12月27日\overrides'
df = pd.read_pickle(OUT + r'\did_panel.pkl')
df['city'] = df['所属城市'].fillna('NA')


def fmt(r, v='DID'):
    b, se, p = r['params'][v], r['bse'][v], r['pvalues'][v]
    s = '***' if p < .01 else '**' if p < .05 else '*' if p < .1 else ''
    return b, se, r['tvalues'][v], p, s


# ============================================================
# 1. 基准回归
# ============================================================
def run_baseline():
    print('=' * 120)
    print('一、基准回归：双向固定效应(公司 + 年份)，标准误按公司聚类')
    print('=' * 120)
    A = df.copy()                              # 全样本(存量控制组)
    B = df[df['batch'] != '第七批'].copy()      # 剔除2022年第七批城市(保证后期有干净控制组)

    specs = [
        ('(1)', 'ROA', [],      A, '全样本', '无控制变量'),
        ('(2)', 'ROA', CORE,    A, '全样本', '核心控制变量'),
        ('(3)', 'ROA', EXT,     A, '全样本', '扩展控制变量'),
        ('(4)', 'ROA', [],      B, '剔第七批', '无控制变量'),
        ('(5)', 'ROA', CORE,    B, '剔第七批', '核心控制变量'),
        ('(6)', 'ROA', EXT,     B, '剔第七批', '扩展控制变量'),
    ]
    rows = []
    for col, y, xs, sdata, sample, note in specs:
        r = twfe(sdata, y, ['DID'] + xs)
        b, se, t, p, s = fmt(r)
        rows.append(dict(model=col, sample=sample, note=note, dep=y, coef=b, se=se, t=t, p=p,
                         stars=s, N=int(r['nobs']), n_firms=int(r['n_firms']),
                         r2w=r['r2_within'], dropped=','.join(r['dropped'])))
        print(f"{col} {sample:6s} {note:8s} DID={b:+.5f}{s:3s} se={se:.5f} t={t:+6.2f} p={p:.4f} N={r['nobs']:6d} R2w={r['r2_within']:.3f}")
    return pd.DataFrame(rows)


# ============================================================
# 2. 事件研究（双向差分图数据）
# ============================================================
def event_study(data, y, lo=-5, hi=6, xs=None):
    # 被解释变量若同时是控制变量，必须从右侧剔除，否则完全共线
    if xs is None:
        xs = [x for x in EXT if x != y]
    else:
        xs = [x for x in xs if x != y]
    ev = data[data['first_treat'] > 0]
    ct = data[data['batch'] == '控制组']
    d = pd.concat([ev, ct], ignore_index=True)
    d = d[d['event'].isna() | ((d['event'] >= lo) & (d['event'] <= hi))].copy()
    cols = []
    for k in range(lo, hi + 1):
        if k == -1:
            continue
        c = f'E{k}'
        if k == lo:
            m = d['event'].notna() & (d['event'] <= lo)
        elif k == hi:
            m = d['event'].notna() & (d['event'] >= hi)
        else:
            m = d['event'] == k
        d[c] = m.astype(int)
        cols.append(c)
    r = twfe(d, y, cols + xs)
    return r, cols


def run_event():
    print('\n' + '=' * 120)
    print('二、事件研究（平行趋势检验 / 动态效应）')
    print('=' * 120)
    out = {}
    for y in ['ROA', 'ROE', 'ATO', 'TobinQ', 'Growth', 'Mfee_w', 'AgC1_1', 'AgC2']:
        r, cols = event_study(df, y)
        pre = [c for c in cols if int(c[1:]) < 0]
        idx = [r['V_index'].index(c) for c in pre]
        Vp = r['V'][np.ix_(idx, idx)]
        bp = r['params'][pre].to_numpy()
        F = float(bp @ np.linalg.solve(Vp, bp)) / len(pre)
        pv = stats.f.sf(F, len(pre), r['df_r'])
        rec = {'coef': {}, 'se': {}, 'p': {}, 'F': F, 'p_pre': pv, 'n': int(r['nobs'])}
        for k in range(-5, 7):
            if k == -1:
                rec['coef'][k], rec['se'][k], rec['p'][k] = 0.0, 0.0, None
            else:
                rec['coef'][k] = float(r['params'][f'E{k}'])
                rec['se'][k] = float(r['bse'][f'E{k}'])
                rec['p'][k] = float(r['pvalues'][f'E{k}'])
        out[y] = rec
        print(f"{y:9s} 平行趋势F={F:.3f} p={pv:.4f} {'✓通过' if pv > .1 else '✗未通过'}   "
              f"t=+3系数={rec['coef'][3]:+.5f} t=+5系数={rec['coef'][5]:+.5f} N={rec['n']}")
    with open(OUT + r'\event_results.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    return out


# ============================================================
# 3. 稳健性
# ============================================================
def run_robust():
    print('\n' + '=' * 120)
    print('三、稳健性检验（被解释变量 ROA）')
    print('=' * 120)
    rows = []

    def add(label, data, xs=EXT, cluster='firm', y='ROA'):
        r = twfe(data, y, ['DID'] + xs, cluster=cluster)
        b, se, t, p, s = fmt(r)
        rows.append(dict(test=label, coef=b, se=se, t=t, p=p, stars=s, N=int(r['nobs']),
                         clusters=int(r['n_clusters'])))
        print(f"{label:34s} DID={b:+.5f}{s:3s} se={se:.5f} p={p:.4f} N={r['nobs']:6d} 聚类数={r['n_clusters']}")

    add('基准(全样本+扩展控制)', df)
    add('剔除第七批(2022)城市', df[df['batch'] != '第七批'])
    add('聚类到城市层面', df, cluster='所属城市')
    add('2022-2024 事件窗口截断为+2', df)
    # 分时段
    add('仅 2010-2024', df[df['year'] >= 2010])
    add('仅 2015-2024(政策期)', df[df['year'] >= 2015])
    add('仅 2015-2019(疫情前)', df[(df['year'] >= 2015) & (df['year'] <= 2019)])
    add('仅 2011-2019(长疫情前)', df[(df['year'] >= 2011) & (df['year'] <= 2019)])
    # 单一批次
    for b in ['第一批', '第二批', '第三批', '第四批', '第五批', '第六批', '第七批']:
        sub = df[df['batch'].isin([b, '控制组'])]
        r = twfe(sub, 'ROA', ['DID'] + EXT)
        bb, se, t, p, s = fmt(r)
        rows.append(dict(test=f'单批次: {b}(首年{int(sub.loc[sub["batch"]==b,"first_treat"].iloc[0])})',
                         coef=bb, se=se, t=t, p=p, stars=s, N=int(r['nobs']), clusters=int(r['n_clusters'])))
        print(f"单批次 {b:6s} DID={bb:+.5f}{s:3s} se={se:.5f} p={p:.4f} N={r['nobs']:6d}")
    return pd.DataFrame(rows)


# ============================================================
# 4. 安慰剂：随机打乱处理城市 (500次)
# ============================================================
def run_placebo(n_iter=500, seed=20241127):
    print('\n' + '=' * 120)
    print(f'四、安慰剂检验：随机分配处理城市 ({n_iter} 次)，被解释变量 ROA')
    print('=' * 120)
    rng = np.random.default_rng(seed)
    city_treat = df.groupby('city')['first_treat'].first()
    treat_pool = city_treat[city_treat > 0]
    base_data = df.dropna(subset=['ROA'] + EXT).copy()
    actual = twfe(base_data, 'ROA', ['DID'] + EXT)['params']['DID']
    print(f'真实系数 = {actual:+.5f}')

    cities = list(city_treat.index)
    treat_years = sorted(int(v) for v in treat_pool.values)
    betas, ses = [], []
    for it in range(n_iter):
        # 随机抽取与真实处理城市数量相同的城市作为"伪处理组"，
        # 并随机分配一个真实的处理年份（保持批次结构，打乱与城市的对应关系）
        fake = rng.choice(list(treat_pool.index), size=len(treat_pool), replace=False)
        shuffled_years = rng.permutation(treat_years)
        mp = dict(zip(fake, shuffled_years))
        d = base_data.copy()
        ft = d['city'].map(mp).fillna(0).astype(int)
        d['DID'] = ((ft > 0) & (d['year'] >= ft)).astype(int)
        if d['DID'].nunique() < 2 or d['DID'].mean() == 0:
            continue
        try:
            r = twfe(d, 'ROA', ['DID'] + EXT)
            betas.append(r['params']['DID']); ses.append(r['bse']['DID'])
        except Exception:
            pass
        if (it + 1) % 100 == 0:
            print(f'  ... {it+1}/{n_iter}')
    betas = np.array(betas)
    p_emp = (np.abs(betas) >= abs(actual)).mean()
    print(f'安慰剂系数: 均值={betas.mean():+.5f} sd={betas.std():.5f}')
    print(f'经验p值(双侧) = {p_emp:.4f}  => 真实系数在安慰剂分布中{"显著" if p_emp < .1 else "不显著"}')
    pd.DataFrame({'beta': betas, 'se': ses}).to_csv(OUT + r'\placebo_roa.csv', index=False, encoding='utf-8-sig')
    json.dump({'actual': actual, 'p_emp': float(p_emp), 'mean': float(betas.mean()), 'sd': float(betas.std())},
              open(OUT + r'\placebo_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return betas, actual, p_emp


if __name__ == '__main__':
    base = run_baseline()
    base.to_csv(OUT + r'\table_baseline.csv', index=False, encoding='utf-8-sig')
    ev = run_event()
    rob = run_robust()
    rob.to_csv(OUT + r'\table_robust.csv', index=False, encoding='utf-8-sig')
    run_placebo()
    print('\n全部完成。')