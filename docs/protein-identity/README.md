# 3B9F 五行节选：逐行核对 / Five-row 3B9F excerpt: line-by-line verification

本页是 [`docs/case-3b9f.md`](../case-3b9f.md) 的双语补充，不替代原页。原页给出高层错配结论；本页补充五行原始记录、逐行字段、插入码与 altLoc 的区别、缺链合成例，以及一个只用 Python 标准库的离线核对脚本。

This page is a bilingual companion to [`docs/case-3b9f.md`](../case-3b9f.md), not a replacement. The original page gives the high-level mismatch; this page adds the five raw records, a row-by-row field table, the distinction between insertion codes and altLoc, a synthetic missing-chain example, and an offline checker that uses only the Python standard library.

## 1. 范围与来源 / Scope and provenance

**中文**　本页只核对仓库内 `benchmark/data/3b9f.cif` 的五条 `ATOM` 记录（第 29–33 行，原子 ID 1035、1036、1057、1058、1072）。这是 3B9F 的五行节选：只保留一个聚合物实体（`_entity.id = 2`）、一个模型（model 1）和这五个原子。它不是完整 mmCIF 结构，也不是分子图像或生物功能证据，所有结论只适用于这五行。节选共 956 字节，SHA-256 为 `4328a7037e6f7f852312e640bcd1d9839ab99b786a03edb9f38d5b958d714bbc`。数据出处与档案版本见 [`benchmark/README.md`](../../benchmark/README.md)：节选原子记录来自 3B9F 档案，本页不复制外部图像。

**中文**　`B:74` 是节选中真实存在且能唯一解析的编号（对应 `H:78`、ASN）。把 `H:77A` 与 `B:74` 配对是**人工构造的错配演示**，不是原论文、原作者或 PDB 档案报告的错误；节选中的原子记录本身没有改动。

**English**　This page verifies only the five `ATOM` records in `benchmark/data/3b9f.cif` (file lines 29–33; atom IDs 1035, 1036, 1057, 1058, 1072). The file is a five-row excerpt from 3B9F: it retains one polymer entity (`_entity.id = 2`), one model (model 1), and these five atoms. It is not a complete mmCIF structure, a molecular image, or biological-function evidence, and every statement below is limited to these five rows. The excerpt is 956 bytes with SHA-256 `4328a7037e6f7f852312e640bcd1d9839ab99b786a03edb9f38d5b958d714bbc`. Provenance and archive revision are recorded in [`benchmark/README.md`](../../benchmark/README.md): the excerpt atom records come from the 3B9F archive, and this page does not reproduce external images.

**English**　`B:74` is a real, valid identifier in the excerpt (it maps to `H:78`, ASN). Pairing `H:77A` with `B:74` is a **constructed mismatch demonstration**, not an error reported by the original paper, the authors, or the PDB archive; the atom records in the excerpt are unchanged.

## 2. 与现有材料的关系 / Relation to existing materials

**中文**　先审阅了已有材料，本页只补空缺：`docs/case-3b9f.md` 已有 `H:77A` 与 `B:74` 的两行高层摘要；`tests/test_resolve.py` 已覆盖 `resolve` 的通用行为（含 `H:77A` 唯一、`H:77` 空插入码为 `unknown`、`B:74` 唯一）；`src/residuetrace/demo/teaching.cif` 是另一份合成教学夹具（其中 `H:77` 无插入码对应 `B:74`，不是 3B9F）。本页不改核心解析逻辑，也不改原例，只增加面向读者的五行证据、插入码与 altLoc 对照、缺链歧义合成例和独立离线脚本。

**English**　The existing materials were reviewed first, and this page only fills gaps: `docs/case-3b9f.md` already gives the two-row summary of `H:77A` versus `B:74`; `tests/test_resolve.py` already covers general `resolve` behavior (including `H:77A` uniqueness, `H:77` with an empty insertion code returning `unknown`, and `B:74` uniqueness); `src/residuetrace/demo/teaching.cif` is a separate synthetic teaching fixture (there, `H:77` without an insertion code maps to `B:74`, unlike 3B9F). This page changes neither the core parsing logic nor the original example; it adds the five-row evidence, the insertion-code versus altLoc comparison, the synthetic missing-chain example, and an independent offline checker.

