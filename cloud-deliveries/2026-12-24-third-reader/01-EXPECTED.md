# What I expect, before opening the three parts

Written 2026-12-24 19:21 UTC. Until now I have read only the names of the files of A, B and C, the subjects of their commits, and the pages of after-the-freeze and last-lines-four on which they stand. All of it is INFERENCE.

## A, second-lines

**Should do.** 03 to 06: the playground in the browser runs edition 4 beside edition 3, and gives the record of the reference evaluator byte for byte, with the same exit, or says that it can't. 07 to 09: the pages for visitors say so, whichever of the owner's a to i are in. 10: PROVED.md says of each program what is proved. 11: Lean theorems that a program *enters* (it isn't refused, it does start), so that a theorem "if the run says yes …" isn't empty. apply_more.py puts all that on the finished clone.

**My mistakes there.**
1. The page would keep a price of edition 3 in one path of edition 4, most likely one that ends by a stop: a grant that is just too small, a division by 0, a shift by a huge number, a tuple with 9 or more places.
2. A number above 2^53, or a string compared as UTF-16, would come out otherwise in JavaScript.
3. Words fitted for "all yes" would be false for some other choice (07 without g; 09 without a).
4. "Enters" would be proved for one input or one grant, and the page would say "every". Or the hypothesis would contain what is to be shown.
5. apply_more.py would go on after a patch that failed, or not compare digests, or say "all in" with a letter missing.

## B, four-new-programs

**Should do.** 21 checks a colouring of a graph, 22 a statement about circuits of gates (an assignment, or that two circuits agree). A yes means the mathematical sentence, a no means its opposite, for every input that is let in. The program in the theorem is the file on the shelf, not a copy that looks like it. j, k: the pages; l: how to repeat the graph on 42 points.

**My mistakes there.**
1. `Scans.lean`: a scan over edges leaves out the last one, or the theorem speaks of `i < n` where the program stops at `n - 1`; an edge from a point to itself; an edge whose end isn't a point (then a read past the end is a stop, and "no" and "stop" get mixed).
2. A colour that is out of range passes when only neighbours are compared: "k colours" is then false.
3. `Answered.lean`: a gate that reads a later gate or itself. "The value of the circuit" is defined in Lean by a default (0 for a missing wire), and the page doesn't say so.
4. The theorem is an implication, the page says "exactly if".
5. The theorem holds only with a grant that is large enough, or for a size limit, and the page leaves that out.
6. Empty graph, 0 colours, 0 gates, 0 inputs: the sentence on the page is false or strange.
7. The digest of the program is pinned in a list, but the term in Lean is made by hand.

## C, written-form-two

**Should do.** A written form for programs, read by a tool; whatever it takes means one program, and that is the one that a careful person sees. EXACT.md says the rules so that two people would build the same reader. The box in the playground gives the same as the tool.

**My mistakes there.**
1. Layout that lies: a line indented as if it belonged to an inner part, read as part of the outer one; a line that goes on after an operator.
2. `a - b - c`, `a - b + c`, `a / b * c`: grouped otherwise than at school. `-` that is cut off at 0.
3. Names: a second binding of the same name in an inner part; letters that look alike (l, 1, I; Cyrillic a); names that differ in capitals only.
4. Numbers: `007`, `1_000`, digits of other scripts, `0x10`.
5. Comments that swallow a line, line ends CR alone or U+2028, tab against blanks, a blank that has no width.
6. The two readers, Python and JavaScript, differ where the languages do: `\s`, `isdigit`, `trim`, sorting, deep nesting.
