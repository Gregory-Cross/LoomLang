# How to read the record of a Loom run

This follows the first-program tutorial. You can read it without installing anything.
One small program takes the natural number 2 and returns a one-field tuple (ordered group of values), ⟨2⟩.
In familiar notation, `f(x) = (x,)`; in the actual [tuple.json](tuple.json) the function is named d.
It contains the program, input, two allowances and which action to observe.
Work (W) counts prescribed logical effort; construction (C) counts newly made logical cells.
Neither counts seconds or physical memory. Here we start with [6,2]; every pair below is [W,C].

## 1. Four lines, one run
The full JSON-lines record is [tuple-linked-exact.jsonl](tuple-linked-exact.jsonl), also printed below.
Each line is a separate JSON object; the table is a reading aid, not replacement bytes.
These are real old-evaluator captures translated to the decided name rule for this example (see report).
A formation is the making of a logical value, not merely reading one.
The new rule names each committed formation value 1, value 2, and so on, even if its contents equal an earlier one.
A read keeps the name it obtained: names identify formation occurrences here, not physical memory addresses.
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
The entry and read have work-only WorkCheck, because their construction charge is zero.
This tuple knows its two prices, so PairCheck tests both at once. Natural Add and Sub first check work
(WorkCheck) because the construction size must still be measured; that is not the case here.
The hold is not a second payment. Here the terminal commit and committed prefixes count 1, 2, 3.
The record names the new tuple `["formed",1]`, and its field refers to the supplied name `"two"`, not the numeral 2.
The final line reads the tuple header, slot 1 and natural payload to display the contents, ⟨2⟩.
The selection in tuple.json is ["d","pair",1]. We choose the linked-exact observer (a view of the record)
to include that event’s paid debit and balance immediately afterward. It adds no separate paid event here.
The ordinary observation omits those two sample fields ([ordinary record](tuple-ordinary.jsonl));
the actual ordinary capture has the same result, three paid events and total [6,2].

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
Run ordinary Python, not `python -O`, which would disable the assertions.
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
{"activation":null,"attempted_debit":[1,0],"balances_before":[6,2],"batch":"record","committed_pair":[1,0],"committed_prefix_after":1,"committed_prefix_before":0,"debit_attempted":true,"deficits":[0,0],"definition":"d","event":"entry","event_debit":[1,0],"fragments":[{"phase":"Quote","requested":[1,0]},{"affordable":true,"phase":"WorkCheck"},{"pair":[1,0],"phase":"FullHold","unreserved":[5,2]},{"activation":1,"bindings":[{"binder":"d.x","bound_by_commit":1,"reference":"two"}],"definition":"d","phase":"Stage"},{"debit":[1,0],"paid_event":{"activation":1,"commit_ordinal":1,"definition":"d","occurrence":"entry","site":"d.entry","visit":1},"phase":"Commit","publication":{"activation":1,"bindings":[{"binder":"d.x","bound_by_commit":1,"reference":"two"}],"definition":"d"}}],"held_account":[],"holds_consumed":[[1,0]],"holds_reached":[[1,0]],"holds_released":[],"initial":[6,2],"kind":"private-event","latest_debit":[1,0],"observer":"linked-exact","occurrence":"entry","outstanding":[0,0],"pending_arguments":[],"phase":"Commit","request_prefix":[],"requested":[1,0],"settled":[5,2],"site":"d.entry","source":{"binder":"d.x","handle":"offer","reference":"two"},"start":"tuple","start_context":{"admission":"demo","admission_map":"map","admitted_input":"two","build":"tutorial","choices":{"option":2,"order":3,"truth":2},"descriptors":{"canonical":"K0","hash":"H0","profile":"a3a-pair"},"entry":"d","export":"b","grant":{"C":2,"W":6},"offered":["offer"],"program":"tuple","schedule":"no-external-interruption","scope":"serial-root","selection":["d","pair",1]},"terminal":{"commit":{"activation":1,"commit_ordinal":1,"definition":"d","occurrence":"entry","site":"d.entry","visit":1}},"trail_prefix":[],"visit":1}
{"activation":1,"attempted_debit":[1,0],"balances_before":[5,2],"batch":"record","committed_pair":[2,0],"committed_prefix_after":2,"committed_prefix_before":1,"debit_attempted":true,"deficits":[0,0],"definition":"d","event":"local","event_debit":[1,0],"fragments":[{"phase":"Quote","requested":[1,0]},{"affordable":true,"phase":"WorkCheck"},{"pair":[1,0],"phase":"FullHold","unreserved":[4,2]},{"phase":"Stage","reference":"two"},{"debit":[1,0],"paid_event":{"activation":1,"commit_ordinal":2,"definition":"d","occurrence":"read","site":"d.read","visit":1},"phase":"Commit","publication":{"reference":"two"}}],"held_account":[],"holds_consumed":[[1,0]],"holds_reached":[[1,0]],"holds_released":[],"initial":[6,2],"kind":"private-event","latest_debit":[1,0],"observer":"linked-exact","occurrence":"read","outstanding":[0,0],"pending_arguments":[],"pending_construction":[{"activation":1,"child":"read","completed":[],"contribution_reads":[],"definition":"d","event":"tuple","occurrence":"pair","position":1,"site":"d.pair"}],"phase":"Commit","request_prefix":[],"requested":[1,0],"settled":[4,2],"site":"d.read","source":{"binder":"d.x","bound_by_commit":1,"reference":"two"},"start":"tuple","start_context":{"admission":"demo","admission_map":"map","admitted_input":"two","build":"tutorial","choices":{"option":2,"order":3,"truth":2},"descriptors":{"canonical":"K0","hash":"H0","profile":"a3a-pair"},"entry":"d","export":"b","grant":{"C":2,"W":6},"offered":["offer"],"program":"tuple","schedule":"no-external-interruption","scope":"serial-root","selection":["d","pair",1]},"terminal":{"commit":{"activation":1,"commit_ordinal":2,"definition":"d","occurrence":"read","site":"d.read","visit":1}},"trail_prefix":[],"visit":1}
{"activation":1,"attempted_debit":[4,2],"balances_before":[4,2],"batch":"record","committed_pair":[6,2],"committed_prefix_after":3,"committed_prefix_before":2,"debit_attempted":true,"deficits":[0,0],"definition":"d","event":"tuple","event_debit":[4,2],"fragments":[{"arity":1,"contribution_reads":[{"access":"argument-contribution","contribution":2,"phase":"OperandObtained","position":1,"reference":"two"}],"phase":"Quote","requested":[4,2]},{"construction_affordable":true,"phase":"PairCheck","work_affordable":true},{"pair":[4,2],"phase":"FullHold","unreserved":[0,0]},{"header":{"arity":1,"kind":"tuple"},"phase":"Stage","reference":["formed",1],"slots":["two"]},{"debit":[4,2],"paid_event":{"activation":1,"commit_ordinal":3,"definition":"d","occurrence":"pair","site":"d.pair","visit":1},"phase":"Commit","publication":{"header":{"arity":1,"kind":"tuple"},"reference":["formed",1],"slots":["two"]}}],"held_account":[],"holds_consumed":[[4,2]],"holds_reached":[[4,2]],"holds_released":[],"initial":[6,2],"kind":"private-event","latest_debit":[4,2],"observer":"linked-exact","occurrence":"pair","outstanding":[0,0],"pending_arguments":[],"phase":"Commit","request_prefix":[],"requested":[4,2],"settled":[0,0],"site":"d.pair","source":{"operands":[{"paid_event":{"activation":1,"commit_ordinal":2,"definition":"d","occurrence":"read","site":"d.read","visit":1},"position":1,"reference":"two","site":{"definition":"d","occurrence":"read","site":"d.read"}}]},"start":"tuple","start_context":{"admission":"demo","admission_map":"map","admitted_input":"two","build":"tutorial","choices":{"option":2,"order":3,"truth":2},"descriptors":{"canonical":"K0","hash":"H0","profile":"a3a-pair"},"entry":"d","export":"b","grant":{"C":2,"W":6},"offered":["offer"],"program":"tuple","schedule":"no-external-interruption","scope":"serial-root","selection":["d","pair",1]},"terminal":{"commit":{"activation":1,"commit_ordinal":3,"definition":"d","occurrence":"pair","site":"d.pair","visit":1}},"trail_prefix":[],"visit":1}
{"batch":"record","kind":"public-projection","observer":"linked-exact","private_projection_accesses":[{"access":"construction-header","observer":"linked-exact","phase":"Projection","reference":["formed",1]},{"access":"construction-slot","observer":"linked-exact","obtained_reference":"two","phase":"Projection","position":1,"reference":["formed",1]},{"access":"natural-payload","observer":"linked-exact","phase":"Projection","reference":"two"}],"projection":{"available":[0,0],"later_readable_state":{},"public_actions":[],"result":"⟨2⟩","selected_debit":[4,2]},"start":"tuple"}
```

</details>
