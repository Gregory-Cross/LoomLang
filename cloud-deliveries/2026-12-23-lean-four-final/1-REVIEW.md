# 1. First reading of the four pieces

Read line by line, then run in separate copies of 4f07c55 with `E4.patch`. The numbers are from [logs/review.txt](logs/review.txt).

| Piece | Verdict | What I tried |
|---|---|---|
| `patch/fit.patch` | **PASS WITH NITS** | Taken out of E4.patch again, the audit stops ("7 documents for 6 programs") and check 6 finds another digest, as its author says. With it all checks pass. Every name in the audit of edition 3 is in that of edition 4 |
| `patch/nits.patch` | **PASS** | All checks pass. I listed every theorem of the library that has a place in a source file, 664 of them: none is left out by the new `theirs`. A condition added to `eq_of_digits` is noticed |
| `sharper/Sharper.lean` | **PASS** | Builds on Lean's three axioms. With the lower end one higher, and with another exception than 7, it doesn't build. A count of my own over all operands of up to 9 digits gives the sets of `div_exact`, the exception included |
| `sharper/range.patch` | **PASS** | Builds; audit and kernel pass, alone and together with nits.patch (both NOT RUN before). Check 5 shows 3 differences, all in the range shown, as announced. The words of the page on this decision are the same set |

## Nits

1. **fit.patch cures the symptom.** It writes a new digest and a longer list, so the next file in edition 3 breaks the same two checks in the same way. That is point 4 of this task; see [3-GROWTH.md](3-GROWTH.md).
2. **fit.patch, OPERATIONS.md:** "Of the 482 statements 461 stand word for word" was counted by hand. A check counts it now. It also counts conditions that stand in structures, so its numbers are 506 and 484. INFERENCE: both counts agree, since of the 22 others one is such a condition.
3. **nits.patch still goes by names.** `eq_def` or `inj` as the last part of a name of ours would be passed over in silence. Today there is none. The final text asks instead whether the theorem has a place in a file, and says what it leaves out.
4. **Sharper.lean and range.patch** share the lemma `div_width_low`, as their author says. In the final text it stands once.
5. **Two comments of Sharper.lean** speak of the owner's choice as open. It is made; they are gone.
