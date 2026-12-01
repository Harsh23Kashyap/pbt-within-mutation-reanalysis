#!/usr/bin/env python3
"""Separately implemented validator for the sealed extension run of study-007.

Written from PROTOCOL.md, the released CSV, loc.txt and the paper's metric
definitions. It does not import the producer package or the runner scripts.
The CSV is parsed with the csv module, so a pandas parsing choice in the
producer cannot be shared by both programs.

Usage: environment/.venv/bin/python validate/validate_extension.py [--dry-run]
"""
import argparse
import copy
import csv
import datetime
import gzip
import hashlib
import json
import math
import os
import platform
import re
import sys
import time
from array import array

import numpy as np
from scipy import special

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
ARTIFACT = os.path.join(ROOT, "cache", "coblenz-pbt-artifact")
CSV_PATH = os.path.join(ARTIFACT, "unzipped", "results_w_cov_test.csv")
LOC_PATH = os.path.join(ARTIFACT, "python-pbt-eval", "mutation-testing", "data", "loc.txt")
RUN_DIR = "results/extension/run-20261201T105606"
OUT_REL = "results/extension-validation.json"

CATEGORIES = ["roundtrip", "partial_roundtrip", "commutative", "const_eq", "const_inclusion", "inclusion",
              "typecheck", "const_bounds", "gen_val_bounds", "exception", "const_neq", "gen_val_neq"]
HEADER = ["mutation", "killed?", "function", "coverage_percent"] + CATEGORIES + ["unit"]
DEV_SLICE = ["dataclasses-json", "buku", "hyperlink", "attrs", "elm-ops-tooling", "datacube-core",
             "dc_stat_think", "Harmonbot"]
SEED, DRAWS = 20261201, 2000
FLOOR_STRATA, FLOOR_PROJECTS = 100, 10
POINT_REL = 1e-9      # independent arithmetic, different summation order
BOOT_REL = 1e-12      # same draws, different summation order
FIT_REL = 1e-6        # iterative maximum likelihood, different stopping rules
UNIT, PBT0, EMPTY, OTHER = 0, 1, 2, 3


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_name(name):
    return hashlib.sha256(name.encode("utf-8")).hexdigest()


def load_loc(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.reader(f) if r]
    return rows[0], [r[0] for r in rows[1:]]


def load_csv(path, projects):
    """Parse every row into compact arrays. Values outside the registered codes are kept as codes, not dropped."""
    mut_index, fn_index = {}, {}
    mut, fn, killed, unit, flags, catbad = (array("i") for _ in range(6))
    cov = array("d")
    zeros = ["0"] * 12
    unit_map = {"1": UNIT, "0": PBT0, "": EMPTY}
    unit_other, field_counts = {}, {}
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            field_counts[len(row)] = field_counts.get(len(row), 0) + 1
            # 19,665 rows end before the unit field; PROTOCOL.md counts them as empty-coded.
            if len(row) == 16:
                row.append("")
            elif len(row) != 17:
                continue
            i = mut_index.get(row[0])
            if i is None:
                i = mut_index[row[0]] = len(mut_index)
            mut.append(i)
            j = fn_index.get(row[2])
            if j is None:
                j = fn_index[row[2]] = len(fn_index)
            fn.append(j)
            killed.append(1 if row[1] == "True" else 0 if row[1] == "False" else 2)
            u = unit_map.get(row[16], OTHER)
            if u == OTHER:
                unit_other[row[16]] = unit_other.get(row[16], 0) + 1
            unit.append(u)
            c = row[3]
            cov.append(float(c) if c.strip() != "" else math.nan)
            cats = row[4:16]
            if cats == zeros:
                flags.append(0)
                catbad.append(0)
            else:
                fl = bad = 0
                for b, v in enumerate(cats):
                    if v == "1":
                        fl |= 1 << b
                    elif v != "0":
                        bad |= 1 << b
                flags.append(fl)
                catbad.append(bad)
    mut_names = list(mut_index)
    proj_id = {p: k for k, p in enumerate(projects)}
    mut_proj, bad_mutation_ids = [], []
    for m in mut_names:
        head, _, tail = m.partition("_")
        if not head.isdigit() or tail not in proj_id:
            bad_mutation_ids.append(m)
            mut_proj.append(-1)
        else:
            mut_proj.append(proj_id[tail])
    return {
        "header": header, "projects": list(projects), "proj_id": proj_id,
        "mut_names": mut_names, "mut_proj": np.array(mut_proj, dtype=np.int64),
        "fn_names": list(fn_index),
        "mut": np.frombuffer(mut, dtype=np.int32).astype(np.int64),
        "fn": np.frombuffer(fn, dtype=np.int32).astype(np.int64),
        "killed": np.frombuffer(killed, dtype=np.int32).astype(np.int8),
        "unit": np.frombuffer(unit, dtype=np.int32).astype(np.int8),
        "flags": np.frombuffer(flags, dtype=np.int32).copy(),
        "catbad": np.frombuffer(catbad, dtype=np.int32).copy(),
        "cov": np.frombuffer(cov, dtype=np.float64).copy(),
        "unit_other": unit_other, "bad_mutation_ids": bad_mutation_ids, "field_counts": field_counts,
    }


def fnum(x):
    """Float as the output file writes it: 'inf' and 'nan' as strings."""
    x = float(x)
    if math.isnan(x):
        return "nan"
    if math.isinf(x):
        return "inf" if x > 0 else "-inf"
    return x


def ratio(num, den):
    if den == 0:
        return math.inf if num > 0 else math.nan
    return num / den


def g_statistic(cells):
    """Likelihood-ratio chi-squared of a 2 by 2 table (a, b, c, d)."""
    a, b, c, d = (float(v) for v in cells)
    n = a + b + c + d
    rows, cols = (a + b, c + d), (a + c, b + d)
    obs = ((a, 0, 0), (b, 0, 1), (c, 1, 0), (d, 1, 1))
    return 2 * sum(o * math.log(o * n / (rows[r] * cols[k])) for o, r, k in obs if o > 0)


def average_ranks(x):
    x = np.asarray(x, dtype=float)
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x))
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(x, y):
    rx, ry = average_ranks(x), average_ranks(y)
    rho = float(np.corrcoef(rx, ry)[0, 1])
    n = len(x)
    t = rho * math.sqrt((n - 2) / max(1e-300, (1 - rho) * (1 + rho)))
    return rho, float(2 * special.stdtr(n - 2, -abs(t)))


def sign_test_p(k, n):
    m = max(k, n - k)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(m, n + 1)) / 2 ** n)


def logit_grouped(pbt, cov, y, n):
    """Binomial logistic regression of kills on [1, pbt, coverage] over grouped rows (exact row-level MLE)."""
    X = np.column_stack([np.ones(len(cov)), pbt, cov])
    beta = np.zeros(3)
    converged = False
    for _ in range(200):
        p = special.expit(X @ beta)
        grad = X.T @ (y - n * p)
        hess = (X * (n * p * (1 - p))[:, None]).T @ X
        step = np.linalg.solve(hess, grad)
        beta = beta + step
        if np.max(np.abs(step)) < 1e-11 * (1 + np.max(np.abs(beta))):
            converged = True
            break
    eta = X @ beta
    ll = float(np.sum(-y * np.logaddexp(0, -eta) - (n - y) * np.logaddexp(0, eta)))
    p0 = y.sum() / n.sum()
    ll0 = float(y.sum() * math.log(p0) + (n.sum() - y.sum()) * math.log1p(-p0))
    return {"n": int(n.sum()), "coef": [float(v) for v in beta], "pbt_or_0_1_coding": math.exp(beta[1]),
            "lr_chi2_df2": 2 * (ll - ll0), "converged": converged}


