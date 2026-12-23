# PARTIAL — two explicit implementation limits found; matching records otherwise in the completed panel

SOURCE (actual run on Linux by Dot, author evidence): 56 targeted starts / 112 observer runs and 1000 of 1,000 seeded draws (1000 with both observers) / 2000 observer runs. Targeted {'equal': 106, 'nonagreement': 6}; draws {'equal': 2000}. Matching means full stdout bytes and exit 0 (not merely same value), with terminal structure separately sampled in terminal-audit.json. Six initial observer nonagreements are reproducible record-cap or frame-limit exits. No other discrepancy in this panel. NOT RUN: remaining 0 complete random starts; allowance-short at every kind of boundary; full catalogue/host/Windows ceiling probes; exhaustive size-branch inventory and every below/equal/above/twice point; every dimension pair; absolute global minimum counterexamples; installed/accepted execution and independent implementation review. All seeded draws completed within the frozen aggregate time cap. Random draws repeat structural templates at different sizes/labels; they are not 1,000 independent shapes. 

## Inputs and method

SOURCE: 747 public files from the card's listed base 8b383d71d886cfed0ec3d2fa8dee54b6d639e105 and bound earlier manifests, staged from GitHub by the coordinator, all byte counts and SHA-256 independently checked (INPUT_BINDINGS.json). No extra sources used. Linux x86_64, OCaml 4.14.1, gcc Debian 14.2.0-19, Python 3.12.16. run.py stages the bound reference source via the bound run.py's regular-profile transformations and checks staged hashes against its own lock tables before building. Imports only explicitly bound emitter/bundler files; production unit prefix and generated C from a1_bundle; GCC -std=gnu11 -O2 -DA1_DEVELOPMENT=0 with the bound 0302 windows.h/io.h stand-ins and child readiness pipe; no source changes except staging transformation and Linux compatibility layer. The same generated start bytes are given to reference program-stdin and compiler; native gets the compiler's prepared offer. One shared exclusive flock around case/build, RLIMIT_AS 4GiB; 12s reference/native, 20s compile command, 330s main panel aggregate. Supplemental runs separately frozen, same caps. stdout compared directly in RAM and digested; only public counts/hashes/diagnostic text retained, not raw records. Max main reference stream 6,696,278 bytes. No injected memory faults, no installed compiler claims.

SOURCE: INVENTORY.md references explicit compiler/runtime boundaries. Independent reader selected five predictions using inventory alone before runs (INDEPENDENT-READER.md), supplement adds source-scan items later; this is not exhaustive. FREEZE and recorded SHA bind original design; subsequent separately frozen reduction, supplement, correction and terminal audit do not replace earlier results.

## Largest matched size, by family

| Thing (size meaning) | Largest matched in stated panel | What comes after |
|---|---:|---|
| Tuple slots | 200 | >200 NOT RUN |
| Add operand bits and sub operand bits | 20,000 | add carry can create 20,001 result bits; >20k input NOT RUN |
| Equal-width natural compare | 13,840 bits | 13,841 bits native record cap (see below) |
| Unequal-width compare (larger operand) | 129 bits | larger unequal pair NOT RUN |
| Decimal (digits rendered) | 19 | larger decimal boundary indirectly reached by arithmetic, not isolated decimal test |
| Nested single-child tuple | 200 | >200 NOT RUN |
| Non-tail frames including root | 64 | 65, 128 native HostStop |
| Parameter arity | 200 | >200 NOT RUN |
| Lexical let names plus entry parameter | 62 (61 lets) | larger NOT RUN |
| Case arms | 40 | >40 NOT RUN |
| Match rules with last unconditional head | 40 | >40 NOT RUN, no unconditional head refused already at 3 |
| Nested analysis selected bodies | 30 | >30 NOT RUN |
| Reuse from 60 nested lets × fields | 100 reads of repeating binders | larger pair NOT RUN |
| 40 parameters × repeated fields | 100 fields | larger pair NOT RUN |
| 128-bit natural × tuple | 200 fields | 20,000-bit operand only tested 2 fields |
| Add short construction grant | 20,000-bit input | same stop record; other shortage axes NOT RUN |

