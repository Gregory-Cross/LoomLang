# Ten Loom patterns to copy (proposed text)
Paste a line or block into a file `p.loom`; add `input 3` and `grant 100000 10000` (or the inputs shown). `python3 loomtext.py doc p.loom > p.json` makes today's JSON start: run that start. Text is proposed, not an edition. All ten current JSON pairs are in `documents/`, exact written forms in `text/`. W/C below is **actual paid work/construction** for the two named inputs, not time.

1. **Read:** `main(x) = x` — 3→3, 6→6; **2/0 → 2/0**. A read costs 1; don't rebuild an already held value.
2. **Calculate:** `main(x) = x + x` — 3→6, 6→12; **32/3 → 41/4**. Wider operands cost more; save repeated calculations. Minus stops at zero.
3. **Compare:** `main(x) = compare(x, 4)` — 3→order.0, 6→order.2; **28/2 → 39/2**. Equal operand widths add a premium; avoid repeated compares.
4. **Choose:** `main(x) = if x < 4 then 4 else x` — 3→4, 6→6; **29/2 → 40/2**. Only chosen branch runs; don't compute both first.
5. **Call a helper:** 3→6, 6→12; **34/3 → 43/4**. Call fee plus args and body; avoid needless wrappers.
```
main(x) = twice(x)
twice(n) = n + n
```
6. **Read a tuple:** `main(t) = t[1]` — input <2,5> or <2,5,7,9> gives 5; **6/0 → 6/0**. Zero-based index determines fee; don't copy the tuple to access it.
7. **Length:** `main(t) = length(t)` — same tuples give 2 or 4; **5/2 → 6/3**. Length's bit width matters; bind once before a loop.
8. **Bind and reuse:** 3→12, 6→24; **72/7 → 86/9**. Let itself is free; using the result twice avoids the repeated addition.
```
main(n) =
  let double = n + n
  double + double
```
9. **Optional answer:** `main(x) = option.1(x)` — 3→option.1(3), 6→option.1(6); **6/2 → 7/2**. Payload width changes W; new case costs two cells. Use `option.0` for absence, not 0.
10. **Loop:** use input 4 or 8 (sum 10 or 36); **395/30 → 868/77**. Twice rounds plus more digit work; carry total rather than recomputing a prefix.
```
main(n) = sum(n, 0)
sum(n, acc) = if n = 0 then acc else sum(n - 1, acc + n)
```

**Last place matters:** Compare the same sum (input 4,8,32,64) with `main(n) = sum(n)` and `sum(n) = if n = 0 then 0 else n + sum(n - 1)`. Both E3 and E4 (first line `edition 4`) paid these W/C:
| n | last call | pending addition |
|---:|---:|---:|
|4|395/30|375/26|
|8|868/77|801/66|
|32|4342/475|4073/420|
|64|9807/1132|9179/1017|
At 64, E3 last/pending record bytes 1958229/9531922; E4 1889869/9470531. In both, last call saves bytes, not price in these runs. Same operations in both editions; E4 does not make a pending continuation free. No physical memory/stack guarantee.

**Common beginner mistakes** (actual evaluator messages in MISTAKES.md). Names must be bound; tuples aren't numbers; indexing starts at 0; check length; don't pretend an unknown function or choice exists; spell let names exactly; allow enough W. Wrong-kind expressions can give an ordinary none rather than an error. A stop isn't a false result. If an `if` needs to supply an arithmetic operand, bind it with let or call a helper.

Use `check.py` to check the recorded figures against frozen inputs and completed ledgers. The measured panel uses E3 except the labelled E4 tail controls; host record bytes aren't logical prices.

**Combine:** the independent reader's original first-hit program also runs unchanged (nested else-if and tuple access in a condition are supported):
```
main(t) = first(t, 0)
first(t, i) =
  if i = length(t) then option.0
  else if t[i] < 6 then first(t, i + 1) else option.1(t[i])
```
For <2,5,8,10> it returns option.1(8) at **274/26**; for <2,5> option.0(⟨⟩) at **223/19**. Here `option.0` alone really is the empty-payload spelling.