class Recompute:
    """Every quantity of the extension output, rebuilt from the parsed rows."""

    def __init__(self, D, cohort, dev):
        self.D, self.cohort, self.dev = D, cohort, dev
        P = len(D["projects"])
        self.row_proj = D["mut_proj"][D["mut"]]
        self.nm = len(D["mut_names"])
        self.P = P

    def mask_for(self, projects):
        keep = np.zeros(self.P, dtype=bool)
        keep[[self.D["proj_id"][p] for p in projects]] = True
        rp = self.row_proj
        return (rp >= 0) & keep[np.where(rp >= 0, rp, 0)]

    def strata(self, mask):
        D = self.D
        m, k, u = D["mut"][mask], D["killed"][mask] == 1, D["unit"][mask]
        unit_row, pbt_full, pbt_paper = u == UNIT, u != UNIT, u == PBT0

        def cnt(sel):
            return np.bincount(m[sel], minlength=self.nm).astype(float)

        s = {"a_f": cnt(pbt_full & k), "b_f": cnt(pbt_full & ~k), "a_p": cnt(pbt_paper & k),
             "b_p": cnt(pbt_paper & ~k), "c": cnt(unit_row & k), "d": cnt(unit_row & ~k)}
        n = s["a_f"] + s["b_f"] + s["c"] + s["d"]
        with np.errstate(invalid="ignore", divide="ignore"):
            s["R"] = np.where(n > 0, s["a_f"] * s["d"] / np.where(n > 0, n, 1), 0.0)
            s["S"] = np.where(n > 0, s["b_f"] * s["c"] / np.where(n > 0, n, 1), 0.0)
        s["n"] = n
        return s

    def project_sums(self, s, projects):
        keys = ["a_p", "b_p", "a_f", "b_f", "c", "d", "R", "S"]
        idx = [self.D["proj_id"][p] for p in projects]
        mp = np.where(self.D["mut_proj"] >= 0, self.D["mut_proj"], 0)
        valid = self.D["mut_proj"] >= 0
        cols = [np.bincount(mp[valid], weights=s[k][valid], minlength=self.P)[idx] for k in keys]
        return np.column_stack(cols)

    @staticmethod
    def logs_from_sums(T):
        """T columns: a_p, b_p, a_f, b_f, c, d, R, S (rows are draws or a single total)."""
        a_p, b_p, a_f, b_f, c, d, R, S = (T[..., i] for i in range(8))
        with np.errstate(divide="ignore", invalid="ignore"):
            l_paper = np.log(a_p) + np.log(d) - np.log(b_p) - np.log(c)
            l_full = np.log(a_f) + np.log(d) - np.log(b_f) - np.log(c)
            l_mh = np.log(R) - np.log(S)
        zero_den = {"paper": (b_p * c) == 0, "full": (b_f * c) == 0, "mh": S == 0}
        return {"paper": l_paper, "full": l_full, "mh": l_mh}, zero_den

    def bootstrap(self, PS, reading, seed=SEED):
        n = PS.shape[0]
        rng = np.random.Generator(np.random.PCG64(seed))
        if reading["draw"] == "multinomial":
            W = rng.multinomial(n, np.full(n, 1.0 / n), size=DRAWS).astype(float)
        else:
            W = np.stack([np.bincount(r, minlength=n) for r in rng.integers(0, n, size=(DRAWS, n))]).astype(float)
        logs, zero_den = self.logs_from_sums(W @ PS)
        out = {}
        pairs = {"log_r_total": ("paper", "mh"), "log_r_coding": ("paper", "full"), "log_r_strat": ("full", "mh")}
        for name, (x, y) in pairs.items():
            v = logs[x] - logs[y]
            ok = np.isfinite(v)
            out[name] = {"ci": [float(q) for q in np.percentile(v[ok], [2.5, 97.5])],
                         "degenerate_fraction": float(1 - ok.mean()),
                         "zero_denominator_draws": int((zero_den[x] | zero_den[y]).sum())}
        for name, key in (("or_paper_pooled", "paper"), ("or_full_pooled", "full"), ("or_full_mh", "mh")):
            v = logs[key]
            ok = np.isfinite(v)
            out[name] = {"exp_of_log_percentiles": [float(math.exp(q)) for q in np.percentile(v[ok], [2.5, 97.5])],
                         "percentiles_of_ratio": [float(q) for q in np.percentile(np.exp(v[ok]), [2.5, 97.5])]}
        return out

    @staticmethod
    def classify(point, ci, degenerate, floors_ok):
        lo, hi = ci
        if not floors_ok or degenerate > 0.05:
            return "inconclusive"
        if lo >= math.log(0.8) and hi <= math.log(1.25):
            return "tie"
        if lo > 0 and point >= math.log(2):
            return "inflation supported"
        if lo > 0:
            return "inflation present but below the target"
        if hi < 0:
            return "reverse"
        return "inconclusive"

    def per_project(self, mask, projects):
        D = self.D
        rp, k, u, m = self.row_proj[mask], D["killed"][mask] == 1, D["unit"][mask], D["mut"][mask]
        fnc, cov, flags = D["fn"][mask], D["cov"][mask], D["flags"][mask]
        out = {}
        for p in projects:
            pid = D["proj_id"][p]
            sel = rp == pid
            uu, kk, mm, ff = u[sel], k[sel], m[sel], fnc[sel]
            unit_row, pbt_row = uu == UNIT, uu != UNIT
            muts = np.unique(mm)
            idx = [int(D["mut_names"][i].partition("_")[0]) for i in muts]
            killed_unit_m = set(mm[unit_row & kk].tolist())
            killed_pbt_m = set(mm[pbt_row & kk].tolist())
            any_flag = flags[sel] != 0
            out[p] = {
                "mutations_distinct": int(len(muts)), "mutation_index_max_plus_1": int(max(idx) + 1) if idx else 0,
                "unit_found": len(killed_unit_m), "pbt_found": len(killed_pbt_m),
                "total_found": len(killed_unit_m | killed_pbt_m),
                "unit_rows": int(unit_row.sum()), "pbt_rows": int(pbt_row.sum()),
                "unit_kill_rows": int((unit_row & kk).sum()), "pbt_kill_rows": int((pbt_row & kk).sum()),
                "unit_functions": len(set(ff[unit_row].tolist())), "pbt_functions": len(set(ff[pbt_row].tolist())),
                "pbt_rows_code_0": int((uu == PBT0).sum()), "pbt_rows_code_empty": int((uu == EMPTY).sum()),
                "kills_code_empty": int(((uu == EMPTY) & kk).sum()),
                "coverage_values": sorted({(int(c) if float(c).is_integer() else float(c)) for c in cov[sel].tolist()}),
                "mismatch_candidates": {
                    "flag_set_on_unit_row_or_unset_on_pbt_row": int(((any_flag & unit_row) | (~any_flag & pbt_row)).sum()),
                    "flag_set_on_unit_row": int((any_flag & unit_row).sum()),
                    "flag_unset_on_pbt_row": int((~any_flag & pbt_row).sum()),
                    "name_pattern_disagrees_with_code": int(sum(
                        1 for f, cu in zip(ff.tolist(), uu.tolist())
                        if D["fn_names"][f].startswith("pbt_") != (cu != UNIT))),
                },
            }
        return out

    def categories(self, mask):
        D = self.D
        out = {}
        rp, k, u, m, flags = self.row_proj[mask], D["killed"][mask] == 1, D["unit"][mask], D["mut"][mask], D["flags"][mask]
        for b, name in enumerate(CATEGORIES):
            fl = ((flags >> b) & 1) == 1
            res = {}
            for coding, keep in (("full", np.ones(len(u), dtype=bool)), ("paper", u != EMPTY)):
                fk = np.bincount(m[keep & fl & k], minlength=self.nm).astype(float)
                fn_ = np.bincount(m[keep & fl & ~k], minlength=self.nm).astype(float)
                nk = np.bincount(m[keep & ~fl & k], minlength=self.nm).astype(float)
                nn = np.bincount(m[keep & ~fl & ~k], minlength=self.nm).astype(float)
                res[f"pooled_or_{coding}"] = ratio(fk.sum() * nn.sum(), fn_.sum() * nk.sum())
                tot = fk + fn_ + nk + nn
                with np.errstate(invalid="ignore", divide="ignore"):
                    R = np.where(tot > 0, fk * nn / np.where(tot > 0, tot, 1), 0).sum()
                    S = np.where(tot > 0, fn_ * nk / np.where(tot > 0, tot, 1), 0).sum()
                res[f"mh_or_by_mutation_{coding}"] = ratio(R, S)
            res["flagged_rows"] = int(fl.sum())
            res["flagged_kills"] = int((fl & k).sum())
            res["projects_with_flagged_kill"] = int(len(np.unique(rp[fl & k])))
            out[name] = res
        return out

    def logistic(self, mask, coding):
        D = self.D
        u, k, cov = D["unit"][mask], (D["killed"][mask] == 1).astype(float), D["cov"][mask]
        keep = u != EMPTY if coding == "paper" else np.ones(len(u), dtype=bool)
        pbt = (u[keep] == PBT0) if coding == "paper" else (u[keep] != UNIT)
        cov_k, y_k = cov[keep], k[keep]
        key = pbt.astype(np.int64) * 1_000_003 + np.round(cov_k * 1000).astype(np.int64)
        uniq, inv = np.unique(key, return_inverse=True)
        n = np.bincount(inv).astype(float)
        y = np.bincount(inv, weights=y_k)
        g_pbt = np.bincount(inv, weights=pbt.astype(float)) / n
        g_cov = np.bincount(inv, weights=cov_k) / n
        return logit_grouped(g_pbt, g_cov, y, n)

    def data_quality(self, mask):
        D = self.D
        u = D["unit"][mask]
        codes = {"1": int((u == UNIT).sum()), "": int((u == EMPTY).sum()), "0": int((u == PBT0).sum())}
        bad = D["catbad"][mask]
        return {"unit_codes": codes, "unit_other": int((u == OTHER).sum()),
                "killed_other": int((D["killed"][mask] == 2).sum()),
                "category_values_outside_0_1": {c: int((((bad >> b) & 1) == 1).sum()) for b, c in enumerate(CATEGORIES)},
                "coverage_missing": int(np.isnan(D["cov"][mask]).sum())}

    def run(self):
        R = {}
        cohort, D = self.cohort, self.D
        mask = self.mask_for(cohort)
        s = self.strata(mask)
        R["rows_read"] = int(mask.sum())
        R["data_quality"] = self.data_quality(mask)
        in_cohort_mut = np.zeros(self.nm, dtype=bool)
        in_cohort_mut[np.unique(D["mut"][mask])] = True
        informative = (s["R"] + s["S"]) > 0
        contributing = sorted({D["projects"][D["mut_proj"][i]] for i in np.nonzero(informative)[0]})
        R["mutations"] = int(in_cohort_mut.sum())
        R["informative_strata"] = int(informative.sum())
        R["contributing_projects"] = len(contributing)
        R["floors_ok"] = R["informative_strata"] >= FLOOR_STRATA and R["contributing_projects"] >= FLOOR_PROJECTS
        tot = {k: float(s[k].sum()) for k in ("a_f", "b_f", "a_p", "b_p", "c", "d", "R", "S")}
        R["cells_full"] = [tot["a_f"], tot["b_f"], tot["c"], tot["d"]]
        R["cells_paper"] = [tot["a_p"], tot["b_p"], tot["c"], tot["d"]]
        or_paper = tot["a_p"] * tot["d"] / (tot["b_p"] * tot["c"])
        or_full = tot["a_f"] * tot["d"] / (tot["b_f"] * tot["c"])
        or_mh = tot["R"] / tot["S"]
        R["or"] = {"or_paper_pooled": or_paper, "or_full_pooled": or_full, "or_full_mh": or_mh}
        R["points"] = {"log_r_total": math.log(or_paper) - math.log(or_mh),
                       "log_r_coding": math.log(or_paper) - math.log(or_full),
                       "log_r_strat": math.log(or_full) - math.log(or_mh)}
        se = math.sqrt(sum(1 / v for v in R["cells_paper"]))
        R["woolf_ci_z1.96"] = [math.exp(math.log(or_paper) + z * 1.96 * se) for z in (-1, 1)]
        zq = float(special.ndtri(0.975))
        R["woolf_ci_zexact"] = [math.exp(math.log(or_paper) + z * zq * se) for z in (-1, 1)]

        PS = self.project_sums(s, cohort)
        self.PS = PS
        R["boot_readings"] = {}
        readings = {"multinomial, cohort order": ({"draw": "multinomial"}, list(range(len(cohort)))),
                    "multinomial, alphabetical order": ({"draw": "multinomial"}, sorted(range(len(cohort)), key=lambda i: cohort[i])),
                    "multinomial, loc.txt order": ({"draw": "multinomial"}, sorted(range(len(cohort)), key=lambda i: D["proj_id"][cohort[i]])),
                    "index draws, cohort order": ({"draw": "integers"}, list(range(len(cohort))))}
        for name, (reading, order) in readings.items():
            R["boot_readings"][name] = self.bootstrap(PS[order], reading)
        mc = {k: [] for k in ("log_r_total", "log_r_coding", "log_r_strat")}
        for extra in range(1, 41):
            b = self.bootstrap(PS, {"draw": "multinomial"}, seed=SEED + 1000 + extra)
            for k in mc:
                mc[k].append(b[k]["ci"])
        R["boot_mc"] = {k: {"mean": np.mean(v, axis=0).tolist(), "sd": np.std(v, axis=0, ddof=1).tolist()} for k, v in mc.items()}

        # secondary measures
        pp = self.per_project(mask, cohort)
        R["per_project"] = pp
        A = {p: (pp[p]["pbt_kill_rows"], pp[p]["pbt_rows"] - pp[p]["pbt_kill_rows"],
                 pp[p]["unit_kill_rows"], pp[p]["unit_rows"] - pp[p]["unit_kill_rows"]) for p in cohort}
        num = sum(a * d / (a + b + c + d) for a, b, c, d in A.values() if a + b + c + d > 0)
        den = sum(b * c / (a + b + c + d) for a, b, c, d in A.values() if a + b + c + d > 0)
        R["mh_or_by_project_full"] = ratio(num, den)
        size = [math.log(pp[p]["unit_rows"] / pp[p]["mutations_distinct"]) for p in cohort]
        kill_rate = [pp[p]["unit_kill_rows"] / pp[p]["unit_rows"] for p in cohort]
        share = [pp[p]["pbt_rows"] / (pp[p]["pbt_rows"] + pp[p]["unit_rows"]) for p in cohort]
        r1, p1 = spearman(size, kill_rate)
        r2, p2 = spearman(size, share)
        R["mechanism"] = {"projects": len(cohort), "rho_kill": r1, "p_kill": p1, "rho_share": r2, "p_share": p2,
                          "dilution_pattern": r1 < 0 and p1 < 0.05 and r2 < 0 and p2 < 0.05}
        hald = {}
        for p in contributing:
            a, b, c, d = A[p]
            hald[p] = math.log((a + 0.5) * (d + 0.5) / ((b + 0.5) * (c + 0.5)))
        R["haldane"] = hald
        pos = sum(1 for v in hald.values() if v > 0)
        R["sign_test"] = {"projects": len(hald), "positive": pos, "p": sign_test_p(pos, len(hald))}
        full_point = R["points"]["log_r_total"]
        deltas = {}
        for i, p in enumerate(cohort):
            keep = [j for j in range(len(cohort)) if j != i]
            logs, _ = self.logs_from_sums(PS[keep].sum(axis=0))
            deltas[p] = float(logs["paper"] - logs["mh"]) - full_point
        R["lopo"] = deltas
        R["categories"] = self.categories(mask)
        R["logit_paper"] = self.logistic(mask, "paper")
        R["logit_full"] = self.logistic(mask, "full")

        # whole data, all 40 projects
        mask40 = self.mask_for(D["projects"])
        s40 = self.strata(mask40)
        t40 = {k: float(s40[k].sum()) for k in ("a_f", "b_f", "a_p", "b_p", "c", "d", "R", "S")}
        u40 = D["unit"][mask40]
        R["all40"] = {
            "rows": int(mask40.sum()),
            "data_quality": self.data_quality(mask40),
            "full": {"rows": int(mask40.sum()), "cells": [t40["a_f"], t40["b_f"], t40["c"], t40["d"]],
                     "pooled_or": t40["a_f"] * t40["d"] / (t40["b_f"] * t40["c"]), "mh_or_by_mutation": t40["R"] / t40["S"],
                     "lr_chi2": g_statistic([t40["a_f"], t40["b_f"], t40["c"], t40["d"]])},
            "paper": {"rows": int((u40 != EMPTY).sum()), "cells": [t40["a_p"], t40["b_p"], t40["c"], t40["d"]],
                      "pooled_or": t40["a_p"] * t40["d"] / (t40["b_p"] * t40["c"]),
                      "lr_chi2": g_statistic([t40["a_p"], t40["b_p"], t40["c"], t40["d"]])},
            "logit_paper": self.logistic(mask40, "paper"),
            "categories": self.categories(mask40),
        }
        # Paper coding MH: strata from paper-coded PBT rows only.
        n_p = s40["a_p"] + s40["b_p"] + s40["c"] + s40["d"]
        with np.errstate(invalid="ignore", divide="ignore"):
            Rp = np.where(n_p > 0, s40["a_p"] * s40["d"] / np.where(n_p > 0, n_p, 1), 0).sum()
            Sp = np.where(n_p > 0, s40["b_p"] * s40["c"] / np.where(n_p > 0, n_p, 1), 0).sum()
        R["all40"]["paper"]["mh_or_by_mutation"] = Rp / Sp
        R["contributing"] = contributing
        return R


