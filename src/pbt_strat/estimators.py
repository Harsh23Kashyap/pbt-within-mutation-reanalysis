"""Odds-ratio estimators and the project-cluster bootstrap. All inputs are per-stratum 2 by 2 counts a, b, c, d."""
import math

import numpy as np

# a = exposed (PBT) killed, b = exposed not killed, c = reference (unit) killed, d = reference not killed.


def pooled_or(a, b, c, d):
    A, B, C, D = (float(np.sum(x)) for x in (a, b, c, d))
    if B * C == 0:
        return math.inf if A * D > 0 else math.nan
    return (A * D) / (B * C)


def mh_parts(a, b, c, d):
    a, b, c, d = (np.asarray(x, dtype=np.float64) for x in (a, b, c, d))
    n = a + b + c + d
    ok = n > 0
    num = np.where(ok, a * d / np.where(ok, n, 1), 0.0)
    den = np.where(ok, b * c / np.where(ok, n, 1), 0.0)
    return num, den


def mh_or(a, b, c, d):
    num, den = mh_parts(a, b, c, d)
    N, D = float(num.sum()), float(den.sum())
    if D == 0:
        return math.inf if N > 0 else math.nan
    return N / D


def informative_strata(a, b, c, d):
    """A stratum adds to the MH estimate only if it has both groups and at least one kill and one survivor."""
    a, b, c, d = (np.asarray(x) for x in (a, b, c, d))
    both_groups = ((a + b) > 0) & ((c + d) > 0)
    mixed = ((a + c) > 0) & ((b + d) > 0)
    return both_groups & mixed


def lr_chi2_2x2(A, B, C, D):
    """Likelihood-ratio (G) chi-squared for a single 2 by 2 table, df = 1."""
    obs = np.array([[A, B], [C, D]], dtype=np.float64)
    exp = obs.sum(axis=1, keepdims=True) * obs.sum(axis=0, keepdims=True) / obs.sum()
    mask = obs > 0
    return float(2.0 * np.sum(obs[mask] * np.log(obs[mask] / exp[mask])))


def woolf_ci(A, B, C, D, z=1.959963984540054):
    """Row-independent 95% interval for a pooled OR, the assumption the paper's test makes."""
    if min(A, B, C, D) == 0:
        return (math.nan, math.nan)
    se = math.sqrt(1 / A + 1 / B + 1 / C + 1 / D)
    lor = math.log((A * D) / (B * C))
    return (math.exp(lor - z * se), math.exp(lor + z * se))


def haldane_log_or(a, b, c, d):
    return math.log(((a + 0.5) * (d + 0.5)) / ((b + 0.5) * (c + 0.5)))


def per_cluster_sums(strata_df):
    """Collapse strata to per-project sums: pooled cell totals plus MH numerator and denominator parts."""
    num, den = mh_parts(*(strata_df[c].to_numpy(dtype=np.float64) for c in ("a", "b", "c", "d")))
    work = strata_df[["project", "a", "b", "c", "d"]].copy()
    work["mh_num"], work["mh_den"] = num, den
    return work.groupby("project", sort=True)[["a", "b", "c", "d", "mh_num", "mh_den"]].sum()


def cluster_bootstrap(cluster_sums, n_boot, seed, size=None):
    """Resample projects with replacement. Returns pooled OR, MH OR and log(pooled / MH) for each draw.

    size defaults to the number of clusters; a larger size draws synthetic cohorts of that many projects,
    which is how the development slice projects the interval width at the evaluation cohort size.
    """
    M = cluster_sums.to_numpy(dtype=np.float64)
    k = M.shape[0]
    size = k if size is None else size
    rng = np.random.Generator(np.random.PCG64(seed))
    W = rng.multinomial(size, np.full(k, 1.0 / k), size=n_boot).astype(np.float64)
    S = W @ M
    A, B, C, D, NUM, DEN = (S[:, i] for i in range(6))
    with np.errstate(divide="ignore", invalid="ignore"):
        pooled = (A * D) / (B * C)
        mh = NUM / DEN
        log_r = np.log(pooled) - np.log(mh)
    return pooled, mh, log_r


def percentile_ci(values, level=0.95):
    v = values[np.isfinite(values)]
    if v.size == 0:
        return (math.nan, math.nan)
    lo, hi = np.quantile(v, [(1 - level) / 2, 1 - (1 - level) / 2])
    return (float(lo), float(hi))


TABLE_COLUMNS = ["af", "bf", "cf", "df", "mh_num", "mh_den", "ap", "bp", "cp", "dp"]


def per_cluster_table(strata_full, strata_paper):
    """Per-project sums for both codings: full-coding cells and MH parts, then paper-coding cells."""
    full = per_cluster_sums(strata_full).rename(columns={"a": "af", "b": "bf", "c": "cf", "d": "df"})
    paper = strata_paper.groupby("project", sort=True)[["a", "b", "c", "d"]].sum()
    paper = paper.rename(columns={"a": "ap", "b": "bp", "c": "cp", "d": "dp"})
    return full.join(paper, how="outer").fillna(0.0)[TABLE_COLUMNS].astype(np.float64)


def bootstrap_table(table, n_boot, seed, size=None):
    M = table.to_numpy(dtype=np.float64)
    k = M.shape[0]
    size = k if size is None else size
    rng = np.random.Generator(np.random.PCG64(seed))
    W = rng.multinomial(size, np.full(k, 1.0 / k), size=n_boot).astype(np.float64)
    return W @ M


def estimands(S):
    """S holds summed TABLE_COLUMNS, one row per draw (or a single vector). R_total = R_coding * R_strat exactly."""
    S = np.atleast_2d(np.asarray(S, dtype=np.float64))
    af, bf, cf, df, num, den, ap, bp, cp, dp = (S[:, i] for i in range(10))
    with np.errstate(divide="ignore", invalid="ignore"):
        or_full, or_mh, or_paper = af * df / (bf * cf), num / den, ap * dp / (bp * cp)
        out = {"or_paper_pooled": or_paper, "or_full_pooled": or_full, "or_full_mh": or_mh,
               "log_r_total": np.log(or_paper) - np.log(or_mh),
               "log_r_coding": np.log(or_paper) - np.log(or_full),
               "log_r_strat": np.log(or_full) - np.log(or_mh)}
    return out
