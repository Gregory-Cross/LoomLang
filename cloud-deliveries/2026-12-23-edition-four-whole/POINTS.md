# The four points beyond the five rules: which words hang on each

The page of the series in `patches` has none of the four points. `last/1-points` puts in all four. [tools/points.py](tools/points.py) sets any choice of them and touches nothing else but digests: `points.py TREE 1 3` leaves 1 and 3. The list below is made from that script.

| Point | File | With the point | Without it |
|---|---|---|---|
| 1 | EDITION.md | Two limits of a compiled program can be told in the record itself: its bound on open calls (E3-g), and a lack of storage for the line of an event. Then | One limit of a compiled program can be told in the record itself: its bound on open calls (E3-g). Then |
| 1 | EDITION.md | in place of the line of that call or event, in the form of a stop at `hold` with the cause `stack guard` or `memory guard`, | in place of the line of that call, in the form of a stop at `hold` with the cause `stack guard`, |
| 1 | EDITION.md | For the two stops of the build in E4-e compare | For the stop of the build in E4-e compare |
| 1 | EDITION.md | Exit 0 claims a whole answer except for those two stops. | Exit 0 claims a whole answer except for that stop. |
| 1 | EDITION.md | except for the two compiled stops of E4-e. | except for the compiled stop of E4-e. |
| 1 | WORDS.md | except for the two stops of a compiled program in E4-e. | except for the stop of a compiled program in E4-e. |
| 1 | tests/README.md | that stopped for lack of room and says so in the record, with the cause `stack guard` or `memory guard`, | that stopped at its bound on open calls and says so in the record, with the cause `stack guard`, |
| 2 | EDITION.md | even part of a line or the whole record. | even part of a line. |
| 2 | EDITION.md | incomplete and never a match, even with a whole projection. | incomplete and never a match. |
| 2 | EDITION.md | A whole right record with an exit other than 0 is incomplete. | (nothing) |
| 3 | EDITION.md | A refusal where the page allows the document is a difference. | (nothing) |
| 4 | EDITION.md | It writes no line, its exit is neither 0 nor 2, and such a run is incomplete. | (nothing) |

So your sentences stand word for word on the page only with all four points, since three of the points are part of them.

## If the answer to one is no

Taking the words out leaves the page silent, but the runner and the two comparers still judge as if the point held. A page that is silent and a judge that isn't don't belong into a freeze. So a no also changes this:

| No to | What the page then says of such a run | What the judges must learn |
|---|---|---|
| 1 · no room for a line, said in the record | a difference: what was written isn't the beginning of the record | `own_stop` in the set's `run.py`: `memory guard` out of both places. Tried: then just the three tests of `run_test.py` with such a stop change their answer. `guard_stop` in `stream_compare.py`, and `broke_off` and `resource_stop` in `a1_compare.py`, for a4-pair alone: NOT TRIED. **Our own compiled programs would then count as wrong whenever storage runs out at a line** |
| 2 · a whole right record, then a failure | nothing. INFERENCE: such a run still gave no answer by the first rule if it crashed. For an exit such as 1 the page has no word | whatever the owner says in its place |
| 3 · refusing an allowed document | nothing. INFERENCE: "compare all bytes and the exit" makes it a difference all the same. For *no answer* a sentence has to say so | then one line in `judge` in `run.py`. Tried: just one test changes. `refused` in `stream_compare.py` and `resource_stop` in `a1_compare.py`: NOT TRIED |
| 4 · a build without an operation | nothing | nothing: no judge can see why a program ended so |
