# -*- coding: utf-8 -*-
"""twfe2.py —— 双向固定效应估计（公司+年份），公司层面聚类稳健标准误
基于交替投影去均值（与 reghdfe 等价），支持返回联合检验与组内R2。
"""
import numpy as np, pandas as pd
from scipy import stats


def _demean(M, g1, g2, tol=1e-11, maxit=10000):
    M = np.array(M, dtype=float, copy=True)
    n1, n2 = g1.max() + 1, g2.max() + 1
    s1 = np.bincount(g1, minlength=n1).astype(float)
    s2 = np.bincount(g2, minlength=n2).astype(float)
    s1[s1 == 0] = 1
    s2[s2 == 0] = 1
    for _ in range(maxit):
        prev = M.copy()
        for j in range(M.shape[1]):
            M[:, j] -= (np.bincount(g1, M[:, j], minlength=n1) / s1)[g1]
            M[:, j] -= (np.bincount(g2, M[:, j], minlength=n2) / s2)[g2]
        if np.max(np.abs(M - prev)) < tol:
            break
    return M


def twfe(data, y, xs, g1='stkcd', g2='year', cluster='stkcd', collinear_tol=1e-7):
    d = data.dropna(subset=[y] + list(xs)).reset_index(drop=True)
    G1 = pd.factorize(d[g1])[0]
    G2 = pd.factorize(d[g2])[0]
    C = pd.factorize(d[cluster])[0]
    M = _demean(d[[y] + list(xs)].to_numpy(dtype=float), G1, G2)
    yy = M[:, 0]
    Xall = M[:, 1:]
    names = list(xs)

    sd = Xall.std(axis=0)
    keep, dropped = [], []
    for j in range(Xall.shape[1]):
        if not np.isfinite(sd[j]) or sd[j] <= 1e-12:
            dropped.append(names[j]); continue
        z = Xall[:, j] / sd[j]
        if keep:
            Q, _ = np.linalg.qr(Xall[:, keep] / sd[keep])
            z = z - Q @ (Q.T @ z)
        if np.linalg.norm(z) / max(np.linalg.norm(Xall[:, j] / sd[j]), 1e-12) < collinear_tol:
            dropped.append(names[j])
        else:
            keep.append(j)
    cols = [names[j] for j in keep]
    X = Xall[:, keep]
    XtX = X.T @ X
    beta = np.linalg.solve(XtX, X.T @ yy)
    e = yy - X @ beta
    n = len(d); nc = C.max() + 1
    k = (G1.max() + 1) + (G2.max() + 1) + len(cols)
    bread = np.linalg.inv(XtX)
    S = np.zeros((nc, len(cols)))
    np.add.at(S, C, X * e[:, None])
    V = bread @ (S.T @ S) @ bread
    V *= (nc / max(nc - 1, 1)) * ((n - 1) / max(n - k, 1))
    se = np.sqrt(np.diag(V))
    t = beta / se
    df_r = nc - 1
    p = 2 * stats.t.sf(np.abs(t), df_r)
    r2w = 1 - (e @ e) / (yy @ yy)
    # 联合显著性（除常数外全部斜率）
    res = {'params': pd.Series(beta, index=cols), 'bse': pd.Series(se, index=cols),
           'tvalues': pd.Series(t, index=cols), 'pvalues': pd.Series(p, index=cols),
           'nobs': n, 'n_clusters': nc, 'r2_within': r2w, 'dropped': dropped,
           'df_r': df_r}
    try:
        W = beta @ np.linalg.inv(V) @ beta
        res['F'] = W / len(cols)
        res['p_F'] = stats.f.sf(res['F'], len(cols), df_r)
    except Exception:
        res['F'] = np.nan; res['p_F'] = np.nan
    return res


def star(p):
    return '***' if p < 0.01 else ('**' if p < 0.05 else ('*' if p < 0.1 else ''))


def show(res, keys=None, title=''):
    print(f'--- {title}  N={res["nobs"]}  clusters={res["n_clusters"]}  R2w={res["r2_within"]:.4f}  F={res["F"]:.2f} p={res["p_F"]:.4f}')
    idx = keys if keys else res['params'].index
    for v in idx:
        if v in res['params'].index:
            print(f'    {v:12s} {res["params"][v]: .5f}{star(res["pvalues"][v]):3s} ({res["tvalues"][v]: .2f}) p={res["pvalues"][v]:.3f}')
    if res['dropped']:
        print('    dropped:', res['dropped'])