## 3. 原始五行 / Raw five lines

文件 `benchmark/data/3b9f.cif` 第 29–33 行，按文件顺序原样列出：

The five `ATOM` records from `benchmark/data/3b9f.cif`, file lines 29–33, in file order:

```text
29  ATOM 1035 C CA A ARG B 2 73 A -4.110 25.998 -55.355 0.20 19.01 ? 77 ARG H CA 1
30  ATOM 1036 C CA B ARG B 2 73 A -4.119 26.009 -55.287 0.77 21.53 ? 77 ARG H CA 1
31  ATOM 1057 C CA A ASN B 2 74 ? -5.923 29.341 -55.742 0.35 20.71 ? 78 ASN H CA 1
32  ATOM 1058 C CA B ASN B 2 74 ? -5.898 29.211 -56.292 0.45 22.08 ? 78 ASN H CA 1
33  ATOM 1072 C CA . ILE B 2 75 ? -9.173 27.341 -55.927 1.00 21.60 ? 79 ILE H CA 1
```

## 4. 逐行核对表 / Line-by-line verification table

| 文件行<br>File line | 原子 ID<br>Atom ID | altLoc | 标准编号<br>Label chain:seq | 插入码<br>Ins. | 作者编号<br>Author chain:seq | 残基<br>Residue | 残基组<br>Group |
|---:|---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 29 | 1035 | A | B:73 | A | H:77 | ARG | G1 |
| 30 | 1036 | B | B:73 | A | H:77 | ARG | G1 |
| 31 | 1057 | A | B:74 | ?（无 / none） | H:78 | ASN | G2 |
| 32 | 1058 | B | B:74 | ?（无 / none） | H:78 | ASN | G2 |
| 33 | 1072 | . | B:75 | ?（无 / none） | H:79 | ILE | G3 |

**中文**　五条原子记录归并为三个残基观测：G1 含 1035（altLoc A）和 1036（altLoc B）两条记录，属于同一个残基 `H:77A = B:73 ARG`；G2 含 1057（altLoc A）和 1058（altLoc B），属于同一个残基 `H:78 = B:74 ASN`；G3 只有 1072（altLoc `.`），为 `H:79 = B:75 ILE`。因此原子行数是 5，残基观测数是 3，每个残基的观测原子行数依次为 2、2、1。`?` 在插入码列表示没有记录插入码；`.` 在 altLoc 列表示没有备选构象。

**English**　The five atom rows collapse into three residue observations: G1 contains 1035 (altLoc A) and 1036 (altLoc B), both belonging to the same residue `H:77A = B:73 ARG`; G2 contains 1057 (altLoc A) and 1058 (altLoc B), both belonging to `H:78 = B:74 ASN`; G3 contains only 1072 (altLoc `.`), which is `H:79 = B:75 ILE`. The atom-row count is therefore 5, the residue-observation count is 3, and the observed atom-row counts per residue are 2, 2, 1. `?` in the insertion column means no recorded insertion code; `.` in the altLoc column means no alternate conformation.

## 5. 三组编号核对 / Three crosswalk checks

| # | 图注声明<br>Figure claim | 表行声明<br>Table claim | 档案观测<br>Archive observation | 预期<br>Expected | 离线结果<br>Offline result |
|---:|---|---|---|---|---|
| 1 | model 1, H:77, ins A | model 1, B:73 | `H:77A` 与 `B:73` 都在原子 1035、1036 两行上；残基 ARG；两条 altLoc 记录属于同一残基 | 同一 / same | `verified`（PASS） |
| 2 | model 1, H:77, ins A | model 1, B:74 | `B:74` 单独可唯一解析为 `H:78`、ASN；与 `H:77A` 指向的 `B:73`、ARG 不同 | 有效但不同 / valid but different | `conflict`（PASS） |
| 3 | model 1, H:77, ins A | model 1, H:77, ins empty | 本节的五行中没有 `H:77` 无插入码的聚合物位点；不会回落到 `B:74` | 不猜测 / no fallback | `unknown`（PASS） |

