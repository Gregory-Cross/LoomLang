# Why the compiler refused, and who took it for granted

**It was only unwritten.** The runtime had no way to end at such a call, so `choices.waiting` named the form and the image's check asked for a covering head. No page asks for the refusal, and no printed text or driver relied on it: the step after the search already goes to `stop:` for every negative answer.

SOURCE: search over `compiler/`, `contrib/`, `playground/`, `examples/`, `reference/lean/E3*`, `docs/`; each hit read.

## Product

| Place | Takes for granted | Now |
|---|---|---|
| `machine/choices.py`, `waiting` | the refusal itself | gone, author's patch |
| `runtime/a1_rules.h`, `valid_rules`, `a1_match`; `a1_records.c`, `context` | a covering head | author's patch |
| `machine/arms.py`, `live_sites` | nothing: without such a head all rules count as live, as E3-d and E4-d ask | – |
| `machine/calls.py`, a definition whose every body jumps | that it never comes back with a value. Still true; it now can end, by `stop:` | tested: "a loop that ends there" |
| `machine/check_image.py` | nothing: it asks that a "no" of the search leaves the body, not why. **NOT RUN on an image of Windows** | – |

## Judges and tables

| Place | Takes for granted | Now |
|---|---|---|
| `a1_compare.py`, `RESOURCE_ERRORS` | the list of words for a lack of storage | the mend uses a word that is in it |
| **`machine/a1_emit.py`, `completed`** | a frozen row ends in a result, a refusal by the allowance or a report. With a failure: `ending of a later edition` (SEEN) | **OPEN.** Needed before the first frozen row of such a run |
| **`a1_compare.py`, `unfinished`, and `stream_compare.py`, `agreement`** | the first would call a whole failure an agreement, the second says that a failure is none | **OPEN, for the team:** which? E4-f calls the same bytes with exit 0 a match |
| **`integration/p2_receive_e3.py`, `_waits`** | the gate lets no program by rules through, whether a rule fits or not | **OPEN**, and older than this patch |
| `development/stream_compare.py` | nothing: it knows such a run since its own patch | – |
| `development/long_rows.py`, `a1_emit.long_row` | a long row ends in a result | may stay so |
| `editions/E3/tests/compiled.json` | lists 12 documents as not run "yet" | frozen; its runner says by itself "RAN, and right". Leave it |

## Kept tests that fail with the author's patch: 8

| Test | Why | Mend |
|---|---|---|
| `rule_shapes.py`, `a1_offer.py`, `e3_offer.py`, `e3_stops.py`, `a4_set.py` | expect the refusal, or count it | expect the image and its answer. The lines that `e3_stops.py` itself marks for removal are gone |
| `a1_rules.py` | a planted fault "no head of variables only" is none any more; another fault's place moved | taken out; moved |
| `a1_case.py`, `a1_offer.py` | plant faults in `walk_value`, whose lines the patch changed | the function keeps its old lines, with a count as argument and answer |
| `plan_runs.py` | its model of a program had no such end | it has now, in both of its halves, with 8,959 drawn runs of uncovered programs of its own |
