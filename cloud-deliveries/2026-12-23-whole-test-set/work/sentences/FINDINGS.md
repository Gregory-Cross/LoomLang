# Sentences of edition 3 bound to tests

Page: `compiler/m2/editions/E3/EDITION.md` as it stands today. Set: `../../set` with 315 documents and `records.jsonl.gz`. All commands with `python3 -B`.

## Counts

SOURCE, from `faults.py ../../set PAGE sentences.jsonl` (exit 1, because six sentences are untested) and the set's `sentences.py` run beside the new file:

- 689 different sentences. 484 old rows are kept unchanged, 205 are new or changed. No sentence is gone or stands only in another section.
- Of the 205: 164 have new tests, 35 have a WHY word, 6 are untested and stand in `sentences.jsonl` with empty `tests`, so `sentences.py` ends with exit 1.
- 1,433 planted faults. 1,427 are noticed by some document. 3,073 pairs of a fault and a chosen document were checked in the bytes of the whole record or the words.
- One row has more than six documents: `| WorkCheck |` has eight. It names a check for thirteen rows of prices, and a search through all choices found none of six that notices every fault.

## Untested sentences, each with a document that would test it

SOURCE: a fault for each was planted and no document notices it. The five documents are in `proposed/`. SOURCE: the reference evaluator, built from `reference/ocaml` by `../build_evaluator.sh` (its b14 capture has the expected digest), was run on them, and with them added to a scratch copy of the set every fault is noticed, no row is untested and `sentences.py` ends with exit 0. PROPOSED: add them. Expected answers still have to be worked out by hand as the README of the set asks; the reckoner of `truth.py` gives the same records for the last three.

| Sentence | Fault that nobody notices | Document |
|---|---|---|
| E3-a: It has no member `format`. | the program still accepts `format` | `there-is-no-format`: a plain start with `"format":"M2-offer-1"` at the top. Refused, `/format` |
| E3-a: Bind batch/start, … (a start without W or without C is refused …) | a start that lacks only C runs. `report-a-missing-work-grant-alone` lacks W, `report-no-grant-at-all` both | `report-a-missing-construction-grant-alone`: grant `{"W":99}`. Report missing-required-grant |
| E3-c: So a test for zero, for the empty tuple or for a none goes by contents. | a formed none is known by its name only, so the analysis doesn't choose its branch | `a-formed-none-chooses-its-branch`: an analysis of `option` whose subject wraps a formed empty tuple as option.0, with branch 0 and an else |
| E3-c: Equal values are values with equal contents, … | the same | the same |
| E3-h: A width w, … W and C, which are what is left when the event is reached … | `C` in `symbolic_deficit` is that of the grant. In every stored refusal of Add or Sub no construction was spent before | `cut-of-work-in-add-after-construction-was-paid`: length of an empty tuple, plus the input, grant W 9, C 3 |
| E3-h: \| ready argument \| … If that subject is a bare none itself, the same rule gives its payment | no payment for such an argument | `the-payment-of-a-bare-none-below-a-bare-none`: a call whose argument is an analysis of an analysis that both give a bare none |

INFERENCE: the other conditions of these six rows are noticed; only the one named is not.

## Is E3-h true of the stored records?

SOURCE, from `truth.py ../../set PAGE` (exit 0): **no contradiction** in 362 records, 3,652 lines, 596,922 members and values. The same held for the 352 records of the set as committed before. The three printed lines and the ten lines of the example agree too.

How: `truth.py` works out each whole line from the start document and the page alone, by a small reckoner, and compares every member and value, that no other member is there, and the byte convention. SOURCE: with `planted`, 1,394 of the faults are planted in the three smallest records that each of them changes, and every one is contradicted. The rest are refusals or change no record.

Limits. INFERENCE: I had seen some stored records before I wrote the reckoner, so its reading of the page isn't blind. Of the 60 pre-entry records only the member names are checked, since E3-h doesn't speak of them. Two statements of E3-h are true only because no stored record brings the case about: the C that is left (row five above) and the payment below a bare none (row six). The reference evaluator agrees with the page on both.

SOURCE: the two sentences of E3-f on ZeroSeed and ZeroNew also hold by the reckoner: the same names ["formed",1] to ["formed",5], and no difference but the names of the start, program and map, and `canonical_zero`.

## WHY words that need a look

- INSIDE for "An event that is refused, stopped … takes no number": no formation follows such an event, so no record can show the counter.
- FRAME for "Every formation has fresh backing.": the names are tested elsewhere; whether two names share storage shows in no record.
- FILES for the two sentences on ZeroSeed and ZeroNew: they are starts of the edition, not documents of this set.
- WORD for the head rows of the new tables and for the fences `~~~json` and `~~~`. If `HEADS` in `sentences.py` learns the new head rows, `faults.py` leaves out their rows by itself.

INFERENCE: which value is alive or dead when an equal one is formed isn't in a record; `truth.py` reckons it from scopes, returns and jumps. The rows on dead values rest on that.
