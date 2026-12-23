# The 14 questions, judged

SOURCE · D is DESIGN.md, E is E3's EDITION.md, DEC is DECISIONS.md, at commit `93fdc265`. The judgments are INFERENCE, by reading. No evaluator was run.

**Result.** One of the 14 is a real question for the owner: number 4. Number 11 hides a second one that the contributor did not see. The other twelve are answered, or are notes on scope that need no answer now. None shows a slip of E3.

| # | Subject | Real question? | Class | The contributor's lean | My lean |
|---|---|---|---|---|---|
| 1 | One node for equal contents, new names for formed values | No | Different subjects. D 1867 (decided) is about contents. E3-c is about names in a record. D 2007 joins the two: two blocks, one node. | Good | Nothing to do |
| 2 | When rules cover every call | Not now | E3 is wider in one way and narrower in the other. D 1450 (decided) names a *last* all-variable rule. E 144 accepts *any*. Both are safe, since later rules are then never reached. E3 has no sorts, so a rule for each constructor does not cover: a number can arrive. | Good | Keep E3. Ask again when sorts arrive |
| 3 | Form first, and the order of faults | No | Decided: DEC 878 and 876. E3 agrees: document first, then grounds, and no order among document errors. | Good | In the patch |
| 4 | Does `else` take a subject outside the choice? | **Yes** | Open: D 2037, D 2831, DEC 179–182. E3 does what DEC 180 calls B, chosen for now. | Good, but it hides that E3 is about to be frozen | See 2 below |
| 5 | Prices in the design and in the edition | No | D 1979–1993 is a proposal. The shared rows for add, sub, tuple and case agree with E3-b. Compare, get and length are only missing. | Good | A link to the edition's table, later |
| 6 | Equal records against agreement of whole runs | No | Decided: D 1251–1261. A run cut short is incomplete. `compiler/m2/OPEN-ITEM.md` line 14 says so too. | Good | Nothing to do |
| 7 | Sorts, guards, full manifest | No | Scope. E3-a refuses them. | Good | A list of what an edition has, see 4 below |
| 8 | Host output, use-once values | No | Scope. The empty lists in E3 say nothing in general. | Good | As 7 |
| 9 | A store of earlier answers | No | Scope. E3-a refuses it. | Good | As 7 |
| 10 | A record is no proof of a law | No | True and undisputed. | Good | Nothing to do |
| 11 | Cleanup, and the limit on live values | Partly | Cleanup is decided: DEC 874 and 875. The limit is decided for "the edition after edition 3": D 2007. | Misses the clash with the seven operations | See 1 below |
| 12 | Which kinds of value exist | No | Decided: D 2019 names four. E3 has three of them. Bytes are missing, and that is scope. | Good | As 7 |
| 13 | Must a start name its grant? | No | D 667 (decided) is about published functions. A start of E3 is none. | Good | Decide at the first published function |
| 14 | A start is no source text | No | Scope. | Good | Nothing to do |

# What is still open, most important first

1. **Which edition brings the limit on live values?** SOURCE · D 2007 and D 2837 say, decided: it "comes in the edition after edition 3". The task says, decided later: the next edition adds the seven operations. The page of that edition has no such limit. Both cannot be the next edition unless one edition has both. PROPOSED · Lean: the seven first, the limit in the edition after them. The size of a frame is still open, so the limit is not ready, and adding it later changes no earlier result (D 2009). Yes changes two sentences in DESIGN.md. No holds the seven back until the frame size is agreed.
2. **`else` before the freeze of E3.** SOURCE · D 2037 and D 2831 want this back with the owner "before either design or implementation closes". E3 is about to be frozen with one of the two answers. PROPOSED · Lean: freeze E3 as it is. Tell the owner in one line that the freeze fixes the answer for the two names of this edition only. A later edition may choose the other. Without that line a promise in the design is broken silently. Smallest case: a case over `truth` with an `else`, on the number 0. E3 gives none; the other answer runs the `else`.
3. **The newer decisions have no row in DECISIONS.md.** PROPOSED · Lean: write the rows before the page of the seven is reviewed for the freeze. PATCH.md has the sentences that DESIGN.md then gets.
4. **One short table: which edition has what.** PROPOSED · Lean: yes, in the next edition's folder, one line for each kind of value and each form. It settles 7, 8, 9 and 12.
5. **A question in D 2836 looks answered.** SOURCE · It asks what a refused event must keep of its missing construction. D 1948 has the answer, marked decided. PROPOSED · Lean: strike the question. I left it out of the patch, since DECISIONS.md has no row for that record.
6. **"Reading A" of E3 is not "A" of DECISIONS.md.** SOURCE · In E3 line 33 and `docs/spec/evaluator/ANALYSIS.md` line 27, reading A says that an analysis is no event of its own and costs nothing. DEC 180–181 use A and B for another matter: whom `else` serves. The contributor's contrast 5 mixes the two. PROPOSED · Nothing to change in E3. New texts say what they mean and use no letter.
