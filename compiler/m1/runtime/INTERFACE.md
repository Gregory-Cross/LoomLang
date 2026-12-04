# M1 native runtime interface

An *origin* is one resolved program occurrence. An *activation* is one invocation and its ordered parameter bindings. A *box* is one natural with a counted set of owners. A *borrow* permits use while a particular owner is live. A *ticket* identifies the earlier paid operation that obtained a particular argument. A *commit* publishes a single paid operation. A *projection* is the observer’s final record.

**PROPOSED.** This is the private calling contract for the five M1 subjects. The C printer calls the entries in `m1_runtime.h` directly. It emits a separate C function for each resolved definition, with named temporaries and one status check per operation. For a call, evaluate each argument in its own statement in source order.

## Image and offer

The caller supplies the checked image tables, the decoded offer and a writable binary record stream. Their storage stays live and immutable through `m1_close`. The stream stays owned by the caller. Table counts describe real allocated arrays. Text fields are decoded UTF-8 C strings without embedded NUL. The transport reader checks JSON shape, duplicate object keys, the singleton offer and the empty declarations required by this fragment. The image and launcher gates establish the complete subject binding and the identity of the loaded child before semantic entry.

An origin index addresses the retained origin table. Its definition and the operand indices address definitions, zero-based formal slots or constants. The two children of a call are **origin indices in source order**. The table also keeps occurrence, site and binder labels for publication. The external linked observer names its selection at intake. Thereafter each reached operation and sample uses an integer origin. The caller passes an allocated, zero-initialized `m1_value` cell at a stable address for each owned temporary. Assigning its C fields or copying the cell does not transfer ownership.

## Entries and owners

| Entry | What it acquires, borrows, transfers or releases |
| --- | --- |
| `m1_open` | Returns one caller-owned run. It borrows the image, offer and stream and owns its bookkeeping arrays. It checks the supplied subject digest and profile against the image. Even on a diagnostic, close any non-null run it returned. |
| `m1_admit` | Parses canonical decimal naturals, validates distinct catalogue entries, checks each admission target and compares each compiled literal with the offered pool. Each interned box receives exactly one pool owner. Constants and the offered binding borrow these boxes. The run owns its exact grants, visit and initial/available work copies. A single missing-grant or unadmitted-handle ground produces one pre-entry report. Multiple grounds produce a diagnostic before entry. |
| `m1_enter` | On payment, publishes activation 1 and its unary borrowed parameter at ordinal 1. The frame lives in the run. On refusal the output frame stays null. |
| `m1_arguments` | Starts the private list for the specified binary call. It acquires no box, spends no credit and emits no event. The printer places it before the first argument read, at the call named by that read’s origin path. |
| `m1_local` | Checks the active definition, origin and formal slot. A funded read stages one retain on the selected box, then registers the output cell and its paid origin. A refusal acquires nothing. An unpublished retain is rolled back on failure. |
| `m1_literal` | Uses the indexed constant checked during admission. It returns one owning cell by the same paid-read rule. The pool and constant mapping continue to refer to the original box. |
| `m1_call` | Requires two distinct live paid tickets from this run and activation. Each must identify the expected child, argument position and actual acquired box. It assigns both before checking affordability, including at a refused quote. A funded Stage privately allocates a frame borrowing the two caller-owned arguments. Commit publishes the frame and the same binding ordinal for both slots. The caller holds both owners across the callee. |
| `m1_return_value` | Moves the specific live owner from the returning frame to an empty destination. The source becomes empty, the registered owner address changes and the box count stays fixed. The callee-to-caller move records the call’s ordinal as the witness of the returned value. The root move designates the projection owner. A return emits no priced event. |
| `m1_leave` | Pops only the innermost frame and clears its caller-held pointer. It frees a staged-and-committed callee frame and ends its borrows. Leaving the inline root releases no box. On the successful path move the result first. |
| `m1_release` | Clears one registered owning cell and decrements its box count. A still-borrowed argument or copied owning cell fails its check. An empty temporary requires no action. Release acquired arguments in reverse order. A count reaching zero frees the limbs and box. |
| `m1_project` | After frame unwind, validates the exact outgoing owner and borrows its payload for the returned record. Pass null on a work cut. Only a return records a payload access. The caller retains the result through projection and then releases it. |
| `m1_diagnostic`, `m1_close` | The diagnostic is borrowed static text. Closing frees outstanding frame storage, unwinds any remaining read owners in reverse ordinal order, releases the pool in reverse acquisition order and frees the run’s natural and table storage. The normal printer paths explicitly finish their own temporaries. All outstanding cells become invalid at close. |

