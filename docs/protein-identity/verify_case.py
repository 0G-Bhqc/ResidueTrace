"""Offline verification of the five-row 3B9F excerpt and a synthetic missing-chain case.

This checker is deliberately independent of ResidueTrace's runtime: it uses only
the Python standard library, reads the fixed excerpt bytes, and interprets only
the single `_atom_site` loop present in these small fixtures. It is not a
general mmCIF parser and does not import Gemmi or ResidueTrace.

It also parses four in-memory tampered copies of the excerpt bytes (one missing
atom row, one duplicated atom row, one coordinate-only edit that changes the
digest, and one shifted line-number variant) and confirms that each fails the
fixed excerpt checks. Those variants are never written to disk and are neither
3B9F observations nor substitutes for the synthetic fixture.

Usage (from the repository root):
    python -I -B docs/protein-identity/verify_case.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

EXPECTED_STRUCTURE_SHA256 = "4328a7037e6f7f852312e640bcd1d9839ab99b786a03edb9f38d5b958d714bbc"
EXPECTED_STRUCTURE_BYTES = 956
EXPECTED_FIXTURE_SHA256 = "a2725254ce4f771249c563dafcafd5339bcacee9ec3a7b258050f82e506aa6d3"

# atom id, altLoc, author chain, author number, normalized insertion code,
# label chain, label number, component
EXPECTED_ATOM_ROWS = [
    ("1035", "A", "H", "77", "A", "B", 73, "ARG"),
    ("1036", "B", "H", "77", "A", "B", 73, "ARG"),
    ("1057", "A", "H", "78", "", "B", 74, "ASN"),
    ("1058", "B", "H", "78", "", "B", 74, "ASN"),
    ("1072", ".", "H", "79", "", "B", 75, "ILE"),
]
EXPECTED_FILE_LINES = [29, 30, 31, 32, 33]


@dataclass(frozen=True)
class AtomRow:
    site_row: int
    file_line: int
    group: str
    atom_id: str
    altloc: str
    comp: str
    label_asym: str
    label_entity: str
    label_seq: int
    ins_raw: str
    ins: str
    auth_seq: str
    auth_comp: str
    auth_asym: str
    model: int


@dataclass(frozen=True)
class ResidueKey:
    model: int
    auth_asym: str
    auth_seq: str
    ins: str
    label_asym: str
    label_seq: int
    comp: str
    entity: str


@dataclass
class Observation:
    key: ResidueKey
    first_site_row: int
    first_file_line: int
    atoms: list[tuple[str, str]]


def identifier(value) -> bool:
    return (isinstance(value, str) and bool(value.strip()) and value == value.strip()
            and value not in ("?", "."))


def positive(value) -> int:
    if type(value) is int and value > 0:
        return value
    if isinstance(value, str) and value.isascii() and value.isdigit() and int(value) > 0:
        return int(value)
    raise ValueError("expected positive integer")


def parse_cif_bytes(raw: bytes, label) -> dict:
    """Parse the one `_atom_site` loop in fixed small fixture bytes."""
    text = raw.decode("utf-8-sig")
    lines = text.splitlines()
    fields: list[str] = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("_atom_site."):
            name = stripped.split(".", 1)[1]
            if name in fields:
                raise ValueError(f"{label}: duplicate _atom_site field {name!r}")
            fields.append(name)
    required = {"group_PDB", "id", "label_alt_id", "label_comp_id", "label_asym_id",
                "label_entity_id", "label_seq_id", "pdbx_PDB_ins_code", "auth_seq_id",
                "auth_comp_id", "auth_asym_id", "pdbx_PDB_model_num"}
    missing = sorted(required - set(fields))
    if missing:
        raise ValueError(f"{label}: missing _atom_site fields {missing}")
    rows: list[AtomRow] = []
    site_row = 0
    for file_line, line in enumerate(lines, 1):
        if not (line.startswith("ATOM ") or line.startswith("HETATM ")):
            continue
        cells = line.split()
        if len(cells) != len(fields):
            raise ValueError(f"{label}:{file_line}: {len(cells)} values for {len(fields)} fields")
        record = dict(zip(fields, cells))
        site_row += 1
        ins_raw = record["pdbx_PDB_ins_code"]
        ins = "" if ins_raw in ("?", ".") else ins_raw
        rows.append(AtomRow(
            site_row=site_row,
            file_line=file_line,
            group=record["group_PDB"],
            atom_id=record["id"],
            altloc=record["label_alt_id"],
            comp=record["label_comp_id"],
            label_asym=record["label_asym_id"],
            label_entity=record["label_entity_id"],
            label_seq=positive(record["label_seq_id"]),
            ins_raw=ins_raw,
            ins=ins,
            auth_seq=record["auth_seq_id"],
            auth_comp=record["auth_comp_id"],
            auth_asym=record["auth_asym_id"],
            model=positive(record["pdbx_PDB_model_num"]),
        ))
    return {"path": label, "raw": raw, "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw), "fields": fields, "rows": rows}


def parse_cif(path: Path) -> dict:
    """Parse the one `_atom_site` loop in a fixed small fixture on disk."""
    return parse_cif_bytes(path.read_bytes(), path)


def build_observations(rows: list[AtomRow]) -> dict[ResidueKey, Observation]:
    observations: dict[ResidueKey, Observation] = {}
    for row in rows:
        key = ResidueKey(model=row.model, auth_asym=row.auth_asym, auth_seq=row.auth_seq,
                         ins=row.ins, label_asym=row.label_asym, label_seq=row.label_seq,
                         comp=row.comp, entity=row.label_entity)
        observation = observations.get(key)
        if observation is None:
            observation = Observation(key=key, first_site_row=row.site_row,
                                      first_file_line=row.file_line, atoms=[])
            observations[key] = observation
        observation.atoms.append((row.atom_id, row.altloc))
    return observations


def excerpt_checks(document: dict) -> list[tuple[str, bool, str]]:
    """Return the four fixed 3B9F excerpt checks for a parsed document."""
    rows = document["rows"]
    observations = build_observations(rows)
    sizes = [len(observation.atoms) for observation in observations.values()]
    actual_rows = [(row.atom_id, row.altloc, row.auth_asym, row.auth_seq, row.ins,
                    row.label_asym, row.label_seq, row.comp) for row in rows]
    return [
        ("excerpt.digest",
         document["sha256"] == EXPECTED_STRUCTURE_SHA256
         and document["bytes"] == EXPECTED_STRUCTURE_BYTES,
         f"sha256={document['sha256']} bytes={document['bytes']}"),
        ("excerpt.file_lines",
         [row.file_line for row in rows] == EXPECTED_FILE_LINES,
         f"file_lines={[row.file_line for row in rows]}"),
        ("excerpt.atom_rows",
         actual_rows == EXPECTED_ATOM_ROWS,
         f"atom_rows={len(actual_rows)} values_match={actual_rows == EXPECTED_ATOM_ROWS}"),
        ("excerpt.residue_count",
         len(rows) == 5 and len(observations) == 3 and sizes == [2, 2, 1],
         f"atom_rows={len(rows)} residue_observations={len(observations)} "
         f"atoms_per_residue={sizes}"),
    ]


def tamper_missing_atom_row(raw: bytes) -> bytes:
    lines = raw.decode("utf-8-sig").splitlines(keepends=True)
    atom_indexes = [i for i, line in enumerate(lines) if line.startswith("ATOM ")]
    if not atom_indexes:
        raise ValueError("no ATOM row to remove")
    return "".join(line for i, line in enumerate(lines) if i != atom_indexes[-1]).encode("utf-8")


def tamper_duplicate_atom_row(raw: bytes) -> bytes:
    lines = raw.decode("utf-8-sig").splitlines(keepends=True)
    atom_lines = [line for line in lines if line.startswith("ATOM ")]
    if not atom_lines:
        raise ValueError("no ATOM row to duplicate")
    duplicate = atom_lines[-1] if atom_lines[-1].endswith(("\n", "\r")) else atom_lines[-1] + "\n"
    return ("".join(lines) + duplicate).encode("utf-8")


def tamper_digest_change(raw: bytes) -> bytes:
    text = raw.decode("utf-8-sig")
    if text.count("-4.110") != 1:
        raise ValueError("coordinate anchor -4.110 is not unique")
    return text.replace("-4.110", "-4.111", 1).encode("utf-8")


def tamper_shift_file_lines(raw: bytes) -> bytes:
    return b"\n" + raw


class MiniCrosswalk:
    """Small reference implementation of the documented crosswalk semantics."""

    def __init__(self, observations: dict[ResidueKey, Observation]):
        self.auth = defaultdict(list)
        self.label = defaultdict(list)
        for key in observations:
            self.auth[(key.model, key.auth_asym, key.auth_seq, key.ins)].append(key)
            self.label[(key.model, key.label_asym, key.label_seq)].append(key)

    def resolve(self, claim) -> dict:
        result = {"claim": claim, "status": "undeclared", "candidates": []}
        if not isinstance(claim, dict):
            return result
        try:
            model = positive(claim.get("model"))
        except ValueError:
            return result
        fields = set(claim) - {"model"}
        if fields == {"auth_asym_id", "auth_seq_id", "ins_code"}:
            if not all(identifier(claim[k]) for k in ("auth_asym_id", "auth_seq_id")):
                return result
            ins = claim["ins_code"]
            if not isinstance(ins, str) or (ins != "" and not identifier(ins)):
                return result
            found = self.auth.get((model, claim["auth_asym_id"], claim["auth_seq_id"], ins), [])
        elif fields == {"label_asym_id", "label_seq_id"} and identifier(claim["label_asym_id"]):
            try:
                label_seq = positive(claim["label_seq_id"])
            except ValueError:
                return result
            found = self.label.get((model, claim["label_asym_id"], label_seq), [])
        else:
            return result
        peers = found
        if len(found) == 1:
            key = found[0]
            peers = list(dict.fromkeys(
                self.auth[(key.model, key.auth_asym, key.auth_seq, key.ins)]
                + self.label[(key.model, key.label_asym, key.label_seq)]))
        result["candidates"] = list(peers)
        result["status"] = "unique" if len(peers) == 1 else "ambiguous" if peers else "unknown"
        return result


def auth_address(key: ResidueKey) -> str:
    return f"{key.auth_asym}:{key.auth_seq}{key.ins}"


def label_address(key: ResidueKey) -> str:
    return f"{key.label_asym}:{key.label_seq} {key.comp}"


def one_candidate(result: dict) -> ResidueKey | None:
    return result["candidates"][0] if result["status"] == "unique" else None


class Reporter:
    def __init__(self, quiet: bool = False):
        self.quiet = quiet
        self.records: list[dict] = []
        self.failed = 0

    def check(self, name: str, ok: bool, detail: str) -> None:
        status = "pass" if ok else "fail"
        self.records.append({"name": name, "status": status, "detail": detail})
        if not ok:
            self.failed += 1
        if not self.quiet:
            print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="emit one JSON object instead of a human-readable log")
    args = parser.parse_args(argv)

    here = Path(__file__).resolve()
    root = here.parents[2]  # docs/protein-identity -> docs -> ResidueTrace
    structure_path = root / "benchmark" / "data" / "3b9f.cif"
    fixture_path = here.parent / "fixtures" / "missing-chain.cif"
    for path in (structure_path, fixture_path):
        if not path.is_file():
            print(f"FAIL input missing: {path}", file=sys.stderr)
            return 2
    try:
        structure = parse_cif(structure_path)
        fixture = parse_cif(fixture_path)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"FAIL input could not be parsed: {exc}", file=sys.stderr)
        return 2

    reporter = Reporter(quiet=args.json)
    structure_display = structure_path.relative_to(root).as_posix()
    fixture_display = fixture_path.relative_to(root).as_posix()
    observations = build_observations(structure["rows"])
    if not args.json:
        print("== Inputs ==")
        print(f"structure path={structure_display} sha256={structure['sha256']} bytes={structure['bytes']}")
        print(f"fixture   path={fixture_display} sha256={fixture['sha256']} bytes={fixture['bytes']}")
        print("== Five atom rows ==")
        print("file_line atom_id altLoc label   auth    residue group")
        groups = {key: f"G{i}" for i, key in enumerate(observations, 1)}
        for row in structure["rows"]:
            key = ResidueKey(row.model, row.auth_asym, row.auth_seq, row.ins, row.label_asym,
                             row.label_seq, row.comp, row.label_entity)
            print(f"{row.file_line:>9} {row.atom_id:>7} {row.altloc:>6} "
                  f"{row.label_asym}:{row.label_seq:<4} {auth_address(key):<7} {row.comp:<7} {groups[key]}")
        print("== Checks ==")

    for name, ok, detail in excerpt_checks(structure):
        reporter.check(name, ok, detail)

    crosswalk = MiniCrosswalk(observations)
    figure = crosswalk.resolve({"model": 1, "auth_asym_id": "H", "auth_seq_id": "77", "ins_code": "A"})
    table73 = crosswalk.resolve({"model": 1, "label_asym_id": "B", "label_seq_id": 73})
    f_key, t_key = one_candidate(figure), one_candidate(table73)
    reporter.check("case.positive.h77a_b73",
                   f_key is not None and t_key is not None and f_key == t_key
                   and f_key.comp == "ARG" and f_key.label_seq == 73
                   and len(observations[f_key].atoms) == 2,
                   f"H:77A -> {label_address(f_key) if f_key else '?'}; "
                   f"B:73 -> {auth_address(t_key) if t_key else '?'}; "
                   f"observed_atom_rows={len(observations[f_key].atoms) if f_key else '?'}")

    table74 = crosswalk.resolve({"model": 1, "label_asym_id": "B", "label_seq_id": 74})
    t74 = one_candidate(table74)
    reporter.check("case.positive.b74_valid",
                   t74 is not None and auth_address(t74) == "H:78" and t74.comp == "ASN"
                   and len(observations[t74].atoms) == 2,
                   f"B:74 -> {auth_address(t74) if t74 else '?'} {t74.comp if t74 else '?'}; "
                   f"observed_atom_rows={len(observations[t74].atoms) if t74 else '?'}")

    pair = "conflict" if f_key is not None and t74 is not None and f_key != t74 else "same"
    reporter.check("case.negative.b74_mismatch", pair == "conflict",
                   f"H:77A -> {label_address(f_key) if f_key else '?'}; "
                   f"B:74 -> {auth_address(t74) if t74 else '?'} / {label_address(t74) if t74 else '?'}; "
                   f"pair={pair}")

    no_insertion = crosswalk.resolve({"model": 1, "auth_asym_id": "H", "auth_seq_id": "77", "ins_code": ""})
    h78 = crosswalk.resolve({"model": 1, "auth_asym_id": "H", "auth_seq_id": "78", "ins_code": ""})
    h78_key = one_candidate(h78)
    reporter.check("case.negative.empty_insertion",
                   no_insertion["status"] == "unknown" and h78_key is not None
                   and h78_key.label_seq == 74,
                   f"H:77 without insertion={no_insertion['status']}; "
                   f"H:78 without insertion -> {label_address(h78_key) if h78_key else '?'}")

    keys = list(observations)
    if len(keys) == 3:
        g1, g2, g3 = keys
        g1_alt = {alt for _, alt in observations[g1].atoms}
        g2_alt = {alt for _, alt in observations[g2].atoms}
        g3_alt = {alt for _, alt in observations[g3].atoms}
        altloc_ok = (observations[g1].key.ins == "A" and g1_alt == {"A", "B"}
                     and observations[g2].key.ins == "" and g2_alt == {"A", "B"}
                     and g3_alt == {"."} and observations[g3].atoms == [("1072", ".")])
        altloc_detail = (f"G1 insertion=A altLoc={sorted(g1_alt)}; "
                         f"G2 insertion=none altLoc={sorted(g2_alt)}; "
                         f"G3 insertion=none altLoc={sorted(g3_alt)}")
    else:
        altloc_ok = False
        altloc_detail = f"need 3 residue observations, got {len(keys)}"
    reporter.check("case.altloc.orthogonal_to_residue", altloc_ok, altloc_detail)

    reporter.check("fixture.digest", fixture["sha256"] == EXPECTED_FIXTURE_SHA256,
                   f"sha256={fixture['sha256']} bytes={fixture['bytes']}")
    synthetic = build_observations(fixture["rows"])
    synthetic_crosswalk = MiniCrosswalk(synthetic)
    number_only = [key for key in synthetic if key.auth_seq == "77" and key.ins == "A"]
    chainless = synthetic_crosswalk.resolve({"model": 1, "auth_seq_id": "77", "ins_code": "A"})
    h_key = one_candidate(synthetic_crosswalk.resolve(
        {"model": 1, "auth_asym_id": "H", "auth_seq_id": "77", "ins_code": "A"}))
    l_key = one_candidate(synthetic_crosswalk.resolve(
        {"model": 1, "auth_asym_id": "L", "auth_seq_id": "77", "ins_code": "A"}))
    reporter.check("case.negative.missing_chain",
                   len(synthetic) == 2 and len(number_only) == 2
                   and chainless["status"] == "undeclared"
                   and h_key is not None and h_key.comp == "ARG" and h_key.label_seq == 10
                   and l_key is not None and l_key.comp == "ASN" and l_key.label_seq == 20,
                   f"fixture_residues={len(synthetic)} number_only_candidates={len(number_only)}; "
                   f"chainless={chainless['status']}; "
                   f"H:77A -> {label_address(h_key) if h_key else '?'}; "
                   f"L:77A -> {label_address(l_key) if l_key else '?'}")

    negative_cases = [
        ("negative.excerpt.missing_atom_row", tamper_missing_atom_row,
         {"excerpt.digest", "excerpt.file_lines", "excerpt.atom_rows", "excerpt.residue_count"}),
        ("negative.excerpt.duplicate_atom_row", tamper_duplicate_atom_row,
         {"excerpt.digest", "excerpt.file_lines", "excerpt.atom_rows", "excerpt.residue_count"}),
        ("negative.excerpt.digest_change", tamper_digest_change,
         {"excerpt.digest"}),
        ("negative.excerpt.wrong_file_lines", tamper_shift_file_lines,
         {"excerpt.digest", "excerpt.file_lines"}),
    ]
    for name, tamper, expected_failures in negative_cases:
        try:
            tampered_raw = tamper(structure["raw"])
            tampered_document = parse_cif_bytes(tampered_raw, f"<in-memory:{name}>")
            tampered_checks = excerpt_checks(tampered_document)
        except (UnicodeDecodeError, ValueError, IndexError) as exc:
            reporter.check(name, False, f"in_memory_tamper could not be evaluated: {exc}")
            continue
        failed_checks = {check_name for check_name, ok, _ in tampered_checks if not ok}
        rejected = not all(ok for _, ok, _ in tampered_checks)
        reporter.check(name, rejected and failed_checks == expected_failures,
                       f"in_memory_tamper rejected={rejected}; "
                       f"failed_checks={sorted(failed_checks)}; "
                       f"expected_failures={sorted(expected_failures)}; "
                       f"atom_rows={len(tampered_document['rows'])} "
                       f"file_lines={[row.file_line for row in tampered_document['rows']]}")

    total = len(reporter.records)
    if args.json:
        print(json.dumps({
            "ok": reporter.failed == 0,
            "inputs": {
                "structure": {"path": structure_display, "sha256": structure["sha256"], "bytes": structure["bytes"]},
                "fixture": {"path": fixture_display, "sha256": fixture["sha256"], "bytes": fixture["bytes"]},
            },
            "checks": reporter.records,
            "summary": {"passed": total - reporter.failed, "total": total, "failed": reporter.failed},
        }, ensure_ascii=True, indent=2))
    else:
        print("== Summary ==")
        print(f"{'PASS' if reporter.failed == 0 else 'FAIL'}: {total - reporter.failed} of {total} checks passed; "
              f"{reporter.failed} failed")
    return 0 if reporter.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
