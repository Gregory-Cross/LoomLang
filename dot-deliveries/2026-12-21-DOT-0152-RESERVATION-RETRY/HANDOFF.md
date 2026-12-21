# Handoff · 0152 reservation retry

**Standing:** Sealed bounded author evidence at public LoomLang
`928720a550f0a51cc93b88a417163b16562f5a94`. No production or
independent-review claim.

**Lessons:** A free Running read and a successful debit each authorize
the current callback once. An intervening stop affects a new read, not
an already authorized callback. An after-both free return tests latch
retention; it cannot stand in for the delayed free callback or for
an exact accounting read.

**New ideas:** For a subsequent independent review, compare closed-form
labelled words and full stop payloads, then explicitly check delayed
free and paid callback timing even when the terminal result matches
another serial order. That catches the timing-only portions of the
synthetic early/cancel controls without a host-thread test.

**Review requested by the card, NOT RUN:** Proposed Codex H, only after
independence and availability can be established by the authorized
coordinator. The reviewer must not have built the fixtures or models.
Derive candidate words by local step sequences; compare both serial
orders and nonoverlap using the returned bytes, without running the
author scripts. Examine the older delayed free callback separately
from later C. No reviewer was contacted or task started. The internal
pencil and read-back cross-checks here are author evidence only.
