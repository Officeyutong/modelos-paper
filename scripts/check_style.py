#!/usr/bin/env python3
"""Automated terminology, AI-blacklist, hyphen-whitelist, unconventional-term,
and OSDI '27 formatting checker for modelos-paper.

Zero third-party dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "style" / "rules.json"

# Standard academic + systems English vocabulary used for statistical discovery
# of rare / unconventional / colloquial terms. Intentionally compact and
# conservative so unusual words surface for human review.
STANDARD_VOCAB = set(
    """
    a about above across act acting action actions active adapt adapts add added adding
    addition additional address addresses addressing admission admit admits advance advances
    after again against ahead all allocate allocated allocates allocating allocation allocator
    allocators allow allowed allowing allows almost alone along alongside already also although
    always among an analysis analyze and another any appear appears application applications
    applied applies apply approach approaches arbitrary architecture architectures are area
    argue argues around arrival arrivals arrive arrives as assign assigned assignment
    assignments associate associated assume assumes assuming at attach attached attain
    attainment attempt attention avoid avoiding avoids
    back background backward balance balanced bandwidth bare base based baseline baselines
    batch batched batches batching be because become becomes been before begin beginning
    behind being below benchmark benchmarks beneath benefit benefits beside best better
    between beyond binary bind binding bindings bit bits block blocked blocking blocks boot
    booting both bound boundary boundaries break breakdown breaks buffer buffers build
    building builds built bursty busy but by byte bytes
    cache cached caches caching call called calling calls can candidate candidates cannot cap
    capable capacity capture captured captures capturing card care carry carrying case cases
    cause causes center central change changed changes changing channel channels check
    checkpoint checkpoints chunk chunked chunks class clean clear clearly client clients
    close closed closing cloud cluster clusters code cold collect column combine combined
    combines combining command commands common communicate communicates communication compact
    compare compared compares comparing comparison compile compiled compiles compiling
    complete completed completes completion complex complexity compose composed component
    components compute computing concurrent concurrently condition configuration confirm
    conflict connect connection consider consistent consolidate consolidates constant
    constants construct construction consume consumed consumes consuming contain contains
    content context contexts contiguous continue continues continuous continuously contrast
    contribute contribution contributions control controller controllers controls conventional
    conversion convert coordinate coordinates copy copying core cores correct cost costs could
    count counter counters counts couple coupled coupling cover covers crate crates create
    creates creating creation cross crossing crossings current currently cut cuts cycle cycles
    data datacenter datacenters dataplane dataplanes datapath date deadline deadlines decode
    decoding decompress decompression decouple decoupled decouples dedicate dedicated default
    defer define defined defines definition delay delays deliver delivered delivers demand
    demonstrate demonstrates dense dependency dependent deploy deployed deploying deployment
    deployments depth depths derive derived describe describes design designed detail details
    detect deterministic deterministically develop device devices differ difference different
    direct directly directory disable disabled disaggregate disaggregating disaggregation
    discover discovery discrete dispatch dispatches dispatching disrupt disruptive distribute
    distributed diverse divide do does domain dominant done double down draft drafting draw
    drive driven driver drivers drives driving drop due duplicate during dynamic dynamically
    each earlier early effect effective efficiency efficient eight either elastic eliminate
    eliminates eliminating else embed emit emitted emits empty enable enabled enables enabling
    end engine engines ensure ensures ensuring enter entire entries entry environment equal
    error errors establish establishing evaluate evaluated evaluates evaluation even event
    events every exact exactly example exceed exceeded exceeding exceeds except exclude
    exclusive exclusively execute executed executes executing execution exist existing exists
    expand expands expect expected expense expensive experiment experiments expert experts
    explicit explicitly expose exposed exposes extend extended extends extent extents extra
    face factor fail fails failure fair fall family families far fast faster fastest fault
    faults feature features feed few figure figures file files fill final finally find fine
    finish first fit five fix fixed flag flags flash fleet flexible float floating flow focus
    follow following follows footprint for force forced forces form format forward found
    foundation four fraction frame frames framework frameworks free frequency frequent from
    frontier full fully function functional functions future
    gain gained gains gap general generally generate generated generates generation geometry
    get give given gives global globally go goal goals good gradient gradients granularity
    graph graphs great greater group grouped groups grow growth guarantee guest guests
    half handle handles handling happen hardware has have having header heap heavy held help
    here heuristic heuristics hidden hierarchical hierarchy high higher highest hold holds
    host hosts hot hour how however hybrid
    identical identify identifies idle if ignore image images immediate immediately impact
    implement implementation implemented implementing implicit imply import imported improve
    improved improves improvement improvements in include included includes including incoming
    incur incurs independent independently index indexed indexing indicate individual infer
    inference info information init initial initialization initialize inline input inputs
    inside install instance instances instead instruction instructions integer integrate
    integrated integrates integration intel intend inter interface interfaces interference
    internal interrupt interrupts interval into introduce introduced introduces introduction
    invariant invoke invoked invokes involve involved isolate isolated isolates isolation issue
    issues it item items its itself
    job jobs join
    keep keeps keeping kernel kernels key keys kind know known knows
    label lack lacks language large larger largest last late latency later launch launches
    layer layered layers layout layouts lead leads leaf lease leased leases least leave leaves
    leaving left legacy length lengths less let lets level levels library lifecycle life light
    like likely limit limited limits line linear lines link linked linking list live load
    loaded loader loading loads local locate location locations lock locked locking lockless
    log logic long longer longest look loop loops low lower lowered lowering lowest
    machine machines main maintain maintained maintains major make makes making manage
    managed management manager manages many map mapped mapping mappings mark match matched
    matches matching matrix matter max maximum may mean means measure measured measurement
    measurements mechanism mechanisms median meet memory merge message meta metadata method
    methods metric metrics microsecond middle million minimal minimize minimum minor miss
    mismatch misses missing mix mixed mode model models modern modify module modules moment
    moments monitor more most motivate motivation move moved movement moves much multi
    multiple multiplex multiplexing must
    name namely narrow native natural near necessary need needed needs negotiate network
    networking never new next nine no node nodes non none normal not note nothing notice
    notification number numbers numeric numerical
    object objects objective objectives observe observed obtain occupy occupies occur occurs
    of off offer offload offloading offset offsets often on once one only open operate
    operates operating operation operational operations operator operators optimal optimize
    optimized optimizer option or order ordered ordering ordinary orient oriented origin
    original other others our out outcome outer output outputs outside over overall overhead
    overheads overlap overlapping own owned owner ownership owns
    pack package page paged pages pair paired paper parallel parameter parameters parse
    parsing part partial partition parts pass passed passes passing passthrough past patch
    patched patches patching path paths pattern patterns pause pay peak penalty penalties per
    percent percentage perform performance performed performs period periodic persist
    persistent phase phases physical pick pin pinned pinning pipeline pipelined pipelines place
    placed placement placements plain plane plan platform play plug point pointer pointers
    points policies policy poll polled polling pool poor port portion position positions
    possible post power practical practice pre precision predict prediction preempt preemption
    prefer prefill prefix prepare present presented preserve preserved preserves preserving
    pressure prevent previous primarily primary primitive primitives print prior priority
    priorities private problem problems procedure process processes processing produce produces
    product production profile program programs progress project prompt prompts propagate
    proper property protect protected protection protocol protocols prove provide provided
    provides public pull pure purpose push put
    quantify quantize quantized quantizing query queue queued queues quick quiet
    radix random range rate rates ratio raw reach read reading reads ready real realize
    realized really reason recall receive recent recently reclaim reclaimed reclaiming reclaims
    record recorded records recover recovery recurrent reduce reduced reduces reducing
    redundant refer reference referenced references region regions register registered regular
    related relation relative release relevant reliable relocate relocation remain remaining
    remains remote remove removed removes removing repeat repeated replace replaced replaces
    replacing replay replayable replays report reported represent representation represents
    request requests require required requires requiring research reserve reserved resident
    residency resolve resolves resource resources respect respond response rest restore result
    resulting results retain retained retaining retains return returned returns reuse reusable
    reused reuses review right ring rings rise root round rounds route routed router routing
    row rows rule rules run runlist runlists running runs runtime runtimes rust
    safe safely safety same sample scale scales scaling scenario schedule scheduled scheduler
    schedulers scheduling scheme scope scoped scratch second secondary seconds section sections
    see seek seem seen select selective self semantic semantically semantics semaphore
    semaphores send sent separate separated separates separating separation sequence sequences
    sequential serial serialize serialized series serve served server servers serves service
    services serving set sets setting setup seven several share shared sharing shift shifts
    short shorter shortest should show shown shows shrink shrinks side signal simple simpler
    simplest simplify simplifies simulate simultaneous simultaneously since single six size
    sized sizes skip sleep slice slices slow slower small smaller smallest snapshot snapshots
    so socket sockets software solution solve some sort source space span spans sparse
    special specialized specific specification specifications speed speeds speedup speedups
    spend split splits stage staged staging standalone standard start started starting starts
    startup state states static stay steady step steps still stop storage store stored stores
    strategy stream streaming streams strict strictly strong stronger structural structure
    structured study sub submit submission submissions submits subsystem subsystems succeed
    such suffer suffering sufficient sum summarize summarized summarizes summary support
    supported supporting supports surface swap switch switched switches switching symbol
    symmetric sync synchronize synchronization synchronous synchronously syscall syscalls
    system systems
    table tables tail take taken takes taking target targeted targets task tasks tear teardown
    technique techniques telemetry template templates ten tenant tensor tensors term terms
    test text than that the their them then there therefore these they thing think third this
    those though thousand thread threads three through throughput throughout thus tight time
    times timescale timestamp tiny title to today together token tokenizer tokens top total
    touch trace track trade tradeoff traditional traffic train training transfer transfers
    transformer transformers transition transitions translate translates translation transmit
    tree trees trigger triggered triggers true trust try tuning two type typed types typical
    ultra un under underlie underlying understand uniform unify unified unifies unit units
    unknown unless unlike unmap unnecessary until up update updated updates upon upper usage
    use used user users uses using usual usually
    valid value values variable variant variants vary vector vectors vendor vendors verify
    verified version versus via video view virtual visibility visible visit volume
    wait waiting waits wall want warm way ways we weight weights well what when whenever where
    whether which while who whole why wide width will window windows with within without word
    words work workaround workarounds worker workers working workload workloads worst would
    write writes written
    year yet yield zero
    """
    .split()
)


def strip_tikz_preserve_lines(raw: str) -> str:
    def _blank(m: re.Match) -> str:
        return "\n" * m.group(0).count("\n")

    return re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", _blank, raw, flags=re.S)


def extract_prose_lines(path: Path) -> List[Tuple[int, str, str]]:
    """Return list of (lineno, raw_no_comment, cleaned_prose) for a .tex file."""
    raw = path.read_text(encoding="utf-8")
    no_tikz = strip_tikz_preserve_lines(raw)
    result: List[Tuple[int, str, str]] = []
    for idx, line in enumerate(no_tikz.splitlines(), 1):
        no_comment = re.sub(r"(?<!\\)%.*", "", line)
        if not no_comment.strip():
            continue
        # Remove \hypersetup{...} including one level of nested braces
        cleaned = re.sub(r"\\hypersetup\{(?:[^{}]|\{[^{}]*\})*\}", " ", no_comment)
        # Remove LaTeX structural commands whose arguments are identifiers/paths
        cleaned = re.sub(
            r"\\(?:cite|ref|label|input|usepackage|documentclass|bibliographystyle|"
            r"bibliography|includegraphics|usetikzlibrary|pagestyle|"
            r"newcommand|setlength|addtolength|begin|end)\b"
            r"(?:\[[^\]]*\])?(?:\{[^}]*\})*",
            " ",
            cleaned,
        )
        # Replace \sys{} with ModelOS
        cleaned = re.sub(r"\\sys\{\}", "ModelOS", cleaned)
        cleaned = re.sub(r"\\sys\b", "ModelOS", cleaned)
        # Remove \texttt{...} identifiers (paths, symbols, crate names) from prose spelling/hyphen checks
        cleaned = re.sub(r"\\texttt\{[^}]*\}", " ", cleaned)
        # Remove inline math $...$
        cleaned = re.sub(r"\$[^$]*\$", " ", cleaned)
        # Unwrap simple formatting commands (\textbf{X} -> X)
        for _ in range(3):
            cleaned = re.sub(r"\\(?:textbf|textit|emph|text|mathrm)\{([^}]*)\}", r"\1", cleaned)
        # Strip remaining LaTeX command names
        cleaned = re.sub(r"\\[a-zA-Z]+\*?", " ", cleaned)
        cleaned = cleaned.replace("~", " ").replace("{", " ").replace("}", " ").replace("&", " ")
        result.append((idx, no_comment, cleaned))
    return result


def word_pattern(term: str) -> re.Pattern:
    escaped = re.escape(term)
    return re.compile(r"(?<![A-Za-z0-9])" + escaped + r"(?![A-Za-z0-9])", re.I)


def exact_case_pattern(term: str) -> re.Pattern:
    escaped = re.escape(term)
    return re.compile(r"(?<![A-Za-z0-9])" + escaped + r"(?![A-Za-z0-9])")


def check_glossary(files_prose: Dict[str, List[Tuple[int, str, str]]], rules: dict) -> dict:
    issues = []
    stats = {}

    for entry in rules["glossary"]["core_abstractions"]:
        canon = entry["canonical"]
        plural = entry.get("plural", canon)
        canon_hits = 0
        for rel, lines in files_prose.items():
            for idx, _, text in lines:
                canon_hits += len(exact_case_pattern(canon).findall(text))
                if plural != canon:
                    canon_hits += len(exact_case_pattern(plural).findall(text))
                # Abstract intentionally uses plain lowercase descriptions without internal jargon
                if rel == "sections/abstract.tex":
                    continue
                for var in entry.get("forbidden_variants", []):
                    for m in exact_case_pattern(var).finditer(text):
                        issues.append({
                            "severity": "WARN",
                            "category": "glossary_drift",
                            "file": rel,
                            "line": idx,
                            "found": m.group(0),
                            "expected": f"{canon} / {plural}",
                            "context": text.strip()[:140],
                        })
        stats[canon] = canon_hits

    for group in rules["glossary"]["consistency_groups"]:
        canon = group["canonical"]
        exceptions = group.get("exceptions", [])
        for rel, lines in files_prose.items():
            # Abstract intentionally avoids undefined acronyms like VRAM
            if rel == "sections/abstract.tex" and canon == "VRAM":
                continue
            for idx, _, text in lines:
                for var in group.get("variants_to_flag", []):
                    for m in word_pattern(var).finditer(text):
                        # Skip if inside an approved exception phrase
                        if any(ex.lower() in text.lower() for ex in exceptions):
                            continue
                        issues.append({
                            "severity": "WARN",
                            "category": "terminology_variant",
                            "file": rel,
                            "line": idx,
                            "found": m.group(0),
                            "expected": canon,
                            "context": text.strip()[:140],
                        })

    # Host / server / node distribution report
    machine_counts = Counter()
    for rel, lines in files_prose.items():
        for _, _, text in lines:
            for w in ("host", "hosts", "server", "servers", "node", "nodes"):
                machine_counts[w] += len(word_pattern(w).findall(text))

    return {
        "canonical_counts": stats,
        "machine_noun_counts": dict(machine_counts),
        "issues": issues,
    }


def check_blacklist(files_prose: Dict[str, List[Tuple[int, str, str]]], rules: dict) -> dict:
    ban_hits = []
    warn_summary = []

    for term in rules["ai_blacklist"]["ban"]:
        pat = word_pattern(term)
        for rel, lines in files_prose.items():
            for idx, _, text in lines:
                for m in pat.finditer(text):
                    ban_hits.append({
                        "severity": "ERROR",
                        "category": "ai_ban",
                        "term": term,
                        "file": rel,
                        "line": idx,
                        "context": text.strip()[:140],
                    })

    for item in rules["ai_blacklist"]["warn"]:
        term = item["term"]
        max_c = item["max_count"]
        exceptions = item.get("exceptions", [])
        pat = word_pattern(term)
        locs = []
        for rel, lines in files_prose.items():
            for idx, _, text in lines:
                # Mask exception phrases before matching
                masked = text
                for ex in exceptions:
                    masked = re.sub(re.escape(ex), " ", masked, flags=re.I)
                for _ in pat.finditer(masked):
                    locs.append(f"{rel}:{idx}")
        if len(locs) > max_c:
            warn_summary.append({
                "severity": "WARN",
                "category": "ai_warn",
                "term": term,
                "count": len(locs),
                "max_allowed": max_c,
                "reason": item["reason"],
                "locations": locs,
            })

    return {"ban_hits": ban_hits, "warn_over_cap": warn_summary}


def check_hyphens(files_prose: Dict[str, List[Tuple[int, str, str]]], rules: dict) -> dict:
    policy = rules["hyphen_policy"]
    wl_proper = set(policy["whitelist_proper_nouns"])
    wl_std = {w.lower() for w in policy["whitelist_standard_compounds"]}

    em_dash_hits = []
    en_dash_bad = []
    en_dash_ok = []
    unapproved = []
    approved_proper_used = Counter()
    approved_std_used = Counter()

    for rel, lines in files_prose.items():
        for idx, raw_line, text in lines:
            # Em-dash or unicode dashes
            if "---" in text or "\u2014" in text or "\u2013" in text:
                em_dash_hits.append({"file": rel, "line": idx, "context": text.strip()[:140]})

            # En-dash check
            for m in re.finditer(r"(\S*)--(\S*)", text):
                left, right = m.group(1), m.group(2)
                if re.search(r"\d$", left) and re.search(r"^\d", right):
                    en_dash_ok.append(f"{rel}:{idx} ({m.group(0)})")
                else:
                    en_dash_bad.append({"file": rel, "line": idx, "found": m.group(0), "context": text.strip()[:140]})

            # Single hyphenated tokens (exclude en/em dashes)
            text_no_multi = re.sub(r"--+", " ", text)
            for m in re.finditer(r"\b[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)?(?:-[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)?)+\b", text_no_multi):
                tok = m.group(0)
                # Ignore negative numbers or pure numeric ranges like 2020-09 if inside sty
                if re.fullmatch(r"\d+(?:-\d+)+", tok):
                    continue
                if tok in wl_proper:
                    approved_proper_used[tok] += 1
                elif tok.lower() in wl_std:
                    approved_std_used[tok.lower()] += 1
                else:
                    unapproved.append({
                        "severity": "ERROR",
                        "category": "hyphen_not_whitelisted",
                        "token": tok,
                        "file": rel,
                        "line": idx,
                        "context": text.strip()[:140],
                    })

    budget_exceeded = len(approved_std_used) > policy["max_unique_standard_compounds"]
    return {
        "em_dash_hits": em_dash_hits,
        "en_dash_non_numeric": en_dash_bad,
        "en_dash_numeric_ok": en_dash_ok,
        "unapproved_hyphens": unapproved,
        "approved_proper_used": dict(approved_proper_used.most_common()),
        "approved_standard_used": dict(approved_std_used.most_common()),
        "standard_budget_max": policy["max_unique_standard_compounds"],
        "standard_budget_exceeded": budget_exceeded,
    }


def check_unconventional_and_acronyms(files_prose: Dict[str, List[Tuple[int, str, str]]], rules: dict) -> dict:
    # 1. Ambiguous / non-standard jargon & informal shorthands watchlist (e.g., stock, vanilla, ctx, tok)
    jargon_hits = defaultdict(list)
    for term in rules["unconventional_terms"]["jargon_watchlist"]:
        pat = word_pattern(term)
        for rel, lines in files_prose.items():
            for idx, _, text in lines:
                if pat.search(text):
                    jargon_hits[term].append(f"{rel}:{idx}")

    # 2. Paper-specific / systems jargon inventory (with count + first appearance)
    tracked_hits = defaultdict(list)
    for term in rules["unconventional_terms"]["domain_jargon_inventory"]:
        pat = word_pattern(term)
        for rel in rules["paper_order"]:
            if rel not in files_prose:
                continue
            for idx, _, text in files_prose[rel]:
                for _ in pat.finditer(text):
                    tracked_hits[term].append(f"{rel}:{idx}")

    # 3. Statistical discovery of out-of-vocab / rare / unconventional jargon
    known_extra = set()
    for p in rules["hyphen_policy"]["whitelist_proper_nouns"]:
        for part in re.split(r"[-.]", p):
            known_extra.add(part.lower())
    for a in rules["acronyms"]["well_known_no_def_needed"]:
        known_extra.add(a.lower())
    # Common systems/paper proper nouns
    known_extra.update({
        "modelos", "linux", "vllm", "sglang", "llama", "cpp", "criu", "strata",
        "aegaeon", "kvcached", "serverlessllm", "orca", "distserve", "sarathi",
        "exokernel", "unikernel", "unikernels", "arrakis", "demikernel",
        "shenango", "caladan", "qwen", "qwen3", "deltanet", "adam", "geforce",
        "crucial", "mlperf", "libcuda", "ioctl", "gpfifo", "umwait", "mwait",
        "nvfp4", "vfio", "iommu", "kvm", "mps", "mtp", "sllm", "sse", "vfs",
        "tlb", "mmu", "dma", "vram", "ttft", "tpot", "slo", "llm", "llms",
        "moe", "kv", "abi", "acpi", "e820", "ukl", "e2e", "osdi", "usenix",
        "sosp", "eurosys", "asplos", "nsdi", "neurips", "isca", "xxx",
    })
    # Include tracked domain jargon & AI watchlist terms so discovery highlights *new* surprises
    tracked_set = {t.lower() for t in rules["unconventional_terms"]["domain_jargon_inventory"]}
    jargon_watch_set = {t.lower() for t in rules["unconventional_terms"]["jargon_watchlist"]}
    ai_watch_set = {it["term"].lower() for it in rules["ai_blacklist"]["warn"]}
    extra_std = {
        "abstract", "abstraction", "accelerate", "access", "account", "accumulate", "achieve",
        "activate", "activation", "adapter", "admit", "adopt", "advantage", "agent", "algorithm",
        "alter", "anonymous", "answer", "apples", "architectural", "ask", "assign", "assumption",
        "asynchronous", "atop", "attribution", "autoregressive", "auxiliary", "aware", "azure",
        "beat", "behavior", "blind", "bottleneck", "bring", "budget", "bundle", "burden", "burst",
        "bypass", "centric", "cheap", "cheaper", "coarse", "codebase", "collapse", "colocate", "colocated",
        "come", "competitive", "comprise", "conclusion", "concurrency", "confine", "confirm",
        "consecutive", "consequently", "consumption", "contend", "contract", "contrast",
        "conversely", "coordinate", "coordination", "corrupt", "critical", "deactivate",
        "deactivation", "decision", "declaration", "decompose", "delegate", "descriptor",
        "determine", "direction", "disk", "distinct", "distribute", "doubled", "earliest",
        "effectively", "elevate", "empirical", "emulation", "enforce", "engineer", "entangle",
        "enumeration", "equip", "equipped", "establish", "evict", "eviction", "examine",
        "executable", "experimental", "extension", "fence", "firmware", "foundation", "fracture",
        "fragile", "fresh", "fulfill", "gate", "gigabyte", "govern", "heat", "heavyweight",
        "hour", "hundred", "illustrate", "immutable", "instantiation", "interactive",
        "interprocess", "ioctl", "just", "justify", "lend", "leverage", "lifetime", "lightweight",
        "limitation", "logarithmic", "lookaside", "machinery", "manual", "mechanical", "merely",
        "metal", "microbenchmark", "microservice", "migration", "millisecond", "mixture",
        "multiprocessor", "mutually", "natively", "negligible", "onto", "opaque", "organize",
        "outperform", "panel", "passive", "pending", "percentile", "permanent", "philosophy",
        "pioneer", "plot", "plotted", "plus", "populate", "prebuilt", "preference", "processor",
        "promotion", "proprietary", "quantization", "question", "raise", "rapid", "rather",
        "recapture", "recurrence", "regime", "reinforce", "reproducible", "reservation",
        "restart", "resume", "retention", "role", "root", "safeguard", "satisfy", "scarce",
        "seamless", "seamlessly", "sensitive", "separable", "session", "shape", "shorten",
        "simply", "sit", "specialization", "specifically", "specify", "speculative", "stack",
        "stall", "steep", "stem", "stretch", "subsequent", "subset", "subtotal", "supply",
        "sustain", "sweep", "tenant", "testbed", "tie", "tied", "tier", "timing", "toggle",
        "tokenization", "tokenize", "trainable", "transient", "trap", "traverse", "treat", "trip",
        "trivial", "tune", "underneath", "unification", "unite", "unlock", "unpredictable",
        "untrusted", "upload", "urgent", "usable", "utilize", "validate", "violation", "whose",
        "ablation",
    }

    def is_known_word(w: str) -> bool:
        if (
            w in STANDARD_VOCAB
            or w in known_extra
            or w in tracked_set
            or w in jargon_watch_set
            or w in ai_watch_set
            or w in extra_std
        ):
            return True
        # Simple morphological stemming for plurals & regular verb forms
        candidates = []
        if w.endswith("ies") and len(w) > 4:
            candidates.append(w[:-3] + "y")
        if w.endswith("es") and len(w) > 4:
            candidates.append(w[:-2])
            candidates.append(w[:-1])
        if w.endswith("s") and len(w) > 3:
            candidates.append(w[:-1])
        if w.endswith("ing") and len(w) > 5:
            candidates.extend([w[:-3], w[:-3] + "e", w[:-4]])
        if w.endswith("ed") and len(w) > 4:
            candidates.extend([w[:-2], w[:-1], w[:-3]])
        return any(c in STANDARD_VOCAB or c in extra_std or c in tracked_set or c in known_extra for c in candidates)

    discovered = defaultdict(list)
    for rel, lines in files_prose.items():
        for idx, _, text in lines:
            for m in re.finditer(r"\b[A-Za-z][a-z]{2,}\b", text):
                w = m.group(0).lower()
                if is_known_word(w):
                    continue
                discovered[w].append(f"{rel}:{idx}")

    # 4. Acronym first-use definition check (reading order)
    well_known = set(rules["acronyms"]["well_known_no_def_needed"])
    first_seen = {}
    undefined_acronyms = []
    for rel in rules["paper_order"]:
        if rel not in files_prose:
            continue
        for idx, _, text in files_prose[rel]:
            for m in re.finditer(r"\b([A-Z][A-Z0-9]{1,})\b", text):
                acr = m.group(1)
                if acr in well_known or acr in first_seen:
                    continue
                # Check if defined right here as "(ACR)"
                window = text[max(0, m.start() - 60):min(len(text), m.end() + 10)]
                is_defined = bool(re.search(r"\(" + re.escape(acr) + r"\)", window))
                first_seen[acr] = {
                    "file": rel,
                    "line": idx,
                    "defined_on_first_use": is_defined,
                    "context": window.strip(),
                }
                if not is_defined and acr != "XXX":
                    undefined_acronyms.append({"acronym": acr, **first_seen[acr]})

    return {
        "jargon_watchlist_hits": {k: v for k, v in sorted(jargon_hits.items(), key=lambda x: -len(x[1]))},
        "domain_jargon_inventory": {
            k: {"count": len(v), "first": v[0]}
            for k, v in sorted(tracked_hits.items(), key=lambda x: -len(x[1]))
        },
        "discovered_unconventional": {k: v for k, v in sorted(discovered.items(), key=lambda x: (len(x[1]), x[0]))},
        "undefined_acronyms": undefined_acronyms,
    }


def check_osdi27_format(rules: dict) -> dict:
    cfg = rules["osdi27_format"]
    checks = []

    def record(name: str, status: str, detail: str):
        checks.append({"check": name, "status": status, "detail": detail})

    # 1. main.tex documentclass, style, page numbers, anonymization
    main_tex = (ROOT / "main.tex").read_text(encoding="utf-8")
    main_clean = re.sub(r"(?<!\\)%.*", "", main_tex)

    dc_m = re.search(r"\\documentclass\[([^\]]*)\]\{([^}]+)\}", main_clean)
    if dc_m:
        opts = [o.strip() for o in dc_m.group(1).split(",")]
        cls = dc_m.group(2).strip()
        missing = [o for o in cfg["required_documentclass_options"] if o not in opts]
        if cls == "article" and not missing:
            record("Document class", "PASS", f"article with [{dc_m.group(1)}]")
        else:
            record("Document class", "ERROR", f"class={cls}, missing opts={missing}")
    else:
        record("Document class", "ERROR", "Missing \\documentclass[letterpaper,twocolumn,10pt]{article}")

    if f"\\usepackage{{{cfg['required_style']}}}" in main_clean:
        record("USENIX style package", "PASS", f"Uses {cfg['required_style']}.sty")
    else:
        record("USENIX style package", "ERROR", f"Missing \\usepackage{{{cfg['required_style']}}}")

    # Verify usenix-2020-09.sty core geometry untouched
    sty_path = ROOT / f"{cfg['required_style']}.sty"
    if sty_path.exists():
        sty = sty_path.read_text(encoding="utf-8", errors="replace")
        geom_ok = (
            r"\setlength{\textheight}{9.0in}" in sty
            and r"\setlength{\textwidth}{7.00in}" in sty
            and r"\setlength{\columnsep}{0.33in}" in sty
            and r"\usepackage{mathptmx}" in sty
        )
        record(
            "USENIX geometry (7x9in, 0.33in gap, Times)",
            "PASS" if geom_ok else "ERROR",
            "Standard usenix-2020-09.sty geometry verified" if geom_ok else "Geometry modified in .sty",
        )

    if r"\pagestyle{plain}" in main_clean and r"\pagestyle{empty}" not in main_clean:
        record("Page numbering", "PASS", "\\pagestyle{plain} enabled (required for review)")
    else:
        record("Page numbering", "ERROR", "Submission must have page numbers (\\pagestyle{plain})")

    # Caption skip tweak
    cap_m = re.search(r"\\usepackage\[([^\]]*)\]\{caption\}", main_clean)
    if cap_m and "skip=" in cap_m.group(1):
        record(
            "Caption spacing",
            "WARN",
            f"main.tex overrides caption skip ({cap_m.group(1)}); confirm compliant with USENIX no-squeeze rule",
        )
    else:
        record("Caption spacing", "PASS", "Default caption spacing")

    # Author placeholder & anonymization
    if re.search(r"Paper\s*\\?#XXX|XXX", main_clean):
        record("Submission Paper ID", "WARN", "main.tex still has placeholder 'Paper #XXX' — replace with HotCRP ID before submitting")
    else:
        record("Submission Paper ID", "PASS", "No XXX placeholder in main.tex")

    # Check all tex files for spacing hacks, tiny/scriptsize, appendix, acknowledgments, URLs
    tex_files = [ROOT / p for p in rules["paper_order"] if (ROOT / p).exists()]
    table_small_fonts = []
    spacing_hacks = []
    appendix_hits = []
    anon_risks = []
    ai_disclosure_found = False

    for tf in tex_files:
        rel = str(tf.relative_to(ROOT)).replace("\\", "/")
        raw = tf.read_text(encoding="utf-8")
        no_tikz = strip_tikz_preserve_lines(raw)
        for idx, line in enumerate(no_tikz.splitlines(), 1):
            s = re.sub(r"(?<!\\)%.*", "", line)
            if not s.strip():
                continue
            if re.search(r"\\(?:tiny|scriptsize)\b", s):
                table_small_fonts.append(f"{rel}:{idx}")
            if re.search(r"\\vspace\s*\{[^}]*-[^}]*\}|\\(?:linespread|baselinestretch)\b", s):
                spacing_hacks.append(f"{rel}:{idx}: {s.strip()}")
            if re.search(r"\\appendix\b", s):
                appendix_hits.append(f"{rel}:{idx}")
            if re.search(r"\\section\*?\{[^}]*Acknowledg|in our previous work|github\.com|gitlab\.com", s, re.I):
                anon_risks.append(f"{rel}:{idx}: {s.strip()}")
            if re.search(r"coding agent|AI[- ]assist|LLM[- ]assist|generative AI", s, re.I):
                ai_disclosure_found = True

    record("No appendices", "PASS" if not appendix_hits else "ERROR", "None found" if not appendix_hits else f"Found at {appendix_hits}")
    record("No negative vspace / leading hacks", "PASS" if not spacing_hacks else "ERROR", "None found" if not spacing_hacks else "; ".join(spacing_hacks))
    record(
        "Table/body font legibility (>= footnotesize)",
        "PASS" if not table_small_fonts else "WARN",
        "No \\tiny or \\scriptsize outside TikZ"
        if not table_small_fonts
        else f"Found \\scriptsize/\\tiny (7pt) at {', '.join(table_small_fonts)} — OSDI '27 requires B&W legibility without magnification",
    )
    record("Double-blind text scan", "PASS" if not anon_risks else "WARN", "No identifying URLs/acknowledgments/first-person self-cites" if not anon_risks else "; ".join(anon_risks))

    # 2. Check main.log & main.pdf
    log_path = ROOT / "main.log"
    if log_path.exists():
        log = log_path.read_text(encoding="utf-8", errors="replace")
        tot_m = re.search(r"Output written on main\.pdf \((\d+) pages", log)
        total_pages = int(tot_m.group(1)) if tot_m else None
        bbl_idx = log.find("main.bbl")
        body_pages = None
        if bbl_idx != -1:
            nums = [int(n) for n in re.findall(r"\[(\d+)\b", log[:bbl_idx])]
            if nums:
                body_pages = max(nums)
        if body_pages is not None:
            status = "PASS" if body_pages <= cfg["max_body_pages"] else "ERROR"
            record(
                "Page limit (<= 12 body pages + refs)",
                status,
                f"Body = {body_pages} pages (limit {cfg['max_body_pages']}), Total with refs = {total_pages} pages",
            )
        else:
            record("Page limit", "WARN", f"Could not determine body/ref boundary from main.log (total={total_pages})")

        overfull = re.findall(r"Overfull \\hbox.*", log)
        undef = re.findall(r"LaTeX Warning:.*(?:undefined|multiply defined).*", log)
        record("Zero Overfull hbox", "PASS" if not overfull else "WARN", f"{len(overfull)} overfull hbox warnings")
        record("Zero undefined/dup references", "PASS" if not undef else "ERROR", f"{len(undef)} warnings")
    else:
        record("Build log check", "WARN", "main.log not found; compile paper to verify page count")

    pdf_path = ROOT / "main.pdf"
    if pdf_path.exists():
        raw_pdf = pdf_path.read_bytes()
        mboxes = sorted({m.decode("latin1") for m in re.findall(rb"/MediaBox\s*\[([^\]]+)\]", raw_pdf)})
        letter_ok = any(f"{cfg['letter_width_pt']} {cfg['letter_height_pt']}" in mb for mb in mboxes)
        record("PDF US Letter (8.5 x 11 in)", "PASS" if letter_ok else "ERROR", f"MediaBox={mboxes}")
        authors = [v.decode("latin1", errors="replace") for v in re.findall(rb"/Author\s*\(([^)]*)\)", raw_pdf)]
        non_empty_authors = [a for a in authors if a.strip()]
        record(
            "PDF metadata anonymization",
            "PASS" if not non_empty_authors else "ERROR",
            "PDF /Author metadata is empty" if not non_empty_authors else f"Non-empty /Author: {non_empty_authors}",
        )

    # 3. Figure script B&W & fonttype check
    plot_py = ROOT / "scripts" / "plot_figures.py"
    if plot_py.exists():
        ptxt = plot_py.read_text(encoding="utf-8")
        has_ft42 = '"pdf.fonttype": 42' in ptxt
        has_hatch = "hatch=" in ptxt
        fsize_vals = [float(x) for x in re.findall(r"fontsize\s*=\s*([0-9.]+)|labelsize\s*=\s*([0-9.]+)", ptxt) for x in x if x]
        min_fs = min(fsize_vals) if fsize_vals else 0.0
        ok = has_ft42 and has_hatch and min_fs >= cfg["min_figure_font_pt"]
        record(
            "Figures B&W legibility & embedded fonts",
            "PASS" if ok else "WARN",
            f"fonttype42={has_ft42}, hatches={has_hatch}, min_font={min_fs:.1f}pt",
        )

    # 4. OSDI '27 AI & coding agent disclosure reminder
    record(
        "OSDI '27 AI/coding-agent disclosure check",
        "PASS" if ai_disclosure_found else "INFO",
        "Disclosure text detected"
        if ai_disclosure_found
        else "No AI/coding-agent disclosure in Implementation — per OSDI '27 CFP, add disclosure ONLY if coding agents assisted system development",
    )

    return {"checks": checks}


def print_report(report: dict) -> Tuple[int, int]:
    errors = 0
    warns = 0

    print("=" * 76)
    print("MODELOS PAPER AUDIT REPORT (Glossary / Blacklist / Hyphens / Terms / OSDI '27)")
    print("=" * 76)

    # 1. Glossary
    g = report["glossary"]
    print("\n[1] CANONICAL TERMINOLOGY GLOSSARY")
    print("  Core abstraction counts:", ", ".join(f"{k}={v}" for k, v in g["canonical_counts"].items()))
    print("  Machine noun mix:       ", ", ".join(f"{k}={v}" for k, v in g["machine_noun_counts"].items() if v))
    if not g["issues"]:
        print("  PASS: No glossary drift detected.")
    else:
        print(f"  WARN: {len(g['issues'])} glossary/terminology drift hits:")
        warns += len(g["issues"])
        for it in g["issues"]:
            print(f"    - {it['file']}:{it['line']}  found={it['found']!r} -> prefer {it['expected']!r}")

    # 2. AI Blacklist
    b = report["ai_blacklist"]
    print("\n[2] AI CLICHE & RHETORIC BLACKLIST")
    if not b["ban_hits"]:
        print("  PASS: 0 hard-banned AI clichés found.")
    else:
        errors += len(b["ban_hits"])
        print(f"  ERROR: {len(b['ban_hits'])} hard-banned AI clichés found:")
        for it in b["ban_hits"]:
            print(f"    - {it['file']}:{it['line']}  [{it['term']}]  {it['context']}")
    if not b["warn_over_cap"]:
        print("  PASS: All soft-watchlist words within frequency caps.")
    else:
        warns += len(b["warn_over_cap"])
        print(f"  WARN: {len(b['warn_over_cap'])} watchlist words exceed frequency cap:")
        for it in b["warn_over_cap"]:
            locs = ", ".join(it["locations"][:6]) + (" ..." if len(it["locations"]) > 6 else "")
            print(f"    - {it['term']:15s} count={it['count']} (cap={it['max_allowed']}): {it['reason']}")
            print(f"      locs: {locs}")

    # 3. Hyphen Whitelist
    h = report["hyphens"]
    print("\n[3] STRICT HYPHEN WHITELIST")
    print("  Approved proper nouns used:     ", h["approved_proper_used"] or "(none)")
    print(f"  Approved standard compounds ({len(h['approved_standard_used'])}/{h['standard_budget_max']}):", h["approved_standard_used"] or "(none)")
    print("  Numeric-range en-dashes (--):   ", len(h["en_dash_numeric_ok"]), h["en_dash_numeric_ok"])
    if h["em_dash_hits"]:
        errors += len(h["em_dash_hits"])
        print(f"  ERROR: {len(h['em_dash_hits'])} em-dash/unicode-dash hits:")
        for it in h["em_dash_hits"]:
            print(f"    - {it['file']}:{it['line']}  {it['context']}")
    if h["en_dash_non_numeric"]:
        errors += len(h["en_dash_non_numeric"])
        print(f"  ERROR: {len(h['en_dash_non_numeric'])} non-numeric en-dash hits:")
        for it in h["en_dash_non_numeric"]:
            print(f"    - {it['file']}:{it['line']}  {it['found']}")
    if h["unapproved_hyphens"]:
        errors += len(h["unapproved_hyphens"])
        print(f"  ERROR: {len(h['unapproved_hyphens'])} UNAPPROVED hyphenated tokens (not in whitelist):")
        for it in h["unapproved_hyphens"]:
            print(f"    - {it['file']}:{it['line']}  token={it['token']!r}  | {it['context']}")
    else:
        print("  PASS: All hyphenated prose tokens are whitelisted.")
    if h["standard_budget_exceeded"]:
        errors += 1
        print(f"  ERROR: Unique standard hyphenated compounds exceed budget ({h['standard_budget_max']}).")

    # 4. Unconventional Jargon & Acronyms
    u = report["unconventional"]
    print("\n[4] JARGON, UNCONVENTIONAL TERMS & ACRONYMS")
    if u["jargon_watchlist_hits"]:
        warns += len(u["jargon_watchlist_hits"])
        print(f"  WARN: {len(u['jargon_watchlist_hits'])} ambiguous jargon / informal shorthand hits (e.g., stock, ctx, tok):")
        for term, locs in u["jargon_watchlist_hits"].items():
            preview = ", ".join(locs[:5]) + (" ..." if len(locs) > 5 else "")
            print(f"    - {term:20s} ({len(locs):2d}): {preview}")
    else:
        print("  PASS: 0 ambiguous jargon / informal shorthand hits.")

    print("\n  Domain & paper-specific jargon inventory (count, first appearance):")
    for k, meta in u["domain_jargon_inventory"].items():
        print(f"    - {k:20s}: {meta['count']:2d}  (first: {meta['first']})")

    if u["discovered_unconventional"]:
        print(f"\n  Statistically discovered rare / unlisted terms ({len(u['discovered_unconventional'])} unique):")
        for w, locs in u["discovered_unconventional"].items():
            preview = ", ".join(locs[:4]) + (" ..." if len(locs) > 4 else "")
            print(f"    - {w:22s} ({len(locs):2d}): {preview}")
    else:
        print("\n  PASS: 0 unlisted rare/unconventional terms discovered.")

    if u["undefined_acronyms"]:
        warns += len(u["undefined_acronyms"])
        print(f"\n  WARN: {len(u['undefined_acronyms'])} acronyms not explicitly expanded on first use:")
        for it in u["undefined_acronyms"]:
            print(f"    - {it['acronym']:10s} first at {it['file']}:{it['line']} | {it['context']}")
    else:
        print("\n  PASS: All non-trivial acronyms expanded on first use.")

    # 5. OSDI '27 Format Checks
    o = report["osdi27_format"]
    print("\n[5] OSDI '27 FORMATTING & SUBMISSION COMPLIANCE")
    for c in o["checks"]:
        st = c["status"]
        if st == "ERROR":
            errors += 1
        elif st == "WARN":
            warns += 1
        print(f"  [{st:5s}] {c['check']}: {c['detail']}")

    print("\n" + "=" * 76)
    print(f"SUMMARY: {errors} ERROR(s), {warns} WARN(s)")
    print("=" * 76)
    return errors, warns


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit modelos-paper style, terms, hyphens, and OSDI '27 compliance.")
    parser.add_argument("--json", action="store_true", help="Emit full JSON report to stdout")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any ERROR is found")
    args = parser.parse_args()

    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    files_prose: Dict[str, List[Tuple[int, str, str]]] = {}
    for rel in rules["paper_order"]:
        p = ROOT / rel
        if p.exists():
            files_prose[rel] = extract_prose_lines(p)

    report = {
        "glossary": check_glossary(files_prose, rules),
        "ai_blacklist": check_blacklist(files_prose, rules),
        "hyphens": check_hyphens(files_prose, rules),
        "unconventional": check_unconventional_and_acronyms(files_prose, rules),
        "osdi27_format": check_osdi27_format(rules),
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    errors, _ = print_report(report)
    if args.strict and errors > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