**中文**　第 1 组说明 `H:77A` 与 `B:73` 是同一个残基：两个编号出现在同一批原子记录上，反向检查 `B:73 → H:77A` 也唯一。第 2 组说明一个编号“存在”不等于“指向目标”：`B:74` 确实存在且自身唯一，但它指向 `H:78`、ASN，与 `H:77A` 的 `B:73`、ARG 不同，所以配对时应报告冲突。第 3 组是插入码的负例：去掉 `H:77A` 的插入码 A 后，节选中没有该残基，结果是 `unknown`，不能擅自换成 `B:74`。

**English**　Check 1 shows that `H:77A` and `B:73` are the same residue: both identifiers occur on the same atom records, and the reverse check `B:73 → H:77A` is also unique. Check 2 shows that an identifier merely existing does not prove it is the target: `B:74` exists and resolves uniquely by itself, but it points to `H:78`, ASN, whereas `H:77A` points to `B:73`, ARG; the pair must therefore be reported as a conflict. Check 3 is the insertion-code negative control: after removing the insertion code A from `H:77A`, that residue is not observed in the excerpt, so the result is `unknown`; it must not be silently replaced by `B:74`.

## 6. 插入码与两种 altLoc 的区别 / Insertion code versus the two altLoc values

| 概念<br>Concept | CIF 列<br>Column | 本节选中的值<br>Values in this excerpt | 作用与边界<br>Role and boundary |
|---|---|---|---|
| 插入码<br>Insertion code | `_atom_site.pdbx_PDB_ins_code` | G1：1035、1036 均为 `A`；G2、G3：`?`（无记录） | 作者残基编号的一部分；`H:77A` 与 `H:77` 是不同声明。显式空插入码不是通配符，也不会自动回落到相邻编号。它不描述原子的备选位置。 |
| altLoc<br>Alternate location | `_atom_site.label_alt_id` | G1：1035 为 `A`、1036 为 `B`；G2：1057 为 `A`、1058 为 `B`；G3：1072 为 `.` | 原子级的备选构象标识；A/B 两行是同一个残基内同一个原子的两个位置，归并后仍是一个残基观测。altLoc 不改变链号或残基编号。 |
| 同一个字母 A<br>Same letter A | 两个不同的列<br>Two different columns | `H:77A` 末尾的 `A` 与原子 1035 的 `label_alt_id = A` | 字形相同、语义层不同：前者是插入码，后者是备选构象；不能按字符串直接比较。 |

**中文**　关键结论：G1 的两条原子记录有 altLoc A 和 B，但插入码都是 A；G2 的两条记录同样有 altLoc A/B，但插入码为空（`?`）。所以 **altLoc A/B 不会把一条残基拆成两个残基**；插入码才参与作者编号，`H:77A` 末尾的 A 不是 altLoc A。把 `H:77A` 的 A 当作 altLoc，或把原子 1035 的 altLoc A 当作插入码，都会得到错误的对应关系。

**English**　Key point: G1's two atom records carry altLoc A and B, but both carry insertion code A; G2's two records also carry altLoc A/B, but their insertion code is empty (`?`). Therefore **altLoc A/B does not split one residue into two residues**; the insertion code belongs to the author residue identifier, and the trailing A in `H:77A` is not altLoc A. Treating the A in `H:77A` as an altLoc, or treating atom 1035's altLoc A as an insertion code, produces a wrong correspondence.

## 7. 合成例：缺链歧义 / Synthetic example: missing-chain ambiguity

