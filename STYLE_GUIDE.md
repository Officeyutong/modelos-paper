# ModelOS Paper Style Guide, Terminology Glossary & OSDI '27 Checklist

Single source of truth for writing hygiene in `modelos-paper`. Machine-checked by [`scripts/check_style.py`](scripts/check_style.py) using [`style/rules.json`](style/rules.json).

Run the full automated audit anytime:
```bash
python scripts/check_style.py
# or
make check
```

---

## 0. Voice & Tone Principle (写作基调)

- **Plain, direct, concrete English**: Prefer short sentences and direct verbs over stiff or bloated academic phrasing (e.g., prefer `but` / `while` over repeating `whereas`; say the concrete result instead of `answer RQ1 affirmatively`).
- **Clear stance and mild punch are welcome**: Strong, opinionated systems writing (e.g., `blind kernel`, `collapses into a pure function`, `fresh startup`, `bare metal`) reads like a human OSDI author and is **encouraged**, as long as claims are backed by measurements rather than empty hype (`groundbreaking`, `revolutionary`, `game-changer`).

---

## 1. Canonical Terminology Glossary (核心术语表)

Use **one** exact spelling and capitalization for each concept across all sections (`abstract` through `conclusion`):

| Canonical Term (Singular / Plural) | 中文对应 | Avoid / Drifted Variants | Notes |
| :--- | :--- | :--- | :--- |
| **ModOS** (`\sys{}`) | ModOS | `ModelOS`, `Modelos`, `Modos`, `mod-os` | Always use `\sys{}` in prose (double-blind submission name) |
| **Model Image** / **Model Images** | 模型镜像 | `model image(s)` | Core abstraction — keep capitalized |
| **Model Instance** / **Model Instances** | 模型实例 | `model instance(s)` | Core abstraction — keep capitalized |
| **Model Object** / **Model Objects** | 模型对象 | `model object(s)` | Core abstraction — keep capitalized |
| **Step** / **Steps** | 执行步 | — | Capitalize for the ModelOS abstraction; lowercase only for generic steps |
| **Relocatable Canonical Program(s)** | 可重定位规范程序 | `relocatable GPU program(s)`, `relocatable canonical program(s)` | Pick one canonical name everywhere |
| **Step Policy** / **Step Policies** | Step 策略 | `step policy`, `step policies` | Capitalize consistently |
| **VRAM / GPU memory** | 显存 | `device memory`, `video memory` | Both `GPU memory` and `VRAM` are allowed; expand `VRAM` on first body use |
| **user space** | 用户态 | `userspace`, `user-space` | Exception: proper noun `Checkpoint/Restore In Userspace (CRIU)` |
| **replayable page faults** | 可重放页故障 | `replayable faults` | Keep full form |
| **host** (single machine) / **server** (datacenter) | 主机 / 服务器 | `box`, `machine` | Avoid mixing `host`/`server`/`node` for the exact same entity |

### Acronyms Rule
- Define every non-trivial acronym on **first body appearance** (e.g., `GPFIFO`, `ACPI`, `E820`, `TTFT`, `TPOT`, `SLO`, `MTP`, `SLLM`, `NVFP4`, `VFIO`, `IOMMU`, `TLB`, `ABI`).
- Do **not** introduce undefined acronyms in the Abstract.

---

## 2. AI Cliché & Rhetoric Blacklist (AI 高频禁用词表)

### Tier 1 — Hard Ban (0 tolerance)
Only clear LLM clichés / empty hype words (normal systems prose like `leverage`, `utilize`, `seamless`, `unlocks`, `fresh`, `bare metal`, `heavyweight`, `lightweight`, `opaque` are **allowed**):
- Verbs: `delve`, `foster`, `underscore`, `harness`, `empower`, `spearhead`, `pave the way`, `shed light`, `bridge(s) the gap`
- Adjectives: `pivotal`, `paramount`, `holistic`, `intricate`, `nuanced`, `multifaceted`, `groundbreaking`, `revolutionary`, `unprecedented`, `transformative`, `burgeoning`, `bespoke`, `stark`, `ever-growing`, `rapidly evolving`
- Nouns: `tapestry`, `landscape`, `myriad`, `plethora`, `testament`, `catalyst`, `synergy`, `cornerstone`, `linchpin`, `bedrock`, `realm`, `ecosystem`, `blueprint`, `game-changer`
- Adverbs / transitions: `notably`, `importantly`, `crucially`, `dramatically`, `drastically`, `remarkably`, `effortlessly`, `elegantly`, `at its core`, `in essence`

