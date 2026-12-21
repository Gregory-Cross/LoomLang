# Handoff: 0129 limb carries

**PASS, author desk evidence only.** The fixed 196 ordered pairs gave exactly
392 matches, 784 unchanged operand-occurrence snapshots and 165 canonical
zeros. The three model-only controls were detected. No OCaml, native,
original-corpus or outside review run is claimed.

Read [REPORT.md](REPORT.md) first. The frozen oracle and the model records
are [PREDICTIONS.json](PREDICTIONS.json) and [ACTUAL.jsonl](ACTUAL.jsonl).
[COMMANDS.md](COMMANDS.md) gives the source verification and three serial
Python commands. [INPUT_BINDINGS.json](INPUT_BINDINGS.json) binds only the
four public source blobs; [OUTPUT_BINDINGS.json](OUTPUT_BINDINGS.json) binds
all other delivery files.

For review, a positional calculation of the dense five-limb square and
the four-step borrow provides a quick anchor before reconstructing the
finite tables separately. The author's model and readback are not required
for that reconstruction.

Lessons: A maximum carry to the row-final cell can be lost even though every inner digit is correct. Separately record signed subtraction parts, outgoing borrow and the path that clamped a negative result.

New ideas: Retain the three smallest separating rows as possible later interface-level controls. That would be a separate selection and run, not a claim about the compiler from this packet.
