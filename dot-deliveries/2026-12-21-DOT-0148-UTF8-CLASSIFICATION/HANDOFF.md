# Handoff · 0148

Standing: sealed author evidence for the pinned Loom reader's finite UTF-8/position models. No compiler or native decoder execution, source edits, install, admission, independent review or issue closure. REPORT.md is the result; UTF8.json is the streamed census, fixtures, mutation outcomes and descriptor metadata. CHECK.py is the standalone reproduction, with its inputs and commands identified separately.

Lessons: Full decoding precedes character refusal; the position of a later malformed sequence still counts each preceding decoded scalar once, even if that scalar would be rejected by the lexer. Reader line and column are deliberately absent from the driver projection.

New ideas: An independent native check could separate failure-byte selection, scalar-width column accounting and interior BOM handling with three small paired witnesses, without extending the general parser test surface.
