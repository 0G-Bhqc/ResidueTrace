"""Tests for the manifest-free `residuetrace inspect` CLI and Python API."""

import dataclasses
import gzip
import json
from pathlib import Path

import pytest

import residuetrace
from residuetrace import InspectReport, InspectRow, inspect_structure
from residuetrace.cli import main

REPO = Path(__file__).resolve().parents[1]
PDB_3B9F = REPO / "benchmark" / "data" / "3b9f.cif"
TEACHING = Path(residuetrace.__file__).with_name("demo") / "teaching.cif"
MISSING_CHAIN = REPO / "docs" / "protein-identity" / "fixtures" / "missing-chain.cif"


def test_inspect_3b9f_full_and_filtered():
    report = inspect_structure(PDB_3B9F)
    assert isinstance(report, InspectReport)
    assert report.total_residues == 3
    assert len(report.rows) == 3
    assert [(r.auth_asym_id, r.auth_seq_id, r.ins_code, r.label_asym_id, r.label_seq_id) for r in report.rows] == [
        ("H", "77", "A", "B", 73),
        ("H", "78", "", "B", 74),
        ("H", "79", "", "B", 75),
    ]
    assert all("shifted" in r.notes for r in report.rows)
    assert report.rows[0].observed_atom_rows == 2

    by_exact_ins = inspect_structure(PDB_3B9F, res="77A")
    assert len(by_exact_ins.rows) == 1
    assert by_exact_ins.rows[0].label_comp_id == "ARG"

    by_range = inspect_structure(PDB_3B9F, res="73-74")
    assert [(r.auth_seq_id, r.label_seq_id) for r in by_range.rows] == [("77", 73), ("78", 74)]


def test_inspect_chain_prefixes():
    by_auth = inspect_structure(PDB_3B9F, chain="auth:H")
    assert len(by_auth.rows) == 3
    by_label = inspect_structure(PDB_3B9F, chain="label:B")
    assert len(by_label.rows) == 3
    assert inspect_structure(PDB_3B9F, chain="auth:B").rows == ()
    assert inspect_structure(PDB_3B9F, chain="label:H").rows == ()
    assert len(inspect_structure(PDB_3B9F, chain="H").rows) == 3
    assert len(inspect_structure(PDB_3B9F, chain="B").rows) == 3


def test_inspect_teaching_insertion_family_and_model_scope():
    plain_77 = inspect_structure(TEACHING, model=1, res="77")
    assert [(r.auth_seq_id, r.ins_code, r.label_seq_id) for r in plain_77.rows] == [
        ("77", "A", 73),
        ("77", "", 74),
    ]
    assert all("insertion_family" in r.notes for r in plain_77.rows)
    assert any("insertion code family" in w for w in plain_77.warnings)

    m2 = inspect_structure(TEACHING, model=2)
    assert len(m2.rows) == 1
    assert m2.rows[0].model == 2
    assert "insertion_family" not in m2.rows[0].notes


def test_inspect_missing_chain_cross_chain_collision():
    report = inspect_structure(MISSING_CHAIN, res="77A")
    assert [(r.auth_asym_id, r.label_asym_id, r.label_comp_id) for r in report.rows] == [
        ("H", "A", "ARG"),
        ("L", "B", "ASN"),
    ]
    assert all("cross_chain_collision" in r.notes for r in report.rows)
    assert any("cross-chain" in w for w in report.warnings)

    # Single-chain view still retains the structure-wide collision flag.
    single = inspect_structure(MISSING_CHAIN, chain="auth:H", res="77A")
    assert len(single.rows) == 1
    assert "cross_chain_collision" in single.rows[0].notes


def test_inspect_ambiguous_mapping_flagged(tmp_path):
    extra = "ATOM 7 C CA . GLY B 1 76 A 2 2 2 1 77 GLY H CA 1\n"
    path = tmp_path / "ambiguous.cif"
    path.write_text(TEACHING.read_text(encoding="utf-8") + extra, encoding="utf-8")
    report = inspect_structure(path, model=1, res="77A")
    assert len(report.rows) == 2
    assert all("ambiguous" in r.notes for r in report.rows)
    assert any("ambiguous" in w for w in report.warnings)


def test_inspect_gzip_and_bytes_input():
    raw = PDB_3B9F.read_bytes()
    from_bytes = inspect_structure(raw)
    from_gz = inspect_structure(gzip.compress(raw, mtime=0))
    assert from_bytes.source == "<bytes>"
    assert from_gz.rows == from_bytes.rows
    assert from_gz.total_residues == 3


def test_inspect_immutability():
    report = inspect_structure(PDB_3B9F)
    row = report.rows[0]
    assert isinstance(row, InspectRow)
    with pytest.raises(dataclasses.FrozenInstanceError):
        report.total_residues = 0
    with pytest.raises(dataclasses.FrozenInstanceError):
        row.label_comp_id = "ALA"


def test_inspect_cli_outputs_and_exit_codes(capsys, tmp_path):
    assert main(["inspect", str(PDB_3B9F)]) == 0
    out = capsys.readouterr().out
    assert "MODEL" in out and "AUTH" in out and "LABEL" in out and "COMP" in out and "ATOMS" in out and "NOTES" in out
    assert "H:77A" in out and "B:73" in out and "ARG" in out

    assert main(["inspect", str(PDB_3B9F), "--chain", "H", "--res", "77A", "--model", "1", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["total_residues"] == 3
    assert len(payload["rows"]) == 1
    assert payload["rows"][0]["label_seq_id"] == 73

    assert main(["inspect", str(PDB_3B9F), "--res", "999"]) == 1
    assert "no matching residues" in capsys.readouterr().out

    assert main(["inspect", str(PDB_3B9F), "--res", "80-70"]) == 2
    assert "residuetrace:" in capsys.readouterr().err

    assert main(["inspect", str(PDB_3B9F), "--chain", "auth:"]) == 2
    assert "residuetrace:" in capsys.readouterr().err

    assert main(["inspect", str(tmp_path / "missing.cif")]) == 2
    assert "residuetrace:" in capsys.readouterr().err