def num_ok(mine, rep, rel, abs_tol=1e-13):
    if mine is None or rep is None or isinstance(rep, bool):
        return False
    a, b = fnum(mine), (rep if isinstance(rep, str) else fnum(rep))
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(a - b) <= rel * max(abs(a), abs(b)) + abs_tol


class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, ok, detail=""):
        self.items.append({"name": name, "ok": bool(ok), "detail": detail})

    def failed(self):
        return [c["name"] for c in self.items if not c["ok"]]


def compare(rep, R, cohort, dev, loc_names, C):
    """Compare a reported extension.json (possibly corrupted) with the recomputation."""
    p = rep.get("primary", {})
    sec = rep.get("secondary", {})

    C.add("split: evaluation_cohort equals the 32 loc.txt names after the first 8 by SHA-256, in that order",
          rep.get("evaluation_cohort") == cohort, f"reported {len(rep.get('evaluation_cohort', []))} names")
    C.add("split: cohort and development slice are disjoint and cover loc.txt",
          set(rep.get("evaluation_cohort", [])).isdisjoint(dev) and sorted(set(rep.get("evaluation_cohort", [])) | set(dev)) == sorted(loc_names))

    C.add("count: rows_read", rep.get("rows_read") == R["rows_read"], f"recomputed {R['rows_read']}, reported {rep.get('rows_read')}")
    dq, rdq = R["data_quality"], rep.get("data_quality", {})
    C.add("count: unit codes on the evaluation cohort", rdq.get("unit_codes") == dq["unit_codes"] and dq["unit_other"] == 0,
          f"recomputed {dq['unit_codes']}, other codes {dq['unit_other']}")
    C.add("count: killed? values outside True and False", dq["killed_other"] == 0, f"{dq['killed_other']} rows")
    C.add("count: category values outside 0 and 1", rdq.get("category_values_outside_0_1") == dq["category_values_outside_0_1"])
    C.add("count: coverage missing", rdq.get("coverage_missing") == dq["coverage_missing"])

    C.add("count: projects in primary", p.get("projects") == len(cohort))
    for key in ("mutations", "informative_strata", "contributing_projects", "floors_ok"):
        C.add(f"count: primary.{key}", p.get(key) == R[key], f"recomputed {R[key]}, reported {p.get(key)}")
    names = ["pbt_killed", "pbt_not_killed", "unit_killed", "unit_not_killed"]
    for coding in ("full", "paper"):
        got = [p.get(f"cells_{coding}", {}).get(n) for n in names]
        C.add(f"count: primary.cells_{coding}", got == R[f"cells_{coding}"], f"recomputed {R[f'cells_{coding}']}, reported {got}")

    ors = p.get("odds_ratios", {})
    for k, v in R["or"].items():
        C.add(f"point: {k}", num_ok(v, ors.get(k, {}).get("point"), POINT_REL), f"recomputed {v!r}")
    ratios = p.get("ratios", {})
    for k, v in R["points"].items():
        r = ratios.get(k, {})
        C.add(f"point: {k}", num_ok(v, r.get("point"), POINT_REL), f"recomputed {v!r}, reported {r.get('point')!r}")
        C.add(f"identity: {k}.ratio equals exp(point)", num_ok(math.exp(r.get("point", math.nan)), r.get("ratio"), 1e-12))
        ci, rci = r.get("ci", [math.nan, math.nan]), r.get("ratio_ci", [math.nan, math.nan])
        C.add(f"identity: {k}.ratio_ci equals exp(ci)", all(num_ok(math.exp(a), b, 1e-12) for a, b in zip(ci, rci)))
        C.add(f"identity: {k} interval is ordered", ci[0] <= r.get("point", math.nan) <= ci[1] if k == "log_r_total" else ci[0] <= ci[1])
    if all(k in ratios for k in R["points"]):
        C.add("identity: log R_total = log R_coding + log R_strat",
              abs(ratios["log_r_total"]["point"] - ratios["log_r_coding"]["point"] - ratios["log_r_strat"]["point"]) < 1e-12)

    # Bootstrap: exact under one reading of the protocol, else Monte Carlo tolerance.
    match = None
    for name, b in R["boot_readings"].items():
        ok = all(num_ok(x, y, BOOT_REL) for k in R["points"] for x, y in zip(b[k]["ci"], ratios.get(k, {}).get("ci", [])))
        ok = ok and all(len(ratios.get(k, {}).get("ci", [])) == 2 for k in R["points"])
        if ok:
            match = name
            break
    if match:
        b = R["boot_readings"][match]
        C.add("bootstrap: all three log-ratio intervals reproduced from the registered seed", True,
              f"reading '{match}', relative tolerance {BOOT_REL}")
        for k in R["points"]:
            C.add(f"bootstrap: {k}.degenerate_fraction", num_ok(b[k]["degenerate_fraction"], ratios[k].get("degenerate_fraction"), 0),
                  f"zero-denominator draws {b[k]['zero_denominator_draws']}")
        for k in R["or"]:
            rep_ci = ors.get(k, {}).get("cluster_ci", [])
            forms = [f for f in ("exp_of_log_percentiles", "percentiles_of_ratio")
                     if len(rep_ci) == 2 and all(num_ok(x, y, BOOT_REL) for x, y in zip(b[k][f], rep_ci))]
            C.add(f"bootstrap: {k}.cluster_ci", bool(forms), f"matching form {forms}")
    else:
        for k in R["points"]:
            mc = R["boot_mc"][k]
            rep_ci = ratios.get(k, {}).get("ci", [math.nan, math.nan])
            ok = all(abs(x - m) <= 4 * s for x, m, s in zip(rep_ci, mc["mean"], mc["sd"]))
            C.add(f"bootstrap: {k}.ci within 4 Monte Carlo SD (no reading reproduced the draws)", ok, json.dumps(mc))
    bs = p.get("bootstrap", {})
    C.add("bootstrap: n and seed as registered", bs.get("n") == DRAWS and bs.get("seed") == SEED)

    use = R["boot_readings"][match] if match else None
    for k in R["points"]:
        ci = use[k]["ci"] if use else ratios.get(k, {}).get("ci", [math.nan, math.nan])
        deg = use[k]["degenerate_fraction"] if use else 0.0
        label = Recompute.classify(R["points"][k], ci, deg, R["floors_ok"])
        rep_label = str(ratios.get(k, {}).get("outcome", "")).split(":")[0]
        C.add(f"classification: {k}", rep_label == label, f"recomputed '{label}', reported '{rep_label}'")
    C.add("classification: primary outcome equals the log R_total classification",
          str(p.get("outcome", "")).split(":")[0] == str(ratios.get("log_r_total", {}).get("outcome", "")).split(":")[0])
    mh_ci = (use["or_full_mh"]["exp_of_log_percentiles"] if use else ors.get("or_full_mh", {}).get("cluster_ci"))
    ordering = "PBT higher" if mh_ci[0] > 1 else "unit higher" if mh_ci[1] < 1 else "not resolved"
    C.add("classification: within-mutation ordering", p.get("ordering_within_mutation") == ordering, f"recomputed '{ordering}'")

    woolf = p.get("paper_pooled_or_woolf_ci_rows_independent", [])
    forms = [f for f in ("woolf_ci_z1.96", "woolf_ci_zexact") if len(woolf) == 2 and all(num_ok(x, y, POINT_REL) for x, y in zip(R[f], woolf))]
    C.add("point: Woolf interval of OR_paper (rows independent)", bool(forms), f"matching z {forms}")

    C.add("secondary: Mantel-Haenszel OR stratified by project", num_ok(R["mh_or_by_project_full"], sec.get("mh_or_by_project_full"), POINT_REL))
    m, rm = R["mechanism"], sec.get("mechanism", {})
    C.add("secondary: Spearman suite size vs unit kill rate",
          num_ok(m["rho_kill"], rm.get("spearman_suite_size_vs_unit_kill_rate", {}).get("rho"), POINT_REL)
          and num_ok(m["p_kill"], rm.get("spearman_suite_size_vs_unit_kill_rate", {}).get("p"), 1e-7))
    C.add("secondary: Spearman suite size vs PBT row share",
          num_ok(m["rho_share"], rm.get("spearman_suite_size_vs_pbt_row_share", {}).get("rho"), POINT_REL)
          and num_ok(m["p_share"], rm.get("spearman_suite_size_vs_pbt_row_share", {}).get("p"), 1e-7))
    C.add("secondary: dilution pattern flag", rm.get("dilution_pattern") == m["dilution_pattern"] and rm.get("projects") == len(cohort))
    ps = sec.get("per_project_signs_full", {})
    rh = ps.get("haldane_log_or", {})
    C.add("secondary: Haldane project set equals the projects contributing to the Mantel-Haenszel sums",
          sorted(rh) == sorted(R["haldane"]), f"reported {len(rh)}, recomputed {len(R['haldane'])}")
    C.add("secondary: Haldane log odds ratios", sorted(rh) == sorted(R["haldane"]) and all(num_ok(R["haldane"][k], rh[k], POINT_REL) for k in rh))
    st = R["sign_test"]
    C.add("secondary: sign test", ps.get("projects") == st["projects"] and ps.get("positive") == st["positive"]
          and num_ok(st["p"], ps.get("sign_test_p"), POINT_REL), json.dumps(st))
    lo = sec.get("leave_one_project_out", {})
    rd = lo.get("deltas", {})
    C.add("secondary: leave-one-project-out deltas", sorted(rd) == sorted(R["lopo"]) and all(num_ok(R["lopo"][k], rd[k], POINT_REL, 1e-12) for k in rd))
    worst = max(R["lopo"], key=lambda k: abs(R["lopo"][k]))
    C.add("secondary: largest leave-one-out change and its project", lo.get("project") == worst
          and num_ok(abs(R["lopo"][worst]), lo.get("max_abs_delta_log_r_total"), POINT_REL), f"recomputed {worst} {R['lopo'][worst]!r}")

    def cat_check(label, rep_cats, mine):
        bad = []
        for c in CATEGORIES:
            r, me = rep_cats.get(c, {}), mine[c]
            for k in ("pooled_or_full", "mh_or_by_mutation_full", "pooled_or_paper", "mh_or_by_mutation_paper"):
                if not num_ok(me[k], r.get(k), POINT_REL):
                    bad.append(f"{c}.{k}")
            for k in ("flagged_rows", "flagged_kills", "projects_with_flagged_kill"):
                if r.get(k) != me[k]:
                    bad.append(f"{c}.{k}")
        C.add(label, not bad, f"mismatches {bad}" if bad else "12 categories x 7 values")

    cat_check("secondary: 12 category odds ratios and counts, evaluation cohort", sec.get("categories", {}), R["categories"])
    a40 = sec.get("all_40_projects", {})
    cat_check("whole data: 12 category odds ratios and counts, all 40 projects", a40.get("categories", {}), R["all40"]["categories"])
    t4 = [c for c in CATEGORIES if a40.get("categories", {}).get(c, {}).get("table4_or") is not None
          and round(R["all40"]["categories"][c]["pooled_or_full"], 2) == a40["categories"][c]["table4_or"]]
    C.add("whole data: full-coding pooled category ORs equal the Table 4 values carried in the output to 2 decimals",
          len(t4) == 12, f"{len(t4)} of 12")

    for label, rep_fit, mine in (("evaluation cohort, paper coding", sec.get("logistic_with_coverage_paper_coding", {}), R["logit_paper"]),
                                 ("evaluation cohort, full coding", sec.get("logistic_with_coverage_full_coding", {}), R["logit_full"]),
                                 ("all 40 projects, paper coding", a40.get("logistic_with_coverage_paper_coding", {}), R["all40"]["logit_paper"])):
        ok = rep_fit.get("n") == mine["n"] and rep_fit.get("converged") is True and mine["converged"]
        ok = ok and len(rep_fit.get("coef", [])) == 3 and all(num_ok(x, y, FIT_REL, 1e-9) for x, y in zip(mine["coef"], rep_fit["coef"]))
        ok = ok and num_ok(mine["pbt_or_0_1_coding"], rep_fit.get("pbt_or_0_1_coding"), FIT_REL)
        ok = ok and num_ok(mine["lr_chi2_df2"], rep_fit.get("lr_chi2_df2"), FIT_REL)
        C.add(f"control: coverage-adjusted logistic, {label}", ok,
              f"recomputed n {mine['n']}, coef {[round(v, 6) for v in mine['coef']]}, OR {mine['pbt_or_0_1_coding']:.6f}, LR {mine['lr_chi2_df2']:.6f}")

    A40 = R["all40"]
    C.add("whole data: rows", a40.get("rows") == A40["rows"], f"recomputed {A40['rows']}")
    C.add("whole data: unit codes and data quality", a40.get("data_quality", {}).get("unit_codes") == A40["data_quality"]["unit_codes"]
          and a40.get("data_quality", {}).get("category_values_outside_0_1") == A40["data_quality"]["category_values_outside_0_1"]
          and a40.get("data_quality", {}).get("coverage_missing") == A40["data_quality"]["coverage_missing"])
    for coding in ("full", "paper"):
        rc, me = a40.get("codings", {}).get(coding, {}), A40[coding]
        got = [rc.get(n) for n in names]
        ok = rc.get("rows") == me["rows"] and got == me["cells"]
        ok = ok and num_ok(me["pooled_or"], rc.get("pooled_or"), POINT_REL) and num_ok(me["mh_or_by_mutation"], rc.get("mh_or_by_mutation"), POINT_REL)
        ok = ok and num_ok(me["lr_chi2"], rc.get("lr_chi2"), POINT_REL)
        C.add(f"whole data: {coding} coding cells, pooled OR, MH OR, likelihood-ratio chi-squared", ok,
              f"recomputed rows {me['rows']}, cells {me['cells']}, G {me['lr_chi2']:.6f}")
    fig = a40.get("fig21", {})
    fig_cells = [fig.get("pbt_caught"), fig.get("pbt_not_caught"), fig.get("unit_caught"), fig.get("unit_not_caught")]
    matches = fig_cells == A40["paper"]["cells"]
    C.add("whole data: paper_coding_matches_fig21 flag agrees with the recomputed cells", a40.get("paper_coding_matches_fig21") is matches,
          f"recomputed paper cells {A40['paper']['cells']} against Fig. 21 values {fig_cells}")
    C.add("whole data: Fig. 21 cells sum to n_reported and n_reported equals the paper-coding rows",
          None not in fig_cells and sum(fig_cells) == a40.get("n_reported") == A40["paper"]["rows"])

    # Per-project table and Table 2 detection counts.
    pp, rp_list = R["per_project"], sec.get("projects", [])
    rp_map = {e.get("project"): e for e in rp_list}
    fields = ["unit_found", "pbt_found", "total_found", "unit_rows", "pbt_rows", "unit_kill_rows", "pbt_kill_rows",
              "unit_functions", "pbt_functions", "pbt_rows_code_0", "pbt_rows_code_empty", "kills_code_empty", "coverage_values"]
    bad = []
    if [e.get("project") for e in rp_list] != sorted(cohort):
        bad.append("project list order or membership")
    for proj in cohort:
        e, me = rp_map.get(proj, {}), pp[proj]
        for f in fields:
            if e.get(f) != me[f]:
                bad.append(f"{proj}.{f}")
        nmut = e.get("mutations")
        if nmut not in (me["mutations_distinct"], me["mutation_index_max_plus_1"]):
            bad.append(f"{proj}.mutations")
        if not isinstance(nmut, (int, float)) or nmut == 0:
            continue
        derived = {"unit_rows_per_mutation": me["unit_rows"] / nmut, "pbt_rows_per_mutation": me["pbt_rows"] / nmut,
                   "unit_kill_rate": ratio(me["unit_kill_rows"], me["unit_rows"]),
                   "pbt_kill_rate": ratio(me["pbt_kill_rows"], me["pbt_rows"]) if me["pbt_rows"] else math.nan,
                   "pbt_row_share": me["pbt_rows"] / (me["pbt_rows"] + me["unit_rows"])}
        for f, v in derived.items():
            if not num_ok(v, e.get(f), POINT_REL):
                bad.append(f"{proj}.{f}")
    C.add("per project: 32 projects x 19 recomputable fields", not bad, f"mismatches {bad[:12]}" if bad else "all equal")

    t2 = sec.get("table2_evaluation", {})
    exact = within1 = cells = 0
    bad2 = []
    for e in t2.get("projects", []):
        proj = e.get("project")
        if proj not in pp:
            bad2.append(f"{proj} not in cohort")
            continue
        me = pp[proj]
        for f in ("unit_found", "pbt_found", "total_found"):
            ours, paper = e.get(f, {}).get("ours"), e.get(f, {}).get("paper")
            if ours != me[f]:
                bad2.append(f"{proj}.{f}")
            cells += 1
            exact += ours == paper
            within1 += paper is not None and ours is not None and abs(ours - paper) <= 1
        tf = e.get("test_functions", {})
        if tf.get("ours_unit") != me["unit_functions"] or tf.get("ours_pbt") != me["pbt_functions"]:
            bad2.append(f"{proj}.test_functions")
        tot_f = me["unit_functions"] + me["pbt_functions"]
        if tot_f and not num_ok(100 * me["pbt_functions"] / tot_f, tf.get("ours_pbt_percent"), POINT_REL):
            bad2.append(f"{proj}.ours_pbt_percent")
    C.add("table 2: 'ours' detection and function counts for the 32 evaluation projects",
          not bad2 and sorted(e.get("project") for e in t2.get("projects", [])) == sorted(cohort), f"mismatches {bad2[:12]}" if bad2 else "all equal")
    C.add("table 2: cells, exact and within-1 tallies against the paper values carried in the output",
          (t2.get("cells"), t2.get("exact"), t2.get("within_1")) == (cells, exact, within1), f"recomputed {cells}, {exact}, {within1}")
    return C


