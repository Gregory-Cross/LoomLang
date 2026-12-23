# The exact corrections

**PROPOSED.** Made by `corrections.py`, which finds each old text exactly once in the delivery at commit 38edc4eb. *must*: the text is wrong or has two readings. *choice*: the better of two answers, for a decision. Texts of MEMBERS.md are made from `members/table.py` there, so the same change goes into that file. None of the *must* corrections changes a byte of any kept record.

## T1 · MEMBERS.md · must

The value had no meaning. For `non-empty-payload` one reader writes the depth of the pattern, another that of the payload. Start `empty-payload`.

Old:

```text
| `payload_depth` |  | number |  |
| `reason` |
```

New:

```text
| `payload_depth` |  | number | that of the last item of `accesses`; so for `non-empty-payload` it is one more than the depth of the constructor pattern |
| `reason` |
```

## T2 · MEMBERS.md · must

Both analyses "returned" the none; the text said only what a let does. Start `bare-body`.

Old:

```text
A let whose body is bare is bare.
```

New:

```text
A let whose body is bare is bare. So is an analysis whose chosen body is bare, and its `origin` stays that of the inner analysis.
```

## T3 · MEMBERS.md · must

A bare none has no payment of its own, so the old sentence ends nowhere. Start `bare-subject`.

Old:

```text
for a bare none the payment that supplied the subject of its analysis
```

New:

```text
for a bare none the payment that supplied the subject of its analysis; if that subject is itself a bare none, the payment that goes with that one, and so on
```

## T4 · MEMBERS.md · must

"Right after the line of the call" asks for a line that E3-e forbids. Start `ruled-call-stopped`.

Old:

```text
before its body, and also if that call was refused for work.
```

New:

```text
before its body, and also if that call was refused for work. A call that is interrupted has no such line, not even after its Commit.
```

## T5 · EDITION.md · must

"Any stop" takes in a refusal, and there a line comes in between.

Old:

```text
After any stop come the `analysis-subject-cut` lines of the open analyses and the projection.
```

New:

```text
After any stop come the `analysis-subject-cut` lines of the open analyses and the projection. Only the `rule-selection` line of a call refused for work comes before them.
```

## T6 · MEMBERS.md · must

E3-c says it, this page did not. Start `failure-in-a-subject`.

Old:

```text
one `analysis-subject-cut` for each analysis whose subject is still being evaluated, the innermost first.
```

New:

```text
one `analysis-subject-cut` for each analysis whose subject is still being evaluated, the innermost first. A call that no rule matches is no stop: such a run has none of these lines.
```

## T7 · EDITION.md · must

False in two ways. The second time that a definition runs, the visits are 3 and 4 (start `shared-twice`). And a shared child that is an operation gives two values with two names.

Old:

```text
It is then reached and paid twice, with visits 1 and 2, and both operands have the same name.
```

New:

```text
It is then reached and paid twice, and each reach is a visit of its own. Both operands have the same name if the child is a read; a child that forms a value forms two, with two names.
```

## T8 · EDITION.md · must

Without an order between text and pages, AGENTS.md stops the work at each difference.

Old:

```text
Where this text and E3 differ, this text holds for E4.
```

New:

```text
Where this text and E3, or this text and a page of `docs/spec/evaluator/`, differ, this text holds for a4-pair. [pages/CHANGED-SENTENCES.md](pages/CHANGED-SENTENCES.md) lists such sentences of the pages.
```

## T9 · pages/CHANGED-SENTENCES.md · must

Part 5 of the report.

Old:

```text
Whoever edits a page can say so in one line at its top: "For a4-pair read the sentences marked E4; the others belong to the earlier trials."
```

New:

```text
No page is edited: the descriptors of E2 and E3 cite lines of WRONG-KIND, and the digests of these pages are recorded. Every sentence of a page holds for a4-pair too, except where this list gives another one. For every other profile, E1 to E3 included, the page holds as it stands.
```

## T10 · EDITION.md · choice

The emission of a product with a zero factor, part 4 of the report.

Old:

```text
| `add.natural`, `sub.natural`, `mul.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | the same |
```

New:

```text
| `add.natural`, `sub.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | the same |
| `mul.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | operand 1, 0 to min(a,c)−1, `column`; operand 2, 0 to min(b,c)−1, `column`. That is the whole width unless a factor is 0 |
```

## T11 · EDITION.md · choice

Goes with T10.

Old:

```text
and in the rows of `and`, `or`, `xor` c is the construction
```

New:

```text
and in the rows of `mul`, `and`, `or`, `xor` c is the construction
```

## T12 · EDITION.md · must

A whole word at the edge of a range holds digits outside it, so the old sentence forbids what the one before it allows. The example is a zero difference, which stays also with T10.

Old:

```text
It must not take a digit outside the ranges, but it may do without some of them, for example when one factor is zero.
```

New:

```text
Each word that it reads holds a digit of a range of the same pass, and the width and the number that it gives do not depend on digits of that word outside the ranges. It may do without some digits of a range, for example when a difference is 0.
```

## B1 · BUILD-ORDER.md · must

Counted.

Old:

```text
`cases/records/` has 104 whole records
```

New:

```text
`cases/records/` has 112 whole records of 56 starts
```

## B2 · BUILD-ORDER.md · must

The digest of the commit.

Old:

```text
(724fd4f0, on `main`)
```

New:

```text
(724fd4f1, on `main`)
```

## B3 · BUILD-ORDER.md · must

Step 0 contradicts E4-g.

Old:

```text
Then the descriptor with its digest, and the freeze of the text and the starts.
```

New:

```text
Then the descriptor with its digest. Text, descriptor and starts are bound by their digests, but not frozen: E4-g asks for the records of the reference first, so the freeze is a step after 11.
```

## B4 · BUILD-ORDER.md · must

It needs a definition by rules, which an image does not run yet. It belongs to step 10, as `matched-rule`, and `ruled-call-refused` to step 3, for the reference only.

Old:

```text
`let-shared-division`, `unmatched-after-division` |
```

New:

```text
`let-shared-division` |
```

## B5 · BUILD-ORDER.md · must

The named file tests the release.

Old:

```text
a failure of each reservation in turn, as `development/a1_release.py` does it now
```

New:

```text
a failure of each reservation in turn, as `development/a1_form.py`, `a1_kinds.py`, `a1_case.py` and `a1_order.py` do it now
```

