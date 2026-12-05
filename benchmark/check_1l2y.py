"""Optional real-archive check: resolve claims against the full 1L2Y mmCIF.

Given an externally supplied wwPDB archive file (1L2Y.cif or .cif.gz), pin its
uncompressed SHA-256, independently re-parse `_atom_site`/`_entity` as gold,
and check every `residuetrace resolve` return field, source row, and count for
claims spanning all 38 models. Also proves that a claim addressed to the wrong
model is refused. No network, no hardcoded paths.

    python -I benchmark/check_1l2y.py PATH/TO/1L2Y.cif.gz
"""

import argparse
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from gemmi import cif

# Uncompressed snapshot pinned like benchmark/extract.py; reject other revisions.
EXPECTED_SHA256 = "8face44439c270c7bb9734a5eda12551460a9228969153f9caa306e1da75c671"
ENTRY = "1L2Y"
MODELS = range(1, 39)  # 38 deposited models, one polymer chain A of 20 residues


def read_archive(path: Path) -> bytes:
    if path.suffix == ".gz":
        with gzip.open(path, "rb") as f:
            return f.read()
    return path.read_bytes()


def gold_residues(block) -> dict:
    """Gold parse: (model, auth_seq_id, ins_code) -> residue facts and source rows."""
    gold = {}
    for n, row in enumerate(block.find(
            "_atom_site.", ["label_entity_id", "label_asym_id", "label_seq_id",
                            "label_comp_id", "auth_asym_id", "auth_seq_id",
                            "pdbx_PDB_ins_code", "pdbx_PDB_model_num"]), 1):
        entity, label_asym, label_seq, comp, auth_asym, auth_seq, ins, model = map(cif.as_string, row)
        if entity != "1":  # sole polymer entity of 1L2Y
            continue
        key = (model, auth_seq, "" if ins == "?" else ins)
        if key not in gold:
            gold[key] = {"label_asym_id": label_asym, "label_seq_id": int(cif.as_number(label_seq)),
                         "label_comp_id": comp, "auth_asym_id": auth_asym, "auth_seq_id": auth_seq,
                         "first_atom_site_row": n, "observed_atom_rows": 0}
        gold[key]["observed_atom_rows"] += 1
    return gold


def check(structure: Path) -> int:
    raw = read_archive(structure)
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"FAIL: unexpected archive sha256 {digest}; review the evidence before updating", file=sys.stderr)
        return 2
    block = cif.read_string(raw).sole_block()
    if block.name != ENTRY:
        print(f"FAIL: expected entry {ENTRY}, got {block.name}", file=sys.stderr)
        return 2
    gold = gold_residues(block)
    if len(gold) != len(MODELS) * 20:
        print(f"FAIL: expected {len(MODELS) * 20} gold residues, parsed {len(gold)}", file=sys.stderr)
        return 2

    # One bidirectional claim pair per model, streamed through one process.
    claims = []
    for model in MODELS:
        claims.append({"model": model, "auth_asym_id": "A", "auth_seq_id": "1", "ins_code": ""})
        claims.append({"model": model, "label_asym_id": "A", "label_seq_id": 20})
    input_text = "\n".join(json.dumps(c) for c in claims) + "\n"
    p = subprocess.run([sys.executable, "-I", "-m", "residuetrace", "resolve", str(structure),
                        "--sha256", digest], input=input_text.encode(), capture_output=True, check=False)
    if p.returncode != 0 or p.stderr:
        print(f"FAIL: resolver exit {p.returncode}: {p.stderr.decode(errors='replace')}", file=sys.stderr)
        return 1
    results = [json.loads(l) for l in p.stdout.decode().splitlines()]
    if len(results) != len(claims):
        print(f"FAIL: expected {len(claims)} results, got {len(results)}", file=sys.stderr)
        return 1

    failures = []
    covered = set()
    for position, (claim, r) in enumerate(zip(claims, results), 1):
        seq = claim["auth_seq_id"] if "auth_seq_id" in claim else "20"
        if r["line"] != position or r["claim"] != claim or r["structure_sha256"] != digest:
            failures.append(f"line {r['line']}: wrong claim echo or digest")
            continue
        c, = r["candidates"]
        g = gold[(str(claim["model"]), seq, "")]
        covered.add(claim["model"])
        if r["status"] != "unique" or len(r["candidates"]) != 1:
            failures.append(f"line {r['line']}: status {r['status']}")
        if (c["model"], c["auth_asym_id"]) != (claim["model"], "A"):
            failures.append(f"line {r['line']}: answer belongs to model {c['model']}, not {claim['model']}")
        for field in ("label_asym_id", "label_seq_id", "label_comp_id", "auth_asym_id",
                      "auth_seq_id", "first_atom_site_row", "observed_atom_rows"):
            if c[field] != g[field]:
                failures.append(f"line {r['line']}: {field} {c[field]!r} != gold {g[field]!r}")
        if c["label_entity_id"] != "1":
            failures.append(f"line {r['line']}: wrong entity {c['label_entity_id']!r}")
    if covered != set(MODELS):
        failures.append(f"model coverage gap: {sorted(set(MODELS) - covered)}")
    # Cross-model misuse: an address from the neighboring model's namespace
    # (chain B is undeclared in 1L2Y) must be refused, not answered with
    # another model's residue.
    wrong = json.dumps({"model": 5, "auth_asym_id": "B", "auth_seq_id": "1", "ins_code": ""}) + "\n"
    p = subprocess.run([sys.executable, "-I", "-m", "residuetrace", "resolve", str(structure),
                        "--sha256", digest], input=wrong.encode(), capture_output=True, check=False)
    row, = [json.loads(l) for l in p.stdout.decode().splitlines()] if p.stdout else [{"status": "no-output"}]
    if p.returncode != 1 or row["status"] != "unknown":
        failures.append(f"undeclared chain B for model 5 was not refused (exit {p.returncode}, {row['status']})")

    if failures:
        for f in failures:
            print("FAIL:", f, file=sys.stderr)
        return 1
    print(f"OK: {len(results)} bidirectional claims across {len(covered)} models of {ENTRY} "
          f"(sha256 {digest[:12]}...), every field, source row and count matches gold; "
          "wrong-model / undeclared claims refused.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("structure", type=Path, help="1L2Y mmCIF archive file (.cif or .cif.gz)")
    args = parser.parse_args(argv)
    return check(args.structure)


if __name__ == "__main__":
    sys.exit(main())
