# 4 · Tried

SOURCE, all on Linux with GCC 13, first form against second form. The scripts are in [checks](checks), their last lines in [results](results). They were written for this and use none of the patch author's.

**All 843 documents of edition 4's set and the 434 of edition 3, for limits of 1, 2, 3 and 64 open calls, both observers** ([both.py](checks/both.py)). Whether the limit stopped a run is decided from the record, not from the exit.

| | Runs | Second form |
|---|---:|---|
| edition 4, own limit | 154 | exit 0 and no words become exit 3 and `m1 child: stack guard`. The record is the same bytes |
| edition 4, every other run | 5,688 | the same exit, bytes and words. **Each run with exit 0 is now the evaluator's whole record** |
| edition 3 | 1,077 images, 2,154 runs | the images are the same files, byte for byte |
| not compiled, with the same words in both | 285 documents | |
| edition 3's documents that aren't UTF-8 or JSON | 7 | left out |

These counts include 58 made-up starts (29 for each edition): orders at three boundaries, three visits and three causes, at a limit of 5.

**While something else goes wrong** ([edge.py](checks/edge.py)), at a limit of 5: the output ends at 59 places in the last two lines; every one of 134 requests for storage fails, alone and with all later ones; standard error closed and full; 27 orders against the evaluator; work that ends just before the limit. No difference but the one meant.

**Planted faults.** Six were asked for, eight are here.

| | Fault | `edge.py` | Kept tests |
|---|---|---|---|
| 1 | the limit counts as an answer (as today) | seen | `a4_ends` |
| 2 | a stop ordered at the limit counts as the limit | seen | `a4_ends` |
| 3 | any schedule makes the limit an answer | seen | `a4_ends` |
| 4 | edition 3 gets the new exit too | seen | `e3_gaps`, `a1_deep` |
| 5 | the limit's name hides a failure after its line | seen | **not seen** by `a4_ends`, `a4_storage`, `a1_hand`. The exit is 3 all the same, only the word is wrong |
| 6 | the memory guard gets the limit's name | seen, after I had let single requests fail: my first version missed it | `a4_storage` |
| 7 | with a closed error stream the exit is 0 | seen | not tried |
| 8 | the comparer doesn't know the new ending | – | `broken_off_test` |

**The kept tests that build images:** 23 of 23 pass on the first form and on the second ([first](results/kept-first.txt), [second](results/kept-second.txt)). The run on the second form had an earlier wording of two sentences of the page, and the same code. Old profiles: `older.py` gives "as expected" against main, and all 12 the same against the first form.
