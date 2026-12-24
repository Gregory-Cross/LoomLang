# Three runs by hand

Written from the page of dot/0563 (PAGE.md, A-b to A-d) and the pages of editions 3 and 4, **before I opened any model or any list of expected answers**, and before any program ran. I had read the page for the owner in `next-editions`, so I knew the pair 780 and 19 for program 15; no other number.

*Step* counts the priced events of the record from 1, also one that is refused. *Asked* is the growth g. *Held* is A when the event asks, *after* is A when everything that ends with the event has ended (choice, rule, let, return). The peak is the greatest held + asked. `f3` is the value `["formed",3]`. Values of the start weigh nothing.

A = digits and slots of the formed values alive + open calls + places kept by calls that wait.

## 1-share (edition 4), x = 5: `let t = x divmod 2 in ⟨t[0], t[0]+x⟩`

| Step | Event | Held | Asked | Sum | After | Why |
|---|---|---|---|---|---|---|
| 1 | entry | 0 | 1 | 1 | 1 | one open call |
| 2, 3 | x, 2 | 1 | 0 | – | 1 | |
| 4 | divmod | 1 | 6 | 7 | 7 | f1 = 2 (2), f2 = 1 (1), f3 = ⟨f1,f2⟩ (3). t owns f3 |
| 5–7 | t, 0, get | 7 | 0 | – | 7 | f1 now also waits as a field: no more digits |
| 8–10 | t, 0, get | 7 | 0 | – | 7 | |
| 11 | x | 7 | 0 | – | 7 | |
| 12 | add 2+5 | 7 | 3 | 10 | 10 | f4 = 7 (3) |
| 13 | tuple | 10 | 3 | **13** | 9 | f5 = ⟨f1,f4⟩ (3); then t ends: f3 and f2 die. f1 2 + f4 3 + f5 3 + 1 call |

**Peak 13 at step 13: values 9, open calls 1, kept places 0, asked 3.** The remainder, which nobody reads, is in it.
A call in last place doesn't occur, so the other rule gives 13 too.

## 2-sum (edition 3), x = 2: `f(n) = if n = 0 then 0 else n + f(n−1)`, `main(x) = f(x)`

| Step | Event | Held | Asked | Sum | After | Values, calls, places after |
|---|---|---|---|---|---|---|
| 1 | entry | 0 | 1 | 1 | 1 | 0, 1, 0 |
| 2 | x | 1 | 0 | – | 1 | |
| 3 | call f | 1 | 2 | 3 | 3 | 0, 2, 1: main keeps x |
| 4, 5 | n, 0 | 3 | 0 | – | 3 | |
| 6 | compare | 3 | 2 | 5 | 3 | f1 dies at the choice |
| 7–9 | n, n, 1 | 3 | 0 | – | 3 | |
| 10 | sub | 3 | 1 | 4 | 4 | f2 = 1 waits as argument. 1, 2, 1 |
| 11 | call f | 4 | 3 | 7 | 7 | 1, 3, 3: f keeps n and the left operand |
| 12, 13 | n, 0 | 7 | 0 | – | 7 | |
| 14 | compare | 7 | 2 | 9 | 7 | f3 dies |
| 15–17 | n, n, 1 | 7 | 0 | – | 7 | |
| 18 | sub | 7 | 1 | 8 | 8 | f4 = 0 (1 digit). 2, 3, 3 |
| 19 | call f | 8 | 3 | 11 | 11 | 2, 4, 5 |
| 20, 21 | n, 0 | 11 | 0 | – | 11 | |
| 22 | compare | 11 | 2 | **13** | 11 | f5 dies |
| 23 | 0 | 11 | 0 | – | 7 | the call returns: f4 dies. 1, 3, 3 |
| 24 | add 1+0 | 7 | 1 | 8 | 4 | f6 = 1, then the call returns and f2 dies. 1, 2, 1 |
| 25 | add 2+1 | 4 | 2 | 6 | 3 | f7 = 3; everything returns. 2, 1, 0 |

**Peak 13 at step 22: values 2, open calls 4, kept places 5, asked 2.**
If a call in last place lets its caller go, only the call of main (step 3) changes. If main is let go too, everything from there on is 2 less: **11**. If the first call always stays, as edition 4 says of the first frame, it is 13.

## 3-pass-on (edition 3), x = 2

```text
main(x)     = down(x, ⟨x⟩)
down(n, t)  = let s = n − 1 in if s = 0 then pick(t, option.1(s)) else down(s, ⟨n⟩)
pick(u, option.1(v)) = ⟨v, u[0]⟩
```

| Step | Event | Held | Asked | Sum | After | Why |
|---|---|---|---|---|---|---|
| 1 | entry | 0 | 1 | 1 | 1 | |
| 2, 3 | x, x | 1 | 0 | – | 1 | |
| 4 | tuple | 1 | 2 | 3 | 3 | f1 = ⟨2⟩ |
| 5 | call down | 3 | 2 | 5 | 5 | main keeps x |
| 6, 7 | n, 1 | 5 | 0 | – | 5 | |
| 8 | sub | 5 | 1 | 6 | 6 | f2 = 1, owned by s |
| 9, 10 | s, 0 | 6 | 0 | – | 6 | |
| 11 | compare | 6 | 2 | 8 | 6 | f3 dies |
| 12, 13 | s, n | 6 | 0 | – | 6 | |
| 14 | tuple | 6 | 2 | 8 | 8 | f4 = ⟨2⟩ |
| 15 | call down | 8 | 0 | – | 6 | a jump, no check. n, t, s end: f1 dies, f2 is the new n |
| 16, 17 | n, 1 | 6 | 0 | – | 6 | |
| 18 | sub | 6 | 1 | 7 | 7 | f5 = 0 |
| 19, 20 | s, 0 | 7 | 0 | – | 7 | |
| 21 | compare | 7 | 2 | 9 | 7 | f6 dies |
| 22, 23 | t, s | 7 | 0 | – | 7 | |
| 24 | case | 7 | 2 | 9 | 9 | f7 = option.1(f5). f2 1, f4 2, f5 1, f7 2, calls 2, place 1 |
| 25 | call pick | 9 | 5 | 14 | 14 | another definition: down keeps n, t, s and the name of the branch |
| 26–29 | v, u, 0, get | 14 | 0 | – | 14 | |
| 30 | tuple | 14 | 3 | **17** | 5 | f8 = ⟨f5, two⟩; all return. f5 1 + f8 3 + 1 call |

**Peak 17 at step 30: values 6, open calls 3, kept places 5, asked 3.**

If a call in last place lets its caller go, step 25 asks 0 and works like a jump; n, t, s and the branch's name end, so f2 dies: after it 8 (f4 2, f5 1, f7 2, calls 2, place 1), and step 30 is 8 + 3 = **11**, the peak. If main is let go too, everything after step 5 is 2 less and the peak is **9**, at step 30.
