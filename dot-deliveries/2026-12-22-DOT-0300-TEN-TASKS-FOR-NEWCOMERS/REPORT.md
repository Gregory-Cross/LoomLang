# SEALED — bounded contribution drafts and two desk trials
**Limits first.** This is a draft for Greg's decision, not an accepted contributor policy, compiler change, closure claim or assignment to an actual person. Ten complete standalone task packets and a 40-line friendly page are supplied; both small prompts were tried, amended, and checked against their named sources. **NOT RUN:** an independent fresh assistant trying the revised prompts, either toy evaluator, a real contributor workflow, Loom executable/native builds, and any outside contribution or communication. Independent review and owner approval remain due.

## Input binding and method

**SOURCE:** the supplied public branch card at queue commit 3ada194eadcfe4d9bc5e61fad28c400f23eb31df pins LoomLang 7bae139e15a710fc57c1136afbb8a795c8b267cc. The coordinator materialized the nine named files directly as public Git blobs at that base. I independently read their exact bytes from the staged input set and recomputed SHA-256 for each against the card's bindings before use (9/9; INPUT_BINDINGS.json and input-check.log). No other repository sources or linked files were used. The source standing is mixed: README 9–21 identifies unfinished/partial work and no full acceptance; E3 EDITION 3 calls itself a review draft; QUESTIONS 3,13 says hold and no gate claimed closed; BYTE-CASES 3 explicitly says desk predictions, no private capture. The proposed rates in MUL 21 and DIVMOD 31 are not evidence of an installed implementation. OBSERVATION 53–66 presents windows as an open comparison.

**INFERENCE:** a newcomer can be useful without implementing or even operating Loom; small proof, comparison, or controls bind a semantic point more cheaply than a new integration. Numeric answers are scoped to the pinned rule table. All ten packets use only those public files, have an isolated suggested new folder, prohibit changes to existing files, supply a small independently checkable artifact, and preserve a proof/control/approach when record spelling or surface syntax changes. That is a design assessment, not independent review of outsider deliverables.

## Deliverables and priority

**PROPOSED:** TASKS.md provides the ten complete paste prompts, three-sentence purposes, reading order, finish lines, checks before outsider-code execution, mistakes, and the five fit tests for each. CONTRIBUTING-DRAFT.md is the proposed page. No contributor folder was created in the actual repository.

| Priority | Packet / size | What the reviewer can check before any execution |
|---|---|---|
| 1 | E01 Evidence gates / evening, no code | Five source rows, questions versus actual evidence |
| 2 | E02 Interruption ledger / evening, no code | 12 pair equalities, 4 planted wrong rows |
| 3 | E03 Width envelope / evening, pure math | Binary inequalities and witnesses for 16 width pairs |
| 4 | E04 Observation controls / evening, no code | Six paired premises/conclusions against V rules |
| 5 | W08 Order and aliasing / weekend | Hand trace, duplicate-position/child-order separators |
| 6 | W05 Paired arithmetic / weekend, JS BigInt | Independent invoices, phase sequence and grants |
| 7 | W06 Division / weekend, Rust | Euclidean relation, two arms, exact grants |
| 8 | W07 Credit diagram / weekend, visual | Source numbers and SVG text safety |
| 9 | K09 Window incidence / week, math | Incidence identity, overlap and omission examples |
| 10 | K10 Independent observation / week | Premises and independently derived expected outcomes |

**Recommendation (PROPOSED):** if one of the prospective helpers is a newcomer with no shared-repository experience, offer E01 first, after Greg's decision. Their concrete deliverable is one Markdown table (exactly five anchored rows) and a short explanation of an evidence ledger versus a receipt. Greg can check it directly against QUESTIONS and REFERENCE in minutes without accepting or running any code or letting anybody into the repository. No prospective helper's identity, hours, or acceptance is confirmed here. E02 is an equally low-risk alternative for somebody who prefers arithmetic.

## Trial results and exact limits

**INFERENCE:** TRIAL-PROMPTS-R0.md and FREEZE.md were written before the two self-trials. E01 enumerated all five gates from the pinned text, no closure inferred; ambiguity clarified by separating demanded evidence from supplied evidence. E02 hand-derived four starting pairs, fixed the start per group, and separated pre-release reservation from post-cleanup settled balance. Simple independent-source arithmetic checked 12/12 equalities, four selected-debit deltas and four rejected wrong hold rows. These are checks against *paper predictions*, not an observation of runtime. Both changes are incorporated in TASKS.md. The final structural lint passed ten packets, their size split, two toy hosts, a visualization, math, and the page's 40 lines. No cap reached.

Replayable desk checks (run serially under the shared lock, 1024 MiB virtual memory limit; paths are relative to the directory containing the input and delivery folders):
```sh
flock queue-check.lock bash -c 'ulimit -v 1048576; python -B delivery/check-trials.py inputs'
flock queue-check.lock bash -c 'ulimit -v 1048576; python -B delivery/check-packet.py delivery'
```
The scripts only read those input and delivery files, impose fixed small row counts, and use Python standard library. Input hash check was a separate exact SHA-256 pass; logs show all nine. Outside code remains NOT RUN. For an independent review, ask fresh readers to try E01 and E02 using TASKS.md prompts without reading TRIALS.md first, compare source anchors and arithmetic, then read the contribution page for the owner's decision.
