# E4 · The members of every line

This file belongs to [E4](EDITION.md), which says which of its bytes count and what standing it has. It gives every member of every line that a run of a4-pair writes, and stands in place of E3-h and of the paragraph "Members of the lines between the events" in E3-e. E4-a to E4-e are sections of EDITION.md, E3-a to E3-h those of edition 3's page. A *member* is one name with its value in an object of the record. An object has exactly the members listed for it, and a member is there on every path unless the column "When" limits it.

**How to write a line.** Sort the members of every object by the bytes of their names, so capital letters come first, then `_`, then small letters. The tables show this order. No space outside a text, no byte-order mark, one line feed after each line. A number is written in decimal without leading zeros, however long it is. In a text only `"` and `\` get a backslash. A list keeps its order.

**Forms.** *number*: a natural number. *pair*: the list of two numbers [work, construction]. *text*: a JSON text. *truth*: `true` or `false`. *reference*: a name of E4-c, which is a pool label (a text), `["canonical","natural-zero"]`, `["formed",k]`, `["builtin","empty-tuple"]` or `["builtin","none"]`. *map*: an object whose member names are not fixed here. *requested* and *deficits*: a pair in which one or both numbers can be `null`.

`binary_digits` is a text of the digits 0 and 1 with **the highest first**. Write exactly as many digits as the width of the number, so zero is `"0"`. This holds for each of the two numbers of a division too. (In a start, `["natural",w,s]` has the lowest first, E4-a.)

W and C are what is left when the event is reached (`balances_before`), w and c its price. x and y are the operands, a and b their widths. For `get`, i is the index and j the arity of the tuple. For `length`, j is the arity. The other letters are those of E4-b.

**The lines of a run, in order.** One `private-event` for each event reached. Between them the `private-structure` lines: `analysis-enter` before the subject; `analysis-select` after it and before the chosen body; `let-extension` after the initializer and before the body; `rule-selection` right after the line of the call of a definition with rules, before its body, and also if that call was refused for work. A call that is interrupted, by the schedule or by a stop of the build, has no such line, not even after its Commit. When an event is refused or interrupted, one `analysis-subject-cut` for each analysis entered but not yet selected, innermost first. An analysis whose subject was supplied by the very Commit at which the run is stopped is one of them. A call that no rule matches is no stop: such a run has none of these lines. Last the `public-projection`. Each observer gets a run and a record of its own.

<a id="t-private-event"></a>

## Line `private-event`

One line for each reached event. An event *commits*, is *refused* by a check (E4-b), or is *stopped* by the schedule of the start or by one of two limits of the build (E4-e). Stopped after its Commit, it has both.

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number or `null` | the number of the running activation. The entry has 1, each call takes the next number when it commits. `null` in the entry's own line |
| `attempted_debit` |  | pair or `null` | the pair paid, if the event commits; else `null` |
| `balances_before` |  | pair | what is left of the grant when the event is reached, after its operands |
| `batch` |  | text | of the document |
| `committed_pair` |  | pair | sum of all debits, with this one if the event commits |
| `committed_prefix_after` |  | number | number of commits, with this one if the event commits |
| `committed_prefix_before` |  | number | number of commits before the event |
| `debit_attempted` |  | truth | true if the event commits |
| `deficits` |  | deficits or `null` | for a refused event see E4-b. `[0,0]` if the event commits, also at a stop at `hold`. `null` at a stop before the quote |
| `definition` |  | text | of the site |
| `event` |  | text | `entry`, `literal`, `local`, `call`, `tuple`, `case`, `length`, `get`, or the name of the operation of `prim`: `add`, `sub`, `compare`, `mul`, `divmod`, `shl`, `shr`, `and`, `or`, `xor` |
| `event_debit` |  | pair | the pair paid, `[0,0]` if the event does not commit |
| `fragments` |  | list of [Quote](#t-fragment-quote), [checks](#t-fragment-check), [size](#t-fragment-size), [commit](#t-fragment-commit), [Stage](#t-stage) | the phases reached, in order; `[]` at a stop before the quote. See the tables of the phases |
| `held_account` |  | `[]` |  |
| `holds_consumed` |  | list of pair | the pair paid, as the only item; `[]` if the event does not commit |
| `holds_reached` |  | list of pair | `[w,0]` if WorkHold was reached, then `[w,c]` if FullHold was reached |
| `holds_released` |  | list of pair | the pair of the Release phase, if there is one |
| `initial` |  | pair | the grant |
| `kind` |  | `"private-event"` |  |
| `latest_debit` |  | pair | the pair paid, if the event commits; else the debit of the last commit before; `[0,0]` if there is none |
| `observer` |  | text | `ordinary` or `linked-exact` |
| `occurrence` |  | text | of the site; `entry` for the entry, whose `site` is then the entry definition, a dot and `entry` |
| `outstanding` |  | pair | `[0,0]`: at the end of the event nothing is held |
| `pending_arguments` |  | list of [pending-argument](#t-pending-argument) | the calls whose arguments are being evaluated, the outermost first. The event itself is never among them, not even when it is stopped before its quote. A call leaves the list when its own event is reached, so it is not there while its body runs. But what was pending around the call stays there. The same order and the same rules hold for `pending_construction` and `pending_primitives`. An open analysis or let has no item in any of the lists |
| `pending_construction` | there is at least one | list of [pending-construction](#t-pending-construction) | the tuples and cases whose children are being evaluated |
| `pending_loops` | the run stops before the quote | `[]` |  |
| `pending_primitives` | there is at least one, or the run stops before the quote | list of [pending-primitive](#t-pending-primitive) | the operations, `length` and `get` whose operands are being evaluated |
| `phase` |  | text | `Commit` if the event commits, also if the run is stopped after it. Else the check that refused, `WorkCheck`, `PairCheck` or `ConstructionCheck`, or `HostStop` |
| `primitive` | the event is one of the ten operations of `prim`, and the run does not stop before the quote | [primitive](#t-primitive) | not for `length` and `get` |
| `request_prefix` |  | `[]` |  |
| `requested` |  | requested or `null` | `[w,c]`, also if the event is refused for construction or stopped at `hold`. On a refused WorkCheck of a sized row: `[w,s]` if S has the single number s, else `[w,null]`. `[null,null]` on a certified stop. `null` at a stop before the quote |
| `settled` |  | pair | what is left after the event and after every release |
| `site` |  | text | definition, a dot, occurrence |
| `source` |  | [source](#t-source) | where the event takes its values from |
| `start` |  | text | of the document |
| `start_context` |  | [start_context](#t-start_context) | the same in every line that has it |
| `terminal` |  | [terminal](#t-terminal) | how the event ended |
| `trail_prefix` |  | `[]` |  |
| `visit` |  | number | how often this site has been reached in the run, this time included |

<a id="t-start_context"></a>

### `start_context`

The eight members of the document's `context`, and beside them eight more: `admitted_input`, `canonical_zero`, `choices`, `entry`, `grant`, `meaning_manifest`, `offered`, `selection`. Without a zero in the pool `canonical_zero` is left out.

| Member | When | Form | Value |
|---|---|---|---|
| `admission` |  | text | of the context |
| `admission_map` |  | text | of the context |
| `admitted_input` |  | reference | the name of the offered value |
| `build` |  | text | of the context |
| `canonical_zero` | the pool has the number zero, used or not | `["canonical","natural-zero"]` | `["canonical","natural-zero"]` |
| `choices` |  | map | the count of every choice: those declared and `option` 2, `order` 3, `truth` 2 |
| `descriptors` |  | map | of the context: `canonical`, `hash`, `profile` |
| `entry` |  | text | the entry definition |
| `export` |  | text | of the context |
| `grant` |  | map | the grant object of the document |
| `meaning_manifest` |  | [meaning_manifest](#t-meaning_manifest) |  |
| `offered` |  | list of text | of the document |
| `program` |  | text | of the context, the program's name |
| `schedule` |  | map or text | of the context |
| `scope` |  | text | of the context |
| `selection` |  | list | of the document, under both observers |

<a id="t-meaning_manifest"></a>

### `meaning_manifest`

| Member | When | Form | Value |
|---|---|---|---|
| `head_coverage` |  | map | for each definition with rules: `"all-variable-head"` if some head has only variables, else `"coverage-unestablished"`. A head without patterns, which a definition without parameters has, counts as one that has only variables. `{}` if no definition has rules |
| `possible_effects` |  | list of text | `["unmatched-call"]` if any coverage is unestablished, else `[]` |

<a id="t-source"></a>

### `source`, by the event

**entry**

| Member | When | Form | Value |
|---|---|---|---|
| `binder` |  | text | definition, a dot, the parameter |
| `handle` |  | text | the offered handle |
| `reference` |  | reference | the offered value |

**literal**

| Member | When | Form | Value |
|---|---|---|---|
| `literal` |  | text | the pool label as written |
| `reference` |  | reference | the value's name. They differ for the number zero |

**local, of a parameter**

| Member | When | Form | Value |
|---|---|---|---|
| `binder` |  | text | definition, a dot, the parameter |
| `bound_by_commit` |  | number | ordinal of the commit of the entry or of the call |
| `reference` |  | reference |  |

**local, of a let**

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number | the running one |
| `binder` |  | text | the site of the let |
| `bound_at_prefix` |  | number | commits when the let was extended |
| `initializer_origin` | the initializer is a bare none | [origin](#t-origin) |  |
| `initializer_paid_event` | the initializer is no bare none | [paid_event](#t-paid_event) | the payment that supplied it |
| `let_site` |  | [place](#t-place) |  |
| `reference` |  | reference |  |

**local, of a branch**

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number | the running one |
| `analysis_site` |  | [place](#t-place) |  |
| `analysis_visit` |  | number |  |
| `binder` |  | text | site of the analysis, `.b`, position of the branch from 0 |
| `bound_at_prefix` |  | number | commits when the branch was chosen |
| `branch_position` |  | number | from 0 |
| `reference` |  | reference | the payload |
| `subject_origin` |  | [supplier](#t-supplier) |  |
| `subject_reference` |  | reference |  |

**local, of a rule**

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number | the callee's, also in `substitution` and `discarded_bindings` |
| `argument_origin` | the argument is a bare none, also if the variable stands for a value inside it, at any depth | [origin](#t-origin) |  |
| `argument_paid_event` |  | [paid_event](#t-paid_event) | for a bare none as in `prepayment` |
| `argument_reference` |  | reference |  |
| `binder` |  | text | definition, `.r`, rule from 0, a dot, the variable |
| `bound_at_prefix` |  | number | commits when the rule was tried, the call's included |
| `parameter_position` |  | number | from 1 |
| `payload_depth` |  | number | from 0 |
| `reference` |  | reference |  |
| `rule` |  | number | from 0 |

**call**

| Member | When | Form | Value |
|---|---|---|---|
| `child_sites` |  | list of text | the occurrences of the written arguments, without the definition |
| `formals` |  | list of text | the callee's parameters, each as a binder; also for a definition with rules |
| `target` |  | text | the callee |

**case**

| Member | When | Form | Value |
|---|---|---|---|
| `alternative` |  | number | the written number |
| `choice` |  | text |  |
| `count` |  | number |  |
| `operands` |  | list of [operand](#t-operand) | the payload |

**tuple, length, get and the ten operations of `prim`**

| Member | When | Form | Value |
|---|---|---|---|
| `operands` |  | list of [operand](#t-operand) | the obtained children in written order; `[]` for an empty tuple. Also there if the event is refused or interrupted |

<a id="t-place"></a>

### A place: `site` inside an operand, `let_site`, `subject_site`, `analysis_site`, `body`

| Member | When | Form | Value |
|---|---|---|---|
| `definition` |  | text |  |
| `occurrence` |  | text |  |
| `site` |  | text | definition, a dot, occurrence |

<a id="t-paid_event"></a>

### `paid_event`: a payment

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number | the activation in which the event ran. For the entry 1 |
| `commit_ordinal` |  | number | from 1 |
| `definition` |  | text |  |
| `occurrence` |  | text |  |
| `site` |  | text |  |
| `visit` |  | number |  |

<a id="t-origin"></a>

### `origin`: the analysis that returned a bare none

*Bare none*: the none that an analysis returns when its subject is no case of its choice. A let whose body is bare is bare. So is an analysis whose chosen body is bare, and its `origin` stays that of the inner analysis. A call pays, so its result never is, and neither is a value read through a local.

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number |  |
| `definition` |  | text |  |
| `occurrence` |  | text |  |
| `origin` |  | `"Q-CaseNone"` |  |
| `site` |  | text |  |
| `visit` |  | number |  |

<a id="t-supplier"></a>

### `subject_origin`

The members of `origin` if the subject is a bare none, else those of `paid_event`.

<a id="t-operand"></a>

### An item of `operands`, of `completed` in `pending_construction` and `pending_primitives`

Which payment supplied a value: its own event for a read or an operation; the call's own Commit for a call; the body's for a let; the chosen body's for an analysis.

| Member | When | Form | Value |
|---|---|---|---|
| `origin` | the value is a bare none | [origin](#t-origin) |  |
| `paid_event` | the value is no bare none | [paid_event](#t-paid_event) | the payment that supplied the value |
| `position` |  | number | from 1 |
| `reference` |  | reference |  |
| `site` |  | [place](#t-place) | the written child |

<a id="t-argument"></a>

### An item of `prepayment`, `ready_arguments`, and of `completed` in `pending_arguments`

`completed` of `pending_arguments` follows the rule of an operand: a bare none has `origin` alone there. In `prepayment` and `ready_arguments` it has both.

| Member | When | Form | Value |
|---|---|---|---|
| `origin` | the value is a bare none | [origin](#t-origin) |  |
| `paid_event` | always in `prepayment` and `ready_arguments`; in `completed` only if the value is no bare none | [paid_event](#t-paid_event) | for a bare none the payment that supplied the subject of its analysis; if that subject is itself a bare none, the payment that goes with that one, and so on |
| `position` |  | number | from 1 |
| `reference` |  | reference |  |

<a id="t-pending-argument"></a>

### An item of `pending_arguments`

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number | in which the call is written |
| `child` |  | text | the occurrence of the written child being evaluated, also while an event inside it runs |
| `completed` |  | list of [argument](#t-argument) | the children already obtained |
| `definition` |  | text |  |
| `occurrence` |  | text |  |
| `position` |  | number | of the child, from 1 |
| `site` |  | text |  |
| `target` |  | text | the callee |

<a id="t-pending-primitive"></a>

### An item of `pending_primitives`

If one site is written in both places of a `prim`, `child` is the same for both and `position` tells them apart.

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number |  |
| `child` |  | text | the occurrence of the written child being evaluated, also while an event inside it runs |
| `completed` |  | list of [operand](#t-operand) |  |
| `definition` |  | text |  |
| `event` |  | text | name of the operation, `length` or `get` |
| `occurrence` |  | text |  |
| `position` |  | number | of the child, from 1 |
| `site` |  | text |  |

<a id="t-pending-construction"></a>

### An item of `pending_construction`

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number |  |
| `child` |  | text | the occurrence of the written child being evaluated, also while an event inside it runs |
| `completed` |  | list of [operand](#t-operand) |  |
| `contribution_reads` |  | list of [contribution](#t-contribution) | one for each completed child |
| `definition` |  | text |  |
| `event` |  | text | `tuple` or `case` |
| `occurrence` |  | text |  |
| `position` |  | number |  |
| `site` |  | text |  |

<a id="t-contribution"></a>

### An item of `contribution_reads`

| Member | When | Form | Value |
|---|---|---|---|
| `access` |  | `"argument-contribution"` |  |
| `contribution` |  | number | h of the value |
| `phase` |  | `"OperandObtained"` |  |
| `position` |  | number | from 1 |
| `reference` |  | reference |  |

<a id="t-fragment-quote"></a>

### Phase `Quote`, by the row

**top.entry, literal.read, local.read**

| Member | When | Form | Value |
|---|---|---|---|
| `phase` |  | `"Quote"` |  |
| `requested` |  | requested | `[1,0]` |

**call.ordinary**

| Member | When | Form | Value |
|---|---|---|---|
| `phase` |  | `"Quote"` |  |
| `prepayment` |  | list of [argument](#t-argument) | the arguments |
| `requested` |  | requested | `[1,0]` |

**tuple.form, case.form**

| Member | When | Form | Value |
|---|---|---|---|
| `arity` |  | number | number of children, 1 for a case |
| `contribution_reads` |  | list of [contribution](#t-contribution) |  |
| `phase` |  | `"Quote"` |  |
| `requested` |  | requested | `[w,c]` |

**length, all rows; get, all rows**

| Member | When | Form | Value |
|---|---|---|---|
| `operand_headers` |  | list of [operand_header](#t-operand_header) |  |
| `phase` |  | `"Quote"` |  |
| `requested` |  | requested | `[w,c]` |

**add.natural**

| Member | When | Form | Value |
|---|---|---|---|
| `natural_add_price` |  | [old_price](#t-old_price) |  |
| `operand_headers` |  | list of [operand_header](#t-operand_header) |  |
| `phase` |  | `"Quote"` |  |
| `requested` |  | requested | `[w,null]` |

**sub.natural**

| Member | When | Form | Value |
|---|---|---|---|
| `natural_sub_price` |  | [old_price](#t-old_price) |  |
| `operand_headers` |  | list of [operand_header](#t-operand_header) |  |
| `phase` |  | `"Quote"` |  |
| `requested` |  | requested | `[w,null]` |

**add.wrong-kind**

| Member | When | Form | Value |
|---|---|---|---|
| `operand_headers` |  | list of [operand_header](#t-operand_header) |  |
| `phase` |  | `"Quote"` |  |
| `requested` |  | requested | `[w,0]` |
| `wrong_kind_add_price` |  | [wrong_price](#t-wrong_price) | route `wrong-kind` |

**sub.wrong-kind**

| Member | When | Form | Value |
|---|---|---|---|
| `operand_headers` |  | list of [operand_header](#t-operand_header) |  |
| `phase` |  | `"Quote"` |  |
| `requested` |  | requested | `[w,0]` |
| `wrong_kind_sub_price` |  | [wrong_price](#t-wrong_price) | route `wrong-kind` |

**compare, all rows**

| Member | When | Form | Value |
|---|---|---|---|
| `b8_price` |  | [compare_price](#t-compare_price) or [wrong_price](#t-wrong_price) | the latter with route `wrong-kind` |
| `operand_headers` |  | list of [operand_header](#t-operand_header) |  |
| `phase` |  | `"Quote"` |  |
| `requested` |  | requested | `[w,2]`, or `[w,0]` for a wrong kind |

**the seven operations, all rows**

| Member | When | Form | Value |
|---|---|---|---|
| `e4_price` |  | [e4_price](#t-e4_price) or [wrong_price](#t-wrong_price) | the latter for the `.wrong-kind` rows, with route the row's name |
| `header_size` | the row is `shr.natural` far, b > bits(a) | [header_size](#t-header_size) |  |
| `operand_headers` |  | list of [operand_header](#t-operand_header) |  |
| `phase` |  | `"Quote"` |  |
| `requested` |  | requested | `[w,null]` for a sized row, also if S has one number and also for `shr.natural` far. `[w,c]` for `divmod.zero`, `divmod.short` and `shl.zero`, `[w,0]` for a wrong kind, `[null,null]` for a certified stop |

The phases of a row and their order are in E4-b.

<a id="t-operand_header"></a>

### An item of `operand_headers`

One for each operand, in order.

| Member | When | Form | Value |
|---|---|---|---|
| `access` |  | `"operand-header"` |  |
| `arity` | the event is `length` and the operand a tuple | number |  |
| `contribution` |  | number | h: the width of a number, else 1 |
| `kind` |  | text | `natural`, `tuple` or `case` |
| `phase` |  | `"Quote"` |  |
| `position` |  | number | from 1 |
| `reference` |  | reference |  |
| `width` | the operand is a number | number |  |

<a id="t-e4_price"></a>

### `e4_price` of a natural row

The letters are those of table E4-b.

| Member | When | Form | Value |
|---|---|---|---|
| `K` | `divmod.short`, `divmod.funded` | number | max(1, a−b+1) |
| `R` | all but a certified stop | number |  |
| `T` | all but a certified stop | number |  |
| `a` |  | number | width of the left operand |
| `alpha` |  | number | a+b |
| `b` |  | number | width of the right operand |
| `divisor_classification` | the operation is `divmod` | [divisor_classification](#t-divisor_classification) |  |
| `gamma` | all but a certified stop | number | γ |
| `p` | all but a certified stop, also `divmod.zero` | number | of the row; the shifts have their own |
| `route` |  | text | the row's name alone. Both right shifts say `shr.natural`, without `near` or `far`. Use that same name in `price_row` and in the route of a committed natural right shift |

<a id="t-divisor_classification"></a>

### `divisor_classification`

| Member | When | Form | Value |
|---|---|---|---|
| `classification` |  | text | `zero` or `positive` |
| `method` |  | text | `validated-width` if b ≥ 2, `zero-mark` if b = 1 |
| `reference` |  | reference | the divisor |

<a id="t-header_size"></a>

### `header_size`

| Member | When | Form | Value |
|---|---|---|---|
| `basis` |  | `"headers"` |  |
| `construction` |  | number | 1 |
| `size_pass` |  | `"unreached"` |  |

<a id="t-wrong_price"></a>

### The price of a wrong kind

| Member | When | Form | Value |
|---|---|---|---|
| `R` |  | number | 0 |
| `T` |  | number | 0 |
| `alpha` |  | number | sum of the two contributions |
| `contributions` |  | list of number | h of both operands, in order |
| `gamma` |  | number | 1 |
| `route` |  | text | `wrong-kind` for `add`, `sub`, `compare`; the row's name for the seven |

<a id="t-old_price"></a>

### `natural_add_price`, `natural_sub_price`

| Member | When | Form | Value |
|---|---|---|---|
| `R` |  | number | add: m+1; sub: a |
| `T` |  | number | 4p |
| `left_width` |  | number |  |
| `m` |  | number |  |
| `p` |  | number |  |
| `right_width` |  | number |  |
| `work` |  | number | w |

<a id="t-compare_price"></a>

### `b8_price` of two numbers

| Member | When | Form | Value |
|---|---|---|---|
| `R` |  | number | 3 |
| `T` |  | number | 4p |
| `a` |  | number |  |
| `alpha` |  | number | a+b |
| `b` |  | number |  |
| `gamma` |  | number | 1, and 1+2m if a = b |
| `m` |  | number |  |
| `p` |  | number |  |
| `route` |  | `"natural-compare"` |  |

<a id="t-fragment-check"></a>

### The checks and holds

**PairCheck**

| Member | When | Form | Value |
|---|---|---|---|
| `construction_affordable` |  | truth | c ≤ C, tested by itself: it can be `true` when the work fails |
| `phase` |  | `"PairCheck"` |  |
| `work_affordable` |  | truth | w ≤ W |

**WorkCheck, passed, and refused for a row that is not sized**

| Member | When | Form | Value |
|---|---|---|---|
| `affordable` |  | truth | w ≤ W |
| `phase` |  | `"WorkCheck"` |  |

**WorkCheck, refused, for a sized row, `shr.natural` far included**

| Member | When | Form | Value |
|---|---|---|---|
| `affordable` |  | truth | false |
| `phase` |  | `"WorkCheck"` |  |
| `size_pass` |  | `"unreached"` |  |
| `width_evidence` |  | [width_evidence](#t-width_evidence) |  |
| `work_certificate` | the stop is certified | [work_certificate](#t-work_certificate) |  |

**WorkHold**

| Member | When | Form | Value |
|---|---|---|---|
| `pair` |  | pair | `[w,0]` |
| `phase` |  | `"WorkHold"` |  |
| `unreserved` |  | pair | `[W−w,C]` |

**ConstructionCheck, only if it refuses**

| Member | When | Form | Value |
|---|---|---|---|
| `affordable` |  | truth | false |
| `deficit` |  | number | c−C |
| `phase` |  | `"ConstructionCheck"` |  |

**FullHold**

| Member | When | Form | Value |
|---|---|---|---|
| `pair` |  | pair | `[w,c]` |
| `phase` |  | `"FullHold"` |  |
| `replaces` | there was a WorkHold | pair | `[w,0]` |
| `unreserved` |  | pair | `[W−w,C−c]` |

**PositionCheck, only `get.inside` and `get.outside`**

| Member | When | Form | Value |
|---|---|---|---|
| `accesses` |  | list of [index_access](#t-index_access) | one item if j ≥ 1 and bits(i) ≤ bits(j), else `[]` |
| `arity` |  | number | j |
| `in_range` |  | truth | i < j |
| `index` |  | reference |  |
| `phase` |  | `"PositionCheck"` |  |
| `tuple` |  | reference |  |

**HostStop, at the stop `hold`**

| Member | When | Form | Value |
|---|---|---|---|
| `after` |  | `"hold"` |  |
| `cause` |  | text | the cause of the schedule, or for a stop of the build the cause given in E4-e |
| `outstanding` |  | pair | `[w,c]` |
| `phase` |  | `"HostStop"` |  |

**Release**

| Member | When | Form | Value |
|---|---|---|---|
| `pair` |  | pair | the hold that is given back: `[w,0]` after ConstructionCheck, `[w,c]` after HostStop |
| `phase` |  | `"Release"` |  |

<a id="t-index_access"></a>

### The access of PositionCheck

| Member | When | Form | Value |
|---|---|---|---|
| `access` |  | `"index-value"` |  |
| `phase` |  | `"PositionCheck"` |  |
| `position` |  | number | 2 |
| `reference` |  | reference |  |
| `value` |  | number | i |

<a id="t-width_evidence"></a>

### `width_evidence`

S and D of E4-b.

| Member | When | Form | Value |
|---|---|---|---|
| `classification` |  | text | `sufficient`, `short` or `undetermined` |
| `deficit_image` |  | [numbers](#t-numbers) | D |
| `exact_deficit` |  | number or `null` | the number of D if it has only one, else `null` |
| `exact_width` |  | number or `null` | the number of S if it has only one, else `null` |
| `minimum` |  | number or [power](#t-power) | the least number of D |
| `possible_widths` |  | [numbers](#t-numbers) | S |
| `symbolic_deficit` |  | [symbolic_deficit](#t-symbolic_deficit) |  |

<a id="t-numbers"></a>

### S and D as written

**set**

| Member | When | Form | Value |
|---|---|---|---|
| `kind` |  | `"set"` |  |
| `members` |  | list of number | increasing, each once |

**interval**

| Member | When | Form | Value |
|---|---|---|---|
| `kind` |  | `"interval"` |  |
| `lower` |  | number or [power](#t-power) |  |
| `upper` |  | number or [power](#t-power) | included |

<a id="t-power"></a>

### A number that is not written out

It means 2^power + plus − minus. Only in a certified stop.

| Member | When | Form | Value |
|---|---|---|---|
| `minus` |  | number |  |
| `plus` |  | number |  |
| `power` |  | number |  |

<a id="t-symbolic_deficit"></a>

### `symbolic_deficit` in `width_evidence`

| Member | When | Form | Value |
|---|---|---|---|
| `C` |  | number | what is left of the construction |
| `definition` |  | text |  |
| `expression` |  | text | the text `max(0,E-C)` with E of the operation, below. The letter C stays; its number is the member `C` |
| `occurrence` |  | text |  |
| `operands` |  | list of reference | both, in order |
| `price_row` |  | text | the row's name, such as `mul.natural`; for the two old operations `add` and `sub` |
| `profile` |  | text | `a4-pair` |
| `site` |  | text |  |
| `visit` |  | number |  |

| Operation | E |
|---|---|
| `add` | `bits(left+right)` |
| `sub` | `bits(max(left-right,0))` |
| `mul` | `bits(left*right)` |
| `divmod` | `3+bits(quotient)+bits(remainder)` |
| `shl` | `bits(left<<right)` |
| `shr` | `bits(left>>right)` |
| `and` | `bits(left&right)` |
| `or` | `bits(left\|right)` |
| `xor` | `bits(left^right)` |

For `or` the text is `bits(left|right)`. The backslash in the table belongs to the table and not to the text.

<a id="t-work_certificate"></a>

### `work_certificate`

| Member | When | Form | Value |
|---|---|---|---|
| `available` |  | number | W |
| `power` |  | number | b−1: the price is above 2^(b−1), and that is above W |
| `row` |  | `"shl.natural"` |  |
| `symbolic_deficit` |  | [symbolic_work](#t-symbolic_work) |  |
| `width` |  | number | b |

<a id="t-symbolic_work"></a>

### `symbolic_deficit` in `work_certificate`

| Member | When | Form | Value |
|---|---|---|---|
| `W` |  | number | what is left of the work |
| `definition` |  | text |  |
| `expression` |  | `"a+b+R+T+gamma-W"` |  |
| `occurrence` |  | text |  |
| `operands` |  | list of reference | the left operand's name, then the right one's, also when the two names are equal |
| `price_row` |  | `"shl.natural"` |  |
| `profile` |  | text | `a4-pair` |
| `site` |  | text |  |
| `visit` |  | number |  |

<a id="t-fragment-size"></a>

### Phase `SizePass`

Not for `shr.natural` far.

| Member | When | Form | Value |
|---|---|---|---|
| `construction` |  | number | c |
| `digit_ranges` |  | list of [digit_range](#t-digit_range) | table E4-b, size pass |
| `phase` |  | `"SizePass"` |  |
| `widths` | the row is `divmod.funded` | [division_widths](#t-division_widths) |  |

<a id="t-division_widths"></a>

### `widths` of a division

Write `bits(q)` under `quotient` and `bits(r)` under `remainder`, also in the Stage of a short division, where the widths are 1 and a.

| Member | When | Form | Value |
|---|---|---|---|
| `quotient` |  | number |  |
| `remainder` |  | number |  |

<a id="t-digit_range"></a>

### An item of `digit_ranges`

| Member | When | Form | Value |
|---|---|---|---|
| `first` |  | number | the digit read first; place 0 has weight 1 and its digit may be 0 or 1 |
| `last` |  | number | the digit read last |
| `position` |  | number | 1 or 2, the operand |
| `reference` |  | reference | the operand's name |
| `sweep` |  | text | table E4-b |

<a id="t-stage"></a>

### Phase `Stage`, and `publication` in `Commit`, by the row

`Stage` has the member `phase` besides, with the value `"Stage"`, at its place in the order. `publication` has the same members and values without this `phase`. A `phase` inside another member, as in `accesses`, stays.

**top.entry, call.ordinary**

| Member | When | Form | Value |
|---|---|---|---|
| `activation` |  | number | the new activation |
| `bindings` |  | list of [binding](#t-binding) | one for each parameter |
| `definition` |  | text | the entry or the callee |

**literal.read, local.read**

| Member | When | Form | Value |
|---|---|---|---|
| `reference` |  | reference |  |

**tuple.form, case.form**

| Member | When | Form | Value |
|---|---|---|---|
| `header` |  | [header](#t-header) |  |
| `reference` |  | reference | the new name |
| `slots` |  | list of reference | the children |

**length.tuple**

| Member | When | Form | Value |
|---|---|---|---|
| `accesses` |  | `[]` |  |
| `arity` |  | number | j |
| `reference` |  | reference | the new name |
| `result_source` |  | [result_source](#t-result_source) | kind `arity` |
| `route` |  | `"tuple"` |  |
| `width` |  | number | bits(j) |

**length.wrong-kind; get, all three rows**

| Member | When | Form | Value |
|---|---|---|---|
| `accesses` |  | list of [slot_access](#t-slot_access) | one item for `get.inside`, else `[]` |
| `reference` |  | reference | the field, or the admitted none |
| `result_source` |  | [result_source](#t-result_source) | kind `field-slot` for `get.inside`, else `admitted-none` |
| `route` |  | text | `in-range`, `out-of-range` or `wrong-kind` |

**`shl.zero`, and the natural rows of `add`, `sub`, `mul`, `shl`, `shr`, `and`, `or`, `xor`**

| Member | When | Form | Value |
|---|---|---|---|
| `binary_digits` |  | text | the result, highest digit first |
| `digit_ranges` |  | list of [digit_range](#t-digit_range) | table E4-b, emission |
| `natural` |  | number | the result |
| `reference` |  | reference | the new name |
| `width` |  | number |  |

**compare of two numbers**

| Member | When | Form | Value |
|---|---|---|---|
| `construction` |  | number | 2 |
| `header` |  | [header](#t-header) | choice `order`, count 3, alternative 0, 1, 2 for less, equal, greater |
| `order_witness` |  | [order_witness](#t-order_witness) |  |
| `payload_source` |  | [payload_source](#t-payload_source) |  |
| `reference` |  | reference | the new name |
| `slots` |  | list of reference | the empty tuple |

**the wrong kind of `add`, `sub`, `compare` and of the seven**

| Member | When | Form | Value |
|---|---|---|---|
| `construction` |  | number | 0 |
| `reference` |  | reference | the admitted none |

**divmod.zero**

| Member | When | Form | Value |
|---|---|---|---|
| `construction` |  | number | 3 |
| `header` |  | [header](#t-header) | tuple of arity 2 |
| `reference` |  | reference | the new name |
| `slot_origins` |  | list of [slot_origin](#t-slot_origin) | two |
| `slots` |  | list of reference | `["canonical","natural-zero"]` and the dividend's name |

**divmod.short, divmod.funded**

| Member | When | Form | Value |
|---|---|---|---|
| `construction` |  | number | c |
| `digit_ranges` |  | list of [digit_range](#t-digit_range) | table E4-b, emission |
| `header` |  | [header](#t-header) | tuple of arity 2 |
| `natural_stages` |  | list of [natural_stage](#t-natural_stage) | quotient, then remainder |
| `reference` |  | reference | the new name of the tuple |
| `slots` |  | list of reference | the new names of quotient and remainder |
| `widths` |  | [division_widths](#t-division_widths) |  |

<a id="t-header"></a>

### `header` of a formed value

**tuple**

| Member | When | Form | Value |
|---|---|---|---|
| `arity` |  | number |  |
| `kind` |  | `"tuple"` |  |

**case**

| Member | When | Form | Value |
|---|---|---|---|
| `alternative` |  | number |  |
| `choice` |  | text |  |
| `count` |  | number |  |
| `kind` |  | `"case"` |  |

<a id="t-natural_stage"></a>

### An item of `natural_stages`

| Member | When | Form | Value |
|---|---|---|---|
| `binary_digits` |  | text | highest digit first |
| `natural` |  | number |  |
| `reference` |  | reference | the new name |
| `role` |  | text | `quotient` or `remainder` |
| `width` |  | number |  |

<a id="t-slot_origin"></a>

### An item of `slot_origins`

| Member | When | Form | Value |
|---|---|---|---|
| `reference` |  | reference | the same two names as in `slots`, in the same order |
| `source` |  | text | `descriptor-canonical-zero` first, `obtained-dividend` second |

<a id="t-binding"></a>

### An item of `bindings`

| Member | When | Form | Value |
|---|---|---|---|
| `binder` |  | text | definition, a dot, the parameter |
| `bound_by_commit` |  | number | ordinal of this commit |
| `reference` |  | reference |  |

<a id="t-order_witness"></a>

### `order_witness`

**a ≠ b**

| Member | When | Form | Value |
|---|---|---|---|
| `digit_ranges` |  | `[]` |  |
| `method` |  | `"width"` |  |
| `widths` |  | list of number | `[a,b]` |

**a = b**

| Member | When | Form | Value |
|---|---|---|---|
| `digit_ranges` |  | list of [digit_range](#t-digit_range) | two, one for each operand: table E4-b |
| `first_difference` |  | number or `null` | the highest place at which the digits differ, `null` if the numbers are equal |
| `method` |  | `"digits"` |  |

<a id="t-payload_source"></a>

### `payload_source`

| Member | When | Form | Value |
|---|---|---|---|
| `kind` |  | `"admitted-empty-tuple"` |  |
| `reference` |  | reference | the empty tuple |

<a id="t-result_source"></a>

### `result_source`

In a Stage the kinds are `arity`, `field-slot` and `admitted-none`, as said there. In `primitive` the kind is `constructed-sum` (`add`), `constructed-difference` (`sub`), `order-case` (`compare`), `constructed-product` (`mul`), `formed-tuple` (`divmod`), `constructed-shift` (`shl`, `shr`), `constructed-bits` (`and`, `or`, `xor`) or, for a wrong kind, `admitted-none`.

| Member | When | Form | Value |
|---|---|---|---|
| `kind` |  | text |  |
| `reference` |  | reference | the result |

<a id="t-slot_access"></a>

### The access of `get.inside`

| Member | When | Form | Value |
|---|---|---|---|
| `access` |  | `"field-slot"` |  |
| `index` |  | number | i |
| `obtained_reference` |  | reference | the field |
| `phase` |  | `"Stage"` |  |
| `position` |  | number | 1 |
| `reference` |  | reference | the tuple |

<a id="t-fragment-commit"></a>

### Phase `Commit`

| Member | When | Form | Value |
|---|---|---|---|
| `debit` |  | pair | `[w,c]` |
| `paid_event` |  | [paid_event](#t-paid_event) | this event |
| `phase` |  | `"Commit"` |  |
| `publication` |  | [Stage object](#t-stage) | the members of Stage without `phase` |

<a id="t-primitive"></a>

### `primitive`

Only for the ten operations of `prim`, and not at a stop before the quote. If the event does not commit, all three members are there and each is `"unreached"`, with one exception taken over from E3: `add.natural` and `sub.natural` keep their route at a stop at `hold` that the schedule ordered. At a compiled program's own stop (E4-e) theirs is `"unreached"` too.

| Member | When | Form | Value |
|---|---|---|---|
| `position_check` | always, but for a committed `compare` of two numbers | `"unreached"` |  |
| `result_source` |  | [result_source](#t-result_source) or `"unreached"` |  |
| `route` |  | text | if the event commits: for the seven the row's name; for the old operations `natural-add`, `natural-sub`, `natural-compare`, `wrong-kind`. Else `unreached`, with the exception above |

<a id="t-terminal"></a>

### `terminal`

| Member | When | Form | Value |
|---|---|---|---|
| `commit` | the event commits | [paid_event](#t-paid_event) | this event |
| `stop` | the event is refused or interrupted | [stop](#t-stop) |  |

<a id="t-stop"></a>

### `stop` in `terminal`

**refused**

| Member | When | Form | Value |
|---|---|---|---|
| `axis` |  | text | `work` or `construction` |
| `definition` |  | text |  |
| `limiting_scope` |  | `"serial-root"` |  |
| `occurrence` |  | text |  |
| `phase` |  | text | `WorkCheck`, `PairCheck` or `ConstructionCheck` |
| `site` |  | text |  |
| `visit` |  | number |  |

**interrupted**

| Member | When | Form | Value |
|---|---|---|---|
| `after` |  | text | of the schedule: `before-quote`, `hold` or `commit`; for a stop of the build `hold` |
| `cause` |  | text | the cause of the schedule, or for a stop of the build the cause given in E4-e |
| `committed_pair` |  | pair | sum of the debits, with this event's after `commit` |
| `committed_prefix` |  | number | commits, with this one after `commit` |
| `definition` |  | text |  |
| `occurrence` |  | text |  |
| `outstanding_at_stop` |  | pair | `[w,c]` at `hold`, else `[0,0]` |
| `phase` |  | `"HostStop"` |  |
| `scheduled_stage` | at `hold` and `commit` | text | `after_full_hold`, `after_commit` |
| `site` |  | text |  |
| `visit` |  | number |  |

<a id="t-private-structure"></a>

## Line `private-structure`, by its `transition`

Common to all: `activation` (the one in which the analysis, the let or the call is written; so in `rule-selection` it is the caller's, and the callee's stands in `callee_activation`), `available` (what is left), `batch`, `committed_prefix` (commits so far), `definition`, `kind` (`"private-structure"`), `observer`, `occurrence`, `site`, `start`, `start_context`, `transition`. The place given by `definition`, `occurrence` and `site` is that of the analysis, the let or the call. The tables show the other members; the record has all of them in one order.

**`analysis-enter`**

| Member | When | Form | Value |
|---|---|---|---|
| `choice` |  | list | name and count |
| `subject_prefix_before` |  | number | commits when the analysis was entered |
| `subject_site` |  | [place](#t-place) | the written subject |
| `visit` |  | number | of the analysis |

**`analysis-select`**

| Member | When | Form | Value |
|---|---|---|---|
| `accesses` |  | list of [analysis_access](#t-analysis_access) |  |
| `choice` |  | list |  |
| `selection` |  | [selection](#t-selection) |  |
| `subject_header` |  | [header](#t-header) or [natural_header](#t-natural_header) |  |
| `subject_origin` |  | [supplier](#t-supplier) |  |
| `subject_prefix_before` |  | number |  |
| `subject_reference` |  | reference |  |
| `subject_site` |  | [place](#t-place) |  |
| `visit` |  | number |  |

**`analysis-subject-cut`**

| Member | When | Form | Value |
|---|---|---|---|
| `choice` |  | list |  |
| `stop` |  | [stop](#t-stop) | the `stop` of the event that ended the run |
| `subject_prefix_before` |  | number | as in its `analysis-enter` |
| `subject_site` |  | [place](#t-place) |  |
| `visit` |  | number | of the analysis, as in its `analysis-enter` |

**`let-extension`**

| Member | When | Form | Value |
|---|---|---|---|
| `binder` |  | text | the site of the let |
| `bound_at_prefix` |  | number |  |
| `initializer_origin` | the initializer is a bare none | [origin](#t-origin) |  |
| `initializer_paid_event` | the initializer is no bare none | [paid_event](#t-paid_event) |  |
| `let_site` |  | [place](#t-place) |  |
| `reference` |  | reference |  |

**`rule-selection`**

| Member | When | Form | Value |
|---|---|---|---|
| `call_commit_ordinal` | the call was paid | number |  |
| `callee_activation` | the call was paid | number |  |
| `failure` | no rule matched | [rule_failure](#t-rule_failure) |  |
| `phase` |  | text | `RuleSelection`, or `WorkCheck` if the call was refused |
| `ready_arguments` |  | list of [argument](#t-argument) |  |
| `rejected` | the call was paid | list of [rejected](#t-rejected) | the rules tried before, in order |
| `selected` | a rule matched | [selected](#t-selected) |  |
| `selection` |  | text | `matched`, `unmatched` or `unreached` |
| `target` |  | text | the callee |
| `visit` |  | number | of the call |

<a id="t-natural_header"></a>

### The header of a number, in an analysis or a match

| Member | When | Form | Value |
|---|---|---|---|
| `kind` |  | `"natural"` |  |

<a id="t-analysis_access"></a>

### An access of `analysis-select`

The second one only if a branch is chosen.

**first**

| Member | When | Form | Value |
|---|---|---|---|
| `access` |  | `"subject-header"` |  |
| `phase` |  | `"AnalysisSelection"` |  |
| `reference` |  | reference | the subject |

**second**

| Member | When | Form | Value |
|---|---|---|---|
| `access` |  | `"payload-reference"` |  |
| `obtained_reference` |  | reference | the payload |
| `phase` |  | `"AnalysisSelection"` |  |
| `reference` |  | reference | the subject |

<a id="t-selection"></a>

### `selection` of `analysis-select`

**a branch**

| Member | When | Form | Value |
|---|---|---|---|
| `binding` |  | [branch_binding](#t-branch_binding) |  |
| `body` |  | [place](#t-place) |  |
| `kind` |  | `"branch"` |  |
| `position` |  | number | from 0 |

**the else**

| Member | When | Form | Value |
|---|---|---|---|
| `body` |  | [place](#t-place) |  |
| `kind` |  | `"else"` |  |

**the subject is no case of the choice**

| Member | When | Form | Value |
|---|---|---|---|
| `kind` |  | `"Q-CaseNone"` |  |
| `reference` |  | reference | the admitted none |

<a id="t-branch_binding"></a>

### `binding`

The members of `source` for a local of a branch.

<a id="t-selected"></a>

### `selected`

| Member | When | Form | Value |
|---|---|---|---|
| `accesses` |  | list of [match_access](#t-match_access) |  |
| `body` |  | [place](#t-place) |  |
| `rule` |  | number | from 0 |
| `substitution` |  | list of [rule_binding](#t-rule_binding) | in the order of the heads |

<a id="t-rejected"></a>

### An item of `rejected`

| Member | When | Form | Value |
|---|---|---|---|
| `accesses` |  | list of [match_access](#t-match_access) |  |
| `discarded_bindings` |  | list of [rule_binding](#t-rule_binding) | those found before the mismatch |
| `failing_position` |  | number | parameter from 1 |
| `failure` |  | [mismatch](#t-mismatch) |  |
| `rule` |  | number | from 0 |

<a id="t-rule_binding"></a>

### An item of `substitution` or `discarded_bindings`

The members of `source` for a local of a rule.

<a id="t-mismatch"></a>

### `failure` of a rejected rule

| Member | When | Form | Value |
|---|---|---|---|
| `expected` | the reason is `different-tag` | list | [choice, count, alternative] of the pattern |
| `observed` | the reason is `different-tag` | list | the same three of the value |
| `payload_depth` |  | number | that of the last item of `accesses`; so for `non-empty-payload` it is one more than the depth of the constructor pattern |
| `reason` |  | text | `non-case`, `different-tag` or `non-empty-payload` |

<a id="t-match_access"></a>

### An access of a match

A variable makes no access. A constructor pattern at depth k reads the header of its value (`pattern-header`, depth k). If kind, choice, count or number differ, the rule is rejected and nothing more is read. Else it reads the payload's reference (`pattern-payload-reference`, also depth k, with the case as `reference` and the payload as `obtained_reference`). A child pattern goes on with the payload at depth k+1. Without a child pattern the payload's header is read (`empty-payload-header`, depth k+1, with the payload as `reference`), and it must be the empty tuple's.

| Member | When | Form | Value |
|---|---|---|---|
| `access` |  | text | `pattern-header`, `pattern-payload-reference` or `empty-payload-header` |
| `header` | not for `pattern-payload-reference` | [header](#t-header) or [natural_header](#t-natural_header) |  |
| `obtained_reference` | only for `pattern-payload-reference` | reference |  |
| `parameter_position` |  | number | from 1 |
| `payload_depth` |  | number | from 0 |
| `phase` |  | `"RuleSelection"` |  |
| `reference` |  | reference | the value whose header or slot is read |

<a id="t-rule_failure"></a>

### `failure` of an unmatched call

| Member | When | Form | Value |
|---|---|---|---|
| `argument_references` |  | list of reference | in order |
| `definition` |  | text | the callee, whose rules did not match |
| `held` |  | `[]` |  |

<a id="t-public-projection"></a>

## Line `public-projection`

The last line of every run that entered.

| Member | When | Form | Value |
|---|---|---|---|
| `batch` |  | text |  |
| `kind` |  | `"public-projection"` |  |
| `observer` |  | text |  |
| `private_projection_accesses` |  | list of [projection_access](#t-projection_access) | for a result all its accesses, for a failure those of all arguments in order, for a stop `[]` |
| `projection` |  | [projection](#t-projection) |  |
| `start` |  | text |  |

<a id="t-projection"></a>

### `projection`

*The text of a value*: a number is its decimal digits; a tuple is `⟨`, the texts of its fields separated by commas, `⟩`; a case is its choice, a dot, its number, `(`, the text of its payload, `)`. There are no spaces. So `⟨2,1⟩`, `⟨⟩`, `option.0(⟨⟩)`, `a.1(⟨7,order.2(⟨⟩)⟩)`. A number is a JSON number only if it is the whole result or a whole argument of a failure.

| Member | When | Form | Value |
|---|---|---|---|
| `available` | the observer is `linked-exact` | pair | what was left right after the selected event's Commit; if it never committed, what is left at the end |
| `failure` | a call was unmatched | [projected_failure](#t-projected_failure) |  |
| `later_readable_state` |  | `{}` |  |
| `public_actions` |  | `[]` |  |
| `result` | the run returned | number or text | a number as a number, anything else as its text, see above |
| `selected_debit` | the observer is `linked-exact` | pair | the debit of the selected event, `[0,0]` if it never committed |
| `stop` | the run stopped | [public_stop](#t-public_stop) |  |

<a id="t-public_stop"></a>

### `stop` in `projection`

**refused**

| Member | When | Form | Value |
|---|---|---|---|
| `axis` |  | text | `work` or `construction` |

**interrupted**

| Member | When | Form | Value |
|---|---|---|---|
| `cause` |  | text | the cause of the schedule, or for a stop of the build the cause given in E4-e |

<a id="t-projected_failure"></a>

### `failure` in `projection`

| Member | When | Form | Value |
|---|---|---|---|
| `held` |  | `[]` |  |
| `payload` |  | [failure_payload](#t-failure_payload) |  |

<a id="t-failure_payload"></a>

### `payload` in `failure`

| Member | When | Form | Value |
|---|---|---|---|
| `arguments` |  | list | each as a result is shown |
| `definition` |  | text | the callee |

<a id="t-projection_access"></a>

### An item of `private_projection_accesses`

Read the shown value from the top. A number is one `natural-payload`. A tuple or case is one `construction-header`, then for each slot in order one `construction-slot` followed by everything of that child. Values met twice are read twice.

| Member | When | Form | Value |
|---|---|---|---|
| `access` |  | text | `natural-payload`, `construction-header` or `construction-slot` |
| `failure_argument` | the projection is a failure | number | which argument, from 1 |
| `observer` |  | text |  |
| `obtained_reference` | only `construction-slot` | reference | the child |
| `phase` |  | `"Projection"` |  |
| `position` | only `construction-slot` | number | from 1 |
| `reference` |  | reference | the value read; for a slot its parent |

<a id="t-pre-entry"></a>

## Line `pre-entry`

The only line of a purchase with exactly one ground. The grounds, causes and loci are those of E3-d.

| Member | When | Form | Value |
|---|---|---|---|
| `batch` |  | text |  |
| `kind` |  | `"pre-entry"` |  |
| `observer` |  | text |  |
| `report` |  | [report](#t-report) |  |
| `start` |  | text |  |

<a id="t-report"></a>

### `report`

`category`, `cause`, `detail`, `locus`, `phase` and `subject` always; the extras of table E3-d by the cause.

| Member | When | Form | Value |
|---|---|---|---|
| `category` |  | text |  |
| `cause` |  | text |  |
| `detail` |  | text | equal to `cause` |
| `locus` |  | map | its `kind` and the names of table E3-d |
| `phase` |  | `"pre-entry"` |  |
| `subject` |  | map | `{"kind":"program","program":P}` with P the program's name |
