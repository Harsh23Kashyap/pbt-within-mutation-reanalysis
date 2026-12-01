"""Analysis entry points. `baseline` reads only the development slice; `extension` reads the evaluation cohort.

Usage: python -m pbt_strat.cli {baseline,extension} --csv PATH --loc PATH --out PATH
Writes one JSON file that must not exist yet.
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np
from scipy import stats

from . import data, estimators as est, reported

N_BOOT = 2000
SEED = 20261201
TARGET_R = 2.0
TIE_LOW, TIE_HIGH = 0.8, 1.25
MIN_INFORMATIVE_STRATA = 100
MIN_CONTRIBUTING_PROJECTS = 10
MAX_DEGENERATE_FRACTION = 0.05
RESOLUTION_HALF_WIDTH = math.log(TARGET_R) - math.log(TIE_HIGH)


def clean(obj):
    """JSON cannot hold NaN or infinity; write them as strings so nothing is silently dropped."""
    if isinstance(obj, dict):
        return {str(k): clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        x = float(obj)
        return x if math.isfinite(x) else str(x)
    if isinstance(obj, np.bool_):
        return bool(obj)
    return obj


def classify(log_r, lo, hi, floors_ok, degenerate_fraction):
    """Pre-registered decision order: floors, tie, supported, present below target, reverse, inconclusive."""
    if not floors_ok or degenerate_fraction > MAX_DEGENERATE_FRACTION:
        return "inconclusive: floor not met"
    if not (math.isfinite(lo) and math.isfinite(hi)):
        return "inconclusive: interval not finite"
    if lo >= math.log(TIE_LOW) and hi <= math.log(TIE_HIGH):
        return "tie: pooled and within-mutation odds ratios agree within 0.8 to 1.25"
    if lo > 0 and log_r >= math.log(TARGET_R):
        return "inflation supported: pooled odds ratio at least twice the within-mutation odds ratio"
    if lo > 0:
        return "inflation present but below the target of 2"
    if hi < 0:
        return "reverse: within-mutation odds ratio larger than pooled"
    return "inconclusive"


RATIOS = ("log_r_total", "log_r_coding", "log_r_strat")


def endpoint(rows, label):
    """Primary: log R_total = log OR_pooled(paper coding) - log OR_MH by mutation(full coding), cluster bootstrap over projects."""
    full, paper = data.mutation_strata(rows, "full"), data.mutation_strata(rows, "paper")
    a, b, c, d = data.as_arrays(full)
    info = est.informative_strata(a, b, c, d)
    table = est.per_cluster_table(full, paper)
    contributing = table[(table["mh_num"] + table["mh_den"]) > 0]
    point = {k: float(v[0]) for k, v in est.estimands(table.sum().to_numpy()).items()}
    draws = est.estimands(est.bootstrap_table(table, N_BOOT, SEED))
    floors_ok = int(info.sum()) >= MIN_INFORMATIVE_STRATA and len(contributing) >= MIN_CONTRIBUTING_PROJECTS
    ratios = {}
    for name in RATIOS:
        lo, hi = est.percentile_ci(draws[name])
        degenerate = float(np.mean(~np.isfinite(draws[name])))
        ratios[name] = {"point": point[name], "ratio": math.exp(point[name]) if math.isfinite(point[name]) else math.nan,
                        "ci": (lo, hi), "ratio_ci": (math.exp(lo), math.exp(hi)) if math.isfinite(lo) else (math.nan, math.nan),
                        "degenerate_fraction": degenerate, "outcome": classify(point[name], lo, hi, floors_ok, degenerate)}
    ors = {}
    for name in ("or_paper_pooled", "or_full_pooled", "or_full_mh"):
        with np.errstate(divide="ignore", invalid="ignore"):
            lo, hi = est.percentile_ci(np.log(draws[name]))
        ors[name] = {"point": point[name], "cluster_ci": (math.exp(lo), math.exp(hi)) if math.isfinite(lo) else (math.nan, math.nan)}
    mh_lo = ors["or_full_mh"]["cluster_ci"][0]
    mh_hi = ors["or_full_mh"]["cluster_ci"][1]
    P = paper[["a", "b", "c", "d"]].sum()
    return {
        "label": label, "projects": int(table.shape[0]), "mutations": int(len(full)),
        "informative_strata": int(info.sum()), "contributing_projects": int(len(contributing)), "floors_ok": floors_ok,
        "cells_full": {k: float(v) for k, v in zip(("pbt_killed", "pbt_not_killed", "unit_killed", "unit_not_killed"), (a.sum(), b.sum(), c.sum(), d.sum()))},
        "cells_paper": {k: float(P[c_]) for k, c_ in zip(("pbt_killed", "pbt_not_killed", "unit_killed", "unit_not_killed"), "abcd")},
        "paper_pooled_or_woolf_ci_rows_independent": est.woolf_ci(*(float(P[c_]) for c_ in "abcd")),
        "odds_ratios": ors, "ratios": ratios,
        "outcome": ratios["log_r_total"]["outcome"],
        "ordering_within_mutation": "PBT higher" if mh_lo > 1 else ("unit higher" if mh_hi < 1 else "not resolved"),
        "bootstrap": {"n": N_BOOT, "seed": SEED},
    }


def table2_comparison(summary):
    rows, exact, within = [], 0, 0
    for r in summary.to_dict("records"):
        rep = reported.TABLE2[r["project"]]
        cells = {"unit_found": (r["unit_found"], rep[2]), "pbt_found": (r["pbt_found"], rep[3]), "total_found": (r["total_found"], rep[4])}
        for ours, paper in cells.values():
            exact += ours == paper
            within += abs(ours - paper) <= 1
        total_functions = r["unit_functions"] + r["pbt_functions"]
        rows.append({
            "project": r["project"], "mutations": r["mutations"],
            **{k: {"ours": v[0], "paper": v[1]} for k, v in cells.items()},
            "test_functions": {"ours_unit": r["unit_functions"], "ours_pbt": r["pbt_functions"], "paper_total_tests": rep[0],
                               "ours_pbt_percent": 100.0 * r["pbt_functions"] / total_functions if total_functions else math.nan,
                               "paper_pbt_percent": rep[1]},
            "rows_per_mutation": {"unit": r["unit_rows_per_mutation"], "pbt": r["pbt_rows_per_mutation"]},
            "flag_unit_mismatch_rows": r["flag_unit_mismatch_rows"], "coverage_values": r["coverage_values"],
        })
    return {"projects": rows, "cells": 3 * len(rows), "exact": exact, "within_1": within}


def arithmetic_check():
    f = reported.FIG21
    chi2 = est.lr_chi2_2x2(f["pbt_caught"], f["pbt_not_caught"], f["unit_caught"], f["unit_not_caught"])
    unit_or = (f["unit_caught"] * f["pbt_not_caught"]) / (f["unit_not_caught"] * f["pbt_caught"])
    n = sum(f.values())
    eq = reported.COVERAGE_EQUATION
    return {
        "n_from_fig21": n, "n_reported": reported.N_REPORTED,
        "lr_chi2_from_fig21": chi2, "lr_chi2_reported": reported.CHI2_UNIT_VS_PBT,
        "lr_chi2_relative_difference": abs(chi2 - reported.CHI2_UNIT_VS_PBT) / reported.CHI2_UNIT_VS_PBT,
        "unit_or_from_fig21": unit_or, "unit_or_reported": reported.UNIT_OR, "unit_or_rounds_to_reported": round(unit_or, 3) == reported.UNIT_OR,
        "pbt_or_from_fig21": 1 / unit_or,
        "coverage_equation_or_if_p_coded_0_1": math.exp(eq["pbt"]),
        "coverage_equation_or_if_p_coded_minus1_plus1": math.exp(2 * eq["pbt"]),
        "pbt_or_with_coverage_reported": reported.PBT_OR_WITH_COVERAGE,
    }


def discriminating_power(rows, cohort_projects, informative_cohort_projects):
    """Synthetic cohorts: draw the evaluation cohort's number of projects with replacement from the slice."""
    table = est.per_cluster_table(data.mutation_strata(rows, "full"), data.mutation_strata(rows, "paper"))
    out = {"resolution_half_width_required": RESOLUTION_HALF_WIDTH}
    for name, size in (("all_cohort_projects", cohort_projects), ("informative_cohort_projects", informative_cohort_projects)):
        draws = est.estimands(est.bootstrap_table(table, N_BOOT, SEED + 1, size=size))
        entry = {"size": size}
        for r in RATIOS:
            lo, hi = est.percentile_ci(draws[r])
            entry[r] = {"interval": (lo, hi), "half_width": (hi - lo) / 2, "degenerate_fraction": float(np.mean(~np.isfinite(draws[r])))}
        with np.errstate(divide="ignore", invalid="ignore"):
            plo, phi = est.percentile_ci(np.log(draws["or_paper_pooled"]))
            mlo, mhi = est.percentile_ci(np.log(draws["or_full_mh"]))
        entry["log_or_paper_pooled_interval"] = (plo, phi)
        entry["log_or_full_mh_interval"] = (mlo, mhi)
        entry["shows_paper_ordering"] = plo > 0
        entry["resolves_primary"] = entry["log_r_total"]["half_width"] <= RESOLUTION_HALF_WIDTH
        out[name] = entry
    return out


