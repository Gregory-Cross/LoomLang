# The 22 sentences, one at a time

SOURCE: runs of [tools](tools) here; logs in [logs](logs). "Seen true on n" counts different states before the call (program, offer, memory, call), from two runs of 24 programs with 700 orders of calls each ([walks](logs/walks.txt), [walks2](logs/walks2.txt)): 370,793 calls compared, no difference. All of them have the entry first and once; what happens otherwise stands below.

How: [a1_single.c](tools/a1_single.c) stands in the place of `root` in a text from the emitter. It does one call after another from a script and writes the whole state before and after each. [model.py](tools/model.py) is written from the sentences, `pay` and the price table of `LoomE3`, not from the runtime. The orders of the calls are random among those that the sentences allow, not only the emitter's.

## The runtime

| Sentence | Verdict | Seen |
|---|---|---|
| `r_begin` | **true** | 33,600 starts |
| `r_step` | **false as written**; true if the entry's event is the first paid one and only that, and `written` has every literal's row | true on 126,915 states |
| `r_release` | **true only for a cell that this activation filled**; the same order of the entry gives it | true on 20,607 |
| `r_releaseResult` | **true** | 4,583 |
| `r_clean` | **false as written**: no bound for i; and as `r_release` | true on 57,491 with i in the frame |
| `r_abandon` | **true**, in texts without calls | 23,146 |
| `r_move` | as `r_release` | true on 12,357 |
| `r_project` | **true** | 674 |
| `r_projectStop` | **true**, also if the result is full | 15,410 |
| `r_limit` | **true by definition only**: no variable of the runtime is `limit` | 24,248 calls; says nothing of the code |
| `r_exit` | **false as written**; true for texts whose lines behind `stop:` are the emitter's | 33,600 ends, of which 18,019 with exit 0 |

### The smallest states against them

All on the text `sum`, `d(x) = x + 2`, with rows 0 entry, 1 `x`, 2 `two`, 3 the sum. [small.txt](logs/small.txt): every one of the 909 orders of five calls that the sentences allow (without the calls that empty an empty cell).

| Sentence | State | What the code does |
|---|---|---|
| `r_release`, `r_move`, `r_clean` | after `step 2`, `step 0`: two calls, both true as `r_step` says | cell 2 is full, but the call gives false with the fault "holder pair" |
| `r_step` | after `step 2`, `step 0`, `step 1`: `step 3` | the same fault, instead of the sum |
| `r_release` | after `step 0`, `step 1`, `release 0`, `step 0`, the entry twice: `release 1` | the same |
| `r_step` | the text `nested` with `written` = {2,2}: `step 4` | "empty read source t4". The image check counts the list and doesn't notice the double |
| `r_clean` | any state, i = 4 = the length of the frame | reads behind the array. Shown with a sweep that begins at 5: the address sanitizer stops it ([behind.txt](logs/behind.txt)) |
| `r_exit` | `if(!a1_release(r,&f,0,false)) goto stop;`, `stop:`, `return M1_DONE;` | a fault, DONE, no limit: exit 2, where the sentence says 0 |
| `r_exit` | `step 0`, `step 1`, `step 2`, `step 3` with storage refused for the block, one more paid step, DONE | a limit was met: exit 0, where the sentence says not 0 |

195 of the 909 orders contradict a sentence. Of the 374 with the entry first and once, none.

Why the first: a ticket has the number that the activation had when it was made. It is 0 until the entry is paid.
Why the last: the runtime remembers a memory guard only in `stop`, and the next event overwrites it.

### Do the emitter's texts always give what is missing?

**Yes, for this kind** (INFERENCE from `Source.tree`, which `accepts` compares with the whole text): row 0 is stepped first and nowhere else, the sweep has the frame's length, `written` is tested by `writtenRight`, the ending is always the same five lines, and nothing is stepped after a refusal. So the theorem's conclusion for the three texts isn't touched. What it was missing is a true reading of its premises: as the sentences stand, the real computer doesn't satisfy them, so the theorem didn't speak of it.

[patches/sentences.patch](patches/sentences.patch) repairs that in Lean. `Machine.Taken` gets `written` and `ends`, `r_step` gets `i = 0 ↔ trace = []`, `r_clean` gets `i < t.frame`. SOURCE: with Lean 4.34.0 everything builds again, the statement of `text_right` and the file `Real.lean` are unchanged, the axioms are the same three. Made by a subagent, rebuilt and read by me. 74 lines more, 56 fewer.
Two things remain a matter of reading, also after the patch: `cells i` means nothing outside the frame, and a `State` in which a call was made that no sentence allows must count as one with a fault.

### Edges, one by one

Zero as a value, as an allowance and as a difference; naturals around 2^32, 2^64, 2^96; tuples and cases as operands: in the walks. Beyond them ([edge.txt](logs/edge.txt)): the last ordinal, activation, visit and generation, and the last unit of 64-bit work and construction. Each does what it should at the last value, and gives false with a fault one further; the generation begins again at 0 without harm.
**Two limits are nearer than the sentences sound.** The runtime calls the account full if the *widest possible* sum wouldn't fit, though the real one would. That needs 2^64 spent, so it never comes. But a line of more than 4,000,000 bytes is refused, and a sum's line lists every digit that was read: `x + 2` ends in the limit "record bytes" as soon as **x has more than 65,059 binary digits** (19,585 decimal). For those inputs the theorem says nothing, on any computer.
Storage refused at each of the 29 requests of a sum's event, the 7 of a read and the 5 of the closing line: always false, never exit 0 at once.

## C

| Sentences | Verdict |
|---|---|
| `c_body`, `c_orStop`, `c_orInvalid`, `c_projectOrStop`, `c_return`, `c_ifFault`, `c_sweep_end`, `c_sweep`, `c_abandon`, `c_ifShort`, `c_returnProject` | **true**: every way through the three texts, 4,439, under gcc and clang with `-O0` and `-O2` ([05](05-the-c-sentences.md)) |

NOT RUN: Windows and the pinned compiler; choices that a program declares itself, in the first eleven (in part 8 they are); a `short write`, for which the stand-in writes all or nothing.
