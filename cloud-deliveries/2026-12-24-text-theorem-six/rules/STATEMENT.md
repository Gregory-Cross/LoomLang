# Rules: the statement, before the proof

Written 2026-12-24T23:14:24Z. PROPOSED. The three files in [first/](first) build; nothing about rules is proved yet.

The theorem keeps its words: `accepts text p = true → Right text p`. What grows is `Source`: a definition is `plain` or `ruled`, a list of rules, each with a head (one pattern for each parameter) and a body.

One supposition more, `r_match`: `a1_match(r,&f,i)`, with every parameter full and the cells to be filled empty, gives the number of the **first** rule in written order whose head fits, and fills each variable of that head with the payload at its place; the parameters stay; one line, no price. Or a limit. Of parameters that fit no head it says nothing, and `accepts` asks for a rule that fits every call.

Two programs whose texts the emitter wrote are accepted (compiled Lean, run here): `two`, a definition with two rules, the first with a pattern two deep and two variables; and `count`, three rules with a jump, a call handed over, a constructor without payload.
