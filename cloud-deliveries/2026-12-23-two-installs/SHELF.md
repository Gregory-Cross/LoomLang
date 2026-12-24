# The shelf and the pages, read

SOURCE (run here on Linux: OCaml 4.14.1 and 5.5.2, Rust, Python 3.13, Node 22) unless marked. Tools in [tools](tools).

## 1 Program 14: may go in with a change of its page (patch 5)

**What the page allows:** n ≥ 1, positions below n, natural numbers.

**Proof that the answer is right.** Let L be the least number with 4^L ≥ n.

1. *Ways.* `run.py` writes a position i as its L digits in base 4, highest first. Since i < n ≤ 4^L, L digits are enough. So all ways have length L, and two positions have the same way only if they are equal.
2. *Form.* Call a tree full of height 0 if it is `leaf.0(v)`, and full of height h + 1 if it is a tuple of four full trees of height h.
3. *`zeros(k, t)`* returns t for k = 0, else `zeros(k − 1, ⟨t,t,t,t⟩)`. By induction on k: if t is full of height h, the result is full of height h + k. `main` calls it with L and `leaf.0(0)`, so the first tree is full of height L and holds 0 everywhere. `sub` never goes below 0, since the round with k = 0 stops first.
4. *`read(t, w)`*, t full of height h, w of length h. h = 0: t is a leaf and w is `way.0(⟨⟩)`, so the first rule fits and gives its number. h + 1: w begins with one of `way.1` to `way.4`. The first rule doesn't fit, since it wants `way.0`; of the other four exactly one does. It goes into branch 0 to 3 with the rest, of length h.
5. *`change(t, w, v)`* returns a full tree t′ of the same height, with `read(t′, w) = v` and `read(t′, u) = read(t, u)` for each other way u of that length. h = 0: there is only one way, and the new leaf holds v. h + 1: the branch that w names is changed, the other three are taken over (site by site: `keep j_i` stands at place i and reads place i, `new j` stands at place j and reads place j; compared for all 16). If u begins with another digit, it goes into a branch that was taken over. If it begins with the same digit, the rest differs, and the induction applies.
6. *`writes`* applies the changes in the order of the list, *`reads`* adds up in its order; both go one cell further in each round, so they end. By 5, a read gives the last number written to its place, or 0.
7. *The end.* Each call goes to a shorter way, a shorter list or a smaller k. With enough allowance the run returns the sum. With less it stops with `work` or `construction`; it never returns another number.

**Test.** 300 inputs of my own (n from 1 to 2^80, repeated places, no changes, no reads, numbers to 200 digits) against a Python dictionary: 300 right. Four planted faults (wrong branch kept, wrong branch read, changes dropped, sum turned round) were seen in 5, 15, 33 and 33 of 60 inputs.

**Prices.** I wrote a small evaluator of the ten forms from [SHEET.md](../../docs/start/SHEET.md) alone. Answer and price are the same in all 300, among them 478 / 43 and 3174 / 339. With the generator of the delivery it also gives all 15 pairs of the table for ways with 2, 4 and 8 branches. NOT RUN: the column "compares positions". That program isn't in this repository, so nobody can repeat it. Patch 5 says so.

**Other inputs.**

| Input | Answer |
|---|---|
| 0 places, a position ≥ n | `Nothing compared: a position must be below the number of places`, exit 2 |
| a negative number, `true`, `4.0`, a tuple as number, more than 4096 binary digits | `Nothing compared: expected bounded natural` |
| a change with three members | the message about positions: right to refuse, wrong words. A nit, left |
| **100 changes and 100 reads** | right |
| **130 of each** | `No answer: stdout-cap`: the record passes 64 MiB |
| **500 of each** | `Nothing compared: maximum recursion depth exceeded` |

The last two are allowed by the page and get no answer. None gets a wrong one. But the page showed prices for n = 1024 and didn't say that `run.py` can't do them. Patch 5 does.