### Tier 2 — Soft Watchlist (Frequency-capped)
- `whereas` (cap: **<= 6** in full paper)
- `crucial` (cap: **0**, except hardware brand `Crucial T710`)
- `cleanly` (cap: **<= 1**), `paradigm` (cap: **<= 1**), `affirmatively` (cap: **0**)

---

## 3. Strict Hyphen Whitelist Policy (连字符白名单规则)

- **Em-dashes (`---`, `—`, `–`)**: **BANNED (0 tolerance)**.
- **En-dashes (`--`)**: Allowed **only** for numeric ranges (e.g., `59.6--65.9~ms`).
- **Single hyphens (`-`) in prose**: **Whitelist-only**. Every hyphenated word outside LaTeX commands, labels/citations, TikZ code, and `\texttt{...}` must belong to:
  1. **Proper nouns / model & arch IDs**: `Qwen3-0.6B`, `Qwen3-8B`, `Qwen3.5-27B`, `Qwen3.8-Flash-Next`, `x86-64`, `Sarathi-Serve`, `usenix-2020-09`.
  2. **Minimal standard compounds** (hard budget `<= 8` unique terms across the entire paper): `first-class`, `end-to-end`, `real-time`, `zero-copy`, `open-source`, `read-only`, `fine-grained`, `coarse-grained`.
- Any unapproved/coined hyphenated word (e.g., `update-lived`) is an **ERROR**.

---

## 4. Jargon & Unconventional Terminology Statistics (非常规术语 / Jargon 统计)

Natural systems prose (`fresh`, `bare metal`, `heavyweight`, `lightweight`, `opaque`, `apples to apples`) is **allowed**. Focus strictly on **jargon & terminology discipline**:
1. **Ambiguous / non-standard jargon & informal shorthands (flag & verify)**: `stock` (e.g., "stock Linux" — specify exact version/config instead), `vanilla`, `off-the-shelf`, `out-of-the-box`, `bolted-on`, `shoehorned`, `duct-tape`, `plumbing`, `glue`, `hack`/`hacky`, `stop-the-world`, `black box`, and unexpanded shorthands like `ctx`, `tok`, `pts`.
2. **Domain & paper-specific jargon inventory**: `scripts/check_style.py` counts every specialized term (`park`/`wake`, `substrate`, `doorbell`, `runlist`, `slab`, `arena`, `tiering`, `headroom`, `recipe`, `operator bundle`, `passive data`, `libcuda`, `ioctl`, `GPFIFO`, `VFIO`, `IOMMU`, `NVFP4`, `UMWAIT`/`MWAIT`, `radix`, `prefill`/`decode`, etc.) along with its **first appearance** (`file:line`), so you can verify each term is clearly introduced and used consistently.
3. **Automatic discovery of unlisted rare terms**: Any uncommon word/shorthand outside standard English, the glossary, and the jargon inventory is automatically surfaced for review.

---

## 5. OSDI '27 Submission & Formatting Checklist

Per the [OSDI '27 Requirements for Authors](https://www.usenix.org/conference/osdi27/requirements-authors) & CFP:
- [ ] **Page limit**: `<= 12` single-spaced pages body (including figures & tables); unlimited extra pages strictly for **References**; **no appendices**.
- [ ] **Paper & layout**: US Letter (`8.5" x 11"`, `612 x 792 pt`), two columns, `7" x 9"` text block, `0.33"` column gap, 10pt Times Roman on 12pt leading via unmodified `usenix-2020-09.sty`.
- [ ] **Page numbers**: Enabled (`\pagestyle{plain}`) for submission.
- [ ] **No layout/font hacks**: No negative `\vspace`, no margin/leading overrides, avoid `\tiny`/`\scriptsize` in tables (prefer `\footnotesize` or `\small` for B&W print legibility without magnification), watch `\usepackage[font=small,skip=4pt]{caption}` (default skip is `10pt`).
- [ ] **B&W legibility**: All figures readable in grayscale (Okabe-Ito + hatches in `scripts/plot_figures.py`, TrueType `fonttype 42`, text `>= 7pt`).
- [ ] **Double-blind anonymization**: Replace `\author{Paper \#XXX}` with real HotCRP paper ID; empty PDF `/Author` & `/Title`; no acknowledgments, identifying URLs, or first-person self-citations.
- [ ] **OSDI '27 AI & Coding Agents Disclosure**: If coding agents/AI assisted in developing the system, disclose clearly (e.g., in Implementation) per OSDI '27 CFP policy.
