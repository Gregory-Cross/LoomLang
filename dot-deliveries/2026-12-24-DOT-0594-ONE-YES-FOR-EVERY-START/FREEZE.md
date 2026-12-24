# Frozen paper judgement and experiment plan

SOURCE: two-tools-read/C-SPLIT.md proposes a second canonical writer and
a full-cell path check. INFERENCE: equal bytes implies one fixed generated
program (including every branch) is identical to the independent canonical
writer's prediction, not that either writer's semantics, resolved source,
or compile/link/runtime are correct. A shared wrong row mapping or wrong
trusted helper can give the same bytes. A full-set check alone accepts
a wrong *live* cell if cell identity is not tracked; check lexical source
and per-read provenance as well. Equal full sets at a join are not enough
unless the content roles agree or the join has an explicit phi/result role.
Do not confuse source-independent semantics with runtime admission,
machine execution, or arbitrary C equivalence. Byte inequality is a
request for investigation, not a proof of incorrect C.

PROPOSED: generate rows from ordered source trees independently, verify
lexical bindings, canonical allocation, capacities, eligibility, and
derive body actions from the relation already bound in 0586. Emit deterministic
canonical token/text form without calling the production writer; compare
actual emitted text offline. If exact cosmetic formatting cannot be
derived from the contract, state that (no claim of byte equality);
do not silently normalize it. Existing checker modules are explicitly
shared within the independent path, not the production emitter.
Plan checker: abstract cells hold an empty marker or a semantic role;
ordinary writes require empty, reads require expected role, releases
require full and no later use. Traverse branches separately, forget
unreachable paths only by a proved rule, validate each success/stop
and transfer. Back edge requires exact entry invariant after parameter
handover; finite domain of role/cell states means worklist terminates
(or cap is NOT RUN). Include unmatched exits, heterogeneous arm
roles, and root versus called body. A cleanup helper is a trusted
contract, not a proof of its C implementation.

Tests: all SHA-bound final E3/E4 public archive starts; all available
bound shelf/four forms; compare emitted C only, never execute changed
texts/plans. Healthy controls and small harmless token edits and
synthetic plan mistakes frozen before cases. One attempt per candidate,
4GiB virtual memory, 120s per heavy batch, 4MB text cap, one shared
build slot. Report unsupported and incomplete separately. Prediction:
byte comparison catches all changes relative to exact canonical text;
initial formatting mismatch likely; full-set only checker insufficient;
static rejection of some noncanonical but lawful plans expected.
R4 prohibits unlisted shelf files despite card's broader clause.
