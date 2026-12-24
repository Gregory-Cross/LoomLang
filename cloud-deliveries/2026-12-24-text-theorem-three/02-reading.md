# 2. The version at 91167a78, read

Compared with [01](01-supposed.md), which was pushed before I opened its Lean files. SOURCE = read in the files or run here; logs: [hole](logs/hole.txt), [killed](logs/killed.txt), [braces](logs/braces.txt).

## The verdict

**The proof is right and says what `Right` says. The suppositions are now true of the real runtime on the states that an emitted text reaches; I found none false there. But `accepts` said yes to texts that the emitter never writes, and for two kinds of them the public sentence was false.** Both are closed now. The words "or the run itself says that it is incomplete" are too strong.

| | What I looked for | Found |
|---|---|---|
| 1 | A supposition false of the **runtime** | None on emitted texts. The old falsehoods (a step before the entry's, a literal listed twice, a cell outside the frame) are gone: each needs a state or a text that `Machine.At` excludes. `runtime-sentences` had found the same ones, one function at a time; its REPORT wasn't there yet, its pages 01, 02 and 05 were, and I used them |
| 2 | A supposition false of **C** | **One, on an accepted text.** `print` writes any number in plain digits. A case number from 2^64 on is another number in C: 2^64+1 becomes 1 (seen). `accepts` took such a text. The recipe's `-Werror` stops it; without that flag the program would be another |
| 3 | `accepts` and programs that the language refuses | **A real hole.** With `mark` declared twice, the layout's own text is accepted; its image runs, writes a whole record with `mark.2(5)` and ends with exit 0. The evaluator writes a report, `duplicate-choice-declaration`. The emitter writes another text there, so nobody was hurt. But the theorem is about texts, not about the emitter |
| 4 | The 11 cases of `Machine.line` | Right. `runtime-sentences` went 4,439 scripted ways through three texts with GCC and clang, no difference. I did the same for the new cases ([04](04-next-step.md)) |
| 5 | `print`, columns against `a1.h` | Right |
| 6 | `Source.tree` against LAYOUT.md, L2 to L4, L8 to L11, L13 to L15 | Right for this kind |
| 7 | `limit` | Still only a word. The second half of the theorem is as good as one's reading of it |

## The sentence for the public, word by word

> … then that text, run on any input, any allowance and any planned interruption, reports exactly the payments, the balances and the end that the language prescribes, **or the run itself says that it is incomplete.**

- **"the run itself says"**: not always. A right program with 2,500 additions and 96 KiB of stack is killed by signal 11: no line, no word, no exit code of its own. The one who started it sees that it broke off; the run says nothing. Right would be: "or the run doesn't end with exit 0".
- **"any input"**: any that the runtime takes and the language admits. A `case` with a number out of range is refused before the run.
- **"any planned interruption"**: at a site that has an event. One at a `let` is refused.
- **"the language prescribes"**: `LoomE3.outcome` is that only for a program that edition 3 admits (row 3).
- **"13 things that are tested"**: `limit` can't be tested, and the pinned compiler wasn't.
- **"exactly the payments, the balances and the end"**: right, and it rightly doesn't say "the record".

My sentence for the new version stands in the [REPORT](REPORT.md).

## How it was closed

`Right` now asks for `LoomE3.Program.enters`, the edition's own check of program, input, screen and plan. `CText.sound` asks that each alternative is below 2^63 (from there on the emitter writes a `u`, which `print` doesn't). Both have a planted change that is noticed.

**Not closed, and known before:** the digest is not compared with the program. A text for p with another program's digest is accepted, and the runtime then takes the offers of that other program. "The way from the document to the program" is still a comparison in `textcheck` and in the audit, no proof.
