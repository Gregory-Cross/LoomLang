# Planted faults

SOURCE: run here, each alone in a copy of the tree with my patches 1 to 4 (`tools/faults.py`). Kept tests that ran for each: the starts of `a1_hand.py`, its planted faults and wrong texts with GCC 16.2, `a1_frames.py`, `plan_runs.py`. With no fault all four end with exit 0. Last column: 300 runs of 60 of my drawn programs; fewer if the build made no image.

**All are noticed by a kept test.** The five that patch 5 is for (11, 12, 14, 16, 17) are planted in two ways, 12 in three. The ten and more of mine are m1 to m14. n1 to n6 are in what is new here.

Patch 5 as it was: **17b was noticed by none of its rows**, so I added one (SOURCE: with that fault its row still gives 2,780; in it the member with the largest frame is also the one that goes on). 11b, 12b and 12c write past an array. gcc on Linux stops such a run by its stack protector, which the PC doesn't have; there `plan_runs.py` is the test that sees them for sure.

| Fault | Noticed by | Of my own runs differ |
|---|---|---|
| none | – | 0 of 300 runs |
| 11a narrowest room | `a1_hand` starts, `a1_hand` twins and texts, `a1_frames`, `plan_runs` | 56 of 76 runs |
| 11b the same, and the check counts so too | `a1_hand` starts, `a1_hand` twins and texts, `plan_runs` | 230 of 300 runs |
| 12a room of the first call | `a1_hand` starts, `a1_hand` twins and texts, `a1_frames`, `plan_runs` | 33 of 168 runs |
| 12b the array has one place less than its carry | `a1_hand` starts, `a1_hand` twins and texts, `plan_runs` | 265 of 300 runs |
| 12c array and carry are one place short | `a1_hand` starts, `a1_hand` twins and texts, `plan_runs` | 200 of 300 runs |
| 14a tables follow one hand over | `a1_hand` starts, `a1_hand` twins and texts | 0 of 300 runs |
| 14b a frame counts for two members | `a1_hand` starts, `a1_hand` twins and texts | 5 of 300 runs |
| 16a bound without the driver | `a1_frames` | 0 of 300 runs |
| 16b the driver counted in the first layer only | `a1_frames` | 0 of 300 runs |
| 17a bound of the smallest member | `a1_frames` | 0 of 300 runs |
| 17b the member with the largest frame of its own | `a1_frames` | 0 of 300 runs |
| m1 each argument is written over the first | `a1_hand` starts, `a1_hand` twins and texts | 205 of 300 runs |
| m2 the second argument is written before the first is read | `a1_hand` starts, `a1_hand` twins and texts | 205 of 300 runs |
| m3 an argument is let go and handed over | `a1_hand` starts, `a1_hand` twins and texts | 215 of 300 runs |
| m4 the last release before a hand over is forgotten | `a1_hand` starts, `a1_hand` twins and texts | 220 of 300 runs |
| m5 the arguments keep the caller's activation | `a1_hand` starts, `a1_hand` twins and texts | 220 of 300 runs |
| m6 the payer is the new activation | `a1_hand` starts | 115 of 300 runs |
| m7 the supplier has visit 1 | `a1_hand` starts, `a1_hand` twins and texts | 5 of 300 runs |
| m8 the supplier is the call one level up | `a1_hand` starts, `a1_hand` twins and texts | 15 of 300 runs |
| m9 the value goes one cell too far | `a1_hand` starts, `a1_hand` twins and texts | 163 of 300 runs |
| m10 a way goes to the neighbour | `a1_hand` starts, `a1_hand` twins and texts, `a1_frames`, `plan_runs` | 60 of 60 runs |
| m11 the same, and nobody checks the text | `a1_hand` starts, `a1_hand` twins and texts, `plan_runs` | 240 of 300 runs |
| m12 a stop after the first move | `a1_hand` starts, `a1_hand` twins and texts | 175 of 300 runs |
| m13 a value passed twice is handed over once | `a1_hand` starts, `a1_hand` twins and texts | 105 of 300 runs |
| m14 the ordinal of the bindings is one call old | `a1_hand` starts, `a1_hand` twins and texts, `plan_runs` | 285 of 300 runs |
| n1 the carry leaves out the last argument | `a1_hand` starts, `a1_hand` twins and texts | 270 of 300 runs |
| n2 an array of zeros in place of a filled one | `a1_hand` twins and texts, `plan_runs` | 0 of 300 runs |
| n3 the manifest names the first call of each definition only | `a1_frames` | 0 of 300 runs |
| n4 the manifest names no call | `a1_frames` | 0 of 300 runs |
| n5 the list of the manifest isn't compared | `a1_frames` | 0 of 300 runs |
| n6 edition 3 gets the list too | `a1_frames` | 0 of 300 runs |

What was asked, and where it is: an argument overwritten before it is read m1, m2. Let go twice m3. Not let go m4. A wrong activation m5. A wrong supplier m6, m7, m8. A wrong target m9, m10, m11. A stop between two moves m12. Besides: a value passed twice m13, the ordinal of a binding m14.

- m4 was planted with a wrong name at first, so it didn't compile, and that looked like a notice. The row is that of the second planting.
- In a production build m4 shows only at the end, as six values that were still held. A development build stops at the hand over.
- 16 and 17 show in no run, because no run comes near the bound of the stack.
- 14a shows in none of my 60 programs, only in the start `widens`.
