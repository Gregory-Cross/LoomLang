# Who else builds documents or offers

SOURCE unless marked. Found by a search of the whole repository for the marks of a start and of an offer (`M2-offer-1`, `fixture_key`, `K0`, `admission_map`, `m1_offer`, `prepare(`, `offered(` and others). "Ran" means on Linux, on main and with F1, F2 and `E1-rest.patch`, with the same result. Paths are under `compiler/m2/development` unless they say otherwise.

`calls._emit` goes through `a1_emit.start`, too. So a check in `start` meets every user of `emit`, and many of those write a program and little else. A check of the outer members belongs in `a1_emit.prepare`.

| Builder | What it builds | With the patches | What would break it |
|---|---|---|---|
| `call_shapes.py:12, 22, 342` | Skeletons of edition 1: profile, program, sometimes a reading, nothing else | ran, 0 failures | any check in `start` for members outside the program |
| `arm_shapes.py:602` | Skeletons of all three editions | ran, 0 | the same |
| `plan_runs.py:1026` | Starts of all editions. With a reading they have no key and no statement | ran, 0 | a check of the key or the statement in `start` |
| `runtime_finds.py:35, 44` | Starts of edition 1, and the offer by hand | ran, 0 | another order of the image's checks (it wants "image or offer" for a wrong key, scope, export). It edits lines of `valid_reading` |
| `profile_names.py:53` | One start for each profile, offers by `runtime_finds.offered` | ran, 0 | edits lines of `valid_reading`, too |
| `a1_release.c:281` | **Fills `m1_offer` itself, so it never meets `child.c`.** b13-pair with a reading, a call with two arguments (line 42) and one with three (line 209) | NOT RUN (it asks for the pinned compiler) | **the hunk for `valid_reading` in the older edition 1 patch.** INFERENCE: with it every run of this test would end in "image or offer". `E1-rest.patch` leaves the hunk out |
| `e3_offer.py:37, 307` | Starts of edition 3, and offers changed by hand. Its table wants the writer to take a selection of two parts, a high zero, two zeros and five wrong stops, and the image to refuse them | ran, 0 | those checks, if they came into the writer |
| `a1_offer.py:37, 50, 60` | Starts of editions 2 and 3, and the offer by hand. `a1_form`, `a1_kinds`, `a1_log`, `runtime_finds` and `profile_names` use them | `a1_form`, `a1_log`, `a1_kinds` ran, 0. Its own table NOT RUN (toolchain) | other words or another order of the writer's refusals |
| `machine/resolution_capture_test.py:16` | Starts of editions 2 and 3 with the labels `K` and `H`, through `emit` | ran, OK | a check of the labels in `start`. `N1` has it in `prepare`, and the test stays OK |
| `a1_shapes.py:57`, `form_values.py:153`, `a1_frames.py:29`, `choice_shapes.py:68` | Parts of a start, into `read`, `resolve`, `a1_bundle` or `choices` | ran, 0 (`a1_shapes.py` NOT RUN: it ends with an error on Linux on main, too) | checks there for members that they leave out |
| `export_shapes.py:30`, `rule_shapes.py:23`, `a2_record.py:29`, `e3_shared.py`, `e3_stops.py`, `a1_rules.py`, `a1_analysis.py`, `a1_order.py` | Whole starts | ran, 0 (`a2_record.py` NOT RUN) | nothing found |
| `integration/p2_*_test.py` | Offers by hand for the gate. `e3_offer.py` sends 69 of them to a real image | all five ran, OK | `p2_receive_e3_test.py:171` wants 2^64 - 1 to be withheld. With F2 an image can take it, but the gate then still says it can't |

Tables that pair the evaluator's words with the compiler's: `a1_compare.py`, `REFUSALS`, `BUILD_REFUSALS`, `REFUSALS_E3`, `BUILD_REFUSALS_E3`. Whoever changes the words of a refusal in edition 2 or 3 must change them there. The patches change no such words.

**Frozen starts.** SOURCE, `tools/frozen.py`: the repository holds 1,940 different starts. The writer takes 1,623 of them, before and after `E1-rest.patch`, and the same ones. One that it refuses, MR-nullary, is refused by other words, "Read unary definition", which fit those of the evaluator better. 29 frozen starts of edition 1 have `"declarations":[]`, so the writer must go on taking the empty list. Frozen keys end in several editions, so the image can't ask for one.

With `N1` the writer refuses five more: `reference/ocaml/a3b-program-starts.json`, numbers 12 to 16, whose labels are K1 or H1. The evaluator refuses four of them. It runs number 16, which has a2-pair.
