SEALED — source-bound E3 observation design and bounded desk checks, author evidence only.

SOURCE: Work window (UTC, clock at scratch creation through final packaging): 2026-12-21T15:38:50Z to 2026-12-21T15:44:31Z. All seven public inputs match the sealed pin; no Acer1 write, compile, upload, merge, install, or invocation of the runtime. BINDINGS.log and TESTS.log hold the source/transcript checkpoints. Checkout inputs were acquired through a no-checkout public partial clone and git cat-file blob on exactly the seven pinned paths. Raw input hashes were checked with sha256sum --check; analysis used line inspection (nl, sed, grep) and Python's standard JSON reader for the one specified start. The synthetic checker ran serially under ulimit -v 1048576, Python 3.12.16, with no imports from Loom. No cap was reached.

SOURCE: One private Dot author helper (E3, Max effort) traced the sources, drafted the witness and authored the desk fixtures. The coordinating Dot separately cross-read make_key/forget, stage/record growth and both cleanup branches; it corroborated that the existing samples precede release and that line 612 does not explicitly null k, unlike 593. This is a bounded internal corroboration, not the repository's independent review. No reviewer was contacted. Independent intake, executable observation and installation remain separate.

Lessons: A marker labelled discard/free can occur before freeing the result block, and says nothing about disposal of the reserved key. The HOST path's later null call must not double the evidence.

New ideas: Use a reservation occurrence token and separate block token rather than a pointer or reusable formed id. Pair key-digit clear normal return with disposal normal return and a checked scope end; challenge the resulting boundary with a paper no-op-helper control.

NOT RUN: native build or replay, public/ref equivalence, toolchain switch, real diagnostics receipt and physical reclamation. No compiler postimage or frozen data change. N1 and ref-call precedence were untouched.
