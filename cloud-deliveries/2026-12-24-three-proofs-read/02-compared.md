# The theorems against what I expected

SOURCE: read in Lean, with the definitions under each statement. My expectations are in [01-expected.md](01-expected.md), pushed before I opened a proof.

| | The theorem has, and I hadn't | It leaves out, and I had it |
|---|---|---|
| **11** `rotationRun` | faces defined by the rotations alone, and each dart with one next and one previous dart (`Rotation.one_step`); the edition lets in exactly the inputs whose cases the program knows | nothing of points 1 to 5. The drawing is left out, as I expected |
| **13** `distanceRun` | no yes without rows or for words of no place (`least_pos`) | nothing. It says the page's sentence (two different words), not only the least weight |
| **09**, four statements | also what `no-path.0` and `unbounded.0` mean, and that exactly one kind of certificate exists for each graph (`graphTrichotomy`) | inputs of another form: `shelfShortestRun` holds for typed inputs only, 11 and 13 for every input. Also: that the path has at most n − 1 edges and that a or b is 0 in the answer. The first two stand in the folder's README, the third in no page. `run.py` sends only the typed form |
| **07** `everyRun`, `whole` | a run ends in one of three ways, for every schedule | nothing. All six of my points are there, the inputs that aren't numbers too |

All four start from a run of the program itself. The folder's check compares that program, site by site, with `program.json`.

**My own test of the definitions under 11** ([tools/eleven.py](tools/eleven.py), [logs/eleven.txt](logs/eleven.txt)). SOURCE: over all rotation systems, K4 and K5 less an edge have some with Euler's count, K5 and K3,3 have none, as they should. On 120 drawn graphs with honest certificates, the evaluator says yes exactly when the count holds (97 yes, 23 no). With one number changed (93 certificates) there is no yes for which the theorem's claim fails.

**07 against the evaluator** ([tools/seven.py](tools/seven.py), [logs/seven200.tsv](logs/seven200.tsv)). SOURCE: 200 drawn inputs, 120 of them not two numbers. Ending and price agree 200 of 200 three ways: the evaluator, the theorem's own `answer` and `price` computed by Lean, and a formula I wrote from `docs/start/SHEET.md`. An error planted in my formula is seen: 150, 182 and 80 of 200 agree then. **So the price is right for inputs that aren't numbers.**

**The shorter 09** ([tools/Under.lean](tools/Under.lean)). SOURCE: for the four statements and the three `enters_…`, the type and each of the 434 constants of `Shelf` and `LoomE3` under them are the same in both trees. The comparison sees a changed `Input.cert`.
