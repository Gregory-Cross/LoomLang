# B16 admission starts

A context maps resolved binders to sorts. An occurrence is a position in a program. An obligation is a statement situated at an occurrence in a context. A purchase selects one projection of the judgment, either Report or Record. Admission generates obligations and reads supplied evidence. It runs no term, checker or guard.

## Selecting a purchase

Use `run.py run --suite b16 --build BUILD --out CAPTURE`. The fixture names the 32 starts from the cases page. G30 has two variants, so each image handles 33 variants × two tracks × two observers. Each case row carries the installed family/id@edition key, the original physical line number and its SHA-256 without the terminating LF. The edition is the first twelve hexadecimal digits of the cases-page SHA-256. The snapshot commit and the four full page hashes travel separately. The runner passes one purchase to the standalone driver as follows.

```text
evaluator.exe EDITION/B16/START/VARIANT/TRACK OBSERVER admission HEX-DOCUMENT
```

The hex argument holds UTF-8 JSON in the same bounded syntax as the program reader. Track is `paper` or `direct`. Observer is `report` or `record`. An inconsistent purchase key or an unsupported document has a tool diagnostic. Controls may use a fresh start name in the same local document format.

## Required premises

| Document fields | Meaning |
|---|---|
| `edition`, `family`, `start`, `variant`, `track` | Identify this purchase in the fixture. |
| `common` | Names the T1, B0, slice-1, uninterrupted admission-only trial. |
| `sorts`, `signatures`, `index_symbols` | Complete resolved declaration maps. Keys refer to entries. A declaration's theory and position determine its identity. Display names carry no such information. |
| `program_id`, `program`, `context` | The selected term or rule, occurrence table, root and the context's binder entries. A rule derives its own pattern context from the declared parameter positions. A bound body extends its enclosing context by the parameter profile at that position. |
| `membership_tests` | The grid's complete hypothetical applicability premise. A reached unknown gets the scoped statement, target and context of that occurrence. Only the supplied test for s7 can be selected. |
| `store`, `manifest_qualifications` | Ordered pairs of record id and record summary. The separate map identifies exactly which manifests have supplied qualification. An absent qualification contributes no counted evidence. |
| `tuple_mapping` | `supplied` or `absent` for the tuple as input to the literal inquiry. Both variants present the same tuple value and the same receipt. |

Argument references in a dependent sort are zero-based positions among earlier arguments. Argument positions in a purchase are one-based. Lookup uses the given sort declaration or the resolved binder. Literal and index terms stay unevaluated. A tool bound on traversal produces a diagnostic. It supplies no language limit.

A literal receipt's locator names its program, occurrence and sort. Optional value and context fields must match the situated inquiry. A locator can give the sort as a declaration expression or a resolved node. The reader resolves an expression before comparing the sort. It compares terms by structure and bound variables by binding depth and parameter position. Consistent renaming of a binder preserves its identity. Free references, declaration identities, ordered arguments and index values retain their distinctions.

A direct membership receipt names the program, site, context, statement and checked/target sort pair. All term-bearing fields use the same identity comparison, including sorts in a context or statement. The context's base and its set of resolved binder keys must agree. For a positive direct reading the store must supply a qualified completed affirmative `same-run` with method `same` and an origin made or replayed by B0. A summary can be inspected at the right inquiry and still fail qualification.

A visit is one position reached while walking the selected program. The local locator may supply `visit` as a sequence from the root. A positive integer selects the argument at that one-based position. Zero descends from a bound argument to its body. The root has the empty sequence. Without an explicit visit, the program, site and supplied context must pick out one visit. If two argument positions refer to the same literal label, a bare receipt cannot be assigned to either. Two visit-specific receipts can establish the two inquiries separately. The frozen stores have no ambiguous bare locator. [Evidence scope](../../docs/spec/evaluator/EVIDENCE.md)

G30's named `mapping-present` purchase requires `tuple_mapping` to be `supplied`. Its `mapping-absent` purchase requires `absent`. A mismatch produces a tool diagnostic before either observer receives a record. Fresh control labels carry the mapping their document explicitly supplies.

## Reading a capture

The writer emits the full generation inventory, reached dispositions up to the first refusal or missing prerequisite, and the purchased projection. A placement refusal has its own private position. It generates no obligation below the binder. Later formable obligations remain in the Record with `unvisited after stop`. On the paper track a shared sort node supplies the named identity premise. The direct track needs a qualifying receipt. Conditional guard selections name their pending test contract. A refusal carries no guard put in.

The probe checkers are author tools outside the repository, pending their own review.

Each inventory-append step gives the generated ordinal and its full forward visit. A bare receipt rejected for ambiguity also names the first competing ordinal. Its inventory-append carries the visit that made it a competing inquiry, including when settlement never reaches it. An explicit visit mismatch has no competing ordinal.

For each reached store scan, the probe emits one `candidate-lookup` step per candidate in store order. It includes the id, situated inquiry, visit and routing result. Only an applicable summary emits `evidence-inspected`. The original receipt spelling and manifest remain in that summary. No candidate is scanned after the first stop.

Each purchase must end at the recorded step count.

The formulation, emission order and price standing come from the installed B16 pages. [Case inputs](../../docs/spec/evaluator/CASES-ADMISSION.md) · [Admission](../../docs/spec/evaluator/ADMISSION.md) · [Evidence](../../docs/spec/evaluator/EVIDENCE.md)
