# -*- coding: utf-8 -*-
"""双向固定效应(公司+年份) OLS：交替投影去固定效应 + 公司层面聚类稳健标准误。
自动检测并剔除与固定效应共线的变量(如 ListAge=FirmAge-年份)。"""
import numpy as np, pandas as pd
from scipy import stats


def _demean(M, g1, g2, tol=1e-12, maxit=5000):
    M = np.array(M, dtype=float, copy=True)
    n1, n2 = g1.max() + 1, g2.max() + 1
    s1 = np.bincount(g1, minlength=n1).astype(float)
    s2 = np.bincount(g2, minlength=n2).astype(float)
    for _ in range(maxit):
        prev = M.copy()
        for j in range(M.shape[1]):
            M[:, j] -= (np.bincount(g1, M[:, j], minlength=n1) / s1)[g1]
            M[:, j] -= (np.bincount(g2, M[:, j], minlength=n2) / s2)[g2]
        if np.max(np.abs(M - prev)) < tol:
            break
    return M


def twfe(data, y, xs, g1='firm', g2='year', cluster='firm', collinear_tol=1e-8):
    d = data.dropna(subset=[y] + list(xs)).reset_index(drop=True)
    G1 = pd.factorize(d[g1])[0]
    G2 = pd.factorize(d[g2])[0]
    C = pd.factorize(d[cluster])[0]
    M = _demean(d[[y] + list(xs)].to_numpy(), G1, G2)
    yy = M[:, 0]
    Xall = M[:, 1:]

    # 共线性剔除：先把每列标准化(零方差列直接剔除)，再看投影后残差比例是否接近0
    sd = Xall.std(axis=0)
    keep, dropped = [], []
    for j in range(Xall.shape[1]):
        if not np.isfinite(sd[j]) or sd[j] <= 1e-12:
            dropped.append(list(xs)[j]); continue
        Z = Xall / np.where(sd > 0, sd, 1.0)
        resid = Z[:, j].copy()
        if keep:
            Q, _ = np.linalg.qr(Z[:, keep])
            resid = Z[:, j] - Q @ (Q.T @ Z[:, j])
        ratio = np.linalg.norm(resid) / max(np.linalg.norm(Z[:, j]), 1e-12)
        if ratio < collinear_tol:
            dropped.append(list(xs)[j])
        else:
            keep.append(j)
    cols = [list(xs)[j] for j in keep]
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
    return {'params': pd.Series(beta, index=cols), 'bse': pd.Series(se, index=cols),
            'tvalues': pd.Series(t, index=cols), 'pvalues': pd.Series(p, index=cols),
            'nobs': n, 'n_clusters': nc, 'n_firms': G1.max() + 1, 'df_r': df_r,
            'r2_within': 1 - (e @ e) / (yy @ yy), 'dropped': dropped, 'V': V,
            'V_index': cols}