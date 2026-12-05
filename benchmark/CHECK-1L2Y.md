# 1L2Y full-archive resolve check

`check_1l2y.py` is an optional, compact end-to-end check of the
`residuetrace resolve` verb against a **complete deposited structure** —
unlike the small excerpts in `data/`, which must not be treated as full
structures. 1L2Y is the Trp-cage miniprotein TC5b (structure publication
"Designing a 20-residue protein", Nat. Struct. Biol. 9, 425–430, 2002,
[DOI 10.1038/nsb798](https://doi.org/10.1038/nsb798), as recorded in the
deposited `_citation` block) and deposits 38 models of one 20-residue
polymer chain `A` (entity `1`, 11,552 `_atom_site` rows in total), so
every residue identifier exists
38 times over and only the model number separates them — a strong probe
of model scoping.

## What it does

1. Pins the **uncompressed** archive snapshot by SHA-256
   (`8face444…671`, archive revision dated 2024-05-01). A different
   revision is refused with exit 2 before anything is resolved.
2. Re-parses the raw `_atom_site`/`_entity` records **independently of
   the resolver** with Gemmi as the gold standard.
3. Streams 76 bidirectional claims through one `residuetrace resolve`
   process (auth direction `A:1` and label direction `A:20` for each of
   the 38 models) and verifies, per result: the claim echo, line number
   and structure digest; `status: unique`; and **every returned
   candidate field** — label chain/residue/entity, author address,
   `first_atom_site_row` and `observed_atom_rows` — against gold.
4. Confirms claims for all 38 models are covered, and that a claim in an
   undeclared namespace (`chain B`) is refused (exit 1, `unknown`),
   not answered by a neighboring model's residue.

## Usage

Download the archive once (e.g.
[1L2Y.cif.gz](https://files.rcsb.org/download/1L2Y.cif.gz), about 1.4 MB),
then from the repository root with ResidueTrace installed:

```sh
python -I benchmark/check_1l2y.py PATH/TO/1L2Y.cif.gz
```

Exit 0 and an `OK:` summary mean every field matched; any mismatch lists
the failing field per line and exits 1; a digest/entry mismatch exits 2.
The script needs no network and no path beyond its argument.

## Data provenance and boundaries

The data file is from the wwPDB archive under
[CC0 1.0](https://www.wwpdb.org/about/usage-policies); the repository
license does not change those terms; credit the original deposition and
publication (see above). The check verifies identifier interoperability
of the archived atom-site records only — it says nothing about
coordinates beyond row counting, covers a single entry, and does not
establish generalization to other structures or naming conventions.