def run_baseline(args):
    names = data.read_project_names(args.loc)
    dev, evaluation = data.split_projects(names)
    t0 = time.time()
    rows = data.load_rows(args.csv, dev)
    t_load = time.time() - t0
    summary = data.project_summary(rows)
    informative_eval = sum(1 for p in evaluation if reported.TABLE2[p][3] > 0)
    table2 = table2_comparison(summary)
    result = {
        "stage": "baseline (development slice, before the seal)",
        "dev_slice": dev, "evaluation_cohort_size": len(evaluation),
        "rows_read": int(len(rows)), "seconds_to_load": t_load,
        "table2": table2,
        "table2_within_tolerance": table2["within_1"] == table2["cells"] and table2["exact"] >= table2["cells"] - 2,
        "arithmetic_check": arithmetic_check(),
        "data_quality": rows.attrs["quality"],
        "dev_endpoint": endpoint(rows, "development slice"),
        "discriminating_power": discriminating_power(rows, len(evaluation), informative_eval),
        "projects": summary.to_dict("records"),
    }
    return result


def logistic_with_coverage(rows):
    import statsmodels.api as sm
    X = np.column_stack([np.ones(len(rows)), rows["pbt"].to_numpy(dtype=float), rows["coverage_percent"].astype(float).to_numpy()])
    fit = sm.Logit(rows["killed"].to_numpy(dtype=float), X).fit(disp=0, maxiter=100)
    null = sm.Logit(rows["killed"].to_numpy(dtype=float), X[:, :1]).fit(disp=0, maxiter=100)
    return {"n": int(len(rows)), "coef": fit.params.tolist(), "pbt_or_0_1_coding": float(math.exp(fit.params[1])),
            "lr_chi2_df2": float(2 * (fit.llf - null.llf)), "converged": bool(fit.mle_retvals.get("converged", False))}


