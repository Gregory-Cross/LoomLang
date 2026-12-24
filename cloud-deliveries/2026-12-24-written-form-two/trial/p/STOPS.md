# Stops

## Writing, before any run
1. D, loop. Habit: `for d in range(1, n+1): if n % d == 0: count += 1`. Page: a definition calling itself is the loop. Copied the `sum` example, carrying the count as an argument.
2. D, remainder. Habit: `n % d`. Page: no `%`; `divmod(a, b)` in the table, needs `edition 4`. Took `qr[1]` as the remainder; the page gives the order of the pair.
3. D, `edition 4` "at the top". Before or after remarks? No example shown. Put it on the very first line, above the remark.
4. D, which way to count. Up to n is my habit; down to 0 saves a comparison with n and is what the page's example does. Went down. d = 0 is caught by the guard before divmod; the page doesn't say what divmod by 0 gives.
5. D, `let` between two guards. Habit says fine; page confirms any order. Python-wise it runs only if the guard before it didn't answer; I assumed the same here (else divmod(n, 0) would happen in the last round). Page doesn't say so outright.
6. D, "add 1 if it divides". Habit: `found += 1` under an `if`, then go on. No changing of names here, so I wrote the recursive call twice, once in the guard and once as last line.
7. F, `main` takes one input. Habit: `def main(t, k)`. Page: several values come as one tuple, so `input[0]`, `input[1]`. Is `input` allowed as a name, since `input` is also the line at the bottom? The page's example does it, so yes.
8. F, returning "nothing". Habit: `return None`. Task says option.0(⟨⟩); page says `option.0` without content is shown that way. Wrote `option.0`, not `option.0(<>)`.
9. F, position outside the tuple. Habit: IndexError would warn me. Page: silently none. So the length guard goes first.
10. Grant for D. Page: 100 to 200 work a round; 36 rounds * 200 = 7200, so 20000 to be safe. Construction has no per-round figure on the page; kept the example's 10 to 1 ratio, 2000: a guess.
11. Grant for F. At most 3 or 4 rounds; copied 5000 500 from the example.

## Runs
Count: 7 runs (D: 12, 1, 13, 36; F: three examples). All right with the first versions; only the input line changed. No refusals, so nothing to say about refusal sentences.

| input | result | work | construction |
|---|---|---|---|
| D 12 | 6 | 2351 | 175 |
| D 1 | 1 | 196 | 13 |
| D 13 | 2 | 2411 | 179 |
| D 36 | 9 | 7859 | 597 |
| F <<5, 7, 7>, 7> | option.1(1) | 186 | 15 |
| F <<5>, 6> | option.0(⟨⟩) | 141 | 9 |
| F <<>, 0> | option.0(⟨⟩) | 42 | 3 |

12. After the runs, reading the prices. D costs about 218 work a round at 36, more than the page's "100 to 200". My estimate 36 * 200 = 7200 would have run out (7859); only my padding to 20000 saved it. Construction was about 1/13 of the work, so 10 to 1 was enough.

## What I would have guessed wrong from Python (avoided because the page says it)
- `5 - 7` is 0, not -2. - `t[9]` gives none, no error. - `a - b + c` needs parentheses.
- a question about the wrong kind takes neither `if` nor `else`.
