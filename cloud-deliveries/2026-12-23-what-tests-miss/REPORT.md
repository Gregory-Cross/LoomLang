# What the test sets can't see

| Question | Verdict |
|---|---|
| **Does edition 4's set see faults?** | **Well in what is new, badly in what is old.** Of 150 drawn faults of the evaluator it sees 115. 30 of the other 35 show in no document at all, 5 are gaps |
| **Where it is blind** | the reader (105 of 153 sentences without a document), and the old operations under the new profile: a stopped `tuple`, `case`, `compare`, `get`, `length` or call never occurs, and three rows never run |
| **Compiled programs** | 47 of 60 drawn faults seen, 8 change nothing, 2 are limits, 3 gaps |
| **Before the freeze** | **take `patches/18-what-tests-miss.patch`: 272 documents, 824 instead of 552.** Every gap named here that a document can close is closed. Each of the 272 was seen to fail with a planted fault |
| **New prices** | the documents are made again in about a minute (`tools/again.sh`). Tried with both decided prices |
| **Edition 3** | unchanged. A kept test with 117 documents of its own: `patches/e3-gaps.patch` |

No place was found where page and evaluator differ.

**Still open**

1. **Owner:** may the set grow this way? The small set goes from 176 to 448 documents, since it promises to show every key.
2. **A reader who isn't me** for the documents, for `tools/judged_ml.json` (which faults "change nothing") and for both patches.
3. **The writer of compiled programs crashes on 8 malformed documents** (`KeyError`, `IndexError`, `TypeError`) where it should refuse in words, for example on a program without `entry`. No wrong program comes of it. The patch lets `a4_set.py` name these crashes; the writer itself isn't mended.
4. **The new prices themselves:** patch 18 is made for the seventeen patches with the *old* prices. When the new ones go in, run `again.sh` and take what it gives, not patch 18.
5. `a4_set.py` doesn't ask whether values were still held at the end (`held_before_close`). Two faults of the runtime would then show in documents that the set already has. PROPOSED.
6. **Windows: NOT RUN**, nothing of it.

SOURCE for all numbers: my own runs on Linux (OCaml 4.14.1, gcc), unless marked. Bases: edition 4 = the seventeen patches of `f67c10229c6ffdecec8cd7d1e8f32244c25b852d` on main `875e89ad`; compiled facts = `35e28286`; new prices = `58073742`.

## 1. The page, sentence by sentence

[results/sentences.tsv](results/sentences.tsv), summary in [sentences.md](results/sentences.md).

| Claims | |
|---|---:|
| all | 760 |
| not about a program | 28 |
| a document of the 552 would fail | 518 |
| none would, a new document does | 153 |
| no document of the set can | 61 |

Of the 518, 505 were found by planting the fault and 13 by counting over the records (planting those: NOT RUN). The sample of thirty: 30 of 30 fail as named. It isn't independent, since the table was mostly made by planting. I planted the 153 and the thirty again myself, with the same edits: all as written.

INFERENCE: in E4-d the words "no two of them alike" change no run. Such a start already has a ground.

## 2. 150 faults in the evaluator

The rule ([RULE.md](RULE.md)) was pushed before anybody looked at the documents. Order by SHA-256, 25 for each class. List: [results/evaluator.tsv](results/evaluator.tsv).

| Class | Seen | Nothing to see | Gap |
|---|---:|---:|---:|
| order | 14 | 11 | 0 |
| bound | 17 | 6 | 2 |
| field left out | 22 | 2 | 1 |
| name | 24 | 1 | 0 |
| price | 25 | 0 | 0 |
| case | 13 | 10 | 2 |
| **together** | **115** | **30** | **5** |

| Cause of the 35 | |
|---|---:|
| nothing changes (a sum has no sides, members are sorted afterwards, the first size of a table) | 21 |
| only the evaluator's own bookkeeping | 7 |
| storage | 1 |
| only in a text that is no JSON | 1 |
| gap: an old operation or rule under the new profile | 4 |
| gap: characters of three and four bytes | 1 |

82 places were passed over since they serve older profiles or only words on standard error, each with its reason. "Nothing changes" is INFERENCE from reading; the new documents don't see those faults either.

**The draw alone would have flattered the set.** An instrumented evaluator shows more: edition 3's documents, renamed to the new profile, reach **129 places of `program.ml` that none of the 552 reaches**. The new documents reach all but eight of them: words on standard error, or the evaluator's own limits. Of 1,242 places that nobody reached, 8 can be reached; five of them show in a record, and eight documents now see them ([unreached.tsv](results/unreached.tsv)).

## 3. 60 faults in compiled programs

42 in the runtime, 18 in the writer of the text: [results/compiled.md](results/compiled.md). Two of the three gaps are only other words for the same refusal. The facts of RUNTIME.md again, for edition 4: the set sees 75 of 113 planted faults, 28 more are closed by 17 documents, 9 can't be shown.

## 4 and 5. The documents and their sources

| File in `docs/` | | For |
|---|---:|---|
| `s_sentences.py` | 115 | sentences and members |
| `b_rows.py` | 82 | every priced row with every ending that the set lacked |
| `h_rest.py` | 30 | places that only edition 3's documents reached |
| `c_compiled.py` | 17 | compiled programs, depth, jumps |
| `g_gaps.py` | 12 | the drawn gaps and their neighbours |
| `a_asked.py`, `u_unreached.py` | 8 + 8 | the card's list; unreached places |

