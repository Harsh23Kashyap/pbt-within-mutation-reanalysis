"""Compare every field in dist/data.json back to claims.json and the sealed run output. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
# The path-free copy that the public tree carries, so this check also runs in the public repository.
VALIDATION = "results/public/extension-validation.json"


def resolve(doc, ptr):
    for part in ptr.strip("/").split("/"):
        doc = doc[int(part)] if isinstance(doc, list) else doc[part]
    return float(doc)


def shown(x, decimals):
    return f"{x:,.{decimals}f}" if decimals else f"{round(x):,}"


def main():
    with open(DIST) as f:
        data = json.load(f)
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = {c["id"]: c for c in json.load(f)["claims"]}
    with open(os.path.join(PKG, data["run"])) as f:
        run = json.load(f)
    with open(os.path.join(PKG, VALIDATION)) as f:
        checks = json.load(f)["checks"]
    problems = []

    def check(where, value, ptr, decimals, factor=1.0, claim=None):
        got = shown(resolve(run, ptr) * factor, decimals)
        if got != value:
            problems.append(f"{where}: shows {value}, results give {got}")
        if claim and value not in claims[claim]["display_values"]:
            problems.append(f"{where}: {value} is not a display value of {claim}")

    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
            continue
        for key in ("text", "label", "display_values", "evidence"):
            if src[key] != c[key]:
                problems.append(f"claim {c['id']} {key} differs from claims.json")
        for ref, view in zip(src["evidence"], c.get("evidence_view", [])):
            path, _, ptr = ref.partition("#")
            want = ref
            if path == VALIDATION and ptr.startswith("/checks/"):
                want = f'{path}, check "{checks[int(ptr.split("/")[-1])]["name"]}"'
            if view != want:
                problems.append(f"claim {c['id']} evidence view {view!r} differs from {want!r}")
        if len(c.get("evidence_view", [])) != len(src["evidence"]):
            problems.append(f"claim {c['id']} evidence view has the wrong length")
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim ids differ from claims.json")

    ids = set()
    for c in data["cases"]:
        ids.add(c["id"])
        check(f"case {c['id']}", c["value"], c["at"], c["decimals"], claim=c["claim"])
        if "same_at" in c:
            check(f"case {c['id']} other coding", c["value"], c["same_at"], c["decimals"])
        for i, v in enumerate(c.get("ci", [])):
            check(f"case {c['id']} bound {i}", v, f"{c['ci_at']}/{i}", c["ci_decimals"][i], claim=c["claim"])
    for r in data["relations"]:
        if not set(r["pair"]) <= ids or any(k not in claims for k in r["claims"]):
            problems.append(f"relation {r['pair']} names an unknown case or claim")
    d = data["descent"]
    if d["from"] not in ids or d["to"] not in ids:
        problems.append("descent names an unknown case")
    for leg in d["legs"] + [d["total"]]:
        check(f"descent {leg['name']}", leg["value"], leg["at"], leg["decimals"], claim=leg["claim"])
        for i, v in enumerate(leg["ci"]):
            check(f"descent {leg['name']} bound {i}", v, f"{leg['ci_at']}/{i}", leg["ci_decimals"][i], claim=leg["claim"])
    for ref in data["references"]:
        check(f"reference {ref['name']}", ref["value"], ref["at"], ref["decimals"], ref["factor"], ref["claim"])
    for row in data["fig21"]["rows"]:
        check(f"fig21 {row['name']} caught", row["caught"], row["caught_at"], 0, claim=data["fig21"]["claim"])
        check(f"fig21 {row['name']} not caught", row["not_caught"], row["not_caught_at"], 0, claim=data["fig21"]["claim"])

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected fields")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