def category_table(rows):
    out = {}
    for cat in data.CATEGORY_COLUMNS:
        entry = {}
        for coding in ("full", "paper"):
            st = data.category_strata(rows, cat, coding)
            a, b, c, d = data.as_arrays(st)
            entry[f"pooled_or_{coding}"] = est.pooled_or(a, b, c, d)
            entry[f"mh_or_by_mutation_{coding}"] = est.mh_or(a, b, c, d)
        flagged = rows[rows[cat]]
        entry.update({"flagged_rows": int(len(flagged)), "flagged_kills": int(flagged["killed"].sum()),
                      "projects_with_flagged_kill": int(flagged.loc[flagged["killed"], "project"].nunique()),
                      "table4_or": reported.TABLE4_OR[cat]})
        out[cat] = entry
    return out


def mechanism(summary):
    s = summary[summary["unit_rows"] > 0]
    size = np.log(s["unit_rows_per_mutation"].to_numpy())
    r1 = stats.spearmanr(size, s["unit_kill_rate"].to_numpy())
    r2 = stats.spearmanr(size, s["pbt_row_share"].to_numpy())
    return {"projects": int(len(s)),
            "spearman_suite_size_vs_unit_kill_rate": {"rho": float(r1.statistic), "p": float(r1.pvalue)},
            "spearman_suite_size_vs_pbt_row_share": {"rho": float(r2.statistic), "p": float(r2.pvalue)},
            "dilution_pattern": bool(r1.statistic < 0 and r1.pvalue < 0.05 and r2.statistic < 0 and r2.pvalue < 0.05)}