def hash_checks(C, protocol_text, csv_sha, loc_sha, csv_bytes, csv_rows):
    exp_csv = re.search(r"`results_w_cov_test\.csv`[^\n]*?SHA-256 ([0-9a-f]{64})", protocol_text)
    exp_loc = re.search(r"`loc\.txt`[^\n]*?SHA-256 ([0-9a-f]{64})", protocol_text)
    exp_bytes = re.search(r"`results_w_cov_test\.csv`[^\n]*?([\d,]+) bytes", protocol_text)
    exp_rows = re.search(r"([\d,]+) data rows", protocol_text)
    C.add("hash: CSV SHA-256 equals PROTOCOL.md", bool(exp_csv) and exp_csv.group(1) == csv_sha, csv_sha)
    C.add("hash: loc.txt SHA-256 equals PROTOCOL.md", bool(exp_loc) and exp_loc.group(1) == loc_sha, loc_sha)
    C.add("hash: CSV byte count and data-row count equal PROTOCOL.md",
          bool(exp_bytes and exp_rows) and int(exp_bytes.group(1).replace(",", "")) == csv_bytes
          and int(exp_rows.group(1).replace(",", "")) == csv_rows, f"{csv_bytes} bytes, {csv_rows} rows")
    return (exp_csv.group(1) if exp_csv else None), (exp_loc.group(1) if exp_loc else None)


