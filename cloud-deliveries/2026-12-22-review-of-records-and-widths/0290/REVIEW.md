# Review of 0290 · a short record of a run

**Proposed verdict: PASS WITH NITS** for what it is: a design note with a bounded toy (its own standing is PARTIAL). Every number and digest recomputes. The page SHORT-OBSERVATION.md is not yet precise enough to be implemented or adopted; section 3 says what must be corrected first.
Base: delivery made at 7bae139e, read here at 724fd4f1. Its seven inputs match their hashes at 7bae139e (run); PROGRAM-INPUT.md and a1_records.c have changed since, and no finding depends on that change.
Words: *whole* = the evaluator's own bytes of one run. *Start* = document, observer and identity of the evaluator.

## 1. Does the short record lose nothing?

| Mode | Alone | With the start and a second run |
|---|---|---|
| A ending + digest | loses every line; keeps ending, count, one check | **restores every byte**: 1062 of 1062 E3 runs, digest equal (SOURCE run short_modes.py) |
| B piece digests | loses every line; keeps where a difference lies | the same bytes as A; B then names the piece that differs |
| C states | loses the lines; keeps the states | the same bytes; a later state adds a place to begin and to check, no byte |
| D counts | loses order, identities, places; 159 groups of equal D hold 756 different streams | not checkable by bytes; adds nothing to A |

INFERENCE. Under determinism the start document with one digest is already a short record that loses nothing. Determinism was tested, not proved: 1066 E3 runs repeated with a small heap, random hash seeds and an empty environment, 0 differ (run). The toy's C record restores for the same reason: its first checkpoint is a function of the start.
This proves what the evaluator says of the start. It does not prove that another program (the compiled image) wrote those bytes; for that somebody must hash the captured bytes at the time. SHORT-OBSERVATION S4 says this correctly.

Bytes, 1062 E3 runs with a record (returns 186, work cuts 136, construction cuts 44, failures 26, pre-entry 4, scheduled stops 3 x 222, the stops derived here): whole 22,198,408; documents 751,954; A 460,576 (343,166 without the ending); B with 16 lines a piece 967,054, with 3 lines 1,792,674.

### A real resume from a checkpoint (new)
resume_build.py changes only where the evaluator begins, and saves the live state at an entry of `eval` (an OCaml memory image, bound to that one executable: a proof and an upper bound of the size, not a wire). A new process continues from the file. **Bytes before the cut + bytes after the resume = whole, at 3190 of 3190 cut points in 1058 runs**, and at 3480 of 3480 when every cut point of the 1052 runs of at most 60 lines is tried (run resume_test.py). So the central idea of C holds for the real evaluator, not only for the toy.
- Size: 9,320 to 84,656 bytes, median 9,951; it grows with the run (10 kB after line 1, 61 kB after line 1028 of DC-ordinary). ESTIMATE for these runs: states at every 3rd line cost 5.8 times the whole record, at every 16th 1.8 times. Only long runs gain: DC-ordinary (2.9 MB) with a state each 256 lines needs about 0.26 MB.
- Places: a cut point lies at 2124 of 4248 inner line boundaries. A fixed stride of lines, as in the toy, is therefore not available with these cut points.

### Is the list in S3 complete?
Each part below was removed from the saved state; "seen" = cut points of 1150 whose stream then differs (run resume_faults.log).

| Part | seen | In S3? |
|---|---|---|
| remaining pair, total pair, commit count | 1150 each | yes ("resource … counts") |
| pending primitive frames | 578 | yes ("continuation") |
| live holders, in order | 456 | not by name: S3 has "active holds", which are reservations of the grant, another thing |
| activation number | 142 | yes |
| producer position of a pending argument | 58 | yes ("producer") |
| visits of priced sites; visits of analyses | 52; 24 | one word "visit"; they are two counters |
| counter of formed names | 30 | yes ("next counters") |
| pending analysis subjects | 18 | not by name |
| selected sample | 9 | yes |
| latest debit | 4 | **missing** |
| list of earlier ledger entries | 0 | not needed on E3 |

So the list is nearly right as words. It names no member, order or coding, so two writers cannot produce equal state bytes.

## 2. A short form that loses nothing without a second run (PROPOSED)
compact.py drops members that follow from the other members and earlier lines, writes a repeated subtree once, and checks each rule while writing: where a rule fails the member stays. The decoder knows no price, program or start document. **1970 runs (400 E3, 666 derived stops, the 904 suite runs), 0 bytes lost.** 130 runs of baseline and add-grid are not in the form S1 and are kept whole.

| Bytes, each run by itself | whole | deflate | xz | compact | compact + deflate | compact + xz |
|---|---|---|---|---|---|---|
| E3 starts of the repository, 400 | 17,314,869 | 985,876 | 739,196 | 2,086,230 | 602,617 | 572,172 |
| derived stops, 666 | 4,883,539 | 801,719 | 832,280 | 1,801,475 | 719,330 | 770,892 |
| suites, 904 | 6,786,095 | 970,203 | 1,096,580 | 2,234,195 | 868,629 | 932,072 |