SOURCE: runs.csv, supplement.json, correction.json, terminal-audit.json, reductions.json. Sizes are family-specific observed maxima, not global thresholds. Equal bytes in explicit refusal cases are classified separately; not completed computation. The add-short generator gives C=n to add 1 to 2^n−1; representative n=32 projection contains stop, ordinary and linked-exact, and not result. This is one shortage family only.

## Nonagreement 1: record cap, reduced in one family

SOURCE: initial n=20,000 compare means operands 2^n+1 and 2^n, both n+1 bits. Reference exits 0 with 5 lines, native exits 3 with three prefix lines and diagnostic 'm1 child: record bytes'. Binary search on maximum reference ordinary line length (reductions.json), then both native/reference at adjacent values:
- n=13,838 and 13,839: both match; at n=13,839 ordinary 3,999,985 and linked-exact 3,999,989 max reference line bytes.
- n=13,840 and 13,841: both observer native exit 3, incomplete prefix; at n=13,840 ordinary 4,000,277 / linked-exact 4,000,281 maximum reference line bytes.
- SOURCE runtime/a1_records.c:12,18–22,574: cap 4,000,000 applied before growth of event line. Inference: this is a named implementation limit, not agreement or a wrong successful record. Adjacent size boundary in this family only; not globally minimal.

## Nonagreement 2: frame limit

SOURCE: depth63 and64 exact. Depth65 reference 195 lines versus native 130, both exit0; depth128 reference384 versus native130. Corrected rerun extracts actual native penultimate event HostStop at f63.c (call), native final projection contains stop, reference contains result. SOURCE runtime/a1_runtime.c:1579–1582 checks CALL, !tail and level==A1_DEPTH, sets stack_guard and HOST. machine/a1_emit.py:26 fixes DEPTH 64. Named guard cause source, no fatal stderr expected; not equal projections. Inference: operational depth limit at 65 in this non-tail call chain, not verified semantic disagreement below limit. Minimal crossing in family only.

## Separate supplement accounting and reader

SOURCE: supplement {'equal': 26, 'compile-refusal': 10, 'nonagreement': 10}; correction {'equal': 20, 'nonagreement': 2}; terminal audit 14/14 exact. Initial 5 rule sizes (10 observer starts) with no unconditional head are refused in compiler ('a definition by rules that may not match not supported yet', machine/choices.py:189); reference has records. No successful compiler run. Initial 5 analysis sizes without valid fallback both exit2 with pre-entry faults, zero records; neither side succeeds. Correction used unconditional final head, valid fallback, and reran all sizes: 10 rule/analysis starts × two observers exact. It is a separate repair of test generator, not a change to production code or silent deletion of failed starts. 40 arms, 30 open analysis bodies, 61 nested lets, 40-argument ×100-read and 60-name ×100-read cases match. Independent reader's limb carry, decimal padding (10^9−1 and 10^9+1), equal/unequal compare and cursor probes match in tested controls; predicted 64/65 frame threshold observed. No claim that logical nesting always equals physical projection cursor depth. The reverse borrow supplement (borrow.json) returned exact equality in all eight observer rows, including subtracting one from 2^32. The large record cap was a separate deliberate reduction.

## Commands and replay

Place staged public inputs at inputs/ beside delivery/ with workshop toolchain at peer loom-workshop-r5/. From card scratch invoke python -B delivery/run.py, python -B delivery/reduce.py, python -B delivery/supplement.py, python -B delivery/correction.py, python -B delivery/terminal_audit.py and python -B delivery/borrow.py, respectively. These use separate temporary work paths and common lock; each preregistered supplement preserves initial observations. All public data generated by included scripts; hashes suffice for byte comparison of deterministic outputs. Full stream replay requires rerun, not supplied as archive. A timeout or compiler rejection is never counted as match. SOURCE logs are CSV/JSON row tables, commands in scripts, build success inferred from executed image/ref, detailed toolchain binary attestation NOT RUN.

INFERENCE: 200-slot tuples and large exact arithmetic work far beyond the frozen E3 test set in this bounded Linux panel, until concrete record/stack limits. The largest input does not predict record size: equal-width compare records many digit accesses. PROPOSED: document both limits explicitly; make cap tests at exact adjacent line lengths and frame depth independent regression gates; expand random controls to diverse forms and shortage sites before claiming generality.
