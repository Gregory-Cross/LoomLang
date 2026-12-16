# Dot card 0002 handoff

**INFERENCE — HOLD installation as submitted under card 0002.** The exact frozen gate check and rewrite passed. It rejects all five prescribed material changes but does not show the affected site; a type-only change in an active inventory row can also escape structural comparison if the edition is not independently authenticated. See REVIEW.md for the smallest cases, limits, and conditional optional-gate recommendation. No product change or FC application is part of this handoff.

**SOURCE — Inputs and scope.** The dispatch card, R1 rules, four packet seals and all 1,607 members matched SHA-256 on acer1 in read-only non-windowed PowerShell. Seven necessary private evidence members were read in the cloud after rechecking their hashes. No PC writes, builds, settings changes or downloads took place. Only this review, bindings and original review controls/evidence are delivered.

**SOURCE — Measurement platform.** Cloud `Linux 6.18.64 x86_64`. `Python 3.12.16 (main, Dec  8 2026, 22:30:23) [Clang 23.1.3 ]`; `git version 2.56.1`; OCaml `5.5.2` (ocaml, ocamlc, ocamldep). Scanner and tools are digest-bound in INPUT_BINDINGS.json. Commands were serial; the fresh annotation/scan and mutation harnesses set a 1,024 MiB address-space cap. Windows was used only for read-only verification. Handoff prepared `2026-12-16T23:53:17.373853+00:00`.

**SOURCE — Reproduce in cloud scratch.** From a public LoomLang clone with the three commits (see INPUT_BINDINGS.json) and exact sealed stage5.py + edition5.json in SEALED, run:

    python -B controls/fresh.py LOOM_CLONE SEALED FRESH_DIR --bin OCAML_BIN
    python -B controls/challenges.py FRESH_DIR NEW_CHALLENGE_DIR --bin OCAML_BIN
    python -B controls/coverage.py FRESH_DIR
    python -B controls/account.py FRESH_DIR NEW_ACCOUNT_JSON
    python -B controls/scope_and_binding.py LOOM_CLONE SEALED FRESH_DIR/check/typed FRESH_DIR/check/scans
    python -B controls/inverse_coverage.py FRESH_DIR
    python -B controls/cross-challenge.py FRESH_DIR

**SOURCE — Evidence.** The primary harness regenerated four complete typed inventories and both modes' outputs. An independent second reviewer inverted the lift chains, checked boundaries and replayed metadata controls. Captured diagnostics normalize scratch path prefixes; the mutation output distinguishes source coordinates calculated by the reviewer from the checker's own coarse diagnostics.

**NOT RUN — Windows annotation replay, native evaluator linking/execution, production capture/reseal, separate changed-mode source gate, installation or FC admission update.** Card 0002 is an optional checker/edition review; those are separate operations. Existing Windows product/FC evidence was read only.
