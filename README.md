# ResidueTrace

[![tests](https://github.com/0G-Bhqc/ResidueTrace/actions/workflows/tests.yml/badge.svg)](https://github.com/0G-Bhqc/ResidueTrace/actions/workflows/tests.yml)
[![License: 0BSD](https://img.shields.io/badge/License-0BSD-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-green.svg)](https://www.python.org/)
[![Code of conduct](https://img.shields.io/badge/Code%20of%20Conduct-Contributor%20Covenant-ff69b4.svg)](.github/CODE_OF_CONDUCT.md)
[![Contributing](https://img.shields.io/badge/Contributing-Welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Security](https://img.shields.io/badge/Security-Policy-blue.svg)](SECURITY.md)

**Does the residue marked in your figure match the one in your results table?** ResidueTrace checks both references against the same protein structure and shows which residue each one identifies.

[Read the worked example](docs/case-3b9f.md) · [Try it locally](#try-it-locally) · [简体中文](README.zh-CN.md)

![In 3B9F, figure label H:77A matches table label B:73. Replacing B:73 with B:74 changes the verdict to conflict.](docs/assets/residue-comparison.svg)

In structure **3B9F**, the authors’ numbering calls one residue `H:77A`; the archive’s standard numbering calls it `B:73`. Both are correct. Change the table entry to `B:74` and it still **looks valid**, but now it points to a different residue. The identifiers are from the archive; the mismatch is an example, not a reported error in the paper.

## What you get

Give ResidueTrace an annotated figure, a CSV table and an mmCIF structure, linked by a [small manifest](src/residuetrace/demo/manifest.json). It checks the **declared identifiers**, not the image pixels. If a chain is missing or a reference is ambiguous, it won't guess.

- **For authors and reviewers:** open the offline HTML report, compare the two identifiers, and follow a figure box to its exact table row. [Download a sample report](docs/examples/3b9f-conflict.html?raw=1) and open it in your browser.
- **For analysis pipelines:** read the same verdicts and supporting records as JSON. The [input and output reference](docs/reference.md) covers formats, statuses and exit codes.

## What counts as observed

Gemmi reads one data block from plain mmCIF or a gzip-compressed archive (`.cif.gz`). For gzip, pin the SHA-256 of the downloaded **compressed bytes**, not the unpacked text. Integrity is checked before decompression; gzip data is recognized by its header and limited to 256 MiB of expanded content. No file is unpacked to disk. V1 requires `_entity.id,type` and the following `_atom_site` columns: `label_entity_id`, `label_asym_id`, `label_seq_id`, `label_comp_id`, `auth_asym_id`, `auth_seq_id`, `pdbx_PDB_ins_code`, `pdbx_PDB_model_num`, `Cartn_x`, `Cartn_y`, `Cartn_z`, `occupancy`.

## Try it locally

Requires Python 3.11+. Run these commands in a Python environment of your choice:

```sh
git clone https://github.com/0G-Bhqc/ResidueTrace.git
cd ResidueTrace
python -m pip install .
python -m residuetrace demo --out out/demo
```

Open `out/demo/report.html`. The included teaching example is synthetic and should pass. To see an intentional mismatch before installing anything, [inspect the 3B9F evidence](docs/case-3b9f.md). The audit runs offline; installing dependencies may require a connection. Reports embed the supplied figure and table fields, so share them as carefully as the originals.

For scripts and pipelines that resolve individual identifier claims without figures, CSV, or HTML, see [docs/resolve.md](docs/resolve.md): `residuetrace resolve STRUCTURE --sha256 SHA` reads one JSON claim per stdin line and writes one JSON result per line to stdout — exit `0` when every claim is unique, `1` when any line is unresolved, `2` for bad input or a hash mismatch.

[Benchmark and data provenance](benchmark/README.md) · [API and file formats](docs/reference.md) · [0BSD software license](LICENSE)

## Requirements

- Python 3.11 or newer (`requires-python = ">=3.11"` in `pyproject.toml`).
- Runtime dependencies, installed by `python -m pip install .`: `gemmi>=0.7,<0.8` and `Pillow>=10,<13`.
- The test suite uses the optional `test` extra (`pytest>=8,<10`); CI runs the `tests` workflow on Ubuntu and Windows with Python 3.11.

## Community and support

- Bugs, feature proposals, and usage questions: [GitHub Issues](https://github.com/0G-Bhqc/ResidueTrace/issues)
- Development setup, test expectations, and PR structure: [CONTRIBUTING.md](CONTRIBUTING.md)
- Private vulnerability reports: [SECURITY.md](SECURITY.md)
- Community behavior: [CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- Use synthetic fixtures in public reports; do not post private figures, tables, or structure files.

## License

Released under the [Zero-Clause BSD (0BSD)](LICENSE) license: use, copy, modify, and/or distribute this software for any purpose, with or without fee.

> **AI4S tool family**: this repo is part of a "deterministic verification" line —
> [ThermoLit-Surveyor](https://github.com/0G-Bhqc/ThermoLit-Surveyor) (research-loop agent) ·
> [fieldmate](https://github.com/0G-Bhqc/fieldmate) (physics guardrails for agents) ·
> [pfdenoise](https://github.com/0G-Bhqc/pfdenoise) (physics-prior denoising benchmark) ·
> ResidueTrace (evidence auditing).
