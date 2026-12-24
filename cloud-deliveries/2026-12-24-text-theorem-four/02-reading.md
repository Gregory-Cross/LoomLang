# 2. The version at 7e08c8ab, read

Written 2026-12-24T20:26:42Z. SOURCE = read in the files or run here.

**The proof is right, and says what `Right` says. I found no supposition that is false of the runtime on a text of the emitter.** Four things are worth changing; all four are changed in the version here. None makes the old theorem false.

| Read | Verdict |
|---|---|
| `branch`, `later` | Right. They are what C means by the chain, also nested and without any path. SOURCE: 11 texts with 3,000 scripts each, gcc and clang, -O0 and -O2, against these definitions run in Lean, no difference ([supposed/](supposed)) |
| `CText.way` | Right in every case that the blind list names: the first of two arms with one number, none for a value outside the choice (no path runs, not even the else), the else, no path at all. If no path fits, `way` is silent and the runtime ends with a fault; `enters` excludes it |
| `r_enter`, `r_select` | Right. After a line that isn't taken, the runtime leaves the subject open; nothing in `Memory` looks at that |
| `r_guard` | True there: without a call nothing can bring this stop. With calls it is false, and another sentence takes its place |
| `Whole`, `Right` | Right, and `enters` is needed |
| `Source.tree` | Right for its kind |

**What I would say otherwise, and now do:**

1. **`c_run` supposed too much.** "The run returns what its lines return" also says that the lines end. That isn't C's business; it is a fact about the program and its allowance. Now it is proved, and `c_run` begins with "if".
2. **`r_exit` was one "exactly if".** It also said that a run at the depth limit always ends with exit 0. The theorem doesn't need that, so the version here doesn't suppose it.
3. **`taken` must exclude a report.** A start that is only reported ends with exit 0, and `root` never runs. `Right` holds only if one reads "taken" as "`root` starts". The comment now says so.
4. **`first` was found by the joined name** `definition.occurrence`. With several definitions two sites could share it. INFERENCE: it can't happen in an admitted document, since the evaluator refuses names with a dot; but the reader of texts doesn't.

**One attack on `accepts` that failed.** A `Source` can give one site name to two literals with different labels. No document does. `accepts` says yes to the layout's own text for it, and the runtime reads the literal of the *first* copy, so `r_step` would be false of that text, and with it every use of `Assumed` for a real computer. But the runtime refuses such an image before `root` starts (`valid_copies`, read, NOT RUN), so the text isn't `taken`. The suppositions lean on `valid` in this way at other places too: a reason more to read `taken` as "`root` starts".

## The public sentence at 7e08c8ab, word by word

- **"reports exactly the payments, the balances and the end"**: true.
- **"or it doesn't end with exit 0"**: true for programs without calls. For programs with calls it is false in edition 3 (the stop "stack guard" ends with exit 0).
- **"any input … that the language admits"**: right, if one remembers that a refused start gives a *report*, also with exit 0.
- **"a small checking program, proved in Lean"**: what is proved is that its *yes* is enough. The compiled program `textcheck` isn't proved; for fourteen texts Lean's kernel itself computes the yes.
- **"16 things … that aren't proved"**: true. That they were tried deserves a word too.
- **Not said:** a text that carries another program's digest is accepted all the same (known, still open).

## The new sentence

> For Loom programs without rules, made of any number of definitions that call each other and themselves, of literals, `let`, addition, subtraction, comparison, tuples, cases and choices: if a small checking program, whose yes is proved in Lean to be enough, accepts the C text that the compiler wrote, then that text, run on any input, any allowance and any planned interruption that the language admits, reports exactly the payments, the balances and the end that the language prescribes; or its last line says that calls were nested too deep for this build; or it doesn't end with exit 0. This supposes, by name, 25 things about the C compiler and the runtime library that were tried and aren't proved.
