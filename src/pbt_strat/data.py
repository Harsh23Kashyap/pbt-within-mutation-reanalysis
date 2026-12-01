"""Loading the released per-mutation CSV, the slice rule, and per-mutation 2 by 2 counts."""
import hashlib

import numpy as np
import pandas as pd

INPUT_SHA256 = "44605add2f4bdad480d175e4055ca50cd551a2566cb04d4a14a5acd7a4bf9cd9"
CATEGORY_COLUMNS = [
    "roundtrip", "partial_roundtrip", "commutative", "const_eq", "const_inclusion", "inclusion",
    "typecheck", "const_bounds", "gen_val_bounds", "exception", "const_neq", "gen_val_neq",
]
DEV_SLICE_SIZE = 8


def project_of(mutation):
    """'12_dc_stat_think' -> 'dc_stat_think'. Project names may contain underscores; the index never does."""
    index, project = mutation.split("_", 1)
    if not index.isdigit():
        raise ValueError(f"unexpected mutation id {mutation!r}")
    return project


def read_project_names(loc_txt_path):
    with open(loc_txt_path, encoding="utf-8") as f:
        lines = f.read().splitlines()[1:]
    return [line.split(",")[0].strip() for line in lines if line.strip()]


def split_projects(names, k=DEV_SLICE_SIZE):
    """Development slice = first k names by SHA-256 hex digest of the exact name; the rest is the evaluation cohort."""
    order = sorted(names, key=lambda n: hashlib.sha256(n.encode("utf-8")).hexdigest())
    return order[:k], order[k:]


def load_rows(csv_path, projects=None, chunksize=400_000):
    """Read the CSV in chunks and keep only rows of the given projects, so other projects' outcomes are never held.

    `unit` holds '1' for unit-test rows and either '0' or an empty value for PBT rows (`pbt_N` functions).
    Full coding: every row that is not '1' is a PBT row. Paper coding (see mutation_strata) drops the empty ones,
    as a statistics package does with a missing predictor value.
    """
    keep = None if projects is None else set(projects)
    parts = []
    for chunk in pd.read_csv(csv_path, chunksize=chunksize, dtype=str, keep_default_na=False):
        chunk["project"] = chunk["mutation"].map(project_of)
        if keep is not None:
            chunk = chunk[chunk["project"].isin(keep)]
        parts.append(chunk)
    rows = pd.concat(parts, ignore_index=True)
    killed = rows["killed?"].str.strip()
    if not killed.isin(["True", "False"]).all():
        raise ValueError("killed? column holds values other than True and False")
    unit = rows["unit"].str.strip()
    quality = {"unit_codes": {k: int(v) for k, v in unit.value_counts().items()},
               "category_values_outside_0_1": {c: int((~rows[c].str.strip().isin(["0", "1"])).sum()) for c in CATEGORY_COLUMNS},
               "coverage_missing": int(pd.to_numeric(rows["coverage_percent"], errors="coerce").isna().sum())}
    if not unit.isin(["0", "1", ""]).all():
        raise ValueError("unit column holds values other than 0, 1 and empty")
    for c in CATEGORY_COLUMNS:
        rows[c] = rows[c].str.strip().eq("1")
    rows["coverage_percent"] = pd.to_numeric(rows["coverage_percent"], errors="coerce")
    rows["killed"] = killed.eq("True")
    rows["unit_code"] = unit
    rows["pbt"] = unit.ne("1")
    rows = rows.drop(columns=["killed?", "unit"])
    rows.attrs["quality"] = quality
    return rows


def coded(rows, coding):
    """Return (rows, pbt flag) for the 'full' coding or the 'paper' coding that drops empty-coded PBT rows."""
    if coding == "full":
        return rows, rows["pbt"]
    if coding == "paper":
        kept = rows[rows["unit_code"].ne("")]
        return kept, kept["unit_code"].eq("0")
    raise ValueError(coding)


def mutation_strata(rows, coding="full"):
    """One row per mutation: a = PBT killed, b = PBT not killed, c = unit killed, d = unit not killed."""
    rows, pbt = coded(rows, coding)
    key = pbt.astype(int) * 2 + rows["killed"].astype(int)
    table = pd.crosstab([rows["project"], rows["mutation"]], key).reindex(columns=[3, 2, 1, 0], fill_value=0)
    table.columns = ["a", "b", "c", "d"]
    return table.reset_index()


def category_strata(rows, category, coding="full"):
    """Like mutation_strata, but the exposed group is rows flagged with one category and the rest is every other row."""
    rows, _ = coded(rows, coding)
    exposed = rows[category].astype(bool)
    key = exposed.astype(int) * 2 + rows["killed"].astype(int)
    table = pd.crosstab([rows["project"], rows["mutation"]], key).reindex(columns=[3, 2, 1, 0], fill_value=0)
    table.columns = ["a", "b", "c", "d"]
    return table.reset_index()


def project_summary(rows):
    """Per-project counts used for Table 2 and for the suite-size mechanism checks."""
    out = []
    for project, g in rows.groupby("project", sort=True):
        by_mut = g.groupby("mutation")
        n_mut = by_mut.ngroups
        unit_found = int(g[~g["pbt"]].groupby("mutation")["killed"].any().sum())
        pbt_found = int(g[g["pbt"]].groupby("mutation")["killed"].any().sum()) if g["pbt"].any() else 0
        total_found = int(by_mut["killed"].any().sum())
        unit_rows, pbt_rows = int((~g["pbt"]).sum()), int(g["pbt"].sum())
        unit_kills, pbt_kills = int(g.loc[~g["pbt"], "killed"].sum()), int(g.loc[g["pbt"], "killed"].sum())
        flagged = g[CATEGORY_COLUMNS].sum(axis=1) > 0
        out.append({
            "project": project, "mutations": n_mut,
            "unit_found": unit_found, "pbt_found": pbt_found, "total_found": total_found,
            "unit_rows": unit_rows, "pbt_rows": pbt_rows, "unit_kill_rows": unit_kills, "pbt_kill_rows": pbt_kills,
            "unit_functions": int(g.loc[~g["pbt"], "function"].nunique()),
            "pbt_functions": int(g.loc[g["pbt"], "function"].nunique()),
            "unit_rows_per_mutation": unit_rows / n_mut, "pbt_rows_per_mutation": pbt_rows / n_mut,
            "unit_kill_rate": unit_kills / unit_rows if unit_rows else float("nan"),
            "pbt_kill_rate": pbt_kills / pbt_rows if pbt_rows else float("nan"),
            "pbt_row_share": pbt_rows / (unit_rows + pbt_rows),
            "flag_unit_mismatch_rows": int((flagged != g["pbt"]).sum()),
            "pbt_rows_code_0": int(g["unit_code"].eq("0").sum()), "pbt_rows_code_empty": int(g["unit_code"].eq("").sum()),
            "kills_code_empty": int(g.loc[g["unit_code"].eq(""), "killed"].sum()),
            "coverage_values": sorted({int(v) for v in g["coverage_percent"].dropna().unique()}),
        })
    return pd.DataFrame(out)


def as_arrays(strata):
    return tuple(strata[c].to_numpy(dtype=np.float64) for c in ("a", "b", "c", "d"))
