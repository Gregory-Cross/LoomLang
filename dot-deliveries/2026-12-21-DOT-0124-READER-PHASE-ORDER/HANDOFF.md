# 0124 handoff

Author verdict: PASS for the fixed Python model only. Native/OCaml reader and independent review NOT RUN.

Start with REPORT.md, then follow PHASES.json and the frozen PREDICTIONS.json. SYNTHETIC.json gives the original bytes and SHA-256. RESULTS.json records the reference-model outcome and every divergent mutant. COMMANDS.md and the four clocked logs identify the exact tools, limits and commands. INPUT_BINDINGS.json names only the four pinned public inputs; OUTPUT_BINDINGS.json seals this packet apart from itself.

Lessons: A later byte in an earlier phase can outrank an earlier syntax fault. A complete multibyte prefix before a malformed lead, not a complete multibyte suffix alone, is needed to expose a byte-column decoder.

New ideas: Keep a tiny syntax-plus-malformed pair and an EOF-after-CRLF/previous-token pair as separate future native obligations, alongside a limit overshoot greater than one to distinguish the threshold from total file size. No fixture addition is made here.

Suggested independent check: Reconstruct the 48 matrix byte strings and two limits without using author scripts. Re-derive the earliest pass for the syntax-plus-malformed pair, the consumed prefix on X02, and the EOF boundary on X07. Compare exact returned bytes and records only if the reviewer has their own authorized route. This packet records no contact, scheduling, review result or acceptance.
