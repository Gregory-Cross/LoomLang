# Dot card 0003 handoff

**INFERENCE — PASS for a985a7a's separately authenticated, optional Stage 5 gate.** The independent rereview closes the prior required location and JSON-type controls. The review records one remaining malformed-filename diagnostic nit and the need for a separately reviewed later-tree edition. Nothing was installed.

**SOURCE — Environment.** Cloud `Linux 6.18.64 x86_64`; `Python 3.12.16 (main, Dec  8 2026, 22:30:23) [Clang 23.1.3 ]`; `git version 2.56.1`; OCaml `5.5.2` (ocaml, ocamlc and ocamldep), installed public scan2.ml/controls2.ml with pinned digests. Python subprocess controls used the 1,024 MiB address-space cap; compilation was serial. Handoff prepared `2026-12-17T00:40:07.719994+00:00`. Acer1 was used read-only in non-windowed PowerShell; no tests, builds, downloads or writes there.

**SOURCE — Repeat on a public LoomLang clone at the card pin.** Verify the input seal, apply the checked R1 patch in cloud scratch, compare the five paths to FILES.json and the sealed postimages, and authenticate the installed tools externally. Then run:

    python -B controls/fresh_r1.py LOOM_CLONE R1_TOOLS FRESH_DIR --bin OCAML_BIN
    python -B controls/account.py FRESH_DIR NEW_ACCOUNT_JSON
    python -B controls/challenges_r1.py FRESH_DIR NEW_CHALLENGES_DIR --bin OCAML_BIN
    python -B controls/authenticate_baseline.py R1_TOOLS ORIGINAL_STAGE5_TOOLS
    python -B controls/cross_r1.py FRESH_DIR ORIGINAL_EDITION5_JSON
    python -B controls/cap_and_provenance.py R1_TOOLS FRESH_DIR
    python -B controls/diagnostic_edge.py FRESH_DIR
    python -B controls/companions.py FRESH_DIR OUR_CHALLENGES_JSON SEALED_PERMANENT_JSON NEW_OUTPUT_JSON

**SOURCE — Independence.** Test orchestration and cases are Dot-authored; the sealed author's control files and private scripts were read or hash-checked, not run. We ran the test subject stage5.py, the public committed runner's staging functions and the published scanner using freshly generated compiler annotations. The output contains no author postimage or private archive. See REVIEW.md and the control outputs for precise scope.

**NOT RUN —** Native evaluator test builds, Windows annotation replay, production capture/reseal, latest-tree inventory/edition generation, changed-mode source gate and installation. Card 0003 authorizes an optional checker review at the historical pin and a later-tree scope note, not those operations.
