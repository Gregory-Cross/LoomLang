# Handoff | compiler review | Dot 0005

**SOURCE — Delivery.** One ranked review of the pinned public LoomLang tree, one independent disposition record, and reproducible cloud-side probes. The intended only destination is `dot/0005-compiler-review` in `dot-deliveries/2026-12-16-DOT-COMPILER-REVIEW/`, parent `745c446748f338e784f45630cf7e73a5fb095389`. No source patch is proposed for direct application. Read `REVIEW.md`, then `probes/cross/crosscheck.md` for retained, narrowed and dropped claims.

**SOURCE — Input and authorship.** Get-FileHash in non-windowed read-only PowerShell on acer1 matched the owner-provided card and rules, all 16 expected seals, and all 89 member digests with sizes. Read or materialized selected relevant verified members only; verified their byte hashes again in the cloud. These specs informed the review but are not published here. No use of off-limits inputs. Six separate area reviewers and one independent cross-checker used GPT-6.3 Astra at ultra reasoning. The independent reviewer reran the stale contract gate, reserved B8 case, AW02 companion and static table checks; the other executed cases are original area evidence checked independently by line trace.

**SOURCE — Execution context.** Debian GNU/Linux 13, Linux x86_64 6.18.64, Python 3.12.16, Git 2.56.1, OCaml 5.5.2 (ocamlopt and ocamlc), GCC 14.2.0 available. Python invocations used `-B` and address-space limits of 1024 MiB for the reviewer-run diagnostic processes. Native compiles ran serially under a scratch lock; the independent reference check used a separate bytecode stage. The repo was not changed outside this delivery. Prepared UTC: 2026-12-17T03:58:50+00:00.

**SOURCE — Reproduction (Linux author evidence only).** Use an isolated scratch directory and exact public pin; `REPO` below denotes its absolute path. Use OCaml 5.5.2 on PATH. Do not run simultaneous builds; take your shared native lock for the compilation steps. The Python probes synthesize their diagnostic inputs from public fixtures or simple local controls; do not use these as production forms or silently substitute them for team receipts.

| Files | Run or interpretation |
| --- | --- |
| `probes/a1/bootstrap_edges.{py,txt}` | `python3 -B bootstrap_edges.py "$REPO"` with the build lock. The scalar CLI probe links a stub identity. One output resource-failure control per development probe; the nine evaluator controls are separate. |
| `probes/a2/{stream_probe,printer_probe}.{py,json}` | `python3 -B stream_probe.py "$REPO"` and `python3 -B printer_probe.py "$REPO"`. Mock process and publication boundary checks; not Windows or a native replay. |
| `probes/a3/coverage.{py,out}` | `python3 -B coverage.py "$REPO"`. Checks the committed data and rederives selected outcomes. |
| `probes/a4/{build_ref,ref_probe,arithmetic}.py` and JSONs | Copy these scripts to a scratch subdirectory with a sibling checked-out directory named `repo`; from the scratch subdirectory run `python3 -B build_ref.py ../repo regular` and `python3 -B build_ref.py ../repo probe --probe` in order, with new destinations. That builder also locks its scratch parent. Then `python3 -B ref_probe.py` and `python3 -B arithmetic.py`. `results.json` retains direct boundary results including an alternate premise check not ranked; `arithmetic.json` retains the separate regular arithmetic grid. |
| `probes/a5/test_machinery.{py,out}` | `python3 -B test_machinery.py "$REPO"`. Slot/driver checks use in-memory doubles. Does not open the older private manifest. |
| `probes/a6/a6_grammar.{py,out}`, `a6_ledger.{py,out}` | `python3 -B a6_grammar.py "$REPO" "$(command -v ocamlc)" "$(command -v ocamlrun)" "$LOCK"` with a common lock path; `python3 -B a6_ledger.py "$REPO"`. Grammar probe is three isolated readers, not launch. |
| `probes/cross/{batch_b_preflight,independent}.{py,out}` | `python3 -B batch_b_preflight.py "$REPO"`; use the shared scratch build lock around `python3 -B independent.py "$REPO"`. `crosscheck.md` identifies source-traced versus independently executed evidence. |

**INFERENCE — Standing.** The split between mistakes, open conformance gaps and proposals is deliberate. None of this certifies the complete reference, the Windows launcher, the owner-managed build slot, an M1 historical run or A-1 conformance. **NOT RUN:** Windows builds/tests, private fixtures outside named scope, full regression or conformance corpora, and compiled Batch A/B replay. No owner decision or adoption implied.

**PROPOSED — First triage.** Rebind the intentionally appended B contract under review and run the cheap entrance check before the Windows slot; review the reserved-root validation next. Hold the two comparator/receipt improvements to their stated scopes.

