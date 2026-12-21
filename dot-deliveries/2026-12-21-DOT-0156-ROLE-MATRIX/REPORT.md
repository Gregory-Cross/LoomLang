# SEALED: one spelling, eleven contexts

**INFERENCE (author desk evidence).** The template/role table and a separate scanner, parser and pass-ordered resolver agreed on all 176 labelled cases at LoomLang `554bea9417426cbcedfb2d0117e2b274058d5a66`. All entry arguments were syntactically valid words. On the checker projection, 42 cases admitted and 134 refused. All 32 nesting comparisons passed, and all seven planted model faults were detected. No compiler, probe, recursive program or native process under review was executed.

## What determines the role

- **SOURCE — `compiler/READER.md:9–29,33–40`; `compiler/src/reader.ml:136–181,194–218,221–270`.** The reader retains the maximal case-sensitive word and its byte span. Literal lower-case `def` is required when starting a declaration. At the declaration name, binder, bare reference or application head, any word token is parsed, including each of the five reserved spellings. For example, `def def[z]=z` parses; the fault is later. `Def` is not `def`, and `tuple0` is one ordinary word, not a reserved prefix and a digit. A term occurrence has its own half-open byte span; diagnostic locations start at the offending word.
- **SOURCE — `compiler/CHECKER.md:9–14,18–43`; `compiler/src/checker.ml:60–148,161–211,224–244`.** Collect every global before checking any arity or binder. Check all declaration counts before binders, then resolve all bodies before selecting entry. `def` has keyword role; `add`, `sub`, `mul` have primitive roles; `tuple` constructor role. Bare references require the current definition's local slot zero. A head takes zero or more operands if it is `tuple`, two for each primitive, one for a named definition, and none of these roles can make a parameter or `def` callable. Head checks precede operands; resolved children preserve written order. Use of the ordinary word `row` depends on binding; it is not another constructor. The spelling `none` alone does not denote a literal in this source grammar.
- **SOURCE — `compiler/DRIVER.md:13–21,37–45`; `compiler/src/driver.ml:3–6,27–47,99–108,116–138`.** Invocation WORD validation checks characters, not semantic role. Entry selection then inspects reserved words and globals, never caller-local bindings. The checker retains a definition, path and reader position for a source refusal. The driver's internal location projection passes definition/path/offset or no source anchor for an entry refusal; it does not send the checker line/column through this function. This report does not model rendered report bytes or any post-admission behavior.

## Finite matrix

**INFERENCE.** Each source starts from two LF-terminated definitions; the nine main columns change only their specified occurrence or entry, and the last two add the specified outer tuple. `FIXTURES.jsonl` contains the source+entry pairs. `ROLES.json` contains original tokens/forms, definition and local table prefixes (no speculative local table after an early stop), all selected definition and call indices, ordered resolved operands or first diagnostic and its facts, and driver location projection. Details are based on the sources above; there are no execution observations. Caps: four definitions, 32 expression nodes, 4,096 ASCII bytes; largest census fixture used three definitions and five expression nodes. No cap stopped a census comparison.

Legend: **OK** ordinary admission, **L** local reference, **Call** named call, **Op** arithmetic, **T** tuple; **RG** reserved global, **DG** duplicate global, **RB** reserved binder, **BG** binder/global collision, **WR** wrong role as reference, **WC** wrong role as call, **UV** unbound bare word, **UC** unknown head, **PA/NA** primitive/named arity, **ER/EM** entry wrong role/missing. Nested successful cells show their inner result; the outer tuple still has literal 0 first.

| W | New global | Main binder | Bare | [] | [x] | [x,0] | [x,0,1] | Entry | Late binder | Nested bare | Nested [x] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `def` | RG | RB | WR | WC | WC | WC | WC | ER | RB | WR | WC |
| `add` | RG | RB | WR | PA | PA | Op | PA | ER | RB | WR | PA |
| `sub` | RG | RB | WR | PA | PA | Op | PA | ER | RB | WR | PA |
| `mul` | RG | RB | WR | PA | PA | Op | PA | ER | RB | WR | PA |
| `tuple` | RG | RB | WR | T | T | T | T | ER | RB | WR | T |
| `row` | OK | OK | UV | UC | UC | UC | UC | EM | OK | UV | UC |
| `Def` | OK | OK | UV | UC | UC | UC | UC | EM | OK | UV | UC |
| `ADD` | OK | OK | UV | UC | UC | UC | UC | EM | OK | UV | UC |
| `tuple0` | OK | OK | UV | UC | UC | UC | UC | EM | OK | UV | UC |
| `_x` | OK | OK | UV | UC | UC | UC | UC | EM | OK | UV | UC |
| `x` | BG | OK | L | WC | WC | WC | WC | EM | OK | L | WC |
| `f` | DG | BG | WR | NA | Call | NA | NA | OK | BG | WR | Call |
| `main` | DG | BG | WR | NA | Call | NA | NA | OK | BG | WR | Call |
| `missing` | OK | OK | UV | UC | UC | UC | UC | EM | OK | UV | UC |
| `none` | OK | OK | UV | UC | UC | UC | UC | EM | OK | UV | UC |
| `a9` | OK | OK | UV | UC | UC | UC | UC | EM | OK | UV | UC |
| **Admitted** | 8 | 9 | 1 | 1 | 3 | 4 | 1 | 2 | 9 | 1 | 3 |

