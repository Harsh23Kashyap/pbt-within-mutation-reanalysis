"""Write path-free copies of the validation and rerun records into results/public/ for the public tree.

The originals hold absolute paths from the build laptop, so the public release withholds them. A copy changes those
paths and nothing else: the package folder becomes a package-relative path, and the folder that holds projects/ and
cache/ becomes ../.., matching the package's relative path layout. The script exits 1 if any other leaf would differ, if a
local path would remain, or if an existing copy differs from the one it would write. The originals are only read.

Usage: python3 scripts/public_records.py
"""
import hashlib
import json
import os
import re
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ROOT = os.path.dirname(os.path.dirname(PKG))
RECORDS = ["results/extension-validation.json", "results/rerun.json"]
OUT_DIR = "results/public"
# The same pattern the toolkit's privacy scan rejects.
LOCAL_PATH = re.compile(r"/(Users|home)/[A-Za-z0-9._-]+")


def relocate(text):
    text = text.replace(PKG + "/", "").replace(PKG, ".")
    return text.replace(ROOT + "/", "../../").replace(ROOT, "../..")


def copy_tree(node, ptr, changed):
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            new_key = relocate(key)
            if new_key != key:
                changed.add(f"{ptr} (keys)")
            if new_key in out:
                raise ValueError(f"{ptr}: two keys map to {new_key!r}")
            out[new_key] = copy_tree(value, f"{ptr}/{new_key.replace('~', '~0').replace('/', '~1')}", changed)
        return out
    if isinstance(node, list):
        return [copy_tree(value, f"{ptr}/{i}", changed) for i, value in enumerate(node)]
    if isinstance(node, str):
        new = relocate(node)
        if new != node:
            changed.add(ptr)
        return new
    return node


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def main():
    problems, entries, pending = [], [], []
    for rel in RECORDS:
        with open(os.path.join(PKG, rel), "rb") as f:
            raw = f.read()
        changed = set()
        body = json.dumps(copy_tree(json.loads(raw), "", changed), indent=1) + "\n"
        if LOCAL_PATH.search(body):
            problems.append(f"{rel}: a local path remains after relocation")
        dst = os.path.join(OUT_DIR, os.path.basename(rel))
        data = body.encode("utf-8")
        target = os.path.join(PKG, dst)
        if os.path.exists(target):
            with open(target, "rb") as f:
                if f.read() != data:
                    problems.append(f"{dst} exists and differs from the copy this script writes")
        pending.append((target, data))
        entries.append({"source": rel, "source_sha256": sha256_bytes(raw), "copy": dst,
                        "copy_sha256": sha256_bytes(data), "changed": sorted(changed)})
    if problems:
        for p in problems:
            print("FAIL", p)
        return 1
    os.makedirs(os.path.join(PKG, OUT_DIR), exist_ok=True)
    for target, data in pending:
        with open(target, "wb") as f:
            f.write(data)
    record = {
        "written_by": "scripts/public_records.py",
        "rule": "absolute paths only: the package folder becomes a package-relative path and the folder that holds "
                "projects/ and cache/ becomes ../..; every other key and value is unchanged",
        "records": entries,
    }
    with open(os.path.join(PKG, OUT_DIR, "derivation.json"), "w", encoding="utf-8") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    for e in entries:
        print(f"wrote {e['copy']} from {e['source']}: {len(e['changed'])} changed location(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