def run_record_checks(C, csv_sha, loc_sha):
    sup = json.load(open(os.path.join(PKG, "results/extension-run-supplement.json")))
    rec_path = os.path.join(PKG, RUN_DIR, "receipt-extension.json.gz")
    receipt = json.load(gzip.open(rec_path))
    ins = receipt.get("input_sha256", {})
    C.add("hash: receipt input digests equal the recomputed input digests",
          ins.get(CSV_PATH) == csv_sha and ins.get(LOC_PATH) == loc_sha and len(ins) == 2)
    cmd = receipt.get("cmd", [])
    C.add("run: receipt command is the extension CLI on the pinned inputs, exit 0",
          receipt.get("returncode") == 0 and "extension" in cmd and CSV_PATH in cmd and LOC_PATH in cmd
          and os.path.join(PKG, RUN_DIR, "extension.json") in cmd)
    bad = [rel for rel, h in sup.get("result_sha256", {}).items() if sha256_file(os.path.join(PKG, rel)) != h]
    C.add("hash: run outputs equal the SHA-256 values in extension-run-supplement.json", not bad and sup.get("result_sha256"),
          f"mismatched {bad}" if bad else f"{len(sup.get('result_sha256', {}))} files")
    rr = sup.get("runner_record", {})
    C.add("hash: extension-run.json equals the digest recorded in the supplement",
          sha256_file(os.path.join(PKG, rr.get("path", "results/extension-run.json"))) == rr.get("sha256"))
    seal = json.load(open(os.path.join(PKG, "results/freeze.json")))
    bad = [rel for rel, h in seal.get("files", {}).items() if sha256_file(os.path.join(PKG, rel)) != h]
    C.add("hash: sealed files equal results/freeze.json", not bad and "PROTOCOL.md" in seal.get("files", {}),
          f"mismatched {bad}" if bad else f"{len(seal.get('files', {}))} files")
    stdout = open(os.path.join(PKG, RUN_DIR, "stdout.txt")).read()
    return receipt, stdout


