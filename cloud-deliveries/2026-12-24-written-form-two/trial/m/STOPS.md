# Stops, before any run (page alone)

1. Reading, first lines: "JSON", "the document that Loom reads", "the tool loomtext.py", the box of `python3 ...` lines ("run it like any start"; `record.jsonl`). Not understood, passed over. The page never says how to get the result of the program: it shows doc, price, paid, none of which is "run". The task gave me `loomrun`. Harmless here.
2. "`work` and `construction`": two allowances, but no unit and no meaning of "construction" until "Brackets build" near the end. Not clear whether `a + b` or a call also builds.
3. D: I wanted to write "i divides n", or a sum over i=1..n of [i | n]. Neither exists. Looked for remainder; found `divmod`, and that it needs a line `edition 4` at the top. "edition" is not explained (edition of what?), nor whether the line may stand above or below a remark. Put it in the very first line.
4. D: the pair of `divmod` : is `divmod(n, i)[1]` allowed? The table only has `t[i]` with a name. Did not risk it: `let p = ...`, then `p[1]`. Field 1 is the remainder, because counting begins at 0 (I first thought field 1 = the first).
5. D: by habit: tau(n, i) = tau(n, i-1) + (1 if i | n, else 0). The page forbids `if` as an operand of `+` and says to use `let`. Followed it. The page answered exactly this.
6. D: the page's example carries the sum along as a third argument. By habit I write "value at i = value at i-1 plus something". Page says a definition may call itself, not whether the call may be an operand of `+`, nor whether carrying along is required. Kept my habit.
7. D: a `let` whose right side is `if ... then ... else ...`: is it a guard then? Read: "with else it gives one of two values and may stand inside an expression"; "give it a name with let first". Fine.
8. D: `divmod(n, 0)`: unknown what it is; made sure the line `if i = 0` comes before. The page says lines are read in order ("from here on", "if not, the next line goes on").
9. F: by habit cases in a brace with "otherwise". "Guard" is explained by the remark in the example; the word itself is new to me but the example suffices.
10. F: I wanted `main(<t, k>) = ...` (a function on pairs, as in mathematics). Page: "takes one input"; the rules table shows only cases on the left, no tuple. Copied `input[0]`, `input[1]`.
11. F: `input` is both the name of the argument in main and the word that begins the last line. Confusing for a moment; copied the example since it does so.
12. F: result `option.0` or `option.0(<>)`? Task writes option.0(⟨⟩), page says "without content; results show it as (⟨⟩)" (said of truth.1). Wrote `option.0`.
13. F: is `t[i] = k` read as an equation or as a definition? `=` serves for both; in an `if` it is a question. Fine.
14. F: `i = length(t)`: length inside a question; allowed? "between two numbers"; nothing against it. The end of t is checked before t[i], since a position outside gives *none* silently.
15. F: the names `first`, `one`, `divisors`, and `n`: no list of forbidden names on the page (the page itself uses `last`). Took them.
16. Grant: page says 100 to 200 work a round. D: 36 rounds times 200 = 7200, so 10000. Construction: no rule for it at all; example has 500 for 10 rounds, so 50 a round, 36 rounds = 1800, so 2000. F: kept the example's 5000 500.

# Runs
9 runs in all (d: 12, 1, 13, 36, 12 again; f: example 1, 2, 3, example 1 again). All right at the first run, no refusal, no change to either first version.
d paid: n=1: 195 / 13; 12: 2548 / 193; 13: 2685 / 190; 36: 8817 / 695. f: at most 188 / 15.

17. After running, grant: D costs about 210 to 245 work a round, above the page's "100 to 200". With exactly 36*200 = 7200 the example 36 would have run out; only my rounding up to 10000 saved it. Construction is about 15 to 20 a round here, the page gives no figure.
18. After running: the result of F is printed in quotation marks, "option.1(1)", the number of D without. The page doesn't mention the quotation marks.

Outcome on the doubts: 3 (edition first), 5, 6, 7, 8, 10, 12, 14, 15 as written were right. 4 (`divmod(n, i)[1]` directly) was not tried.
Not honest to hide: the author of this trial is a model that has seen programs; the zero refusals probably flatter the page. A true first reader would likelier fall on 5 (`+ if`), 10 (`main(<t, k>)`) or 3 (no edition line).
