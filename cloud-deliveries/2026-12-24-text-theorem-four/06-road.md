# 6. The road to the rest

Written 2026-12-24T20:27:11Z. INFERENCE throughout; the estimates come from what choices and calls cost. Choices: 1,065 lines of Lean in `Text/`. Calls: 1,388, where the road had said 2,500 to 3,000. What made them cheap was one layout function and one lemma for both outcomes, and suppositions that speak of `At`.

| Step | What | Lines of Lean | Opens |
|---|---|---|---|
| (r) | **Rules.** A new row and one new line, `b=a1_match(..)`; the paths are those of a choice, already there. New: patterns in the text (`tags_`, `heads_`), which rule fits (`firstMatch` against the arrays), several variables bound at once. The definition's root is a choice without a subject, so `Paths.beside` serves again. The end `failed` doesn't come up: the emitter refuses rules that may match nothing | 700 to 900 | 18 programs; 3 more of the shelf (12 of 14) |
| (n) | Names in octal, and `u` behind numbers from 2^63 on: only `print` and `guess`; and that C reads the octal back is a definition to be read | 80 | 4 programs |
| (g) | "Fewer than D frames, no guard": `r_call` with the depth, and a bound on the frames of a run | 150 | no program; the second half of the theorem says more |
| (s) | **From the start document.** Today two readers are compared, the small one of `textcheck` and `LoomE3.Decode`. Better: *one* function from the program that `Decode` gives (with its literals' labels) to `Source`, and a proof that `Source.program` undoes it. Then the theorem speaks of the document's own bytes | 400 | no program; closes a gap that today only tests close |
| (d) | The digest: `accepts` compares it with that of the document. SHA-256 in Lean, compiled; in the kernel it is slow | 150 | the last freedom of a text |
| (4) | **Edition 4** | 900 to 1,200, and a change of base | |

**Edition 4 in more detail.** A call of another definition in last place is handed over: the function empties its frame, notes the call in `r->handed`, moves the arguments out and returns; the driver `group_N` calls the next one in a loop.

1. `Went` gets a third outcome, "returned, with the call g and the arguments ws noted". The state that `jump_beside` reaches is the same one but for the last line, so most of it serves.
2. `calls_beside` is stated for the driver, with one induction more over its loop; each round has paid, so it is the induction of `rounds` again.
3. `Memory` gets `handed`, `Machine.line` the driver's lines. L7 (groups, ways, the width of the driver's array) is the greater part of the layout.
4. `root` hands nothing over but `definition_0` does: `Last` already tells the two apart by its argument.
5. The evaluator below is edition 4's own in Lean, with new operations. The rows of operations are read off its table (`Op.event`), so `r_step` stays as it is.
6. Its stop "stack guard": whether it still ends with exit 0 is the owner's open question of 7e08c8ab (05-guard). `Whole` covers either answer.

**The order I would take:** (r) first, since the shelf and the sets need it and edition 4 has rules too; then (4); (s) before the theorem is shown to anyone outside, because "the text of *this* document" is what a reader will take it to say; (n), (g) and (d) when there is time.

**What gets no cheaper:** the suppositions. 25 now, some 28 with rules, 32 with edition 4. Each needs its trial on the real runtime. `r_step` is still the great one: it holds all prices and all forming of values, and nothing in this folder makes it smaller.
