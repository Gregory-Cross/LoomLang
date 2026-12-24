# B, the converter: read as somebody who trusts nothing

SOURCE unless marked: run here on Linux, on an evaluator built from the base (OCaml 4.14.1). B's own 12 runs came out as it says.

## Can a file be read as another problem, without a word? Yes: 10 of 12

`tools/twelve.py`, rows in `results/twelve.txt`. Each file is one that somebody may write in good faith.

| | File | B says | Way back | Answer |
|---|---|---|---|---|
| 1 | right places numbered on after the left ones | nothing | MATCH | yes; harmless, the names are shifted |
| 2 | a triangle, a graph without sides | nothing | MATCH | **yes to 2 edges; true is 1** |
| 3 | right place written first | nothing | MATCH | no |
| 4 | the same triangle as a table | nothing | MATCH | **yes to 3; true is 1** |
| 5 | counted from 0, where place 0 has no edge | nothing | MATCH | no, to a right solution |
| 6 | cables that go both ways, each written once | nothing | MATCH | **yes to "0 can flow"; true is 1** |
| 7 | file cut off inside its last number, 12 became 1 | nothing | MATCH | **yes to 1; true is 12** |
| 8 | a table where 1 means forbidden | nothing | MATCH | **yes to 1; true is 2** |
| 9 | comparators sorted by wire, not by time | nothing | MATCH | no, to a network that sorts |
| 10 | larger number to the first wire | nothing | MATCH | `truth.0`: "invalid" |
| 11 | a comment line among comparators | refused, but for "expected p comparators" | – | – |
| 12 | two sources | refused | – | – |

**The way back catches none of the ten, and can't.** It reads the file by the same conventions as the converter, so it finds slips of the program and never those of the owner. "MATCH" is then the most misleading word on the screen. It is a good test for the author, and belongs into the tests. The owner needs something else: to be told in words what was read. A rule can refuse only number 7 (a file must end with an end of line).

## Does it ever repair a wrong solution? No

`tools/repair.py`: all 4,096 solutions of all 16 matching problems with two places on each side, 1,500 drawn flows, 500 drawn networks. The checker's answer is that of the definition 6,096 times out of 6,096; 1,000 of them are yes, of each kind enough. With a planted repair (a place taken twice is dropped) 8 differ, so the check can fail.

One form is refused although it could go to the checker: a place named twice in `left`, `right` or `cut`. That is right; nothing is hidden.

## Other faults

1. `run.py` prints `"complete": true, "result": null` for a run that ended in a failure (`results/b-unmatched.txt`). It looks at `stop` only.
2. `convert.py` overwrites whatever its last argument names, also the problem itself.
3. It carries copies of three programs without a digest, builds the start itself and has a runner of its own: all three are in `examples/run.py`, with digests and with `shown` / `not shown` instead of 1 and 0. Its sorting program is, read as JSON, the same as program 18 of `honest-rivals`.
4. The page never says what `left`, `right` and `cut` are.

## The allowance

10^15 for each input. The dearest problems that it lets in (`tools/need.py`, `results/need.txt`):

| Problem | Work | Record | Time |
|---|---|---|---|
| matching, 32 + 32 places, 256 edges | 22,200 | 8 MB | 0.3 s |
| sorting, 10 wires, 256 comparators | 3,677,647 | 207 MB | 6 s |
| flow, 32 places, 248 arcs | 4,512,834 | 2,082 MB | 53 s |

So 10^15 is 200 million times what the largest one needs. Therefore **it never stops anything**. What ends a run is B's cap from outside, 60 s or 2 GiB: a run that isn't an answer and that differs from one computer to the next. The flow above is just below both; 256 arcs, which B lets in, would come out at the 2 GiB (INFERENCE from the bytes for each arc). `examples/run.py` also refuses such a grant: its limit is 10^7. A wrong solution costs no more than a right one: the runs stop at the first thing that fails, or cost the same.

**What it should be:** a formula in the sizes that the file declares and in the length of its longest number, small enough that a stop means "something is odd here", and checked against the shelf's limit *before* the run. So a problem that is too large is refused with words. In my patches (`tools/fit.py`, `results/fit.txt`), b being the digits of the longest number and of the two counts together:

| Form | Work | Largest share used, over 30 wide problems |
|---|---|---|
| walk, n points, m edges, k steps | (n + 2m + k + 4)(900 + 40b) | 43 % |
| equations, m in n unknowns | (m + 2)(n + 4)(300 + 14n) | 33 % |
| network, m on n wires | (m + 2n + 8)(1500 + 200n + 20·2^n) | 71 % |

Construction is a quarter of it; at most 37 % was used. Measured, not proved.

## Which forms, and which next

| Form | Verdict |
|---|---|
| edge list | **keep**, first for program 09, which is on main |
| table of 0 and 1 | **keep, but for equations.** For matchings it invites 4 and 8 above. The right side stands after a written `=`, so it can't be taken for an unknown |
| list of comparators | **keep**, for program 18. The letter `c` must go: it is the comment letter in B's own flow form and in DIMACS files |
| DIMACS flow | **not now.** `count-flow-shelf` keeps the flow program off the shelf. B's program is right |
| B's two-sided edge list | **waits** for the matching program with a row as one number, which `good-for` asks for |

**Next: colouring** (PROPOSED). Neither colouring nor tours has a checker on the shelf or on the four branches; primes and polynomials have (08, 16; 12). For primes there is no file to misread, and `certify.py` of `good-for` makes the input. For polynomials the input is one short list; its one trap, the order of the coefficients, is a sentence. Colourings come as files in a common form (`p edge`), the reader is the one for walks less the cost, the solution is one number for each point, and the checker is short. Tours come second: two visitors each wrote one in this session, both right on 300 drawn claims (`results/tours.txt`), but their common file form gives places on a map and rounds the distances, and a converter would have to compute.

**One file for all:** yes, as long as each form is one function that only reads, and everything about programs stays in `run.py`. Mine has a common strict reader and 10 to 30 lines a form. B's failing isn't the one file but that it holds a second `run.py`.
