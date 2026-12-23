# Review of 0337, "how to read a record"

**PASS WITH NITS for the content; do not publish it before the decided names are in main.** No number on the page is wrong.
Snapshot: commit 36dd7238a114bece4b2d05a648b9cff2eac8d15a. Corrections: `page-and-check.patch`. First reading: `NEWCOMER-NOTES.md`.

## Is it right?

SOURCE (EDITION.md E3-b, E3-c, E3-e, E3's opening paragraph; my runs):
- Prices entry [1,0], read [1,0], tuple [s+j+1, j+1] = [4,2]; all balances and totals; the refusal with deficit [0,1]; the order
  of the stages; WorkCheck against PairCheck; what linked-exact adds: all right.
- The page's four starts, run on the evaluator with the decided names, give exactly the four shipped records, byte for byte.
  The record quoted in the page has the same bytes too. The four `-old` files equal the output of main's evaluator.
- The names: right under the decided rule. In my own run, making ⟨2⟩ twice gives values 1 and 2 (main's evaluator: 1 and 1).
  Where ⟨2⟩ is also supplied by the document, the made one is still value 1 (main's evaluator: the supplied name).

## What to correct (all in the patch)

1. **Lines 13-18, where a newcomer stops.** Before the first record line they talk of an "old evaluator", a "decided name rule",
   a "translator" and a "forthcoming evaluator", with "(see report)" and no link. Once the names are in main this is also out
   of date: the shipped bytes are then what the evaluator writes. The patch removes it and explains names after the table.
2. **Line 15 is incomplete.** A new value gets a new number also when an equal one was supplied by the document, not only when
   an equal one was formed. The page also shows value 1 next to payment 3 without saying that these are two different counts.
3. **Line 27 is false as written.** Line 4 as a whole is not "what the caller may observe": it also holds
   `private_projection_accesses`. Only its member `projection` is.
4. **Line 52: the exercise checks the wrong file.** The reader is told to edit "a new file", without a name; the command then
   checks `tuple-edited-copy.jsonl`, which is already in the folder. It rejects even if the reader's edit is missing or wrong.
5. **Line 56 says too little about what goes unnoticed.** The check also accepts a record with the result ⟨3⟩, with another name
   for the tuple, or with another debit inside the Commit fragment. It rejects the right refusal record of section 3.
   The patch says so and gives two of these as things to try.
6. **check.py** is silent on success and shows a bare traceback on failure, and accepts everything under `python -O`. The patch
   makes it print one plain line either way and work under `-O`. It is then 15 lines, not ten.
7. Line 3 follows a "first-program tutorial" that is not in main. Line 47 cites "the edition" with no link. Missing: what the
   steps `read` and `pair` are, that a record holds only the labels of its program, and how to make the records.

Not in the patch: the author's HANDOFF calls the page 81 lines long; it has 83. The patch changes two files, so the hashes
in the author's OUTPUT_BINDINGS.json no longer fit them; a corrected delivery needs its own.

## Can we use it, and when?

INFERENCE: publish it with, or after, the change that brings the names into main. Main's evaluator today writes two extra
`"interned":false` members on line 3, and EDITION.md E3-c still says that an equal value keeps its old name. A reader who
compares would find the page wrong. After the change, run the four starts once more on main's evaluator and compare bytes.

PROPOSED: put the page in `docs/reading-a-record/` with check.py, tuple.json, cut.json, tuple-linked-exact.jsonl,
tuple-ordinary.jsonl and cut-linked-exact.jsonl, and link it from the list of pages in README.md. That folder is as deep as
the author's, so the patched page's links work unchanged; I checked all eight in a copy. The author's page links only to
files beside it: those work wherever the files go together, and break if the page is moved alone.
`docs/about/reading-a-record/` would also do, with one more `../` in two links. Leave out the -R0 and -R1 pages, the scripts,
the logs and `tuple-edited-copy.jsonl`.

## What I ran

- 4 starts-with-observer (2 starts, 2 observers) on each of 2 evaluators: 8 of 8 equal to the shipped files. As a control, main's
  evaluator against the new record: differs at line 3, so the comparison can fail.
- 3 programs of my own on both evaluators, for names, plus one with another selection.
- The page's exercise as written: exit 0 and exit 1. Author's check on 13 altered records: 4 rejected, 9 accepted (listed in the
  notes). Under `-O` it accepts the false copy.
- Patch: applies with `patch -p1` and `git apply --check` to the author's branch. Patched page in a copy at the proposed place:
  exercise accepted / rejected with the message the page quotes, also under `-O`. 7 further altered records rejected; the 2 the
  page says go unnoticed are accepted. The commands for making the records, run on the evaluator with the names: 3 of 3 equal.

## NOT RUN

The author's scripts, other than check.py; Windows or PowerShell; other Python versions; a build of the evaluator from the
linked README; the names once in main; a second newcomer on the patched page. The evaluator with the decided names is a scratch
build: strong evidence, not authority. My first reading was not quite blind: AGENTS.md was already in my session.
