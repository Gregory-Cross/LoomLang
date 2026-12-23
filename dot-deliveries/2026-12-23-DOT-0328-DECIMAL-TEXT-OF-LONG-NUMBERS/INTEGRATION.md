# Integration worksheet — not a gate acceptance

**SOURCE:** reference/ocaml/run.py's SOURCE_LOCK hashes nat.ml. The delivered decimal-horner.patch updates that one line (old 6268 bytes/SHA aed32cefca880687c8c588b0b3a135d775dbe8399a5532df3cf0a0cf537d75a6; new 7063 bytes/SHA 81698674d06ee4bd4536bc8e927159cf953c8f9affc405c1167c79e5bd2c7999). Exact patch applies both before and after patch1, including patch1's 18 bound regular/probe source locks. PATCH_STAGING.json records a fresh successful 18-unit staging on each. Only nat.ml's compiled input differs. No installed-image digest is renewed.

**SOURCE:** reference/ocaml/tools/source-gate/guard_tree.ml's sink_pins binds the whole exact declaration of Nat.to_decimal by BLAKE2b-256, because the admission observer reaches it through JSON and because the sink may not save or reuse a witness. I reproduced old pin a305a5ec56ced17a01ffa61e7a39a9a45b14b64d0c71b56b26366a903c18e159 on the declaration from "let to_decimal (x : t) =" through the last "end" excluding LF. The new declaration has digest 55a9edeade00107534eacf013c9acbe37da3e5bbcfd18dc1120f9f7645d318a5. The old digest cannot remain the approval of that body. The proposed body reaches only the already-pinned nat bindings (base_bits, divmod_small) and library values, allocates scratch and formats bytes; the typed call-closure obligation remains independent.

**SOURCE:** reference/ocaml/tools/source-gate/scope-rules.json has these seven whole-file dependency locks on nat.ml:
- design-e-nat (nat.ml)
- post-first-add and post-first-add-private (arithmetic.ml)
- post-first-sub and post-first-sub-private (arithmetic.ml)
- post-first-positional-reference (driver.ml)
- post-first-program-event (program.ml)

The decoder interval itself (lines 115–157) has not changed; all these rules nevertheless reopen on any changed dependency. The patch does not renew those exclusions or the sink pin. Per the scope rules and source-gate README, typed source-gate verification in changed mode and its relevant independent review are due before adoption. No new guard exception should be added just to make a count zero.

**NOT RUN:** OCaml 5.5.2 Windows build, exact installed executable, written-order scanner and typed source gate (OCaml 4.14.1 Linux workshop does not supply the required 5.5.2 annotations). The candidate is author evidence, not a merge/installation instruction. Downstream consumers pinning run.py outside the card's authorised reference/ocaml source scope also need pin renewal once the join is decided. The peer patch1 input had an out-of-scope final stream_reference.py pin hunk; it was not applied. This worksheet is not a patch to those consumers or to the guard's approval mechanism.