def status_checks(C, R, rep):
    st = json.load(open(os.path.join(PKG, "LOCAL_STATUS.json"))).get("stages", {}).get("experimenter", {}).get("primary", {})
    r = rep["primary"]["ratios"]["log_r_total"]
    o = rep["primary"]["odds_ratios"]

    def shown(value, text_value):
        dec = len(repr(float(text_value)).split(".")[1]) if "." in repr(float(text_value)) else 0
        return abs(value - text_value) <= 0.5 * 10 ** (-dec) + 1e-12

    pairs = [(math.exp(R["points"]["log_r_total"]), st.get("r_total")), (r["ratio_ci"][0], st.get("r_total_ci", [None])[0]),
             (r["ratio_ci"][1], st.get("r_total_ci", [None, None])[1]), (R["or"]["or_paper_pooled"], st.get("or_paper_pooled")),
             (R["or"]["or_full_pooled"], st.get("or_full_pooled")), (R["or"]["or_full_mh"], st.get("or_full_mh")),
             (o["or_full_mh"]["cluster_ci"][0], st.get("or_full_mh_ci", [None])[0]),
             (o["or_full_mh"]["cluster_ci"][1], st.get("or_full_mh_ci", [None, None])[1])]
    bad = [f"{a!r} vs {b!r}" for a, b in pairs if b is None or not shown(a, b)]
    C.add("status: rounded primary numbers in LOCAL_STATUS.json agree with the recomputation", not bad, "; ".join(bad) or "8 of 8")