def per_project_signs(strata):
    sums = est.per_cluster_sums(strata)
    info = sums[(sums["mh_num"] + sums["mh_den"]) > 0]
    logs = {p: est.haldane_log_or(r.a, r.b, r.c, r.d) for p, r in info.iterrows()}
    pos = sum(v > 0 for v in logs.values())
    test = stats.binomtest(pos, len(logs), 0.5) if logs else None
    return {"projects": len(logs), "positive": pos, "sign_test_p": test.pvalue if test else math.nan, "haldane_log_or": logs}


def leave_one_out(rows):
    table = est.per_cluster_table(data.mutation_strata(rows, "full"), data.mutation_strata(rows, "paper"))
    base = float(est.estimands(table.sum().to_numpy())["log_r_total"][0])
    deltas = {p: float(est.estimands(table.drop(index=p).sum().to_numpy())["log_r_total"][0]) - base for p in table.index}
    finite = {k: v for k, v in deltas.items() if math.isfinite(v)}
    worst = max(finite, key=lambda k: abs(finite[k])) if finite else None
    return {"max_abs_delta_log_r_total": abs(finite[worst]) if worst else math.nan, "project": worst, "deltas": deltas}


def run_extension(args):
    names = data.read_project_names(args.loc)
    dev, evaluation = data.split_projects(names)
    rows = data.load_rows(args.csv, evaluation)
    summary = data.project_summary(rows)
    full = data.mutation_strata(rows, "full")
    sums = est.per_cluster_sums(full)
    result = {
        "stage": "extension (evaluation cohort, sealed)", "evaluation_cohort": evaluation, "rows_read": int(len(rows)),
        "data_quality": rows.attrs["quality"],
        "primary": endpoint(rows, "evaluation cohort"),
        "secondary": {
            "mh_or_by_project_full": est.mh_or(sums["a"], sums["b"], sums["c"], sums["d"]),
            "mechanism": mechanism(summary),
            "per_project_signs_full": per_project_signs(full),
            "leave_one_project_out": leave_one_out(rows),
            "categories": category_table(rows),
            "logistic_with_coverage_paper_coding": logistic_with_coverage(data.coded(rows, "paper")[0]),
            "logistic_with_coverage_full_coding": logistic_with_coverage(rows),
            "table2_evaluation": table2_comparison(summary),
            "projects": summary.to_dict("records"),
        },
    }
    del rows
    every = data.load_rows(args.csv, None)
    cells = {}
    for coding in ("full", "paper"):
        a, b, c, d = data.as_arrays(data.mutation_strata(every, coding))
        cells[coding] = {"rows": int(a.sum() + b.sum() + c.sum() + d.sum()), "pbt_killed": float(a.sum()), "pbt_not_killed": float(b.sum()),
                         "unit_killed": float(c.sum()), "unit_not_killed": float(d.sum()), "pooled_or": est.pooled_or(a, b, c, d),
                         "mh_or_by_mutation": est.mh_or(a, b, c, d), "lr_chi2": est.lr_chi2_2x2(a.sum(), b.sum(), c.sum(), d.sum())}
    result["secondary"]["all_40_projects"] = {
        "note": "includes the development slice; reconciles the released CSV with N, Fig. 21 and Table 4",
        "rows": int(len(every)), "n_reported": reported.N_REPORTED, "fig21": reported.FIG21, "data_quality": every.attrs["quality"],
        "codings": cells,
        "paper_coding_matches_fig21": cells["paper"]["pbt_killed"] == reported.FIG21["pbt_caught"]
            and cells["paper"]["pbt_not_killed"] == reported.FIG21["pbt_not_caught"]
            and cells["paper"]["unit_killed"] == reported.FIG21["unit_caught"]
            and cells["paper"]["unit_not_killed"] == reported.FIG21["unit_not_caught"],
        "logistic_with_coverage_paper_coding": logistic_with_coverage(data.coded(every, "paper")[0]),
        "categories": category_table(every),
    }
    return result


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["baseline", "extension"])
    p.add_argument("--csv", required=True)
    p.add_argument("--loc", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args(argv)
    if os.path.exists(args.out):
        raise SystemExit(f"refusing to overwrite {args.out}")
    result = run_baseline(args) if args.stage == "baseline" else run_extension(args)
    with open(args.out, "x", encoding="utf-8") as f:
        json.dump(clean(result), f, indent=1)
        f.write("\n")
    print(json.dumps(clean({k: result[k] for k in result if k in ("stage", "rows_read")})))
    return 0


if __name__ == "__main__":
    sys.exit(main())
