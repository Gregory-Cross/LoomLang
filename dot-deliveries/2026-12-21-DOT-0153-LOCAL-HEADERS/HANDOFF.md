# Handoff · 0153 local headers

PASS, author evidence only. Public pin and all seven input files match. The two synthetic models agreed on 113,427 labelled rows with 34 successes, and 34 successful repeats did not grow the modeled inventory. Ten deliberately changed model paths were detected. Native execution and independent review: NOT RUN.

Start with REPORT.md, then PREDICTIONS.md, HEADERS.json and COMMANDS.md. The inert TSV readout and executed counts are separately recorded in AUDIT.log and RUN.log.

Lessons: A store count cannot distinguish a reuse lookup from no lookup, and equal tuple header bytes do not distinguish the order of fields.

New ideas: Keep three independent decoding checks for byte spelling, ordered content and constructor/lookup placement. The smallest useful traces are a bare reserved prefix and a refusal that falsely tries to construct an already present value.