def corrupt_outputs(rep):
    """Planted corruptions of the reported output; each must be rejected."""
    cases = []

    def case(name, fn):
        r = copy.deepcopy(rep)
        fn(r)
        cases.append((name, r))

    def swap_ci(r):
        ci = r["primary"]["ratios"]["log_r_total"]["ci"]
        ci[0], ci[1] = ci[1], ci[0]

    def swap_cohort(r):
        c = r["evaluation_cohort"]
        c[0], c[1] = c[1], c[0]

    def swap_lopo(r):
        d = r["secondary"]["leave_one_project_out"]["deltas"]
        d["anonlink"], d["BIGSI"] = d["BIGSI"], d["anonlink"]

    def swap_project_rows(r):
        ps = r["secondary"]["projects"]
        for f in ("unit_found", "pbt_found", "total_found"):
            ps[1][f], ps[2][f] = ps[2][f], ps[1][f]

    def bump_point(r):
        r["primary"]["ratios"]["log_r_total"]["point"] *= 1 + 1e-6

    def bump_bound(r):
        r["primary"]["odds_ratios"]["or_full_mh"]["cluster_ci"][1] *= 1.001

    def bump_cell(r):
        r["primary"]["cells_paper"]["pbt_not_killed"] += 1

    def bump_category(r):
        r["secondary"]["categories"]["exception"]["pooled_or_full"] *= 1.0001

    def member_cohort(r):
        r["evaluation_cohort"][5] = DEV_SLICE[2]

    def member_haldane(r):
        r["secondary"]["per_project_signs_full"]["haldane_log_or"].pop("h2")

    def member_table2(r):
        r["secondary"]["table2_evaluation"]["projects"].pop(0)

    def flip_outcome(r):
        r["primary"]["ratios"]["log_r_total"]["outcome"] = "inconclusive"
        r["primary"]["outcome"] = "inconclusive"

    def flip_fig21(r):
        r["secondary"]["all_40_projects"]["paper_coding_matches_fig21"] = False

    def flip_ordering(r):
        r["primary"]["ordering_within_mutation"] = "PBT higher"

    def flip_floor(r):
        r["primary"]["floors_ok"] = False

    case("reorder: swap the two bounds of the log R_total interval", swap_ci)
    case("reorder: swap the first two evaluation-cohort names", swap_cohort)
    case("reorder: swap the leave-one-out deltas of anonlink and BIGSI", swap_lopo)
    case("reorder: swap detection counts between two per-project rows", swap_project_rows)
    case("score change: log R_total point times 1 + 1e-6", bump_point)
    case("score change: OR_MH upper bound times 1.001", bump_bound)
    case("score change: paper-coding PBT survivors plus 1", bump_cell)
    case("score change: exception pooled OR times 1.0001", bump_category)
    case("membership change: one evaluation project replaced by a development-slice project", member_cohort)
    case("membership change: h2 dropped from the per-project Haldane list", member_haldane)
    case("membership change: first project dropped from the Table 2 list", member_table2)
    case("label flip: primary outcome to inconclusive", flip_outcome)
    case("label flip: paper_coding_matches_fig21 to false", flip_fig21)
    case("label flip: within-mutation ordering to PBT higher", flip_ordering)
    case("label flip: floors_ok to false", flip_floor)
    return cases


