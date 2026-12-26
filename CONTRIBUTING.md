# Contributing to ResidueTrace

ResidueTrace checks declared residue identifiers against a supplied structure.
It does not infer claims from image pixels. Contributions should preserve that
distinction and make ambiguous or missing evidence explicit rather than guessed.

## Before you start

Read [README.md](README.md), [docs/reference.md](docs/reference.md), and
[benchmark/README.md](benchmark/README.md). Open an issue before substantial
changes to input formats, identifier resolution, verdict semantics, or the
report contract.

Please do not submit private figures, unpublished tables, personal data, or
structure files you do not have the right to redistribute. Use the synthetic
demo fixtures for tests whenever possible.

## Development setup

Python 3.11+ is required. From the repository root:

```bash
python -m pip install -e '.[test]'
python -m pytest
```

Keep new logic covered by tests that run offline. For parser or resolver changes,
include:

- a valid reference with a known expected residue;
- an ambiguous or missing reference;
- malformed input and the expected exit status;
- a hash mismatch when archive integrity is relevant.

Do not convert an unresolved claim into a guessed match. Preserve the declared
identifier in outputs and keep scientific examples clearly separated from
claims about real publications.

## Pull requests

Use a focused branch and this description structure:

1. **Summary** — problem and proposed change.
2. **Scope** — affected formats/modules and explicit non-goals.
3. **Validation** — commands, environment, results, and skipped checks.
4. **Limitations** — unverified formats, platforms, or evidence.
5. **AI assistance** — tools used and their role.

CI must pass. Changes to output schemas or exit codes require documentation and
compatibility notes. Report vulnerabilities privately via [SECURITY.md](SECURITY.md).
