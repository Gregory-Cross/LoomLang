# 0475 · Independent hand reading, stretch index 0

**Outcome:** the original two-row stretch is semantically coherent under E3's page rules, conditional on admission and the supplied initial state. P001 must be refused at record line 2; its first divergence is the claimed provenance of the parameter binding, not its contents, price, or public observation.

Method: read the supplied blind seed start, first two record rows and boundary states, and the matching P001 comparison, against the supplied E3 EDITION.md. No checker code, generated checker result, or runtime execution used. This note does not reproduce private record rows, access lists or state snapshots.

Hand derivation:

- E3-b lines 50 and 44: the unary entry binds its offered value once at its Commit. The nested constructions cannot yet run; their payload must be obtained first (lines 29 and 53). The next priced occurrence is the local read of the parameter. Each of these two paid events costs one work unit and no construction. Neither takes a formation number (E3-c line 65).
- Thus the first boundary has no paid prefix; the second has exactly two Commits and a cumulative charge of two work and zero construction. The count of formed values remains zero. Available balances decrease accordingly, both visits are first reaches, and the run remains nonterminal. No enclosing case may already have consumed its payload. Each open enclosing construction is still waiting for its child (E3-h line 231).
- The entry event has no active body activation yet; it commits the first activation (E3-e line 142). The local read occurs in that activation. E3-h lines 185, 237–239 and E3-c line 75 distinguish the ordinal of the Commit that bound a parameter from the ordinal of the fresh paid read of it. The original provenance follows this distinction. The plant wrongly assigns the local's own payment as the binding origin. That cannot be a parameter binding: the local only selects the existing binding (E3-b line 44). P001 differs first at line 2; equal contents, prices, row counts and boundary state cannot justify that claim.
- Entry and local use WorkCheck, FullHold, Stage, Commit following Quote (E3-h lines 247–260 and E3-e line 132). Their work is funded, no construction is needed, and full holds are consumed. No refusal is licensed by the page at either ordinary funded event.

Limits: E3-d lines 85–122 and E3-a incorporate other reader and descriptor material. This reading does not independently establish byte-level admission, descriptor binding, a genuine historical receipt, or the checkpoint serialization and digest/chaining scheme, which are not specified by this page. It confirms the local semantic obligations and divergence only, not the rest of the stream or any implementation acceptance.