**中文**　`fixtures/missing-chain.cif` 是为本页人工编写的合成夹具（826 字节，SHA-256 `a2725254ce4f771249c563dafcafd5339bcacee9ec3a7b258050f82e506aa6d3`），不是 3B9F 或任何沉积记录。它只含两条 `ATOM` 记录，用同一条作者地址 `77A` 放在两条不同的链上：

**English**　`fixtures/missing-chain.cif` is a synthetic fixture written for this page (826 bytes, SHA-256 `a2725254ce4f771249c563dafcafd5339bcacee9ec3a7b258050f82e506aa6d3`), not 3B9F or any deposition. It contains only two `ATOM` records, placing the same author address `77A` on two different chains:

| 原子 ID<br>Atom ID | 作者编号<br>Author | 残基<br>Residue | 标准编号<br>Label | 实体<br>Entity |
|---:|---|---|---|---:|
| 9001 | H:77A | ARG | A:10 | 1 |
| 9002 | L:77A | ASN | B:20 | 2 |

| 声明<br>Claim | 结果<br>Status | 说明<br>Explanation |
|---|---|---|
| `{"model":1,"auth_seq_id":"77","ins_code":"A"}`（无链 / no chain） | `undeclared` | 声明不完整；ResidueTrace 不会默认某条链。按编号加插入码直接检索会得到 2 个候选（H:77A→ARG 与 L:77A→ASN），无法判断指向哪一个。 |
| `{"model":1,"auth_asym_id":"H","auth_seq_id":"77","ins_code":"A"}` | `unique` | H:77A → ARG，标准编号 A:10。 |
| `{"model":1,"auth_asym_id":"L","auth_seq_id":"77","ins_code":"A"}` | `unique` | L:77A → ASN，标准编号 B:20。 |

**中文**　这个合成例只隔离“缺链”问题：真实 3B9F 节选里只有作者链 H，所以省略链号看起来也许无害；但同一个 `77A` 在两条链上可以指向不同残基，任何工具都不应凭编号猜测。既有 `benchmark/README.md` 已把缺链图注列为 `insufficient`，本页的合成例把“为什么不能猜”具体化为两个候选。合成夹具与真实节选互相独立，不能把它的数值当作 3B9F 观测。

**English**　This synthetic example isolates the missing-chain problem: the real 3B9F excerpt contains only author chain H, so dropping the chain might look harmless; however, the same `77A` can designate different residues on two chains, and no tool should guess from the number alone. The existing `benchmark/README.md` already classifies a chainless figure annotation as `insufficient`; this page's synthetic example makes the reason concrete with two candidates. The synthetic fixture is independent of the real excerpt; its values are not 3B9F observations.

## 8. 复现与输入摘要 / Reproduce and input digests

从仓库根目录运行：

From the repository root:

```sh
python -I -B -X utf8 docs/protein-identity/verify_case.py
```

**中文**　脚本只读 `benchmark/data/3b9f.cif` 与 `fixtures/missing-chain.cif`，不联网、不导入 Gemmi/Pillow/ResidueTrace，也不需要安装依赖。它打印输入路径与 SHA-256、五行表格、15 项 PASS/FAIL 检查（11 项原始核对 + 4 项负例）与汇总；全部通过时退出码为 0。`--json` 可输出机器可读结果。该脚本只针对这两个固定小夹具，不是通用 mmCIF 解析器。输入摘要：3B9F 节选 956 字节、`4328a7…`；合成夹具 826 字节、`a27252…`。

**English**　The script reads only `benchmark/data/3b9f.cif` and `fixtures/missing-chain.cif`; it uses no network, does not import Gemmi, Pillow, or ResidueTrace, and needs no dependency installation. It prints the input paths and SHA-256 values, the five-row table, 15 PASS/FAIL checks (11 original checks + 4 negative checks), and a summary; exit code is 0 when all checks pass. `--json` emits a machine-readable result. The script is specific to these two fixed small fixtures, not a general mmCIF parser. Input digests: the 3B9F excerpt is 956 bytes, `4328a7…`; the synthetic fixture is 826 bytes, `a27252…`.

