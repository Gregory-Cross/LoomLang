# Review notes: a short record (0411), one loop for a value and a row (0412)
Proposed verdicts: **0411 PASS WITH NITS** as a reversible codec (0411.diff needed to close it), but not as "the short record": it makes most real records longer. **0412 RETURN**: prices, order and stops hold; the definition is not closed (sites, visits, producer of the result, schedule).

## 0411 · SR1
Method. SOURCE: `sr1own.py` is a second codec written from DEFINITION.md's text alone. `mk.py` made 490 streams from 245 documents under both observers: a3b starts, E3 folder, shared tuples, 12 grants, a missing C, an unknown member. 468 end in a projection (236 returns, 204 stops, 28 failures), 6 are pre-entry, 16 exit 2 with no record. Evaluator: the given Linux image, not rebuilt here.
1. SOURCE: on 488 streams, 10,008 lines, both writers give the same bytes, and decode(encode(r)) = r in both readers. The two 16 MB streams (sh15) were NOT RUN through the codec.
2. SOURCE: planted faults seen: minimum match 9, distance 4096, tie to copy, length 63 (`rt.py`), distance limit 65535 and 65537 (`edge.py`), a distance less by one in a reader.
3. INFERENCE: injective on (start bytes or null, lines). The reader rebuilds each line, then compares its own encoding with the input, so it accepts exactly the writer's image. Thirteen malformed or non-canonical forms were refused.
4. SOURCE: not closed, smallest case: the start bytes `"` `\` LF `"` (4 bytes). "Recognizes quote/backslash escapes" allows the dictionary `["IlwKIg=="]`; the author's code gives `[]`. Of 20,000 random starts of up to 8 bytes over 5 symbols, 130 differ. INFERENCE: no admitted start has a backslash in a string (PROGRAM-INPUT.md), so only refused or foreign start bytes are affected.
5. SOURCE: the cap (16,777,216 bytes a line) is only in the code. A start of 2,445 bytes with 16 doublings and grant 150/60 runs to exit 0, with a last line of 32,047,395 bytes; the writer refuses it. The runs whose size prompted the work have no SR1.
6. SOURCE: nothing about a line is left out, so nothing has to follow from the start. Not in SR1: exit code, observer name, number of lines, and whether lines belong to the start.
   - 16 streams with exit 2 give the head alone. The two observers give the same bytes, and so does a run cut before line 1.
   - The lines of start a00 under the head of a01 decode; so do reversed, doubled or shortened lists of lines, and `["r","Cg=="]` (an empty line).
   - A copy distance less by one decoded to ANOTHER record without an error in 1,304 of 1,400 lines tried. "Verifies" in the text means canonical form, not integrity.
   A reader needs beside it: observer, exit code, line count, a digest.
7. SOURCE: size. All 462 non-empty streams up to 150,000 bytes GROW: 4,965,836 to 6,710,042 bytes, 917,182 of them heads. Smallest: 291 to 2,780. Of the 10 streams from 150,001 to 3,200,000 bytes, 6 grow: 18,369,505 to 16,550,647 in all.
   INFERENCE: base64 of literals costs a third, and the start is repeated. The author's report says 42 of 94 grow and advises against it as a default; that advice is right, more strongly than its table shows.
   PROPOSED: deflate per line in base64, start once, no dictionary: 3,156,234 and 7,695,718 bytes on the same two sets, also line-local. Its bytes are not canonical across libraries, so that needs a fixed encoder or a rule on decoded equality.
8. SOURCE: the bound H + 4R/3 + 12N with H ≤ 5I + 32 held on 468 streams and on a start made only of 4-byte strings (I 7,396, H 30,216). INFERENCE: worst head ratio 4/3 + 11/4 = 4.09. The conditional bounds from start and price were read only; their premises are unproved, as the author says.

## 0412 · one loop
Method. SOURCE: the named `e3_model.py` has no such loop. It holds an older `table` without seed and without count.read; the unified loop is in `unified.py`. `loop.py` compares nine programs, event lists derived by hand from the text, with `unified.py` at every grant up to one over the full price.

| Program (paid pairs include entry) | I paid | U paid | result |
|---|---:|---:|---|
| row, count 0 | 3/1 | 5/1 | ⟨⟩ |
| row, count 1, seed ⟨⟩, body the carry | 9/4 | 11/4 | ⟨⟨⟩⟩ |
| row over i<2 of rows over j<i | 20/9 | 27/9 | ⟨⟨⟩,⟨0⟩⟩ |
| last, count 3, seed 9, body i | 13/4 | same | 2 |
| last, count 0, seed 9 | 3/0 | same | 9 |
| count ⟨⟩, seed 9 | 3/1 | same | none |

1. SOURCE: 1,688 runs, no disagreement in paid pair, events, axis, request, both deficits or result: 1,054 work stops, 562 construction stops, 72 returns. The other three programs: a body that builds and stops inside, wide entries, none as an entry. Four planted price faults give 221 to 931 disagreements.
2. SOURCE: `e3_model.py`'s `table` differs from the text: count 2 costs 13/5, not 16/5; a wrong count costs 4/1, not 2/1.
3. SOURCE: decided and right: empty and single row, row of rows, wrong kind (none, after the seed, no debit), count 0, a body that returns a row, stops at each edge, W before C, exact boundary. Prices agree with E3's tuple.form (s+j+1 / j+1).
4. SOURCE: undecided, smallest cases:
   - **Visits and sites.** The five pages that define the loop never use the word "visit". `for i<0 do i yield row` under U has two events at one written site; under I `for i<1` has three. E3 names an event by definition, occurrence and visit, so linked-exact cannot name one. LOOP.md has the site `.turn` with its own count; header and append have none, and the report says that page was cited but not read.
   - **Producer.** `f(for i<⟨⟩ from s=7 do i yield row)`: E3 needs a paid event for each call argument, and a bare none needs its origin too. Is it the count's event or the seed's? Same gap for `last` with count 0 and for a row (header or last append).
   - **Schedule.** `for i<0 do i yield row` costs 1/1 under I and 3/1 under U; the syntax carries no mark and I is only "preferred".
   - **Refusal class.** "Refused before execution" for `last` without seed: document error (exit 2) or pre-entry record, with which locus?
   - **Number of the row.** DEFINITION: at the header Commit. STOPS: "structural publication (fresh allocated ID)". For count 1 the row is number 1 and the index 2, or the reverse.
   - **Node.** No document form or binder names. The model has one fixed name `i`, so a body in two loops cannot read the outer index.
5. INFERENCE: tail position is not stated, but DESIGN's rule on self tail calls excludes counted loops, so it is settled if this loop counts as one. One sentence should say so.
6. SOURCE: retained as open by the author: storage bound of the private row, records, host stops, compiled runs.

## Patches (PROPOSED)
`0411.diff` closes 4, 5 and states 6. `0412.diff` adds one consistent answer to item 4 and to tail position; these are choices for the owner, not findings. Both apply cleanly to the authors' DEFINITION.md.

## NOT RUN
Probe image, Windows, compiled runs, scheduled stops, the author's own check scripts and archives (their passes not used), the corrected A1 table, exact proofs of the conditional bounds, evaluator runs of the new loop (it has none), checks of the nine task prices.
