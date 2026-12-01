"""Check a setting-comparison export from the site against the package.

Usage: python3 website/tools/check_export.py <export.json>   (run from the package root or anywhere)

Accepts the file only if its data hash matches the built data.json, both settings exist with the same fields,
every value is a display value of its claim, the number at each evidence pointer rounds to the value shown,
the claim ids are exactly the ones the record uses, and the relation claims are the ones the site pairs.
"""
import hashlib
import json
import os
import sys

WEB = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(WEB)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def resolve(doc, ptr):
    for part in ptr.strip("/").split("/"):
        doc = doc[int(part)] if isinstance(doc, list) else doc[part]
    return float(doc)


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    rec = load(argv[1])
    data_path = os.path.join(WEB, "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(WEB, "public", "data.json")
    data = load(data_path)
    claims = {c["id"]: c for c in load(os.path.join(PKG, "claims.json"))["claims"]}
    cases = {c["id"]: c for c in data["cases"]}
    problems = []

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key, want in (("schema", 1), ("kind", "setting comparison"), ("package_version", data["package_version"]), ("data_sha256", data["data_sha256"])):
        if rec.get(key) != want:
            problems.append(f"{key} is {rec.get(key)!r}, expected {want!r}")

    used = set()
    for side in ("selected", "compared"):
        entry = rec.get(side) or {}
        case = cases.get(entry.get("case"))
        if not case:
            problems.append(f"{side}: unknown case {entry.get('case')!r}")
            continue
        setting = f"{case['cohort']}, {case['comparison']}, {case['coding']}"
        expected = {"setting": setting, "value": case["value"], "ci": case.get("ci"), "claim": case["claim"], "evidence": f"{data['run']}#{case['at']}"}
        for key, want in expected.items():
            if entry.get(key) != want:
                problems.append(f"{side}: {key} is {entry.get(key)!r}, expected {want!r}")
        claim = claims.get(entry.get("claim"))
        if not claim:
            problems.append(f"{side}: claim {entry.get('claim')!r} not in claims.json")
            continue
        used.add(claim["id"])
        for v in [entry.get("value")] + list(entry.get("ci") or []):
            if v not in claim["display_values"]:
                problems.append(f"{side}: {v!r} is not a display value of {claim['id']}")
        run_file, _, ptr = str(entry.get("evidence", "")).partition("#")
        try:
            got = resolve(load(os.path.join(PKG, run_file)), ptr)
        except (OSError, KeyError, IndexError, ValueError) as exc:
            problems.append(f"{side}: evidence {entry.get('evidence')!r} does not resolve ({exc})")
            continue
        decimals = len(case["value"].split(".")[1]) if "." in case["value"] else 0
        if f"{got:,.{decimals}f}" != case["value"]:
            problems.append(f"{side}: evidence gives {got}, which does not round to {case['value']}")

    pair = {(rec.get("selected") or {}).get("case"), (rec.get("compared") or {}).get("case")}
    want_rel = []
    if len(pair) == 2:
        for r in data["relations"]:
            if set(r["pair"]) == pair:
                want_rel = r["claims"]
    if rec.get("relation_claims") != want_rel:
        problems.append(f"relation_claims is {rec.get('relation_claims')!r}, expected {want_rel!r}")
    used |= set(want_rel)
    if rec.get("claim_ids") != sorted(used):
        problems.append(f"claim_ids is {rec.get('claim_ids')!r}, expected {sorted(used)!r}")

    for p in problems:
        print("FAIL", p)
    if problems:
        print("export check FAIL")
        return 1
    print("export ok:", rec["selected"]["case"], "against", rec["compared"]["case"], "claims", ", ".join(rec["claim_ids"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