The compact text is 8.3 times smaller than the whole on E3 and still one JSON line per record. Against plain xz the gain on E3 is only 1.3 times, on the 20 long starts 2.7 times. **For storage alone, plain deflate is enough; the use of the compact form is the reader who wants few, independent members.**
Members that carried no information in 11,586 private events (rule held every time): site, visit, prefix before and after, event_debit, settled, committed_pair, latest_debit, outstanding, holds_consumed, request_prefix, trail_prefix, held_account, the unreserved pair, the Commit debit and publication. Batch, observer, start, start_context, initial and balances_before failed only on the first event of a run (1598), as they must. Full table: compact.log.

## 3. Findings on the author's work

| No. | Finding | Smallest repair |
|---|---|---|
| F1 | **checker.py:79, 87, 93, 103 compare parsed Python objects**, where true = 1 and false = 0. In run 01 the footer `"paid":1` changed to `"paid":true` is canonical, no hash covers it, and the comparison takes it (shown with the same comparison in toy_check.py case f; the author's checker was read, not run). S1 calls the two distinct. No published number is touched | compare canon(a) with canon(b) |
| F2 | **S2 does not determine the bytes.** The members of header, checkpoint line and footer are nowhere in the text; C(checkpoint) means the whole line, not the state: of four readings one gives the author's digests (toy_check.log). My writer gives all ten records byte for byte only after copying these members from the data | state the members of each line and use "line" and "state" as two words |
| F3 | **B is not cheaper to define than C.** S2 asks B for hashes of the cut states, so a writer of B needs C's state coding. On the evaluator nobody can compute them today | let pre and post be optional in B |
| F4 | **The footer is outside every hash.** In B a reader of hashes accepts any ending; in C a reader of one piece accepts a full digest of zeroes (cases a, b). A as defined in S2 has no start at all: one unread number added to a program's pool leaves the stream unchanged, so A cannot tell the two starts apart | hash the footer without its own hash under a tag `end`; put the header in A |
| F5 | Unknown header members, another `view` and another `stride` pass once the hashes are made to fit (case e: my reader, which holds only the rules of the text; checker.py:76 fixes them) | the text says: refuse unknown members |
| F6 | The recommendation "pick C" is not carried by the measurements: C expands the toy 3.3 times (stated by the author) and E3 at each stride tried | recommend start + digest first, B to place a difference, C only for long runs |
| F7 | S1 is the evaluator's wire for E3 and for 11 of the 13 suites: 16,713 lines equal; the 446 others are all lines of baseline and add-grid, whose keys are not sorted. The report claims less than this | say so |
| F8 | The checks are Python `assert`: under `python -O` they vanish | raise an error |

H(tag, payload) is unambiguous: no tag holds NUL, and C(x) ends in its only LF, so joined payloads split in one way (INFERENCE). A wrong checkpoint with fitting hashes is taken by the hash reader and by a piece that does not touch it, and refused by replay of the piece that ends or begins there (case c); the report says this honestly.
Strings: control bytes, escapes and surrogates cannot enter (json_in.ml:66-68, run); U+007F, U+2028, U+FFFF, astral names and numbers of 5000 digits pass and keep the form S1.

**Recomputed without a difference:** 45 lines, 19 pieces, 6,927 B, 22,816 B, all ten rows and endings, every state, piece, link and full digest; my toy machine, written from the price table of E3-b, gives the same bytes. Seven controls refuse; the eighth passes on the selected piece and is refused by the whole comparison, as stated. All output bindings hold.

## 4. What it can be used for
As a map of the choices, and for the argument of S4. Not as a wire, not as evidence about the installed compiler, and not as a saving of bytes for the repository's runs.
PROPOSED next step, cheap: publish for each bound run the start document and one digest over H(start) and the whole bytes; add piece digests without states only where a run is long.

## 5. NOT RUN, NOT CHECKED
The author's scripts (read only). Compiled images. The resume on starts other than E3. A state coding other than the memory image: C's cost with a canonical state is unknown, the image is an upper bound for this content, not a measurement of C. Fixed line references of the report into REFERENCE.md and a1_records.c, beyond a look. Security of SHA-256. The mode D histogram is my own reading: S2 fixes no labels.
Counted faults: toy_check.log (changed records), wire_check.log (9 lines), short_modes.log (6 changes), compact_faults.log (5), resume_faults.log (14 parts).

## 6. Run again
    python3 -B corpus.py REPOSITORY EVALUATOR CORPUS          # 3 s; writes 1970 runs to CORPUS
    python3 -B toy_check.py TOY-RUNS.jsonl RUN-RESULTS.jsonl
    python3 -B compact.py CORPUS                              # 25 s; --faults CORPUS
    PATH=OCAML/bin:$PATH python3 -B resume_build.py REPOSITORY FRESH; python3 -B resume_test.py CORPUS FRESH/evaluator SCRATCH 6

Lessons: a CPS evaluator can be cut and resumed in another process with a memory image; it turns "is the state list complete" into a test that removes one part at a time.
New ideas: the resumable evaluator could let a long reference run be checked in pieces in parallel; the list of members without information (section 2) is a candidate for a shorter E4 record.