**中文**　脚本还在内存中从真实节选的字节派生四个被篡改的输入变体，并核对每个变体都会触发失败、不能被判定为通过：删除最后一条原子行（剩 4 条）、重复最后一条原子行（变 6 条）、只把第一个原子的 x 坐标 `-4.110` 改为 `-4.111`（字节与 SHA-256 变化，但五个被比对的编号字段不变）、在文件开头插入一个空行（五行移到第 30–34 行）。这些变体只存在于内存中，不写回磁盘，不是 3B9F 观测，也不是 `fixtures/missing-chain.cif` 合成例的一部分或替代；真实节选与合成夹具均保持原字节。在 `.ri-evidence` 下的临时副本中把节选分别替换为这四个变体后运行脚本，四次均以退出码 1 结束且没有异常回溯；临时副本已清理。

**English**　The script also derives four tampered input variants in memory from the real excerpt bytes and verifies that each must fail and cannot be accepted: remove the last atom row (4 remain), duplicate the last atom row (6 rows), change only the first atom's x coordinate from `-4.110` to `-4.111` (bytes and SHA-256 change while the five compared identifier fields stay the same), and insert one blank line at the top of the file (shifting the five rows to file lines 30–34). These variants exist only in memory, are never written to disk, are not 3B9F observations, and are neither part of nor a substitute for the `fixtures/missing-chain.cif` synthetic example; the real excerpt and synthetic fixture keep their original bytes. Running the script against temporary copies under `.ri-evidence` with the excerpt replaced by each variant exited 1 all four times with no traceback; the temporary copies were removed.

预期汇总 / Expected summary:

```text
PASS: 15 of 15 checks passed; 0 failed
```

初始 11 项运行记录保存在 [`.ri-evidence/verify_case.log`](.ri-evidence/verify_case.log)；加入四个负例后的 15 项运行记录保存在 [`.ri-evidence/verify_case.negatives.log`](.ri-evidence/verify_case.negatives.log)（本地日志，未随仓提交）；机器可读证据追加在 [`.ri-evidence/evidence.jsonl`](.ri-evidence/evidence.jsonl)（历史条目未改写）。

The initial 11-check run log is in [`.ri-evidence/verify_case.log`](.ri-evidence/verify_case.log); the 15-check run log after adding the four negatives is in [`.ri-evidence/verify_case.negatives.log`](.ri-evidence/verify_case.negatives.log) (local log, not committed); machine-readable evidence is appended to [`.ri-evidence/evidence.jsonl`](.ri-evidence/evidence.jsonl) without rewriting historical entries.

本机没有预装带 `gemmi` 的现成虚拟环境。补跑时复用了本机 `uv` 缓存中已解包的 `gemmi 0.7.5`（cp312）、Pillow 12.3.0 与 pytest 9.2.0，在项目证据目录内临时建立只含路径引用的隔离环境，未安装或下载任何包；运行记录见 [`.ri-evidence/core_runtime.log`](.ri-evidence/core_runtime.log)（本地日志，未随仓提交）：

- `python -I -B -m residuetrace audit src/residuetrace/demo/manifest.json --out <tmp>` → 退出码 `0`，`report.ok = true`，2 个 region 均为 `verified`。
- `python -I -B -m residuetrace resolve benchmark/data/3b9f.cif --sha256 4328a7…`（4 条声明）→ 退出码 `1`（符合预期：前三条 `unique`，第 4 条 `H:77` 空插入码为 `unknown`）。
- `python -I -B -m pytest -q -p no:cacheprovider tests benchmark` → `88 passed`，退出码 `0`。