def corrupt_inputs(D, cohort, dev):
    """Planted corruptions of the parsed rows; the recomputation must then disagree with the reported output."""
    cases = []
    first_proj = cohort[0]
    keep = np.zeros(len(D["projects"]), dtype=bool)
    keep[[D["proj_id"][p] for p in cohort]] = True
    row_proj = D["mut_proj"][D["mut"]]
    rows_in = np.nonzero((row_proj >= 0) & keep[np.where(row_proj >= 0, row_proj, 0)])[0]
    first_rows = np.nonzero(row_proj == D["proj_id"][first_proj])[0]

    def with_change(name, key, fn):
        E = dict(D)
        E[key] = D[key].copy()
        fn(E)
        cases.append((name, E))

    def flip_kill(E):
        i = next(i for i in rows_in if D["unit"][i] == PBT0 and D["killed"][i] == 0)
        E["killed"][i] = 1

    def flip_unit(E):
        i = next(i for i in rows_in if D["unit"][i] == EMPTY)
        E["unit"][i] = PBT0

    def flip_unit_row_kill(E):
        i = next(i for i in rows_in if D["unit"][i] == UNIT and D["killed"][i] == 1)
        E["killed"][i] = 0

    def move_mutation(E):
        m = int(D["mut"][first_rows[0]])
        E["mut_proj"][m] = D["proj_id"][dev[0]]

    def drop_category_flag(E):
        i = next(j for j in rows_in if D["flags"][j] != 0)
        E["flags"][i] = 0

    with_change("label flip: one paper-coded PBT row in the evaluation cohort from not killed to killed", "killed", flip_kill)
    with_change("label flip: one empty unit code in the evaluation cohort to 0", "unit", flip_unit)
    with_change("label flip: one killed unit-test row in the evaluation cohort to not killed", "killed", flip_unit_row_kill)
    with_change(f"membership change: one mutation of {first_proj} moved to a development-slice project", "mut_proj", move_mutation)
    with_change("label flip: category flags cleared on one evaluation-cohort row", "flags", drop_category_flag)
    return cases


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=RUN_DIR)
    ap.add_argument("--dry-run", action="store_true", help="print the record instead of writing it")
    a = ap.parse_args()
    t0 = time.time()
    started = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    out_path = os.path.join(PKG, OUT_REL)
    if not a.dry_run and os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {OUT_REL}")

    protocol_text = open(os.path.join(PKG, "PROTOCOL.md"), encoding="utf-8").read()
    rep_path = os.path.join(PKG, a.run_dir, "extension.json")
    rep = json.load(open(rep_path))
    csv_sha, loc_sha = sha256_file(CSV_PATH), sha256_file(LOC_PATH)
    loc_header, loc_names = load_loc(LOC_PATH)
    by_hash = sorted(loc_names, key=sha256_name)
    dev, cohort = by_hash[:8], by_hash[8:]

    C = Checks()
    D = load_csv(CSV_PATH, loc_names)
    csv_rows = len(D["mut"])
    exp_csv, exp_loc = hash_checks(C, protocol_text, csv_sha, loc_sha, os.path.getsize(CSV_PATH), csv_rows)
    receipt, stdout = run_record_checks(C, csv_sha, loc_sha)
    C.add("split: loc.txt has 40 distinct names with no surrounding spaces",
          len(loc_names) == 40 == len(set(loc_names)) and all(n == n.strip() for n in loc_names))
    C.add("split: first 8 names by SHA-256 equal the development slice in PROTOCOL.md, in order", dev == DEV_SLICE,
          f"recomputed {dev}")
    C.add("split: every CSV mutation id is <index>_<loc.txt name>", not D["bad_mutation_ids"],
          f"{len(D['bad_mutation_ids'])} bad ids")
    C.add("split: every loc.txt project has rows in the CSV", len(set(D["mut_proj"].tolist())) == 40)
    C.add("data: CSV header as expected", D["header"] == HEADER)
    fc = D["field_counts"]
    C.add("data: every data row has 17 fields, or 16 with the unit field absent", set(fc) <= {16, 17},
          f"rows by field count {dict(sorted(fc.items()))}")

    R = Recompute(D, cohort, dev).run()
    compare(rep, R, cohort, dev, loc_names, C)
    C.add("data: run stdout reports the recomputed evaluation rows", f'"rows_read": {R["rows_read"]}' in stdout)
    rep_flags = {e.get("project"): e.get("flag_unit_mismatch_rows") for e in rep["secondary"]["projects"]}
    inferred = [p for p in cohort if R["per_project"][p]["mismatch_candidates"]["flag_unset_on_pbt_row"] == rep_flags.get(p)]
    flagged_unit = sum(R["per_project"][p]["mismatch_candidates"]["flag_set_on_unit_row"] for p in cohort)
    C.add("per project: flag_unit_mismatch_rows equals PBT rows with no category flag (inferred definition)",
          len(inferred) == len(cohort), f"{len(inferred)} of {len(cohort)} projects; unit rows with a category flag: {flagged_unit}")
    status_checks(C, R, rep)

    ctests = []
    for name, bad_rep in corrupt_outputs(rep):
        Cc = compare(bad_rep, R, cohort, dev, loc_names, Checks())
        ctests.append({"name": name, "level": "output", "rejected": bool(Cc.failed()), "failed_checks": Cc.failed()[:6]})
    for name, E in corrupt_inputs(D, cohort, dev):
        Re = Recompute(E, cohort, dev).run()
        Cc = compare(rep, Re, cohort, dev, loc_names, Checks())
        ctests.append({"name": name, "level": "input rows", "rejected": bool(Cc.failed()), "failed_checks": Cc.failed()[:6]})
    raw = open(CSV_PATH, "rb").read()
    lines = raw.split(b"\n")
    lines[1], lines[2] = lines[2], lines[1]
    swapped = hashlib.sha256(b"\n".join(lines)).hexdigest()
    ctests.append({"name": "reorder: two data lines of the CSV swapped", "level": "input file",
                   "rejected": swapped != exp_csv, "failed_checks": ["hash: CSV SHA-256 equals PROTOCOL.md"] if swapped != exp_csv else []})
    loc_raw = bytearray(open(LOC_PATH, "rb").read())
    loc_raw[loc_raw.index(b"barva")] = ord("B")
    changed = hashlib.sha256(bytes(loc_raw)).hexdigest()
    ctests.append({"name": "membership change: one project name in loc.txt altered", "level": "input file",
                   "rejected": changed != exp_loc, "failed_checks": ["hash: loc.txt SHA-256 equals PROTOCOL.md"] if changed != exp_loc else []})

    boot_match = next((c["detail"] for c in C.items if c["name"].startswith("bootstrap: all three")), "no exact reading")
    reading = re.search(r"reading '([^']+)'", boot_match)
    boot_ci = R["boot_readings"][reading.group(1)]["log_r_total"]["ci"] if reading else None
    pp = R["per_project"]
    rep_flags = {e.get("project"): e.get("flag_unit_mismatch_rows") for e in rep["secondary"]["projects"]}
    mm = {k: sum(1 for p in cohort if pp[p]["mismatch_candidates"][k] == rep_flags.get(p))
          for k in pp[cohort[0]]["mismatch_candidates"]}
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "scope": "released-output replay: recomputes the sealed extension output from the released CSV and loc.txt; does not rerun mutation testing",
        "started": started,
        "seconds": round(time.time() - t0, 1),
        "environment": {"python": platform.python_version(), "numpy": np.__version__,
                        "scipy": sys.modules["scipy"].__version__, "csv_parser": "Python csv module"},
        "inputs": {
            CSV_PATH: csv_sha, LOC_PATH: loc_sha,
            f"{a.run_dir}/extension.json": sha256_file(rep_path),
            f"{a.run_dir}/receipt-extension.json.gz": sha256_file(os.path.join(PKG, a.run_dir, "receipt-extension.json.gz")),
            "results/extension-run.json": sha256_file(os.path.join(PKG, "results/extension-run.json")),
            "results/extension-run-supplement.json": sha256_file(os.path.join(PKG, "results/extension-run-supplement.json")),
            "results/freeze.json": sha256_file(os.path.join(PKG, "results/freeze.json")),
            "PROTOCOL.md": sha256_file(os.path.join(PKG, "PROTOCOL.md")),
        },
        "tolerances": {"counts and labels": "exact", "point estimates": f"relative {POINT_REL}",
                       "bootstrap bounds": f"relative {BOOT_REL} when the registered draws are reproduced",
                       "logistic fits": f"relative {FIT_REL}", "Spearman p-values": "relative 1e-7"},
        "passed": not C.failed() and all(t["rejected"] for t in ctests),
        "checks": C.items,
        "corruption_tests": ctests,
        "recomputed": {
            "primary_endpoint": R["points"]["log_r_total"],
            "r_total": math.exp(R["points"]["log_r_total"]),
            "log_r_coding": R["points"]["log_r_coding"], "log_r_strat": R["points"]["log_r_strat"],
            "or_paper_pooled": R["or"]["or_paper_pooled"], "or_full_pooled": R["or"]["or_full_pooled"],
            "or_full_mh": R["or"]["or_full_mh"],
            "bootstrap_reading": boot_match,
            "log_r_total_ci": boot_ci,
            "r_total_ci": [math.exp(v) for v in boot_ci] if boot_ci else None,
            "classification": next((c["detail"] for c in C.items if c["name"] == "classification: log_r_total"), None),
            "rows_read": R["rows_read"], "mutations": R["mutations"], "informative_strata": R["informative_strata"],
            "contributing_projects": R["contributing_projects"], "cells_full": R["cells_full"], "cells_paper": R["cells_paper"],
            "all_40_rows": R["all40"]["rows"], "all_40_paper_cells": R["all40"]["paper"]["cells"],
            "all_40_paper_lr_chi2": R["all40"]["paper"]["lr_chi2"],
            "all_40_logistic_paper": R["all40"]["logit_paper"],
        },
        "not_checked": [
            "flag_unit_mismatch_rows: the definition is not in PROTOCOL.md; the check above uses one inferred from the output. Projects matched (of 32) by each tried definition: " + json.dumps(mm),
            "paper-side values (Table 2, Table 4, Fig. 21 cells) are taken from the output file; this validator does not re-read them from the paper PDF",
            "whether the released CSV matches the raw mutmut outputs (the build script is not in the artifact)",
        ],
    }
    text = json.dumps(record, indent=1, default=float)
    if a.dry_run:
        print(text)
        return 0 if record["passed"] else 1
    with open(out_path, "x", encoding="utf-8") as f:
        f.write(text + "\n")
    print(json.dumps({"passed": record["passed"], "failed_checks": C.failed(),
                      "corruptions_rejected": sum(t["rejected"] for t in ctests), "corruptions": len(ctests),
                      "seconds": record["seconds"]}))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
