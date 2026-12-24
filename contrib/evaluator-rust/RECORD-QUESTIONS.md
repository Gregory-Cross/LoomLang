# Questions about the event record

For Gregory. These are the places where the pages left me a choice while I wrote the event record.
The evaluator now writes the whole record of every start, and `compare/record.py` compares it with
the stored ones and with the reference. The second part of the work added question 5, the long lines
in question 4 and the lines of PI in question 3, the third part question 6, and the fourth part
questions 7 and 8.

A *record* is the lines of JSON that an evaluator writes for one start and one observer. A *root* is
the offered value, a literal of the program or a label of `builtin_pool`. E3 is
`compiler/m2/editions/E3/EDITION.md`, PI is `reference/ocaml/PROGRAM-INPUT.md`, and the number is
the line, at commit `8b383d7`. SOURCE: a page says it, or the stored records in
`compiler/m2/editions/E3/tests` show it. INFERENCE: it follows from them. PROPOSED: my suggestion
for the missing sentence.

## 1. What `admitted_input` is (E3 148)

The page has "admitted_input as its translated logical name" and explains neither "translated" nor
"logical name". In edition 2 a logical name denotes a content (line 3 of its page). In edition 3
two names may stand for equal contents (E3 69), so that sentence does not help here.

SOURCE: it is the name that E3-c gives to the admitted value. 340 stored records have a
`start_context`. In 337 of them the member is the label in the pool. In the other 3 the input is
zero, and the member is `["canonical","natural-zero"]`.

PROPOSED: "admitted_input is the name (E3-c) of the value that the offered handle admits."

## 2. When `canonical_zero` is there (E3 130)

The page has "Include canonical_zero only for a zero seeded from the catalogue". It does not say
there whether a zero counts that no root reaches. The answer is in E3 65: "Seed every catalogue
natural".

SOURCE: it counts. 73 stored records have the member, and in 8 of them no root reaches the zero.

PROPOSED: "Include canonical_zero if the pool has a natural zero, also if no root reaches it."

## 3. When `meaning_manifest` is there, and with which definitions (E3 130 and 148)

The page has "meaning_manifest only for a3b-pair" and "head_coverage mapping ruled definitions". It
does not say there whether a program without ruled definitions has the member, or whether a ruled
definition counts that no call reaches. E3 126, for one, looks only at reached definitions. The
answers are in PI 126, "`start_context` always has `meaning_manifest`", and in PI 147, which "gives
each definition by rules its head coverage".

SOURCE: yes to both. All 323 stored records of a3b-pair with a `start_context` have the member.
In 267 of them the program has no ruled definition, and the member is
`{"head_coverage":{},"possible_effects":[]}`. In 8 the member names a ruled definition that no call
reaches.

PROPOSED: "Every start_context of a3b-pair has meaning_manifest. Its head_coverage names every ruled
definition of the program, also one that no call reaches, and is empty if there is none."

## 4. How another evaluator ends an incomplete run (E3 134)

The page has "A tool that can't write the answer ends the run as incomplete". It does not say with
which exit, or whether lines of the record may stand on standard output by then. PI 232 gives the
exits 3, 4 and 5 for the reference alone. The table in the README of the tests (lines 55 to 58) has
only the exits 0 and 2.

The sentence speaks of the answer alone, but a line before it can be too long as well. An add, a sub
or a comparison of two naturals lists each digit that it reads. INFERENCE: a document of less than
8,000,000 bytes has room for a natural of 7,999,000 decimal digits, and the line of an add of this
natural to itself has more than 2,700,000,000 bytes. For a line that can't be stored, the contract
in `descriptor.json` has a fault (entries 50 and 72), and entry 72 calls such a run incomplete too.

My choice for a record of more than 1,073,741,824 bytes: exit 3, a reason on standard error, and
nothing on standard output.

PROPOSED, below that table: "An evaluator that can't finish a record ends with another exit than 0
and 2. What it has written by then counts for nothing."

## 5. Which constants are rooted (E3 65)

A wrong kind gives a none, and the order case of a comparison holds an empty tuple. For the names of
these two constants the page has "Reuse equal rooted constants first". It does not say there what
roots a constant. The answer is in three other places. E3 17 has the paths to check, PI 116 calls
their starts "offered, literal and reserved roots", and entry 34 of the contract in
`descriptor.json` adds "including unused definitions".

SOURCE: these are the roots that count. 14 stored records of the observer ordinary use one of the
constants while the pool has an equal entry. The line has the label of the entry also where only
`builtin_pool` reaches it (10 records) or only a literal of a definition that no call reaches (1).
It has the built-in name where no root reaches the entry (2).

PROPOSED: "An entry of the pool is rooted if the offered value, a literal of any definition, called
or not, or a label of builtin_pool is this entry or contains it."

## 6. Which accesses the projection of a cut has (E3 130)

The page has "The projection's accesses follow the text", and the projection of a run that is cut
has no text. For a stop of the schedule E3 144 adds "no value accesses". No page says it for a cut.

SOURCE: it has none. In all 74 stored records of a cut `private_projection_accesses` is there and is
`[]`, as in all 74 of a stop.

PROPOSED, after the sentence quoted first: "The projection of a cut or a stop has none."

## 7. From where the position of a chosen branch counts (E3 164)

The selection of an `analysis-select` line has `kind "branch" with position, binding and body`. The
page does not say whether this position counts from zero or from one. In the other 19 places where
the stored records have a member `position` it counts from one. Two sentences come near. E3 311 has
"branch_position from zero" for the binding beside it. E3 120 counts "branch position" from zero in
a ground against entry, but adds only that a `rule-selection` line counts in the same way.

SOURCE: it counts from zero. The stored records have 72 lines with a chosen branch. In all of them
`position` is equal to the `branch_position` of the binding, and in 50 it is zero.

PROPOSED: `kind "branch" with position, which is the written position from zero, binding and body`.

## 8. What the refusal of an analysis as an operand has to say (README of the tests, line 64)

The README has "The kind shows in two numbers". The runner knows a third sign: `run.py` (line 244)
looks for the words "analysis as a live primitive operand". The README and E3 do not name them. Only
`docs/start/MESSAGES.md` (line 64) has them, as a message of the reference evaluator. An evaluator
with words of its own passes, but the runner then counts "refusals that don't show their kind".

SOURCE: that happens to this evaluator with the 40 refusals of this kind.

PROPOSED: name these words in that paragraph, or leave such refusals out of the count.

## The guide beside E3

I compared `docs/start/CHECK-A-RECORD.md` with E3 sentence by sentence. SOURCE: they differ in one
place, where E3 holds.

- Line 7 calls E3-d "Pre-entry decision and proposed located records". The title is "Pre-entry
  decision and located records" (E3 87).

Two other places could mislead a reader:

- Line 3 calls the projection "the final report of a completed run". In E3 91 a report is the
  line of a start that is not entered, and line 7 of the guide uses the word in that way too. A
  cut, a failure and a stop of the schedule also have a projection (E3 132), and a reader may not
  call such a run completed. PROPOSED: "A **projection** is the last line of a run and gives its
  result, cut, failure or stop."
- Line 7 sends the reader to E3-a's input rules for the reference evaluator or the compiled
  program (E3 15). An evaluator by somebody else is neither. PROPOSED: name line 53 of the README
  of the tests for it.
