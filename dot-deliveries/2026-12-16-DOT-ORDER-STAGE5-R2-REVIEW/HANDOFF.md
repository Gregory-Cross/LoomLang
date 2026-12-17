# Dot card 0004 handoff

**INFERENCE — PASS** for the separate optional written-order checker on frozen `9f422ca`, with externally authenticated tools and freshly generated evidence. It accepts 9 regular and 11 probe flags, all remaining exclusions are accounted for, and the prior blank-filename defect is closed. No tool was installed on the repository product tree.

**SOURCE — Environment.** Cloud `Linux 6.18.64 x86_64`; `Python 3.12.16 (main, Dec  8 2026, 22:30:23) [Clang 23.1.3 ]`; `git version 2.56.1`; OCaml `5.5.2` (ocaml, ocamlc and ocamldep); digest-bound installed scan2.ml and controls2.ml. Annotation sets were generated serially. The review harnesses used a 1,024 MiB address-space cap. Handoff prepared `2026-12-17T01:39:05.362724+00:00`. Acer1 was used only with read-only, non-windowed PowerShell; all 135 sealed members matched.

**SOURCE — Repeat from the public clone pinned to 9f422ca.** Authenticate the R2 packet; apply the verified five-file patch to scratch, compare all postimages to FILES.json and the seal, and authenticate the reviewed checker and scanner before using them. Then run:

    python -B controls/fresh_r2.py LOOM_CLONE R2_TOOLS FRESH_R2_DIR --bin OCAML_BIN
    python -B controls/challenges_r2.py FRESH_R2_DIR NEW_CHALLENGE_DIR --bin OCAML_BIN
    python -B controls/companions.py FRESH_R2_DIR OUR_CHALLENGES_JSON SEALED_PERMANENT_JSON NEW_COMPARISON_JSON
    python -B controls/baseline_scope.py LOOM_CLONE R1_TOOLS
    python -B controls/inventory_delta.py FRESH_R1_DIR/check FRESH_R2_DIR/check LOOM_CLONE
    python -B controls/mode_boundary.py R2_TOOLS FRESH_R1_DIR FRESH_R2_DIR
    python -B controls/site_tables.py LOOM_CLONE
    python -B controls/cross_r2.py FRESH_R2_DIR --prior FRESH_R1_DIR
    python -B controls/typed_rollbacks.py FRESH_R2_DIR NEW_TYPED_ROLLBACK_JSON --bin OCAML_BIN

**SOURCE — Independence.** The sealed author reports were read, not used as our test harness. The only candidate script executed was stage5.py; the published runner's staging functions, compiler and scanner provided fresh independent data. Card 0003's reviewed data were also read for cross-version comparison. Controls record typed refusals, raw or projected locations, and the allowed no-annotation case. No candidate postimage is included in this deliverable.

**NOT RUN —** Native evaluator link/execution, Windows production qualification, guard-flow gate, compiler-conformance fixtures or an actual installation. This card reviews an optional scanner-backed snapshot gate, not execution equivalence.
