# Questions about the event record

For Gregory. These are the places where the pages left me a choice while I wrote the first part of
the event record. That part is the report of a start that is not entered, and the record of a run
that has only the events entry, local and literal and returns. `compare/record.py` compares it with
the stored records and with the reference.

A *record* is the lines of JSON that an evaluator writes for one start and one observer. A *root* is
the offered value, a literal of the program or a label of `builtin_pool`. E3 is
`compiler/m2/editions/E3/EDITION.md`, PI is `reference/ocaml/PROGRAM-INPUT.md`, and the number is
the line, at commit `8b383d7`. SOURCE: a page says it, or the stored records in
`compiler/m2/editions/E3/tests` show it. PROPOSED: my suggestion for the missing sentence.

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
does not say whether a program without ruled definitions has the member, or whether a ruled
definition counts that no call reaches. E3 126, for one, looks only at reached definitions.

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

My choice, also for a start that needs an event which this evaluator can't write yet: exit 3, a
reason on standard error, and nothing on standard output.

PROPOSED, below that table: "An evaluator that can't finish a record ends with another exit than 0
and 2. What it has written by then counts for nothing."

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