No pre-installed virtual environment with `gemmi` was found. The rerun reused already-unpacked `gemmi 0.7.5` (cp312), Pillow 12.3.0, and pytest 9.2.0 from the local `uv` cache through a temporary path-only isolated environment inside this evidence directory; nothing was installed or downloaded. The run log is [`.ri-evidence/core_runtime.log`](.ri-evidence/core_runtime.log) (local log, not committed): `audit` exited `0` with `report.ok = true` and two `verified` regions; `resolve` on four claims exited `1` as expected (three `unique`, then `H:77` with an empty insertion code as `unknown`); the repository test run reported `88 passed` with exit `0`.

The temporary environment, audit outputs, pytest temporary directory, and bytecode cache were removed after the run.

## 9. 验证边界 / Verification boundaries

| 项目<br>Item | 状态<br>Status | 说明<br>Note |
|---|---|---|
| 五行节选 digest 与原子行 | PASS | `verify_case.py` 独立解析并比对 5 行、3 个残基观测、文件行 29–33。 |
| `H:77A` ↔ `B:73` 同一 | PASS | 双向唯一，均为 ARG；2 条 altLoc 原子记录归并为一个残基。 |
| `B:74` 有效但错配 | PASS | `B:74` 唯一指向 `H:78`、ASN；与 `H:77A → B:73` 判为冲突。 |
| 插入码 vs altLoc | PASS | G1 插入码 A、altLoc A/B；G2 插入码空、altLoc A/B；G3 altLoc `.`。 |
| 合成缺链歧义 | PASS | 无链声明 `undeclared`；按编号直查有 2 个候选；显式 H/L 各自唯一。 |
| 负例：缺失 / 重复 / 摘要变化 / 行号偏移 | PASS | 四个内存变体均被拒绝：缺失或重复原子行使 `excerpt.atom_rows`、`excerpt.residue_count` 等失败；仅改坐标使 `excerpt.digest` 失败；行号偏移使 `excerpt.file_lines` 失败。临时副本端到端运行四次均退出码 1、无异常回溯；真实节选与合成夹具未改动。 |
| ResidueTrace 核心 `audit` / `resolve`（复用 uv 缓存） | PASS | `audit` 退出码 0，`ok=true`，2 个 region 均 `verified`；`resolve` 4 条声明状态为 `unique, unique, unique, unknown`，退出码 1 符合预期。 |
| 仓库测试 `pytest`（复用 uv 缓存） | PASS | `88 passed in 31.88s`，退出码 0。 |
| 完整 3B9F 结构、图像像素、生物功能或原论文结论 | **NOT CLAIMED / 未主张** | 本页只覆盖五行节选中的编号对应；节选不是完整结构，也不能证明图像内容或生物学功能。 |
| 通用 mmCIF 解析或任意篡改检测 | **NOT CLAIMED / 未主张** | 脚本只针对固定节选、合成夹具与四个内存负例，不覆盖其他结构或数据库。 |

**中文**　本页区分“通过”“失败”和“未验证”：上表中的 PASS 行来自本目录离线脚本、核心命令与仓库测试的实际运行；本轮 15 项离线核对由固定 Anaconda Python 3.13.9 以 `-I -B -X utf8` 运行通过，未安装或下载任何依赖。此前标为未验证的核心运行与仓库测试已在复用本机 `uv` 缓存的环境中补跑并通过。未改动 `src/`、`tests/`、`docs/case-3b9f.md`、`benchmark/data/3b9f.cif`、合成夹具或任何其他项目/共享规划文件。

**English**　This page distinguishes pass, fail, and unverified: the PASS rows above come from actual runs of the offline script in this directory, the core commands, and the repository tests; this round's 15 offline checks passed under the fixed Anaconda Python 3.13.9 with `-I -B -X utf8`, with no dependency installed or downloaded. The core runtime and repository tests previously marked unverified were rerun using the local `uv` cache and passed. No changes were made to `src/`, `tests/`, `docs/case-3b9f.md`, `benchmark/data/3b9f.cif`, the synthetic fixture, any other project, or shared planning files.
