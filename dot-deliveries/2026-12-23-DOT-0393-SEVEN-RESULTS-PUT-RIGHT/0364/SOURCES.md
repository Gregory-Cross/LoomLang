# Sources and support ledger

All public pages listed as opened below were retrieved by the web tool on 2026-12-23 UTC, not merely search snippets. Sentences in the page are paraphrases; short quoted fragments below identify the exact location. No external binary or scripts run. Current documentation snapshots may change; this is not a claim about later versions or all related work.

| Neighbour | Source opened and precise section | Supports | Limit |
|---|---|---|---|
| Lean | https://lean-lang.org/doc/reference/latest/External-Kernels/ §28 opening, §28.1 and §28.1.1; lines96–126,149–180 | Core theory translated by elaborator, checked by small kernel; separately implemented kernels consume same JSON-lines terms/declarations; named indices per table and prior-use checks. | Manual describes some kernels as ports, not necessarily independent design or code origins. No equal-run-record bytes or universal artifact-binding result. |
| LRAT | https://www.cs.cmu.edu/~mheule/publications/lrat.pdf abstract and §1, PDF pp1–2 | SAT solver produces proof of unsatisfiability, hints for checking, certified Coq and ACL2 checkers. | Not a program-run ledger or evidence for arbitrary source→input transfer; publication historical. No claim about current ACL2 correspondence implementation. |
| Wasmtime | https://docs.wasmtime.dev/api/wasmtime/struct.Config.html methods consume_fuel, operator_cost, lines295–315 (53.0.0-dev snapshot); https://docs.wasmtime.dev/api/wasmtime/struct.Store.html set_fuel, lines468–473 | Fuel instrumented execution, can trap/yield, configurable flat and operand costs; "Fuel accounting is not precise when WebAssembly traps"; host platform can affect instantiation fuel. | Not a hardware instruction count or guaranteed cross-platform identical fuel. Host-defined runtime limits, not Loom pair meter. |
| Ethereum | https://github.com/ethereum/execution-specs README first paragraph lines213–215; https://eips.ethereum.org/EIPS/eip-3155 Abstract/Motivation, Output, Summary, Backwards Compatibility lines29–43,59–128 | Runnable Python execution reference, tests generate client fixtures. Trace fields include before gas, gasCost, stack; optional memory/time and recommended field order; optional client interface, Last Call. | Not a claim that all clients implement it or all traces equal bytes; no consensus-status inference. |
| RAML | https://www.cs.cmu.edu/~janh/assets/pdf/HoffmannAH12a.pdf abstract, PDF p1; pp4–5 metrics/output, lines159–203 | Polynomial resource bound inference, analysis metric choice, failure to find bound, actual evaluator outputs separate counts. | 2012 prototype paper; no promise current hosted binary works or all functional programs supported. Bound is not exact run charge. |
| JCS | https://www.rfc-editor.org/rfc/rfc8785.html abstract and §§3.1,3.2.2.3,3.2.3 | Repeatable representation for hashing/signing, IEEE754 numbers and UTF-16 key sorting, output UTF-8. | RFC informational; domain restricted; higher precision may need strings. Not program semantics. E3 differs in exact-natural decimal and UTF-8 ordering. |
| CakeML | https://cakeml.org/ About opening and Compiler backend; https://cakeml.org/jfp19.pdf Tan et al., The Verified CakeML Compiler Backend, abstract, §2.3/2.4 & §10.2 Fig10 | Functional language with verified compiler; under config/initial machine/foreign-call assumptions, compiled observable behaviour agrees with source or terminates earlier with Resource_limit_hit (such as out-of-memory) preserving an I/O-event prefix. | Formal theorem about model+hypotheses, not all real hardware, not exact E3 trace/price agreement, not a claim of resource costs. Some wrapper code unverified in cited paper. |
| Reproducible Builds (proposal only, original draft neighbour) | https://reproducible-builds.org/docs/definition/ definition and explanations lines3–15 | Byte-identical named artifacts with same source/environment/instructions, hashes normally used, logs usually not included. | Separate from proving execution; not universal bit-equality. |

