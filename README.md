# ResidueTrace

**Check whether the residue marked in your figure is the same residue reported in your results table.**

ResidueTrace resolves both declared identifiers against one protein structure, then reports whether they agree, conflict, or cannot be determined. It checks **identifiers, not image pixels**—and it does not guess when a chain or numbering scheme is ambiguous.

[See the worked example](docs/case-3b9f.md) · [Run it locally](#try-it-locally) · [JSON interface](docs/resolve.md) · [Benchmark](benchmark/README.md) · [简体中文](README.zh-CN.md)

[![Tests](https://github.com/0G-Bhqc/ResidueTrace/actions/workflows/tests.yml/badge.svg)](https://github.com/0G-Bhqc/ResidueTrace/actions/workflows/tests.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-green.svg)](https://www.python.org/)
[![License: 0BSD](https://img.shields.io/badge/License-0BSD-blue.svg)](LICENSE)

![In 3B9F, figure label H:77A matches table label B:73. Replacing B:73 with B:74 changes the verdict to conflict.](docs/assets/residue-comparison.svg)

In structure **3B9F**, author numbering identifies a residue as `H:77A`; archive standard numbering identifies the same residue as `B:73`. Both are valid. Change the table entry to `B:74` and it still looks plausible—but now it points to a different residue. The identifiers come from the archive; the mismatch is a teaching example, not a reported error in the paper.

## Try it locally

Requires Python 3.11+. The included teaching fixture is synthetic and runs offline after dependencies are installed.

```bash
git clone https://github.com/0G-Bhqc/ResidueTrace.git
cd ResidueTrace
python -m pip install .
python -m residuetrace demo --out out/demo
```

Open `out/demo/report.html` in a browser. The demo is expected to pass. To inspect an intentional mismatch without installing anything, read the [3B9F evidence walkthrough](docs/case-3b9f.md) or open the [sample HTML report](docs/examples/3b9f-conflict.html?raw=1).

Expected artifacts:

```text
out/demo/
├── report.html       # offline, self-contained comparison report
├── result.json       # machine-readable verdict and evidence records
└── ...               # copied fixture inputs used by the report
```

Reports embed the supplied figure and table fields. Share them as carefully as the original inputs.

## What you get

Provide three inputs linked by a [small manifest](src/residuetrace/demo/manifest.json):

1. an annotated figure,
2. a CSV results table,
3. a plain or gzip-compressed mmCIF structure.

ResidueTrace returns:

| Output | Use case |
|---|---|
| Offline HTML report | Authors and reviewers can compare identifiers and follow each figure box to its table row. |
| JSON verdicts and evidence | Pipelines can consume the same decision without parsing HTML. |
| `resolve` JSONL interface | Resolve identifier claims without figures, CSV tables, or HTML reports. |
| Explicit unresolved states | Missing chains and ambiguous references are reported instead of guessed. |

For quick structure inspection without a manifest or SHA-256 pin:

```bash
residuetrace inspect benchmark/data/3b9f.cif --chain H --res 77A
residuetrace inspect benchmark/data/3b9f.cif --res 73-75 --json
```

```python
from residuetrace import inspect_structure

report = inspect_structure("benchmark/data/3b9f.cif", chain="auth:H", res="77A")
```

For scripts and pipelines:

```bash
residuetrace resolve STRUCTURE.cif --sha256 SHA256 < claims.jsonl > results.jsonl
```

One JSON claim per stdin line produces one JSON result per stdout line. Exit `0` when every claim is unique, `1` when any line is unresolved, and `2` for bad input or a hash mismatch. See [`docs/resolve.md`](docs/resolve.md).

## Evidence & maturity

| Capability | Status | Notes |
|---|---|---|
| Declared identifier resolution | Verified offline | Author and archive numbering resolved against the same structure |
| Figure ↔ table manifest audit | Verified offline | Synthetic teaching fixture included |
| Conflict and ambiguity handling | Verified offline | No fallback guess for missing chains or ambiguous references |
| Plain / gzip mmCIF input | Verified offline | Compressed-byte SHA-256 checked before decompression |
| HTML and JSON outputs | Verified offline | Same verdicts and supporting records |
| Image recognition | **Not provided** | ResidueTrace does not read residue identity from pixels |
| Large-scale biological benchmark | Separate evidence track | See [`benchmark/README.md`](benchmark/README.md) for scope and provenance |

## Input contract

Gemmi reads one data block from plain mmCIF or `.cif.gz`. For gzip input, pin the SHA-256 of the downloaded **compressed bytes**, not the unpacked text. Integrity is checked before decompression; gzip is recognized by header and limited to 256 MiB expanded content. No file is unpacked to disk.

V1 requires `_entity.id,type` and these `_atom_site` columns:

```text
label_entity_id, label_asym_id, label_seq_id, label_comp_id,
auth_asym_id, auth_seq_id, pdbx_PDB_ins_code, pdbx_PDB_model_num,
Cartn_x, Cartn_y, Cartn_z, occupancy
```

Runtime dependencies installed by `python -m pip install .`:

- `gemmi>=0.7,<0.8`
- `Pillow>=10,<13`

The optional `test` extra adds `pytest>=8,<10`; CI runs on Ubuntu and Windows with Python 3.11.

## Boundaries

- **Identifiers, not pixels.** The tool checks declared labels and their linkage to a table; it does not perform OCR or verify what is visually drawn inside a figure box.
- **No silent guesses.** Missing chains and ambiguous numbering are unresolved states.
- **Structure-dependent.** A verdict is only as complete as the supplied mmCIF fields and manifest.
- **Share with care.** Reports can contain figure and table content from the supplied inputs.

## Documentation

| Document | Purpose |
|---|---|
| [`docs/case-3b9f.md`](docs/case-3b9f.md) | Worked author-numbering vs archive-numbering example |
| [`docs/reference.md`](docs/reference.md) | Input/output formats, statuses, and exit codes |
| [`docs/resolve.md`](docs/resolve.md) | JSONL identifier-resolution interface |
| [`benchmark/README.md`](benchmark/README.md) | Benchmark scope and data provenance |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Development setup and PR expectations |

## Cite

```bibtex
@software{residuetrace2026,
  author = {0G-Bhqc},
  title = {ResidueTrace: Declared Residue Identifier Auditing},
  year = {2026},
  url = {https://github.com/0G-Bhqc/ResidueTrace}
}
```

## Community & license

- Bugs and usage questions: [GitHub Issues](https://github.com/0G-Bhqc/ResidueTrace/issues)
- Private vulnerability reports: [`SECURITY.md`](SECURITY.md)
- Community conduct: [`.github/CODE_OF_CONDUCT.md`](.github/CODE_OF_CONDUCT.md)
- Use synthetic fixtures in public reports; do not post private figures, tables, or structure files.

ResidueTrace is released under the [Zero-Clause BSD (0BSD)](LICENSE) license: use, copy, modify, and/or distribute the software for any purpose, with or without fee.

> **AI4S tool family**: [ThermoLit-Surveyor](https://github.com/0G-Bhqc/ThermoLit-Surveyor) · [fieldmate](https://github.com/0G-Bhqc/fieldmate) · [pfdenoise](https://github.com/0G-Bhqc/pfdenoise) · ResidueTrace
