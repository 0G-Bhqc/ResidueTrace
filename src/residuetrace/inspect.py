"""Manifest-free inspection of observed polymer residue numbering in mmCIF files."""

import argparse
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .structure import AuditError, Residue, read_crosswalk

_RANGE_RE = re.compile(r"(-?[0-9]+)-(-?[0-9]+)")
_NUM_INS_RE = re.compile(r"(-?[0-9]+)([A-Za-z][A-Za-z0-9]*)")
_NUM_RE = re.compile(r"(-?[0-9]+)")


@dataclass(frozen=True, slots=True)
class InspectRow:
    model: int
    auth_asym_id: str
    auth_seq_id: str
    ins_code: str
    label_asym_id: str
    label_seq_id: int
    label_comp_id: str
    label_entity_id: str
    first_atom_site_row: int
    observed_atom_rows: int
    notes: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "model": self.model,
            "auth_asym_id": self.auth_asym_id,
            "auth_seq_id": self.auth_seq_id,
            "ins_code": self.ins_code,
            "label_asym_id": self.label_asym_id,
            "label_seq_id": self.label_seq_id,
            "label_comp_id": self.label_comp_id,
            "label_entity_id": self.label_entity_id,
            "first_atom_site_row": self.first_atom_site_row,
            "observed_atom_rows": self.observed_atom_rows,
            "notes": list(self.notes),
        }


@dataclass(frozen=True, slots=True)
class InspectReport:
    source: str
    model_filter: int | None
    chain_filter: str | None
    res_filter: str | None
    total_residues: int
    rows: tuple[InspectRow, ...]
    warnings: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "model_filter": self.model_filter,
            "chain_filter": self.chain_filter,
            "res_filter": self.res_filter,
            "total_residues": self.total_residues,
            "rows": [row.to_dict() for row in self.rows],
            "warnings": list(self.warnings),
        }


def _parse_chain(value: str | None) -> tuple[str, str] | None:
    if value is None:
        return None
    if value.startswith("auth:"):
        target = value[5:]
        if not target:
            raise AuditError("inspect: empty chain identifier after 'auth:'")
        return ("auth", target)
    if value.startswith("label:"):
        target = value[6:]
        if not target:
            raise AuditError("inspect: empty chain identifier after 'label:'")
        return ("label", target)
    if not value:
        raise AuditError("inspect: empty --chain filter")
    return ("any", value)


def _match_chain(residue: Residue, spec: tuple[str, str] | None) -> bool:
    if spec is None:
        return True
    kind, target = spec
    if kind == "auth":
        return residue.auth_asym_id == target
    if kind == "label":
        return residue.label_asym_id == target
    return residue.auth_asym_id == target or residue.label_asym_id == target


def _parse_res(value: str | None) -> tuple[str, Any] | None:
    if value is None:
        return None
    match = _RANGE_RE.fullmatch(value)
    if match:
        start, end = int(match.group(1)), int(match.group(2))
        if start > end:
            raise AuditError(f"inspect: invalid --res range {value!r} (start > end)")
        return ("range", (start, end))
    match = _NUM_INS_RE.fullmatch(value)
    if match:
        return ("exact_ins", (match.group(1), match.group(2)))
    match = _NUM_RE.fullmatch(value)
    if match:
        return ("num", match.group(1))
    raise AuditError(f"inspect: invalid --res filter {value!r}")


def _match_res(residue: Residue, spec: tuple[str, Any] | None) -> bool:
    if spec is None:
        return True
    kind, payload = spec
    if kind == "range":
        start, end = payload
        if start <= residue.label_seq_id <= end:
            return True
        if _NUM_RE.fullmatch(residue.auth_seq_id):
            return start <= int(residue.auth_seq_id) <= end
        return False
    if kind == "exact_ins":
        num, ins = payload
        return residue.auth_seq_id == num and residue.ins_code == ins
    return residue.auth_seq_id == payload or str(residue.label_seq_id) == payload


