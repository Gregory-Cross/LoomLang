# What I found in the four

SOURCE: run or read here. Numbers come from the reference evaluator, built on Linux from the patched tree. The scripts in `checks` expect the layout of my scratch folder; they show what was asked, they aren't a tool.

## A. Negative numbers

**The definitions are right.** 1000 drawn questions, zero and both signs first, up to 200 binary digits: 9902 answers, none differs from Python (division left out where the divisor is 0). Two planted faults were noticed.

**The theorems of 0644.** I built them from nothing; only Lean's usual axioms. Each says what its line says, about exactly the graph of `library.json`, and the price in it is exact. Two things a visitor would trip over:

1. They speak of the library *alone*, with `fromNat` as entry. A visitor always has a `main` of their own. The delivery proves the way over only if the old entry stays, and by hand for one small client. So for the visitor's own program nothing was proved. **Mended:** the new theorems hold in every program that has the ten definitions, at any places.
2. The page said "canonical" and nothing more about minus zero. **Now known, run and proved:** nine definitions take signed.1(0) for 0. Only `compare` is misled: it calls it less than 0. (The theorems of 0644 on the other operations never needed the condition either.) None of the ten returns minus zero.

Also: with divisor 0 `dividePositive` answers all the same (the quotient of −7 comes out as −1); the page now says so. The delivered page asks a visitor to merge three lists of names by hand. The new one gives a whole file in which only `main` changes.

Not taken: the exact price formulas. They are right, but each needs the caller's own price on top, and nobody would work them out by hand.

## B. Euclid

The question is good and the program is right (15 and 6: 3 for 469 work and 32 construction, as said). **The solution isn't one a beginner can learn from:** it says that the program is the same as one already proved elsewhere (`rfl`) and takes over that proof. It never uses the steps that the page teaches. For this it also needed a special case in `prepare.py`. Its first hint is a trace, the third gives the whole plan, and none says anything about Lean, where the difficulty is. The delivery says itself that its reader saw all hints at once and did it on paper.

**New:** the program written like the other files of that page, the exercise shorter, four hints from "where to begin" to the one hard line of Lean, and a solution of some 30 lines in the page's own way. No change in `prepare.py`.

## C. Ten price sentences, with inputs of my own

| Sentence | Verdict of 0643 | Mine |
|---|---|---|
| 02: numbers of equally many digits cost more to compare | doesn't hold | **right, it misleads**: against 6, x = 4 costs 40 and x = 65536 costs 52. Its new wording gives a range "in our sample" that helps nobody. Mine: it costs *extra*, here 6 |
| loops: 100 to 225 work for each entry | holds with limit | **misleads**: that is for entries up to 12. With entries of 40 digits, 750 to 850. New wording |
| loops: waiting or carrying costs nearly the same | with limit | stands: 0.98 to 1.00 of the work for 4, 40, 200 entries, small, zero and of 40 digits; the record up to 11 times longer |
| loops: one tuple for two values costs more | with limit | stands: 1.18 to 1.25 times the work |
| 10: edition 4 against the faster one | with limit | stands: 0.33 to 0.50 for d = 3, 5, 7, 13, 19, 61, 94 |
| 17: one by one pays less in nearly all runs | with limit | stands: this one pays 1.03 to 19 times as much in 20 runs |
| 17: the record is shorter from 12 equations on | with limit | stands: 0.99 at 12, 0.57 at 24 |
| 18: never saves work; shorter record from 5 wires on, if it sorts | with limit | stands for 8 other networks and 4 wrong or doubled ones: 2.1 to 18 times the work |
| 19: shorter record from about N = 30 on | with limit, "not universal" | stands: from N = 26 on, every N up to 60, and 100, 200, 500, 1000 |
| front page: the same cost on every computer | with limit | stands. The proposed "logical price … not its host's speed" is harder to read and says no more |

0643's patch would put ranges of ratios into nine places, several of them, as it says there, only from its own model. **Two sentences taken, eight left.** Two of its places are out of date: the pages were mended meanwhile.

**Rather deleted:** in 19, the comparison with a program that isn't on the shelf (patch t). PROPOSED, no patch: the columns in 14 for three programs that nobody can look at either.

## D. An allowance for colourings

**The statement.** If the evidence is right, a run with `allowance n k` or more, that nobody interrupts, answers 1. *Right* is what the page of program 21 asks for: a graph, colours below k that differ where points are joined, and k points in rising order, all joined. The program is the shelf's, compared by Lean.

**What that leaves out, and whether a visitor notices.** Everything that gets 2, 3, 4 or 5, so already the second input of the page, Nevada. A visitor would ask the command before they know whether their evidence is right, and that is what the program is there to find out. The delivered guard answers "no number" for wrong evidence: it does the program's work in Python first. **Better, and proved now from the same theorem:** whoever allows this much and gets anything but 1, a stop too, knows that the evidence isn't right.

In 57 runs on spoilt evidence, 49 of them rejected, the number was enough too, with 0.72 of the work used at most; also with a colour or a row of 60 digits. Tested, not proved. On 60 right ones 0.41 to 0.75 of the work was used, and up to 0.92 of the construction.

**How `examples/allow.py` should say it** (`with-allow/allow-21.patch`, for the command of `allow-this-much`):

~~~
21-colours input-1.json | allow 56,013 work and 3,797 construction: enough if the evidence is right, proved; if the run stops, it isn't
~~~
