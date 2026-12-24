# By hand, before the tool was opened

Rules: SOURCE `PAGE.md` of dot/0563 (A-b, A-c, A-d) and FINDINGS.md of show-alive. The tool, its HAND.md, its results and the older models were not opened before this file was pushed. Everything below is worked out by hand; nothing ran.

`v` = cells of the values that are alive, `c` = open calls, `n` = names and waiting results that a waiting call keeps, `+` = what the step asks for. A check happens only at a step that asks for something; its number is v + c + n + asked. The peak is the largest such number that passed. x = 7, a value of the start: it is not formed and counts 0.

## 1. Shared, and dying late: `main(x) = let t = ⟨x+x, x⟩ in let u = t[0] in ⟨u,u⟩`

| Step | | v c n + | check | after the step: v c n |
|---|---|---|---|---|
| 1 | entry | 0 0 0 +1 | 1 | 0 1 0 |
| 2, 3 | read x, x | – | – | 0 1 0 |
| 4 | x+x = 14, four digits | 0 1 0 +4 | 5 | 4 1 0 |
| 5 | read x | – | – | 4 1 0 |
| 6 | the pair t | 4 1 0 +3 | 8 | 7 1 0 |
| 7, 8, 9 | read t, 0, take field 0 | – | – | 7 1 0 (14 has two owners now, and counts once) |
| 10, 11 | read u, u | – | – | 7 1 0 |
| 12 | the pair of u, u | 7 1 0 +3 | **11** | 10 1 0 at the moment of forming; once the lets have ended t is gone: 7 1 0 |

Peak **11** at step 12: 7 + 1 + 0 + 3. Nothing is called, so both ways of counting give 11.

## 2. Held by a waiting call: `main(x) = let a = ⟨x⟩ in ⟨f(a), x⟩`, `f(y) = g(⟨y,y⟩)`, `g(z) = z[0]`

`g(…)` stands in last place of f, and is another definition.

| Step | | caller stays: v c n + | check | caller goes: v c n + | check |
|---|---|---|---|---|---|
| 1 | entry | 0 0 0 +1 | 1 | the same | 1 |
| 2 | read x | 0 1 0 | – | | – |
| 3 | a = ⟨x⟩ | 0 1 0 +2 | 3 | the same | 3 |
| 4 | read a | 2 1 0 | – | | – |
| 5 | call f; main keeps x and a | 2 1 0 +3 | 6 | the same: not in last place | 6 |
| 6, 7 | read y, y | 2 2 2 | – | | – |
| 8 | ⟨y,y⟩ | 2 2 2 +3 | 9 | the same | **9** |
| 9 | call g; f keeps y | 5 2 2 +2 | **11** | f's place is taken over: +0 | – |
| 10, 11 | read z, 0 | 5 3 3 | – | 5 2 2 | – |
| 12 | take field 0: gives a back; g and f end, ⟨y,y⟩ dies | then 2 1 0 | – | then 2 1 0 | – |
| 13 | read x | 2 1 0 | – | 2 1 0 | – |
| 14 | ⟨a, x⟩ | 2 1 0 +3 | 6 | the same | 6 |

Peak: caller stays **11** at step 9 = 5 + 2 + 2 + 2; caller goes **9** at step 8 = 2 + 2 + 2 + 3.

## Three places where such a tool could be wrong and nobody would notice

1. **An early or a double release.** A value has several owners (a pair, a name, a waiting result). Dropped with its first owner, or never dropped, it changes the number only if a *later* check is near the peak. In run 1 a tool that forgets `t` after its last reading prints 8 or 11 with equal calm.
2. **The wrong start.** The record names no `let`. A tool given a neighbour's start whose steps look alike follows the record without a word and prints a peak that belongs to another program.
3. **What the peak is taken over.** Whether a refused request counts, whether the number is before or after the step, which of two equal peaks is named, and the moment *between* two steps when a rule's variable stands beside its parameter: each shifts a number by a little and leaves the picture looking right.
