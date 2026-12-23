# 0295 · Review: the descriptor of edition 3 against its pages

**Proposed verdict: PASS WITH NITS.** Reviewed at 724fd4f; the author worked at 7bae139e. EDITION.md and descriptor.json are the
same bytes in both. No row, price, name, order, cause, stop word or population of the descriptor disagrees with EDITION.md or with
the evaluator. The author's list has three real items (1, 2 and 4 below). The rest are places where the descriptor is silent and EDITION.md speaks.

**Use it for:** the statement that rows, prices, rules, forms and populations agree; the three items; the list of duplicates.
**Don't use it for:** "hold the freeze pending schema authority" (JOINED, last line). None of the missing schemas is missing from
EDITION.md. **Correct first:** split JOINED 2 and 3 into "descriptor silent, page settles it" and "nothing settles it".

E.. = compiler/m2/editions/E3/EDITION.md, PI = reference/ocaml/PROGRAM-INPUT.md today, D = descriptor.json (JSON pointer).

## In order of urgency

### Settle before edition 3 is frozen (all six need only page text; D and its digest stay)

1. **PI contradicts the edition on a failed call. Real disagreement, in PI.** SOURCE PI 230 (line 221 at the author's base): "Only a
   returned result permits value traversal." SOURCE E116: "Render a top-level natural or natural failure argument as a JSON number",
   "marking each access for a failure argument with its one-based failure_argument"; D `/projection/content` "JSON number for a
   natural result or natural failure argument ... one-based failure_argument on each associated access"; D `/contract/88` "project
   full content with only the failure outcome". SOURCE run: mixed/Fail.json ends with `"failure":{"held":[],"payload":{"arguments":[0]
   ,"definition":"f"}}` and one natural-payload access with `failure_argument` 1. Four more argument lists (compound, repeated,
   shared) under both observers: every position in order, 13+7+1+5 reads for the first list. So D and E116 are right and PI is
   too wide. The author's way out (PI speaks of a3a-pair only) fell away with 9485e68: PI 126 now has a3b-pair in the same page.
   PROPOSED, PI 230: "Only a returned result or the arguments of an uncaught failure permit value traversal."
2. **The line numbers PI, REF and CMP have no stated file. Real gap; the hash itself is right.** SOURCE D `/sources/PI/sha256`
   604b0a83.. is PROGRAM-INPUT.md, `/sources/REF` 642b548f.. is program.ml, `/sources/CMP` cdcdca6d.. is a1_compare.py, all as
   committed at dee02ea. "PI 15", "PI 19–31", "PI 53" (E11, E15), "REF 74", "REF 5221–46", "REF 3812–3816" (E110, E116, E124)
   and "CMP 262–284" (E128) hit the named text there and blank or other lines today. E2/EDITION.md 5 has such a sentence, E3 has
   none. The author could not see this (the old files were not among the inputs) and said so.
   PROPOSED, append to E7: "PI, REF and CMP numbers are lines of the files with the SHA-256 in descriptor.sources (commit dee02ea).
   Where today's PROGRAM-INPUT.md states an E3 rule otherwise, this edition prevails."
   Don't "rebind" `/sources/PI` to today's hash, as JOINED 1 offers: it changes the digest and makes every PI number wrong.
3. **`/standing` "PROPOSED, no freeze" and `/revision` "draft" become false at the freeze. Real; not in the author's list.** Changing
   them changes the digest. PROPOSED, E9: "The members standing and revision record the state when the file was written; the
   freeze is recorded outside it." (E2's descriptor also kept its "PROPOSED for review".) OWNER: this, or new bytes.
4. **`/contract/114` "With provisional D=64" would be frozen. Real gap, seen by the author, ranked too low.** SOURCE a1_emit.py:24
   `DEPTH = 64`, a1_bundle.py:35 "An assumption, so provisional". EDITION.md names no D and the evaluator has no such stop (derived/DC-ordinary.json: 128 calls, result 0); E71
   imports B09–12, so the line counts. PROPOSED, append to E71: "D is a limit of an image, set by its build. Edition 3 fixes no value."
5. **The text form of a compound stands only in old code. Real gap, not in the author's list.** E116 says "following REF 5221–46"; no
   E3 page or PI says that fields are parted by a comma without a space. It decides result bytes: `⟨7,7⟩`. PROPOSED, E116 after
   "Render tuples and cases as full text": "⟨v,w⟩ with commas and no spaces, and name.j(content)".
6. **E11 calls the starts "M2-offer-1 documents, as in mixed/MixA.json". Wording, not in the author's list.** The starts have no
   `format`; the evaluator refuses one that has (run: "unknown member format"); the image offer adds format, subject and
   observer and drops program (a1_emit.py:145-150). D `/offer/format` is right for the offer. PROPOSED, E11: "One start document per
   file". In the same line "No corresponding new reference limit" no longer shows that PI 10 has 8,000,000 for `program-stdin`.

### Can wait

7. D `/row_sources`: seven DESIGN.md numbers (1900, 1958, 1962, 1963, 1965, 1966, 1967) fit DESIGN.md at dee02ea, not the file at
   the commit that added D or today's; no DESIGN hash is in `/sources`. The other 79 locations have unmoved text. `S3R3`
   holds only two number lists for 25 rows, so it doesn't point per row. Evidence only. Repair at the next change of D.
8. Nine of the twelve `/sources` (C837, D695, E2R2, LINE69, M18, PLAN, S2, S3R2, S3R3) are not in this repository; the text of S3 R3
   is here only as `/contract`. It cites errata (7, 11, 15, 16, 17, 22) that are not here. NOT CHECKED: the copy against S3 R3.
9. Exit numbers of an image for delivery, storage and internal faults (PI 232 gives 3, 4, 5 for the evaluator; E11 gives an image
   3 and 2 at intake only), and the member list of a receipt (E116 names the contents). Tools, not results.
10. One rule in several places (rows, prerequisites, profiles, populations, S, compare, schedule). Equal today by script (pages.py).

### None: settled, with the place

| Claim (JOINED / OWN / BLIND) | Ruling |
|---|---|
| Framing at 8,000,000 bytes; `/offer/limits/bytes` alone not enough (2a, OWN 5) | E11 settles, also E2/EDITION.md 32 and 73 |
| Closed grammar, depth 64, repeated member, names, marks (2b, OWN 6) | E11, E13, E15, PI 15 of the pinned file. Runs agree (depth NOT RUN) |
| Counting of grounds, zero cases, repeated variable, dangling handle (2c, OWN 7) | E102–106. Runs agree |
| Live sites for B14 (2d, OWN 8) | E112. Runs: behind the first head of variables runs, before it exit 2, with no work exit 2, one ground goes first |
| Producer of an argument, tickets (2e, OWN 9) | E65, `/contract/76`, `/contract/78` |
| `/work_short` too short (2g) | E53 and `/S`. 648 runs of width sets agree |
| Loci are not wire values; "occurrence + branch" (3a, OWN 11) | E77–98: 21 causes in both. 26 reports byte for byte |
| Canonical bytes, escapes (3b, OWN 12) | E110. Wording: no string of a start can hold a quote or backslash |
| FullHold, construction_affordable, builtin_none (3c, OWN 13) | E118. Runs agree |
| Stop record, start_context, projection keys (3d, 3e, OWN 14, 15) | E116, E120–126. 12 stops equal in stop member, keys, release, last line |
| Suffix n+1 against n+2; "reader iff reading" (3f, OWN 16) | E128 and `/projection/reader` false. No disagreement |
| GET 44, CASE 77, COMPARE 19 against E3 (4, OWN 3) | Older or wider pages; E49 and E51 are the special rule |
| Table heads as contract members (BLIND 4) | Wording |

The tables by class. Reader 1's 917 rows that are not SAME: 620 in `/row_sources`, 23 in `/sources`, 65 `/contract`, 112
`/populations`, 79 rows and prerequisites of profiles, 18 others. Class ruling: the first two are items 2, 7, 8; the rest are equal
by script or summaries of a page. The reverse table's NONE and PARTIAL rows are all of one class: EDITION.md says it, D doesn't.
E9 binds both files, so that is no gap.

## My own comparison

- pages.py: 25 rows (class, price strings, rule text), both form and row sets, 21 causes with loci, stages, choices, bounds, compare,
  30 and 82 starts: 0 differences. Ten changed members were all found. D is canonical and has the digest in E9.
- `/contract` is a copy of S3 R3, not of EDITION.md: one sentence is word for word in both, seven are near copies with equal
  meaning (pages.log). The rule texts of `/rows` are the copied text, and equal E23–47 exactly.
- runs.py: 3,998 checks, 0 misses. The expected price is computed from D's own strings, for exact funding, work short by one and
  construction short by one, over 19 values (zero, widths at a power of two, tuples, cases, nested cases) in every binary place;
  also the three walk bounds at 100,000 and one past, stops, names, failures. Five changed price strings gave 10 to 57 misses, two
  evaluators with a planted fault 6 and 1.
- **Who reads D?** The evaluator never does. The compiler reads its bytes only: a1_emit.py:88-94 wants its digest in checks.json and
  EDITION.md and writes it to the manifest. No tool reads a member. E9's "Reject an absent, extra or changed row" is done by the digest alone.

## If the descriptor changes

e72c0d21.. stands 23 times: EDITION.md 9 (1), checks.json (1), byte-cases.json (1), SST-map.json (20). Scratch run: `/revision` changed
alone, the compiler stops with "E3 pin"; with the first two files updated it compiles, and the C text and the offers of MixA and
ZeroNew are byte for byte as before; only the manifests differ. No Python or OCaml file holds the number, none holds the hashes of those four files. Any
manifest, receipt or package outside the repository that binds the digest goes stale: NOT CHECKED. INFERENCE: with page-only repairs nothing is recaptured.

## Pages between 7bae139e and 724fd4f

Only PI and the evaluator's README changed among the pages. PI 126 and 128 bring a3b-pair and rules, 147 the manifest. They agree
with E67, E69, E126. The change makes item 1 sharper and settles nothing else.

## Not run, not checked

compiler/check_pins.py (stops on Linux: "unexpected scanner tool entry for gcc.exe"). Compiled images. Depth 64/65. Image framing, storage
and delivery faults. Private sources of item 8. The author's 65,536-pair arithmetic was read, not repeated. SST-map's conversions.

## New idea

PROPOSED: let compiler/check_pins.py call the structural part of pages.py. Then the copies of item 10 can't part unseen.