**INFERENCE (small separating cases).** Appending `def x[z]=z` inserts global `x` at index 2, then refuses the original binder at definition 0, byte 9: `check.binder_global_collision`, facts `name=x, definition_index=0, global_index=2`. Appending `def late[x]=0` instead admits: its slot zero is separate from `main`'s slot zero. Selecting invocation `x` with the unchanged source gives `invoke.entry_missing` without a source anchor even though `x` resolves locally in that source. Selecting `f` instead picks definition 1. At the body of `main`, `f[x]` targets 1 and `main[x]` targets 0 (self-call); bare `f` and `main` are wrong-role, not unbound. Neither call was executed.

**INFERENCE (by first refusal).** Globals: 5 reserved, 2 duplicate. Binders: 10 reserved, 5 collisions. Body: 24 wrong role, 16 unbound references, 40 unknown heads, 12 primitive-arity, 6 named-arity. Entry: 5 wrong role, 9 missing. For 28 of the 32 matched wrappers, cause and facts stayed identical, definition remained 0, the path changed from `[]` to `[1]`, and the byte offset moved from 12 to 20. The four admitted controls retained the resolved inner form, with literal 0 preceding it. For example, bare `def` is a keyword in both placements, and `mul[x]` remains one operand short.

## Fixture join, not fixture-name matching

**INFERENCE.** Parsed actual source and entry fields in all 80 inline descriptors in `compiler/fixtures/checker/cases.jsonl:1–80`. Rendered their checker projections and matched all 80 stored expectation strings, including raw offsets and paths. Lines 81–82 are opaque deep descriptors, not expanded and **NOT RUN** because their declared depths exceed the model bound. No supplied descriptor was executed.

**INFERENCE.** There are 47 exact **role-level** cells, 127 with only analogous fixture evidence, and two gaps at the stated join precision. Exact role matching requires the actual same spelling, occurrence kind, expression path and written call arity (where applicable), the same first result and the same role, expected/actual counts or relative target/definition relation as applicable. This does **not** require the same unrelated surrounding declarations, offsets or actual operands. No cell matches an entire supplied source+entry byte-for-byte. An analogue shows the same role/result signature with a different spelling, path or written arity. Unreached incidental words in refused fixtures do not earn roles. Every credited occurrence has a fixture line and an actual anchor in `ROLES.json`.

- **SOURCE — fixture lines 27, 28, 54.** They show `row` as a named definition, a binder, and an unbound call head when not declared. **INFERENCE.** These are exact role witnesses for three different cells, not evidence of an alias.
- **SOURCE — fixture lines 33, 50, 69, 71.** The payloads specify `def` at nested path `[1]`, constructor role for invocation `tuple`, a one-argument `mul` at path `[1]`, and zero-argument `sub` at the root. **INFERENCE.** All four match corresponding role contexts even where the other declarations or arguments differ.
- **SOURCE — fixture lines 21–22 and 62.** The fixture sources spell `later` on a forward call, `f` on its own self-call, and `future` in a later-global collision. **INFERENCE.** They are analogues, not exact coverage of census cells `call1:f`, `call1:main` and `append_global:x`, respectively.
- **INFERENCE (reachable gaps).** `call3:f` and `call3:main` each reach `resolve.named_arity` with expected 1, actual 3. No inline descriptor has that signature; lines 70 and 73 exercise actual 2, not actual 3. More broadly, cells with no exact match can still have useful analogues.
- **SOURCE — `compiler/src/checker.ml:112–148,175–189,237–242`.** A collected definition and admitted binder of the same spelling cannot coexist in scope; needing a local as entry is not a reachable accepted role, and a tuple arity refusal is not a reachable checker cause. **INFERENCE.** A nonunary declaration and a malformed invocation word are possible on other source/argument inputs, but not in this panel because its declarations are unary and its words valid. Neither omission is evidence against the broader checker or its fixture suite.

## Controlled changes

**INFERENCE.** One mutation at a time, taking only externally distinguishable admission/first-diagnostic or resolved-body changes, not comparing internal table implementation:

| Altered model rule | Cells changed | First cell |
|---|---:|---|
| Fold case | 22 | new global `Def`: admission becomes reserved global |
| Treat a reserved prefix as reserved | 11 | new global `tuple0` becomes reserved |
| Treat `row` as another tuple constructor | 11 | new global `row` becomes reserved |
| Accept a global as a local read | 4 | bare `f` admits instead of wrong role |
| Permit a unary local call | 2 | `x[x]` admits instead of wrong role |
| Give tuple arity one | 35 | `tuple[]` becomes an arity refusal |
| Select a parameter as entry | 1 | entry `x` admits instead of missing |

**PROPOSED.** Add the two named-arity-3 cells as a matched pair if consolidating the descriptor set. Keep the three-way `x` contrast (bare / head / entry) and the `row` / `tuple0` contrasts when editing grammar tests. These are candidates for independent review, not adopted policy, a source patch, installation or a closure decision.

**Replay.** Use the seven named public blobs at the listed pin; `INPUT_BINDINGS.json` binds exact bytes. Under Bash with Python 3.12 standard library, from this delivery directory: `ulimit -v 1048576; python -B checker.py --public-root /path/to/extracted/public --output . --verify`. Do not use `-O`. `RUN_LOG.txt` records the executed command and its repeated byte check; `PREDICTIONS.md` was written before replay. Exact scope is the 176 synthetic cases and 80 inline descriptor projections, not every parser/checker path or the behavior of installed tools.
