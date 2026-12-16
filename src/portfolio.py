"""Portfolio engine: weight functions used by the backtest AND by the app.

Every function takes a covariance matrix (pandas DataFrame, assets x assets)
estimated from past data only, and returns long-only weights that sum to 1.

- equal_weight : 1/N
- min_var      : long-only minimum variance (constrained solver, no shorting)
- hrp          : Hierarchical Risk Parity (Lopez de Prado, 2016)
- nco          : Nested Clustered Optimisation (Lopez de Prado, 2019)
- denoise_rmt  : Marcenko-Pastur denoising of the correlation matrix
                 (same method as WK9 fml_w9_rmt.py: flatten the noise eigenvalues)
"""

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.optimize import minimize
from scipy.spatial.distance import squareform
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

from config import LINKAGE, NCO_MAX_CLUSTERS, SEED


# ----------------------------------------------------------------- helpers
def cov_to_corr(cov: pd.DataFrame) -> pd.DataFrame:
    sd = np.sqrt(np.diag(cov))
    return cov / np.outer(sd, sd)


def corr_distance(corr: pd.DataFrame) -> pd.DataFrame:
    """d_ij = sqrt((1 - rho_ij) / 2): 0 for identical assets, 1 for opposite ones."""
    return np.sqrt(((1 - corr) / 2).clip(lower=0))


def _long_only_min_var(cov: np.ndarray) -> np.ndarray:
    """min w'Cw  s.t.  sum w = 1, w >= 0."""
    n = cov.shape[0]
    if n == 1:
        return np.ones(1)
    scale = np.mean(np.diag(cov))          # rescale for numerical stability
    c = cov / scale
    res = minimize(
        lambda w: w @ c @ w,
        x0=np.full(n, 1 / n),
        jac=lambda w: 2 * c @ w,
        bounds=[(0.0, 1.0)] * n,
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones(n)}],
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 500},
    )
    if not res.success:
        raise RuntimeError(f"min-variance solver failed: {res.message}")
    w = np.clip(res.x, 0, None)
    return w / w.sum()


# ----------------------------------------------------------------- methods
def equal_weight(cov: pd.DataFrame) -> pd.Series:
    n = len(cov)
    return pd.Series(np.full(n, 1 / n), index=cov.index)


def min_var(cov: pd.DataFrame) -> pd.Series:
    return pd.Series(_long_only_min_var(cov.values), index=cov.index)


def hrp_order(cov: pd.DataFrame) -> list[str]:
    """Steps 1-2 of HRP: tree clustering, then quasi-diagonal (leaf) order."""
    dist = corr_distance(cov_to_corr(cov))
    link = linkage(squareform(dist.values, checks=False), method=LINKAGE)
    return [cov.index[i] for i in leaves_list(link)]


def _cluster_var(cov: pd.DataFrame, items: list[str]) -> float:
    """Variance of the inverse-variance portfolio inside one cluster."""
    c = cov.loc[items, items].values
    ivp = 1 / np.diag(c)
    ivp /= ivp.sum()
    return float(ivp @ c @ ivp)


def hrp(cov: pd.DataFrame) -> pd.Series:
    """Step 3 of HRP: recursive bisection of the sorted list.

    The less risky half receives the larger share: alpha = 1 - V1 / (V1 + V2).
    """
    order = hrp_order(cov)
    w = pd.Series(1.0, index=order)
    clusters = [order]
    while clusters:
        clusters = [c[j:k] for c in clusters
                    for j, k in ((0, len(c) // 2), (len(c) // 2, len(c))) if len(c) > 1]
        for i in range(0, len(clusters), 2):
            left, right = clusters[i], clusters[i + 1]
            v1, v2 = _cluster_var(cov, left), _cluster_var(cov, right)
            alpha = 1 - v1 / (v1 + v2)
            w[left] *= alpha
            w[right] *= 1 - alpha
    return w.reindex(cov.index)


def _nco_clusters(corr: pd.DataFrame) -> list[list[str]]:
    """K-means on the correlation-distance rows; k picked by silhouette score."""
    n = len(corr)
    if n < 3:
        return [list(corr.index)]
    x = corr_distance(corr).values
    best, best_score = None, -np.inf
    for k in range(2, min(NCO_MAX_CLUSTERS, n - 1) + 1):
        labels = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit_predict(x)
        if len(set(labels)) < 2:
            continue
        score = silhouette_score(x, labels)
        if score > best_score:
            best, best_score = labels, score
    if best is None:
        return [list(corr.index)]
    return [list(corr.index[best == c]) for c in sorted(set(best))]


def nco(cov: pd.DataFrame) -> pd.Series:
    """Min-variance inside each cluster, then min-variance across clusters.

    Both levels are long-only, so the result is long-only and sums to 1.
    """
    clusters = _nco_clusters(cov_to_corr(cov))
    intra = pd.DataFrame(0.0, index=cov.index, columns=range(len(clusters)))
    for j, items in enumerate(clusters):
        intra.loc[items, j] = _long_only_min_var(cov.loc[items, items].values)
    reduced = intra.T @ cov @ intra                    # covariance between cluster portfolios
    inter = _long_only_min_var(reduced.values)
    w = intra.values @ inter
    return pd.Series(w / w.sum(), index=cov.index)


METHOD_FUNCS = {"equal_weight": equal_weight, "min_var": min_var, "hrp": hrp, "nco": nco}


# ----------------------------------------------------------------- RMT
def denoise_rmt(cov: pd.DataFrame, n_obs: int) -> pd.DataFrame:
    """Marcenko-Pastur denoising (as in WK9 fml_w9_rmt.py).

    Eigenvalues of the correlation matrix below lambda+ = (1 + sqrt(N/T))^2 are
    treated as noise and replaced by their average; the correlation matrix is
    rebuilt, its diagonal reset to 1, and rescaled by the original volatilities.
    """
    n = len(cov)
    corr = cov_to_corr(cov).values
    vals, vecs = np.linalg.eigh(corr)
    lam_plus = (1 + np.sqrt(n / n_obs)) ** 2
    noise = vals <= lam_plus
    if noise.sum() > 1:
        vals = vals.copy()
        vals[noise] = vals[noise].mean()
    c = vecs @ np.diag(vals) @ vecs.T
    d = np.sqrt(np.diag(c))
    c = c / np.outer(d, d)
    sd = np.sqrt(np.diag(cov.values))
    return pd.DataFrame(c * np.outer(sd, sd), index=cov.index, columns=cov.columns)


def estimate_cov(log_window: pd.DataFrame, variant: str) -> pd.DataFrame:
    """Sample covariance of a past window of log returns, raw or RMT-denoised."""
    cov = log_window.cov()
    if variant == "rmt":
        cov = denoise_rmt(cov, n_obs=len(log_window))
    return cov


def weights(method: str, cov: pd.DataFrame) -> pd.Series:
    return METHOD_FUNCS[method](cov)
