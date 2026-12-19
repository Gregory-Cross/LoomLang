# PARTIAL author review: 0 demonstrated core faults, 2 evidence gaps

**SOURCE.** Card 0088 examined the historical Milestone B core on LoomLang `59ef6266349dd11985c4d234f4d8b16f2762df45`. The bounded desk checks passed. The locked OCaml build, native and reference runs, and the proposed native controls were **NOT RUN**. No source patch, install or change to a tracked file was made.

| Result | What it establishes |
|---|---|
| **C01 · medium evidence gap** | **SOURCE / INFERENCE.** The normal meter, frame and primitive expectation generators take their provisional prices from the production source. They independently check arithmetic and transition behavior given the table, but a source-table error can move the input budget and both sides together. Established literal driver checks limit this gap; a fixed `sub[2,5]` control already exists there. |
| **C02 · low evidence gap** | **SOURCE / INFERENCE.** The value probe's `intern` rows compare contents and inventory, not whether the exact canonical node came back. Two observations can agree even if a distinct equal object was returned. The pinned implementation itself returns the existing node. |
| **No demonstrated product fault** | **INFERENCE.** Within the reviewed common domain, source inspection and desk contrasts found no wrong return, charge, stop, zero/carry result, evaluation order, sharing or functional digest. This is a bounded source review, not proof of all cases or evidence of production qualification. |

**PROPOSED priority.** First make the existing fixed subtraction anchors an explicit independent tariff contrast in any new meter review. Then add one host-only identity assertion for scalar and tuple hits. See `FINDINGS.md` for precise sources, counterarguments and the control limits; `IDEAS.md` separates additional proposals.

**SOURCE.** The reviewed interfaces and development probes are listed in `FINDINGS.md`. `tests/desk_checks.py` runs only Python-side oracles, static checks and benign abstract counterexamples; `logs/DESK.log` records versions and run clocks. The two OCaml files are unrun proposals for a reviewer with the pinned compiler. No native evidence has been synthesized from those Python results.