## 2 `public.py`: may go in with one sentence of its page (patch 5)

| | Tried | Result |
|---|---:|---|
| wrong evaluators: wide result, price, axis, balance, member missing, other brackets, 1.0 for 1, two lines, wrong ending, `false` for 0 | 10 | all `FAILED` |
| changed sets: emptied, line lost or doubled with renewed digest, document changed or gone, CRLF, answer changed, unknown name | 9 | all `SET ERROR` |
| **one document 70 times under 70 names, and the digest renewed** | 1 | **`ANSWERS ONLY`, exit 4** |
| right evaluators in another dress: no line end, other order, blanks, CRLF, escapes, slow, in two pieces | 8 | all accepted |
| **right, but with a byte order mark, or with a word on standard error** | 2 | **`FAILED`** |

- The set that passed needs somebody who rewrites the set and the digest in `run.py`. No check inside the folder helps against that; a changed digest shows in the diff. I leave it.
- It is right to refuse the last two, but the page didn't name these conditions, nor the 20 seconds that each run has. Patch 5 adds them.
- It never ends with 0 and never says `PASS`.

## 3 `playground.js` and the changed tests: may go in

- **`playground.js`** runs in Node only. No page loads it, and `playground/` isn't changed. It reads two files, `playground/loom.js` and the start that is named, writes one line and ends. It has no network call, `loom.js` neither. I ran it with Node's `--permission` and leave to read just these two: 220 starts of my own, under both observers, the same ending, result and price as the Rust evaluator.
- **`test_runner.py`** starts small Python programs, copies the folder into a temporary folder and deletes that. No network. Of 10 faults that I planted in `run.py` and `public.py` it sees 9. The tenth takes away the count of lines; two answers in two lines are still refused, by the JSON reader.
- **`check_pages.py`** types the new page's commands too. It ran on the final tree with both packages: `96 as printed, 0 not`.
- **`stream-loop.py`** starts the evaluator with a limit of memory and time, and writes only a temporary file.

## 4 The loop page: may go in, with two clearer places (patch 5)

Three new readers (models), who got the page and a run command only:

| Loop | First run | On 60 lists of mine | What stopped them later |
|---|---|---|---|
| place of the first entry equal to x, else the length | right | 60 right | an empty `"list"` refused |
| largest difference between neighbours, 0 if there are none | right | 60 right | the same |
| does the list read the same both ways? | right | 60 right | the same |

- All three met the same refusal when they tried the empty list, though the page has a sentence about it. All three called it hard to read or missed it. It now says what not to do.
- Two asked what `"order"` is. It now says so.
- Checked by runs of my own: the mended sentence about a loop from i = 1 (it runs on for the empty list, until work runs out), `case_of` as an operand (refused in `add`, `get`, `compare`, `length`), the answer 5, the prices for 4, 40 and 200 entries, both rows of the table (36,192 / 3,600 and 36,050 / 3,617 with 102 million bytes). NOT RUN: the 43,195 of the loop with a tuple.

## 5 Patch 4: may not go in as it was. The new one has one sentence

| Part of the old patch 4 | Now |
|---|---|
| README.md, line 7, "any rule may still change" | done on main in other words. Dropped |
| README.md, line 11, bold type | a matter of taste. Dropped |
| README.md, the row "Drafts." | done on main. Dropped, with the added sentence on `docs/spec`: it is true (FREEZE.md, "Pages that the page cites"), but nobody needs it there |
| SHEET.md, line 5 | done on main. Dropped |
| **CHECK-A-RECORD.md, "proposed located records"** | **still needed.** The heading in `compiler/m2/editions/E3/EDITION.md`, line 87, is "E3-d · Pre-entry decision and located records" |

I searched the front pages, `docs/start`, `docs/about`, `examples`, `playground` and `contrib` for words such as draft, provisional and "may still change". No other sentence calls edition 3 unfinished.

Patch 5 also mends a sentence of `examples/README.md` that my reading made false: that nobody had read program 14.
