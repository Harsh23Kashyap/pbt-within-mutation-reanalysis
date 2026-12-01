"""Write public/data.json from validated results only. Fails if a validation did not pass, its input hash changed,
or a path-free public copy in results/public/ no longer matches the record it was made from.

Every value is the exact display string of a claim in claims.json, and the build asserts that the number at the
claim's results pointer rounds to that string, so the page cannot show a number that the results do not hold.
"""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/extension/run-20261201T105606/extension.json"
# The claims cite the copy that the public tree carries; scripts/public_records.py writes it and derivation.json.
VALIDATION = "results/public/extension-validation.json"
DERIVATION = "results/public/derivation.json"

# One entry per computed setting. "value" and "ci" are claim display strings; "at" points into the sealed run output.
CASES = [
    {"id": "all40-paper-coverage", "cohort": "All 40 projects", "coding": "empty rows dropped (paper coding)",
     "comparison": "coverage-adjusted logistic model", "value": "51.91", "claim": "C1",
     "at": "/secondary/all_40_projects/logistic_with_coverage_paper_coding/pbt_or_0_1_coding", "decimals": 2},
    {"id": "all40-paper-pooled", "cohort": "All 40 projects", "coding": "empty rows dropped (paper coding)",
     "comparison": "pooled over all mutations", "value": "51.20", "claim": "C9",
     "at": "/secondary/all_40_projects/codings/paper/pooled_or", "decimals": 2},
    {"id": "all40-full-pooled", "cohort": "All 40 projects", "coding": "empty rows kept",
     "comparison": "pooled over all mutations", "value": "13.59", "claim": "C9",
     "at": "/secondary/all_40_projects/codings/full/pooled_or", "decimals": 2},
    {"id": "all40-within", "cohort": "All 40 projects", "coding": "either coding",
     "comparison": "within each mutation", "value": "1.05", "claim": "C9",
     "at": "/secondary/all_40_projects/codings/full/mh_or_by_mutation", "decimals": 2,
     "same_at": "/secondary/all_40_projects/codings/paper/mh_or_by_mutation"},
    {"id": "held32-paper-pooled", "cohort": "32 held-out projects", "coding": "empty rows dropped (paper coding)",
     "comparison": "pooled over all mutations", "value": "47.7", "claim": "C4",
     "at": "/primary/odds_ratios/or_paper_pooled/point", "decimals": 1},
    {"id": "held32-paper-coverage", "cohort": "32 held-out projects", "coding": "empty rows dropped (paper coding)",
     "comparison": "coverage-adjusted logistic model", "value": "44.2", "claim": "C10",
     "at": "/secondary/logistic_with_coverage_paper_coding/pbt_or_0_1_coding", "decimals": 1},
    {"id": "held32-full-coverage", "cohort": "32 held-out projects", "coding": "empty rows kept",
     "comparison": "coverage-adjusted logistic model", "value": "10.4", "claim": "C10",
     "at": "/secondary/logistic_with_coverage_full_coding/pbt_or_0_1_coding", "decimals": 1},
    {"id": "held32-full-within", "cohort": "32 held-out projects", "coding": "empty rows kept",
     "comparison": "within each mutation", "value": "1.06", "claim": "C5",
     "at": "/primary/odds_ratios/or_full_mh/point", "decimals": 2,
     "ci": ["0.31", "6.81"], "ci_at": "/primary/odds_ratios/or_full_mh/cluster_ci", "ci_decimals": [2, 2]},
]

# Pairs that a claim relates directly. Any other pair is shown side by side without a ratio.
RELATIONS = [
    {"pair": ["held32-paper-pooled", "held32-full-within"], "claims": ["C6", "C7"]},
    {"pair": ["all40-paper-pooled", "all40-full-pooled"], "claims": ["C9"]},
    {"pair": ["all40-paper-pooled", "all40-within"], "claims": ["C9"]},
    {"pair": ["all40-full-pooled", "all40-within"], "claims": ["C9"]},
    {"pair": ["held32-paper-coverage", "held32-full-coverage"], "claims": ["C10"]},
    {"pair": ["all40-paper-coverage", "held32-full-within"], "claims": ["C8"]},
]

# The two legs of the descent from the pooled value to the within-mutation value, and their product.
DESCENT = {
    "from": "held32-paper-pooled", "to": "held32-full-within",
    "legs": [
        {"name": "Keep the 12,952 PBT rows with an empty unit value", "value": "3.21", "ci": ["2.07", "4.90"], "claim": "C7",
         "at": "/primary/ratios/log_r_coding/ratio", "ci_at": "/primary/ratios/log_r_coding/ratio_ci", "decimals": 2, "ci_decimals": [2, 2]},
        {"name": "Compare each PBT with unit tests on the same mutation", "value": "14.0", "ci": ["2.27", "34.7"], "claim": "C7",
         "at": "/primary/ratios/log_r_strat/ratio", "ci_at": "/primary/ratios/log_r_strat/ratio_ci", "decimals": 1, "ci_decimals": [2, 1]},
    ],
    "total": {"name": "R_total", "value": "45.0", "ci": ["6.37", "121.4"], "claim": "C6",
              "at": "/primary/ratios/log_r_total/ratio", "ci_at": "/primary/ratios/log_r_total/ratio_ci", "decimals": 1, "ci_decimals": [2, 1]},
}