**No allowance is typed in.** One exception: `row-top-entry-work` has 0, because the page speaks of 0 there.

| Source beside the evaluator | Agrees |
|---|---|
| `ev4`, written from the page alone | 272 of 272, byte for byte |
| `writer`, written from the page alone | 249, byte for byte. The other 23 are refusals of a sort that it doesn't check |
| my sums from the two price tables, [results/by-hand.md](results/by-hand.md) | 143 of 143 that enter the program. Refusals and reports have no price |

So **no record has one source only**. The sums were worked out by a script that I wrote from the page, not with a pencil. It also agrees with every run of the old set. It first disagreed with three stored records of both sets, and the mistake was mine each time.

[results/documents.tsv](results/documents.tsv) says for each document with which fault it was seen to fail. For 82 of them, the rows, that fault is artificial: a wrong visit in just this shape of line.

## 6. The ones that had to be there

| Asked for | Document |
|---|---|
| a call in last place at the greatest depth | `64-open-and-a-call-in-last-place` |
| the test of the depth itself | **can't stand in the set**, part 7. What can: `64-open-and-no-work-for-one-more`, `64-open-and-a-hold-at-one-more` |
| a value formed twice with equal contents | `equal-value-formed-twice` |
| a zero computed, a zero of the pool | `zero-computed-beside-zero-of-pool` |
| a stop ordered with the guard's own words | `64-open-and-a-stop-before-one-more`, `sum-held-for-the-memory-guard` |
| a number compared with itself | `number-compared-with-itself`, `formed-compared-with-itself` |
| the empty tuple, in use and not | `empty-tuple-used-as-constant`, `empty-tuple-in-pool-not-used` |
| a rule that is never called | `rules-that-nobody-calls`, `rule-that-never-fits` |

## 7. What no document can close

| Gap | Why | What would show it |
|---|---|---|
| the test of the depth | a compiled program stops itself there, and the page calls that incomplete, never a match | a test that expects the stop. The kept test for edition 3 has one (`levels-65`); edition 4 needs its own |
| storage that runs out | no document brings it about | runs in which each allocation in turn is made to fail |
| a build's own limits, a document of 8,000,000 bytes | no rule, or 8 MB in the repository | the build's tests (`a4_limit.py`, `a4_ends.py`) |
| texts that aren't JSON, a line feed inside, broken UTF-8 | one line of `starts.jsonl` must be JSON, and the runner reads it | documents as files. Edition 3's set has them; run it as well |
| what a build does inside: steps, digits read, order of storage | the record says what is due, not what was done | reading; the live record of a compiled run |
| places not emptied, a ticket's generation, sets open after a stop | a sound run never reads them (INFERENCE) | a second fault planted beside the first |
| words on standard error | not fixed | a person |

## 8. Time, and what nobody would miss

| | Before | After |
|---|---:|---:|
| small set, evaluator, two at a time | 0.8 s | 1.6 s |
| large set | 1.7 s | 2.6 s |
| compiled, all four runs of each, four at a time | 14 s | 18 s |
| the folder | 1.1 MB | 1.4 MB |

No two documents are equal but for their names. 221 of the 552 show neither a key nor a sort of line that no other shows, so they are the candidates. **I wouldn't take any out.** One of them, `length-of-a-number`, alone saw one of the drawn faults, and all together cost less than a second.

## Edition 3

[results/e3-gaps.md](results/e3-gaps.md). `patches/e3-gaps.patch` adds two files outside the frozen folder; it fits main and edition 4's series, with or without patch 18. I applied it in a fresh clone: it passes with the evaluator (3 s) and with 124 compiled programs (11 s), and it fails with a fault that I planted. Edition 3's own set still says PASS and PASS, renamed.

## Installing patch 18

After the seventeen patches: `git apply --index 18-what-tests-miss.patch`. The tree of `compiler` is then `7439230`. The runner and its tests keep their bytes. The numbers 552, 1,104, 1,856 and 2,208 in INSTALL, DAY and FREEZE of the other session change to 824, 1,648, 2,428 matches and 3,296 runs. After it: the evaluator matches in 1,648 of 1,648 runs, plain and renamed; `run_test.py` passes all 46; compiled programs 2,428 match, 124 only reported, 720 refused, 12 no image, 12 incomplete, 0 different.

## NOT RUN

Windows, the pinned compiler, the probe image, `check_pins.py`, the evaluator's 13 suites (no source of it changes), planting for the 13 counted claims.

Subagents did the sentences, the compiled programs, edition 3 and the reading of the unreached places. I replanted or ran again what decides: 185 sentences, the 37 unseen facts of the runtime, all documents, both patches.

Lessons: a random draw of faults says how well a set sees the code that it reaches, and nothing about code that it doesn't reach; so also run an instrumented build with documents from elsewhere (here edition 3's under the new name), which took minutes and found the larger half.
New ideas: PROPOSED (1) edition 3's documents under each later profile's name as a standing check of coverage (every new edition); (2) a table "row by ending" in the set's own check, so that an empty cell is noticed at once (`tools/matrix.py`, tests); (3) a small set for the reader alone, since its hundred refusals fit every edition with the same reader (tests, second evaluators); (4) keep allowances out of documents and let a first run make them, in every set (tests).
