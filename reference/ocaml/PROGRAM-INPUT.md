# Program start format

A *start document* fixes one start of the program mode: the resolved program, the starting pool, the admission map, the offered handles, the grant, the declarations and the selected event. The driver takes it whole:

~~~
evaluator.exe <batch>/<start> <observer> program <hex of the document's UTF-8 bytes>
~~~

The observer is `ordinary` or `linked-exact`. The first argument must equal the document's `batch` and `start` joined by `/`.

**Words.** A *site* is an occurrence of an expression in a definition, named `<definition>.<occurrence>`. A *binder* is a parameter, `<definition>.<parameter>`, or a let, named by the let's own site. A *pool reference* names an admitted natural. A *handle* is the name under which the caller offers an input. A *resolved* program has every name already replaced by what it denotes: a local names its binder, a call its definition, a literal its pool reference.

## The document

The reader accepts objects, arrays, strings without escape sequences, and naturals written as canonical decimal numerals. JSON nesting is capped at 64 by this reader. An object's members keep their written order and may not repeat a name. These are interchange restrictions. The labels in `context` are supplied by the caller. A fixture binding must associate them with the underlying program, build, admission and descriptors.

| Member | Value |
|---|---|
| `batch`, `start` | Strings: the labels every record carries. |
| `context` | `admission`, `admission_map`, `build`, `descriptors` (`canonical`, `hash`, `profile`), `export`, `program`, `schedule`, `scope`: strings. They are copied into each event's `start_context`. This increment defines export `b`, the schedule `no-external-interruption` and the scope `serial-root` only. |
| `pool` | Pool reference to natural. Two references may not hold one natural: the pool is interned by content. |
| `admissions` | Handle to pool reference: the complete admission map. |
| `offered` | The offered handles in order. This increment defines one handle and a unary entry. |
| `grant` | The members present among `W` and `C`, each a natural. An absent member is an absent limit, not zero. |
| `declarations` | Choice name to count: the program's complete declaration map. The built-in choices `option` (2), `order` (3) and `truth` (2) are added by the evaluator. |
| `program` | `entry`: the entry definition. `definitions`: name to `parameters` (names in order), `root` (a site) and `sites` (occurrence to node). |
| `selection` | `[definition, occurrence, visit]` identifies the event whose debit the linked-exact observer purchases. A linked-exact visit must be a positive natural and may be wider than a machine integer. |

| Node | Meaning |
|---|---|
| `["local", binder]` | Read the binder's value. |
| `["literal", reference]` | Read the pooled natural. |
| `["call", definition, [site, …]]` | Evaluate the argument sites in order, then call. |
| `["let", initializer, body]` | Evaluate the initializer site, bind it to this let's site, evaluate the body site. |
| `["tuple", [site, …]]` | Evaluate the field sites in order, then form the tuple. |
| `["case", choice, number, payload]` | Evaluate the payload site, then form the case `choice.number(payload)`. |

The profile fixes the operations with a row: `b2-pair` has entry, local and literal; `b3-pair` adds call and let; `b4-pair` adds tuple and case.

## What is a start, a report and a tool error

A resolved document describes a tree of sites for each definition. Every site has one path from its root, every local's binder is in scope, every call names a definition with as many parameters as arguments, and every literal names a pooled natural. Definition, occurrence and parameter names contain no `.`.

A resolved offer with one defined refusal yields one `pre-entry` record before any event or projection.

- Configuration refusals cover an absent required grant or an unknown profile. A present zero grant reaches entry in an otherwise admitted start. For a linked-exact offer, an unknown selected occurrence or a visit of zero also gives a configuration refusal. The Ordinary purchase does not validate the identity or visit in the document's event-selection field.
- Admission refusals cover an unadmitted handle, an undeclared case choice or out-of-range case alternative, and a linked-exact purchase of a structural site. A let has no event of its own. Only the top definition has an entry event. A structural selection leaves the ordinary purchase available.
- Profile refusals cover an operation with no row in the resolved profile, and the frozen B4/G28 program whose outer case takes a payload with no contribution.

Malformed documents and unsettled offers yield a **tool error** with one diagnostic on stderr, exit code 2 and no records. This includes multiple established pre-entry faults (including missing rows at multiple operations), nullary calls under a call profile, and non-unary calls in the B4 trial. For B4 programs with formations, the tool checks the reached argument forms from the resolved syntax and call contexts. An uncovered contribution outside G28, or a recursive context whose forms the pass cannot establish, stays a tool diagnostic. It carries no semantic ordering or rule for counting failures across call contexts.

An admitted run writes one `private-event` per reached event, in order, then one `public-projection`. Each record is one JSON object on one line with its members in name order.

## Prices and checks

| Event | Quote (work, construction) | Check |
|---|---|---|
| Top entry, local read, literal read, supported ordinary call | (1, 0) | WorkCheck |
| Tuple of j fields | (s + j + 1, j + 1), s the sum of the fields' argument contributions | PairCheck |
| Case | (a + 2, 2), a the payload's argument contribution | PairCheck |

The argument contribution of a natural is its validated binary width, of a tuple one, of the built-in none one. PairCheck tests work first, then construction, and holds only when both pass; a refusal keeps both deficits and names work as its axis when work fails. A let has no event. A call's arguments are evaluated left to right in the caller's activation; payment opens a fresh activation. A formation whose content already exists returns the existing reference and still pays in full. The first refusal ends the run; the stop names its own site and visit.

The linked-exact observer adds `selected_debit` and `available`. When the selected event commits, that pair of fields gives its debit and the available credit immediately after commit. A valid selection without a commit gives (0, 0) and the pair available at the end. The implementation still uses machine integers for event counters, activations, commit ordinals and formed references.

**Standing.** These are the trial rules of the installed evaluator pages for batches 2, 3 and 4; this file adopts nothing. The record layout follows the outside captures those batches were frozen against.

The text projection expands shared slots at each position. Its delimiters have been tested on the frozen choice names. The general rendering and the physical size of expanded observations remain open outside those starts.