# Reference marks on the rule: the paper's coverage-adjusted value and half of it.
REFERENCES = [
    {"name": "Paper, coverage-adjusted, all 40 projects", "value": "51.91", "claim": "C8",
     "at": "/secondary/all_40_projects/logistic_with_coverage_paper_coding/pbt_or_0_1_coding", "factor": 1, "decimals": 2},
    {"name": "Half of the paper's value", "value": "25.96", "claim": "C8",
     "at": "/secondary/all_40_projects/logistic_with_coverage_paper_coding/pbt_or_0_1_coding", "factor": 0.5, "decimals": 2},
]

FIG21 = {
    "claim": "C2",
    "rows": [
        {"name": "Property-based tests", "caught": "892", "not_caught": "7,103",
         "caught_at": "/secondary/all_40_projects/fig21/pbt_caught", "not_caught_at": "/secondary/all_40_projects/fig21/pbt_not_caught"},
        {"name": "Unit tests", "caught": "4,671", "not_caught": "1,904,239",
         "caught_at": "/secondary/all_40_projects/fig21/unit_caught", "not_caught_at": "/secondary/all_40_projects/fig21/unit_not_caught"},
    ],
}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def pointer(doc, ptr):
    for part in ptr.strip("/").split("/"):
        doc = doc[int(part)] if isinstance(doc, list) else doc[part]
    return doc


def fmt(x, decimals):
    return f"{x:,.{decimals}f}" if decimals else f"{round(x):,}"


def expect(run, ptr, shown, decimals, factor=1):
    got = fmt(float(pointer(run, ptr)) * factor, decimals)
    assert got == shown, f"{ptr}: results give {got}, page would show {shown}"


def evidence_view(ref, checks):
    """Validator checks are cited by list position; the page names the check instead of showing the position."""
    path, _, ptr = ref.partition("#")
    if path == VALIDATION and ptr.startswith("/checks/"):
        return f'{path}, check "{checks[int(ptr.rsplit("/", 1)[1])]["name"]}"'
    return ref


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        with open(os.path.join(PKG, "results", name)) as f:
            rec = json.load(f)
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    with open(os.path.join(PKG, DERIVATION)) as f:
        derivation = json.load(f)["records"]
    for d in derivation:
        assert sha256(os.path.join(PKG, d["source"])) == d["source_sha256"], f"{d['source']} changed after its public copy"
        assert sha256(os.path.join(PKG, d["copy"])) == d["copy_sha256"], f"{d['copy']} differs from derivation.json"
    assert VALIDATION in {d["copy"] for d in derivation}, f"{VALIDATION} is not a recorded copy"
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = json.load(f)["claims"]
    by_id = {c["id"]: c for c in claims}
    with open(os.path.join(PKG, RUN)) as f:
        run = json.load(f)

    def backed(cid, *values):
        for v in values:
            assert v in by_id[cid]["display_values"], f"{v} is not a display value of {cid}"

    for c in CASES:
        backed(c["claim"], c["value"], *c.get("ci", []))
        expect(run, c["at"], c["value"], c["decimals"])
        if "same_at" in c:
            expect(run, c["same_at"], c["value"], c["decimals"])
        for i, v in enumerate(c.get("ci", [])):
            expect(run, f"{c['ci_at']}/{i}", v, c["ci_decimals"][i])
    ids = {c["id"] for c in CASES}
    for r in RELATIONS:
        assert set(r["pair"]) <= ids and all(k in by_id for k in r["claims"]), r
    for leg in DESCENT["legs"] + [DESCENT["total"]]:
        backed(leg["claim"], leg["value"], *leg["ci"])
        expect(run, leg["at"], leg["value"], leg["decimals"])
        for i, v in enumerate(leg["ci"]):
            expect(run, f"{leg['ci_at']}/{i}", v, leg["ci_decimals"][i])
    for ref in REFERENCES:
        backed(ref["claim"], ref["value"])
        expect(run, ref["at"], ref["value"], ref["decimals"], ref["factor"])
    for row in FIG21["rows"]:
        backed(FIG21["claim"], row["caught"], row["not_caught"])
        expect(run, row["caught_at"], row["caught"], 0)
        expect(run, row["not_caught_at"], row["not_caught"], 0)

    with open(os.path.join(PKG, VALIDATION)) as f:
        checks = json.load(f)["checks"]
    data = {
        "schema": 1, "package_version": "1.0.0", "run": RUN,
        "claims": [{**{k: c[k] for k in ("id", "text", "label", "display_values", "evidence")},
                    "evidence_view": [evidence_view(e, checks) for e in c["evidence"]]} for c in claims],
        "cases": CASES, "relations": RELATIONS, "descent": DESCENT, "references": REFERENCES, "fig21": FIG21,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
