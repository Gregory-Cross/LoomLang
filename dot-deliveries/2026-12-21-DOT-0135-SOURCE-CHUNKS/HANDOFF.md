# DOT-0135 handoff

PASS for 49 synthetic comparisons and four model mutation witnesses at the pinned public source. See `REPORT.md` for source locations and limits, `STREAMS.json` for the comparisons, and `RUN-LOG.txt` for the preregistration and replay. There is no native or installed result.

Lessons: A full retained buffer is not a complete input without true EOF. An over-limit read rejects the whole returned batch, and the EOF count is deliberately published before the digest.

New ideas: Keep the zero-limit twin starts and compare an EOF-probe failure against a digest failure with identical bytes retained. They discriminate parts of the contract that final payload length alone cannot check.

Independent review: Proposed only; reviewer independence and availability are unverified, and nothing was routed. Re-derive the zero- and chunk-boundary last request directly from `driver.ml:57–74`, then independently count the returned bytes for each of the 49 starts without running the author scripts. In particular, compare the rejected batch against the preceding retained prefix, and distinguish the lack of an EOF response from a successful EOF followed by a digest fault.