def inspect_structure(
    structure: Path | str | bytes,
    *,
    chain: str | None = None,
    res: str | None = None,
    model: int | None = None,
) -> InspectReport:
    """Inspect observed polymer residue mappings without a manifest or SHA-256 pin."""
    if model is not None and (type(model) is not int or model <= 0):
        raise AuditError(f"inspect: --model must be a positive integer, got {model!r}")
    chain_spec = _parse_chain(chain)
    res_spec = _parse_res(res)
    if isinstance(structure, bytes):
        raw, source = structure, "<bytes>"
    else:
        path = Path(structure)
        raw, source = path.read_bytes(), str(path)
    index = read_crosswalk(raw)
    all_residues = list(index.sources)

    # Compute structure-wide hazards before filtering so single-chain views keep collision flags.
    ins_codes: dict[tuple[int, str, str], set[str]] = defaultdict(set)
    chains_by_num: dict[tuple[int, str, str], set[str]] = defaultdict(set)
    for r in all_residues:
        ins_codes[(r.model, r.auth_asym_id, r.auth_seq_id)].add(r.ins_code)
        chains_by_num[(r.model, r.auth_seq_id, r.ins_code)].add(r.auth_asym_id)

    rows: list[InspectRow] = []
    ambiguous_hits = 0
    family_hits: list[str] = []
    collision_hits: list[str] = []
    for r in all_residues:
        if model is not None and r.model != model:
            continue
        if not _match_chain(r, chain_spec) or not _match_res(r, res_spec):
            continue
        notes: list[str] = []
        if len(index.auth[r.auth]) > 1 or len(index.label[r.label]) > 1:
            notes.append("ambiguous")
            ambiguous_hits += 1
        if len(ins_codes[(r.model, r.auth_asym_id, r.auth_seq_id)]) > 1:
            notes.append("insertion_family")
            tag = f"M{r.model} {r.auth_asym_id}:{r.auth_seq_id}"
            if tag not in family_hits:
                family_hits.append(tag)
        if len(chains_by_num[(r.model, r.auth_seq_id, r.ins_code)]) > 1:
            notes.append("cross_chain_collision")
            tag = f"M{r.model} {r.auth_seq_id}{r.ins_code}"
            if tag not in collision_hits:
                collision_hits.append(tag)
        if r.auth_asym_id != r.label_asym_id or r.auth_seq_id != str(r.label_seq_id) or r.ins_code != "":
            notes.append("shifted")
        first_row, count = index.sources[r]
        rows.append(
            InspectRow(
                model=r.model,
                auth_asym_id=r.auth_asym_id,
                auth_seq_id=r.auth_seq_id,
                ins_code=r.ins_code,
                label_asym_id=r.label_asym_id,
                label_seq_id=r.label_seq_id,
                label_comp_id=r.label_comp_id,
                label_entity_id=r.label_entity_id,
                first_atom_site_row=first_row,
                observed_atom_rows=count,
                notes=tuple(notes),
            )
        )

    warnings: list[str] = []
    if ambiguous_hits:
        warnings.append(f"{ambiguous_hits} matched residue row(s) have ambiguous auth/label mappings")
    if family_hits:
        warnings.append(f"insertion code family present at {', '.join(family_hits)}")
    if collision_hits:
        warnings.append(f"cross-chain residue number collision at {', '.join(collision_hits)}")

    return InspectReport(
        source=source,
        model_filter=model,
        chain_filter=chain,
        res_filter=res,
        total_residues=len(all_residues),
        rows=tuple(rows),
        warnings=tuple(warnings),
    )


def format_table(report: InspectReport) -> str:
    if not report.rows:
        return "no matching residues"
    headers = ("MODEL", "AUTH", "LABEL", "COMP", "ATOMS", "NOTES")
    body = [
        (
            str(r.model),
            f"{r.auth_asym_id}:{r.auth_seq_id}{r.ins_code}",
            f"{r.label_asym_id}:{r.label_seq_id}",
            r.label_comp_id,
            str(r.observed_atom_rows),
            ",".join(r.notes) if r.notes else "-",
        )
        for r in report.rows
    ]
    widths = [max(len(h), *(len(row[i]) for row in body)) for i, h in enumerate(headers)]
    lines = ["  ".join(h.ljust(widths[i]) for i, h in enumerate(headers)).rstrip()]
    for row in body:
        lines.append("  ".join(row[i].ljust(widths[i]) for i in range(len(headers))).rstrip())
    for warning in report.warnings:
        lines.append(f"warning: {warning}")
    return "\n".join(lines)


def _positive_model(text: str) -> int:
    try:
        value = int(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected positive integer") from exc
    if value <= 0:
        raise argparse.ArgumentTypeError("expected positive integer")
    return value


def add_parser(subparsers: Any) -> Any:
    parser = subparsers.add_parser(
        "inspect",
        help="inspect observed polymer residue numbering in an mmCIF file without a manifest",
    )
    parser.add_argument("structure", type=Path, help="local .cif or .cif.gz structure file")
    parser.add_argument("--chain", help="chain filter (auth or label; supports auth:X / label:Y)")
    parser.add_argument("--res", help="residue filter (e.g. 77, 77A, or 73-75)")
    parser.add_argument("--model", type=_positive_model, help="model number filter")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of an aligned table")
    return parser


def run(args: argparse.Namespace) -> int:
    try:
        report = inspect_structure(args.structure, chain=args.chain, res=args.res, model=args.model)
    except (AuditError, OSError, ValueError) as exc:
        print(f"residuetrace: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(format_table(report))
    return 0 if report.rows else 1