Local Loom claims: SHA-bound README.md at base, sections opening and Status (partial evaluator/compiler, no theorems proved, no surface syntax chosen); E3-a/e at base, draft domain, meter and rules (especially E3-b prices, E3-c naming, E3-d admission and E3-e record). Corrected peer 0349 reports provide historical author-side evidence, not a new independent review in this card. No implementation files outside the 21 inputs read. 
The attempted extra CakeML URL https://cakeml.org/verified-compiler.html was inaccessible; it is not used. The official home page and authors' paper were open. No other primary source result was admitted solely from a search snippet.

## 0393 update — additional primary papers, 2026-12-23 UTC

Both full PDFs opened through web retrieval (relevant parts read; not claimed
read end-to-end). The 2016 RAML technical report and 2020 CakeML paper are
not merely search excerpts. These relevant results are the following:

- Hoffmann, Das and Weng, [Towards Automatic Resource Bound Analysis for OCaml,
  arXiv:1611.00692v1](https://arxiv.org/pdf/1611.00692), submitted Nov 2,
  2016, 74 pages; arXiv metadata identifies a short version at POPL 2017.
  §1 and abstract: multivariate polynomial resource bounds for higher-order,
  polymorphic programs and user-defined inductive types; inference by linear
  optimization. §2 (PDF pages 3–4): inference may fail; user chooses degree
  and cost metric. §6 Soundness, Theorem 2 (PDF pages 26–27): under the given
  well-formed environment and typing judgment for the chosen resource metric,
  initial potential bounds required peak resources, and initial minus final
  potential bounds net consumption on terminating evaluation. §7–8 (PDF
  pages 27–30): heap, steps, user ticks; 47 of 51 standard-list functions
  bounded in paper; not full OCaml coverage (e.g. modules and native C calls).
  This is no all-input bound guarantee for arbitrary programs and no exact
  invoice for execution. 
- Gómez-Londoño et al., [Do You Have Space for Dessert? A Verified Space Cost
  Semantics for CakeML Programs](https://cakeml.org/oopsla20.pdf), PACMPL 4
  OOPSLA article 204, Nov 2020, 29 pages, DOI 10.1145/3428272. DOI URL was
  inaccessible, official project PDF opened instead. §3 (PDF pp.9–10):
  DataLang safe-for-space requires its safety flag for every clocked
  execution, with modeled live heap plus requested allocation and stack
  limits. §6 (p.18): after successful compilation, equality of source
  behaviours and machine behaviours under installed code/data, modeled
  environment, and safe-for-space proof at machine-derived limits.
  §7.1 (pp.19–20): example yes maintains an infinite output stream with
  stated x86-64 machine hypotheses and 56 stack/89 heap words. These are
  not universal resource or timing predictions, nor automatic proofs for
  all programs. Space counts live data, unlike cumulative E3 construction.

Other URLs retain evidence standing of 0364 author source notes and the
bound peer REVIEW.md. They were NOT independently re-opened in 0393.
Record observed version/status only: Wasmtime source/docs snapshot
53.0.0-dev (peer also checked tags 40–52; imprecision text in 51/52);
Ethereum EIP-3155 Last Call with last-call-deadline 2025-03-01, observed by
peer December 23, 2026; EELS gas.py Osaka fork; CakeML compilerProofScript
name compile_correct_safe_for_space as observed by peer. The latter two
moving links have no full source commit in this card's bound material; do
not claim a commit pin. Version-specific URLs not rechecked or substituted.
New paper links are dated publication/version identifiers. Before updating
the page for a later date, pin moving source links to then-verified
commit/version and recheck status. RFC8785 informational (2020); LRAT 2017;
2012 RAML paper, 2016 report and 2020 CakeML paper periods are distinct.
