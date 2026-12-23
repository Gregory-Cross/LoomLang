from pathlib import Path
d=Path('q0337/delivery')
page='''# How to read the record of a Loom run

This follows the first-program tutorial. You can read it without installing anything.
One small program takes the natural number 2 and returns a one-field tuple (ordered group of values), ⟨2⟩.
In familiar notation, `f(x) = (x,)`; the actual input file is [tuple.json](tuple.json).
It contains the program, input, two allowances and which action to observe.
Work (W) counts prescribed logical effort; construction (C) counts newly made logical cells.
Neither counts seconds or physical memory. Here we start with [6,2]; every pair below is [W,C].

## 1. Four lines, one run
The full JSON-lines record is [tuple-linked-exact.jsonl](tuple-linked-exact.jsonl), also printed below.
Each line is a separate JSON object; the table is a reading aid, not replacement bytes.
These are real old-evaluator captures translated to the decided name rule for this example (see report).
A new formation, even equal to a previous value, has a new name: value 1, value 2, and so on.
The first formation here is already a distinct value; the old `["formed",1]` becomes the same name with no old equality flag.
The translator here only removes that old flag; it is not a run of the forthcoming evaluator.

| Line | What happens | Paid here | Allowance left | Paid so far |
|---|---|---:|---:|---:|
| 1 | Enter function d, binding input x to 2. | [1,0] | [5,2] | [1,0] |
| 2 | Read x at d.read, obtain the supplied value named two. | [1,0] | [4,2] | [2,0] |
| 3 | Make the tuple at d.pair, referring to two in its sole field. | [4,2] | [0,0] | [6,2] |
| 4 | Report ⟨2⟩; no further charge. | — | [0,0] | [6,2] |

Lines 1–3 are `private-event` objects: evidence about execution. Line 4 is a `public-projection`: what the caller may observe.
A site is a written expression, here d.read or d.pair. `visit:1` means the first reached instance of that site.
An activation is one function invocation; entry occurs before activation 1 begins.
The same start labels and input context repeat on the event lines so evidence can be associated with its run.
`source` identifies the operand or binding; `pending_construction` on line 2 says the tuple is waiting for its field.
`fragments` show stages within one event: Quote (request), PairCheck (can both be afforded?),
FullHold (reserve the pair), Stage (prepare the effect), Commit (payment and effect become part of the run).
The hold is not a second payment. Here the terminal commit and committed prefixes count 1, 2, 3.
The record names the new tuple `["formed",1]`, and its field refers to the supplied name `"two"`, not the numeral 2.
The final line reads the tuple header, slot 1 and natural payload to display the contents, ⟨2⟩.
We bought the linked-exact observation of d.pair at visit 1: its paid debit and balance immediately afterward are included.
The ordinary observation omits those two sample fields ([ordinary record](tuple-ordinary.jsonl)); it is the same result.

## 2. Check some of it yourself
Entry and reading each cost [1,0]. Binary 10 is two digits wide, so the tuple's one field contributes 2.
The edition gives tuple work = sum of field contributions + field count + 1; construction = field count + 1.
Thus `W=2+1+1=4, C=1+1=2`. Subtract [4,2] from [4,2] to get [0,0].
The actual line 3 has `"requested":[4,2]`, `"event_debit":[4,2]`, `"settled":[0,0]`.
Copy the record into a new file, change only line 3's event_debit to [3,2], keeping the rest unchanged.
Pencil: the price is wrong, and subtracting [3,2] would leave [1,0], not the recorded [0,0].
Or run `python check.py tuple-linked-exact.jsonl` and then `python check.py tuple-edited-copy.jsonl` in this folder.
The first exits successfully; the second rejects. The edited copy is intentionally false, not a real run.
Open the [ten-line check](check.py) to see the arithmetic and which fields are compared.
It does NOT check every field, the actual state transitions, or that the source expression meant what you intended.

## 3. Refusal is a useful answer
Give the same program [6,1] instead ([cut.json](cut.json)). The full real [refusal record](cut-linked-exact.jsonl) also has four lines.
Line 1 pays [1,0] and leaves [5,1]. Line 2 pays [1,0] and leaves [4,1].
Line 3 quotes [4,2]. Work is affordable; construction lacks one unit.
Its `phase` is PairCheck, `deficits:[0,1]`, `event_debit:[0,0]`; no Stage or Commit for the tuple.
The final line says `"stop":{"axis":"construction"}`, available [4,1], selected_debit [0,0].
No new tuple, no value returned, and no charge for the refused formation. The two earlier charges remain paid.
This says this attempt lacked allowance to form its result, not that the mathematical answer does not exist.

## 4. What can a record prove?
Even exact arithmetic checks only constrain what a record says. The intended program and its exact input need separate binding.
The result's mathematical meaning depends on what the data represent. A recorded balance does not certify the machine or its software.
A dishonest run can fabricate internally consistent numbers. A full independent checker must justify the sequence from the program and rules.
Agreement of independent implementations helps but is not a proof if they share the same mistake.
This page only checks a tiny portion of one run and refusal.

<details><summary>Every byte of the four translated funded lines (long JSON lines)</summary>

```jsonl
'''+(d/'tuple-linked-exact.jsonl').read_text()+'''```

</details>
'''
(d/'HOW-TO-READ-A-RECORD.md').write_text(page)
print('lines',len(page.splitlines()))
