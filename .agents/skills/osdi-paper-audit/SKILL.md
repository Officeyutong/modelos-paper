---
name: osdi-paper-audit
description: >-
  Audits the ModelOS OSDI '27 LaTeX manuscript for canonical terminology consistency,
  AI-cliché blacklist violations, strict hyphen-whitelist compliance, unconventional
  or colloquial term statistics, acronym first-use definitions, and OSDI '27
  formatting and double-blind submission requirements. Use whenever editing paper
  sections, polishing prose, adding terminology, or preparing for submission.
---

# OSDI '27 Paper Audit Skill

Run this workflow before and after editing any `.tex` file in `modelos-paper`.

## Source-of-Truth Files

- Rules & lists: [style/rules.json](../../../style/rules.json)
- Human-readable guide: [STYLE_GUIDE.md](../../../STYLE_GUIDE.md)
- Automated checker: [scripts/check_style.py](../../../scripts/check_style.py)

## Procedure

1. **Run the automated audit**:
   ```bash
   python scripts/check_style.py
   ```
   (Use `--strict` to fail with a non-zero exit code on any hard `ERROR`, or `--json` for structured output.)

2. **Resolve all hard `ERROR`s first**:
   - **AI Blacklist (`ban`)**: Zero tolerance. Rewrite any flagged LLM cliché into direct systems prose.
   - **Strict Hyphen Whitelist**: Never introduce em-dashes (`---`, `—`), non-numeric en-dashes, or unwhitelisted hyphenated tokens (e.g., coined compounds like `update-lived`). Only proper nouns/model IDs and the minimal whitelisted standard compounds in `style/rules.json` are permitted.
   - **OSDI '27 Hard Format Rules**: Confirm US Letter (`612 x 792 pt`), unmodified `usenix-2020-09.sty`, `<= 12` body pages before References, no `\appendix`, page numbering enabled (`\pagestyle{plain}`), zero undefined references, and empty PDF `/Author` metadata.

3. **Review `WARN` items and unconventional-term statistics**:
   - **Glossary drift**: Standardize capitalization and preferred terms (`Model Image`, `Model Instance`, `Model Object`, `Step`, `Relocatable Canonical Program`, `Step Policy`, `VRAM`, `user space`).
   - **Voice & AI Soft Watchlist**: Keep prose plain, direct, and crisp; opinionated/punchy systems phrasing (`blind kernel`, `collapses into`, `fresh`, `bare metal`, `leverage`, `utilize`, `seamless`, `unlocks`) is welcome when backed by data. Only trim stiff/bloated LLM tells (`whereas <= 6`, `affirmatively`, `cleanly`, `paradigm`).
   - **Jargon & Unconventional Terminology**: Focus on ambiguous jargon (`stock`, `vanilla`, `bolted-on`) and informal shorthands (`ctx`, `tok`, `pts`), review the full domain-jargon inventory (counts + first appearance) to ensure every specialized term is defined on first use, and inspect any statistically discovered unlisted terms.
   - **Acronyms**: Expand any flagged undefined acronym on first body appearance.
   - **OSDI '27 Legibility & Policy**: Check `\scriptsize` tables for B&W print readability, verify `\author{Paper \#XXX}` is replaced with the real HotCRP ID before submission, and confirm whether an OSDI '27 AI/coding-agent disclosure is required in `sections/impl.tex`.

4. **Verify after edits**:
   Re-compile `main.pdf` (`make`) and re-run `python scripts/check_style.py --strict` to confirm 0 errors and valid 12-page body fit.
