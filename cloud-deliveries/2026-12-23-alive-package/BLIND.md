# A blind reading of PAGE.md

INFERENCE. A reader (a subagent) who had only the page and edition 3 worked out seven runs by hand. All 45 checks, ends and lists equal alive.py and the evaluator (`tools/blind.py`). The page was then repaired in the places named below; the repaired sentences have had no new reader.

The programs:

Notation: ⟨..⟩ forms a tuple; o(e) forms option.1(e); a+b, a-b (0 if b is larger), a mul b, a divmod b (⟨quotient, remainder⟩), a compare b (order.0 less, .1 equal, .2 greater); t[i] is `get`; length(t). Numbers in the program are literals. Definitions with patterns are by rules, tried from the top.
- 1. main(x) = ⟨f(x), f(x) + f(x)⟩ (the two operands of + are written separately); f(y) = let s = y+y in s[0]    ; x = 2
- 2. main(x) = up(x, ⟨⟩); up(n,a) = case n compare 0 of {order.1(e) → a} else let m = n-1 in up(m, ⟨m,a⟩)   ; x = 2
- 3. main(x) = let d = x divmod 3 in ⟨d[1], h(d[0]), 5 divmod d[1]⟩; h(y) = o(y)   ; x = 9
- 4. main(x) = P + P, one site P for both operands; P = q(⟨x⟩); q(t) = r(t[0]); r(o(v)) = v; r(w) = w mul w   ; x = 3
- 5. main(x) = case t(x) of order {order.2(u) → length(⟨u,u,x⟩)} else ⟨x⟩; t(y) = let k = ⟨y,y⟩ in y compare 4   ; x = 6. Then the same with x = 4.
- 6. main(x) = b(b(x)); b(y) = ⟨y⟩[0] ; x = 5. And with L = 5: where does it end, and what does the LiveCheck fragment show?

## The answer, as delivered
Each check is values+calls+growth. N = natural, T = tuple.

**1.** entry 0+0+1; f 0+1+2; y+y 0+3+3; f 0+1+3; y+y 0+4+3; f 0+1+4; y+y 0+5+3; tuple 0+1+3 (s[0] and none+none are wrong kind: no check).
largest 8. Returns ⟨none,none⟩. blocks `[["tuple",[]],["case","option",2,0,0],["tuple",[1,1]]]`, result 2.
**2.** entry 0+0+1; ⟨⟩ 0+1+1; up 1+1+2; 2 cmp 0 1+3+2; 2-1 1+3+1; ⟨m,a⟩ 2+3+3; (jump, none) 1 cmp 0 5+3+2; 1-1 5+3+1; ⟨m,a⟩ 6+3+3; (jump) 0 cmp 0 9+3+2.
largest 14. Returns ⟨0,⟨1,⟨⟩⟩⟩. blocks `[["natural",0],["natural",1],["tuple",[]],["tuple",[1,2]],["tuple",[0,3]]]`, result 4.
**3.** entry 0+0+1; 9 divmod 3 0+1+6; h 6+1+4; o(y) 6+5+2; 5 divmod 0 8+1+3; tuple 11+1+4.
largest 16. Returns ⟨0,o(3),⟨0,5⟩⟩. blocks `[["natural",0],["natural",3],["case","option",2,1,1],["natural",5],["tuple",[0,3]],["tuple",[0,2,4]]]`, result 5.
**4.** entry 0+0+1; ⟨x⟩ 0+1+2; q 2+1+2; r 2+3+2; 3 mul 3 2+5+4; ⟨x⟩ 4+1+2; q 6+1+3; r 6+4+2; mul 6+6+4; 9+9 8+1+5.
largest 16. Returns 18. blocks `[["natural",18]]`, result 0.
**5, x=6.** entry 0+0+1; t 0+1+2; ⟨y,y⟩ 0+3+3; compare 3+3+2; ⟨u,u,x⟩ 0+1+4; length 4+1+2.
largest 8. Returns 3. blocks `[["natural",3]]`, result 0.
**5, x=4.** the same first four; ⟨x⟩ 0+1+2. largest 8. Returns ⟨4⟩. blocks `[["natural",4],["tuple",[0]]]`, result 1.
**6.** entry 0+0+1; b 0+1+2; ⟨y⟩ 0+3+2; b 0+1+2; ⟨y⟩ 0+3+2. largest 5. Returns 5. blocks `[["natural",5]]`, result 0.
L=5: no refusal, it returns as above. Fragment at checks 3 and 5: affordable true, calls 3, deficit 0, growth 2, limit 5, phase "LiveCheck", values 0. (With L=4 it would end at check 3: affordable false, deficit 1, largest_alive 3.)

### Ambiguous, missing or guessed
1. A-c, division by zero: "the zero in a result of a division by zero". Its value is nowhere stated. Guess ⟨0,dividend⟩, only the tuple formed, c = 3 (the example's 1+3 agrees). Program 3 depends on it.
2. The prices and constructions of mul and divmod come from "the edition before it", which isn't named or linked; E3 lacks them. Guess: mul constructs the digits of its product.
3. A-d: which events are "paired" and which "sized" isn't listed. Guess: tuple, case, compare, length paired; arithmetic sized. No number depends on it.
4. A-e 1: does a LiveCheck that passes also write a fragment? E3-b writes none for a size that fits. `affordable` suggests yes; guessed yes. Program 6 depends on it.
5. *Examples*: "Each entry is A+g", but the entry's is a bare `1` (that is 0+1), and also stands so where no other check follows.
6. A-c never says how A splits: that values are the cells and calls the open calls with their kept places shows only by the names in A-e 1. Guessed so.
7. A-c Q1: "also for an outer event" is terse. Guess: waiting operands, fields and arguments of every unfinished event around the call.
8. A-c Q1 "one more for each place that it keeps", with A-b "whatever value it has": I counted places holding none or a start value (program 1, field and left operand). Clear only from both together.
9. *Jump*: "the root, and from there ..." doesn't name the root of a rule's body; E3-c does, and the `go` example needs it. Guessed included.
10. A-b, variable of a rule: a plain variable pattern such as r(w) also makes a place beside the parameter. Guessed yes; not visible in program 4, since r is running.
11. A-e 5: "The accesses go once to each value reached, by its name": two formed values with equal contents share one block; do both get accesses? Guess yes, once per name.
12. A-e 5: that none is `["case","option",2,0,place of the empty tuple]` is inferred; no example of a case or none.
13. A-c: in which order the three values of a division are formed, so which name each gets, isn't said here.
14. A-f 1 "With one less, the run ends at the first check that asked for that much" fails when largest_alive is 0 (refused at the entry): there is no L one less.
15. A-e 3 "also if a stop at hold followed": taken to mean that a check passed counts though its event never commits.
No outright contradiction found. All examples that I recomputed agree with the rules (A-b rows 1, 2, 3, 4; `⟨g(x),g(x)⟩`; `(x divmod 2)[0]`).

### Rules without a mark
The page says that a ◇ covers its paragraph or table; lists aren't mentioned, so these stand unmarked:
- A-c bullets: "A comparison forms a case", "A written ⟨⟩ is formed", "A division by y > 0 forms three values", all of "What wasn't formed counts 0 ...", "A `get` hands on the field itself".
- A-c bullet "So what the running call holds doesn't show. The text of the program bounds it.": a claim, should be INFERENCE.
- A-e 5 sub-bullets (entries, walk, `result`/`arguments`, accesses): under ◇Q3 only if that mark covers a nested list.
- A-f 1 to 6: the INFERENCE stands in a paragraph of its own above the list; 6 reads as a rule for builds.
- Smaller: the notation line *Examples*.