On a funded binary call, the caller receives an independent result owner even when both arguments denote the same box. Move the callee result into the caller, leave the callee, move the caller’s result out, release the second and first arguments, then leave the root. On a callee stop, leave the callee, release only acquired temporaries, unwind the root and project the cut. Earlier stops may leave both, one or neither argument acquired. A physical error takes the cleanup path and retains its diagnostic and emitted prefix.

## Meter and publication

| Trial row | Inputs used to select the price | Price in work and construction |
| --- | --- | --- |
| Top entry | Admitted export and entry origin | (1,0) |
| Local read | Resolved local origin | (1,0) |
| Literal read | Resolved literal origin | (1,0) |
| Ordinary binary call | Call origin and the two ordered, validated earlier tickets | (1,0) |

The affordability test compares the exact current work balance with one. With zero work, the event records Quote and failed WorkCheck. It retains its source, visit, pending or completed arguments, previous latest debit and settled prefix. The deficit is (1,0) and the event debit is (0,0). With sufficient work, the runtime takes a tentative hold and stages the borrow, retain or frame privately. It prepares the complete record and any selected balance before publication. Commit debits one work unit, preserves all construction credit and clears the hold. The four fixed rows make the cumulative debit exactly (paid prefix length,0). The price lookup inspects no box digits or width.

Publication writes compact key-sorted JSON in binary mode with one LF. The event uses its incoming activation, with null on entry. A linked sample binds the balance immediately after the selected commit. If it never commits the observer gets zero selected debit and the final settled balance. Ordinary omits both selected fields. A storage or sink error reports `M1_INCOMPLETE`. A partially written physical stream remains incomplete.

Canonical natural input uses least-significant-first 32-bit limbs. Zero has one limb and width one. Each box stores its natural kind, validated binary width, counted owners and payload. Parsing uses multiply-by-ten plus one digit. Printing divides a scratch copy by ten. `m1_nat_parse`, `m1_nat_copy` and `m1_nat_predecessor` acquire limb storage for an empty destination on success. `m1_nat_decimal` gives its caller a string to free. Width, equality and comparison against a host counter borrow their operands. `m1_nat_clear` releases limbs. Array and object sizes and retains are checked before mutation. In the five acyclic subjects a run has at most five commits, two activations and one visit per origin. The largest live alias count is four. The grants, selected visit and value payload are exact beyond a machine word.

## Development controls

The regular build links `m1_nat.c`, `m1_admission.c`, `m1_runtime.c` and `m1_records.c`. A separate build defines `M1_DEVELOPMENT` and adds `m1_dev.c`. Attach its audit before admission. Audit callbacks borrow their arguments synchronously and write to a separate sink.

In M1ALIAS, the pool owns `v1=5`. Paid reads 2 and 3 add distinct owners for that one box. Call commit 4 publishes activation 2. Its first-formal read at commit 5 acquires the result owner. Owner 5 moves twice without incrementing the count. At projection the call witness is 4 and the surviving result owner is 5. Dropping owner 5 early leaves the pool owner alive and must fail before the payload access.

The separate allocation control selects call origin 1 (`d0.n0`), visit 1. It forces the frame allocation to fail after the tentative (1,0) hold and before registration, activation 2 or commit 4. The preceding event at `d0.n2`, ordinal 3, is the last permitted publication. The settled pair is (2,0). Cancel the hold, release argument owner 3, then owner 2, then the pool at teardown. The result is `M1_INJECTED` with a private diagnostic. An uncontrolled allocation failure yields `M1_INCOMPLETE`.

This interface covers the funded reads, call and work refusal of the private M1 trial. The integration review checks the actual printer, call paths and imports. The arithmetic price split is due for reconsideration at the first compiled arithmetic refusal, its equivalent in a second evaluator, or a change to quote inputs.
