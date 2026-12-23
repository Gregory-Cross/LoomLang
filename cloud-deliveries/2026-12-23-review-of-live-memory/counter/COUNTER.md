# Can a stranger, and a compiled program, keep the count?

Independent review, 2026-12-23. The text reviewed is `text/EDITION.md`, L-a to L-f. SOURCE: what a page says. INFERENCE: derived or run here. PROPOSED: my suggestion. The *counter* is a running number V that is changed when a value is formed or dies, instead of looking at all values. An *owner* is a holder or a slot of a living value. A *cascade* is the chain of deaths when a value takes its parts with it.

## Verdict

- **Yes, a stranger can.** From the program text and the record alone, V, R, growth and `largest_alive` came out equal in 945 of 945 records (27,619 checks, 22,421 of them with V > 0).
- **Yes, a counter keeps exactly the same number.** Owner counts, a walk from the holders, and the image's record agree in the same 945 starts at every check.
- **RUNTIME.md is right that no value needs a new field**, for a build that gives every formed value its own block with a count of owners. It is too short about sharing equal contents and about letting go early. For both I give a case.

## 1. The stranger (`replay.py`)

INFERENCE. `replay.py` reads the document's `program`, the limit L and the lines. It never reads the pool. It computes no sum, compares no numbers and matches no pattern: every result, chosen branch and chosen rule comes from a line. It walks along the text with a cursor, keeps the list of holders of L-b, and at each LiveCheck walks from them over the slots of the lines.

| Fact | From the record | From the document |
|---|---|---|
| name of a result, slots of a formed value | `Stage`: `reference`, `slots` | |
| cost of a formed value | `Stage`: `width`, or the number of slots; checked against the pair paid | |
| growth of a formation that is refused | `requested` (its second number) | for a tuple or case the text gives it too |
| formed or of the document | the name: only `["formed",k]` counts | |
| start of a binding | `let-extension`, `analysis-select`, `rule-selection`, `bindings` of a call | |
| **end of a binding, end of an activation** | **no line says it** | the scope in the text |
| **room of a definition** | only as `rooms`, the number to be checked | table of L-c |
| **a jump** | no mark. Only the missing LiveCheck hints at it | whole-result position |
| waiting operands | `pending_arguments`, `pending_construction` name some; not those of `add`, `get` and the like | the written order. This gives all |
| values of the pool | not needed | not needed: they count 0 and can't have a formed part |

Endings of the 945 records: 305 refused by L, 229 by W, 101 by C, 219 stopped (all three places), 46 returned, 45 with no matching rule. 316 have one formed value in two slots of one tuple, 180 matched rules, 57 "unreached". 15 more seeds were left out because a record was above 6 MB. `replay-results.txt` has the list by event.

**Nothing is ambiguous and nothing is missing**, with two remarks:

- *Nit.* The record does not say which program it belongs to. `start_context.program` is only a label. So the stranger must be given the pair (document, record). That is so in edition 3 too. The INFERENCE at the end of L-e could say "from the document and the record, taken together as a pair".
- *Nit, harmless.* **The row "variable of a rule" of L-b never changes V.** A variable has an argument or a part of one. The parameter holds that argument until the same instant, at a return as at a jump. Taking these holders out of the replayer changed none of 160 records. The row is right and should stay, since places are counted for it. A build needs no owner for such a variable.

**Planted faults**, each tried on 160 records:

| Fault | Seen |
|---|---:|
| `values` + 1 / `rooms` + 1 / `growth` + 1 / `largest_alive` + 1 (four faults) | 160 each |
| a LiveCheck left out | 160 |
| one parameter more in the text | 160 |
| the last name k written as k + 1 | 154, and 6 have no such place |
| a formed field written as a value of the document | 109, and 29 have no such place |
| replayer: the binding of a let is never released | 79 |
| replayer: a jump counts as a call | 30 |
| replayer: the binder of a branch holds nothing | 12 |
| replayer: operands go before their event | 116 |

A fault that isn't seen in a record changed nothing there: for example a jump that no run reaches.

## 2. The counter (`counter.py`)

INFERENCE. `counter.py` is my own evaluator from the text. It has five ways to keep V. The first four gave the same checks, the same ending and the same largest amount in 945 starts, except that *lazy* is only asked for the last two and the number of checks.

| Way | What it does | Result |
|---|---|---|
| count | owner counts and cascades | equal to the image's record, 945 |
| walk | V anew from the holders at each check | equal to count, 945 |
| borrow | a read makes no owner; see below | equal, with 8,234 owners made instead of 13,706 |
| lazy | a release waits until it could matter; see below | largest and ending equal, 945 |
| share | equal contents share one storage and one count | **different in 350 of 757 starts** |

Planted: a death without cascade is seen in 286 of 757 starts; one owner instead of two for `(t,t)` in 49. A borrowed argument without its own owner at a jump is seen in none of the drawn starts, but in the hand-made loop that hands t on (`examples-results.txt`).

**Why it is exact** (proof). A value is formed after its parts, so no value contains itself. Let the count of a formed value be the number of holders and of slots of living values that name it. Then count > 0 means that a chain of slots leads up to a holder, since the chain must end. So count > 0 is the same as alive. ∎ 

**The table.** c is the cost. "Own" means: the reference has its owner.

| Step | Checked | V | R | Owners |
|---|---|---|---|---|
| entry | V + R + room ≤ L, with V = R = 0 | – | + room | the parameter: a value of the document, none |
| read of a binding | no | – | – | + 1 |
| read of a literal | no | – | – | – |
| `let` binds | no | – | – | the result's owner becomes the binding's |
| forming a number, an answer of `compare`, a length | V + R + c ≤ L, operands still counted | + c at Commit | – | result 1. Then operands − 1 each, with cascade |
| forming a tuple or case | the same | + c at Commit | – | result 1. Each operand's owner becomes the slot's: nothing to count |
| `get` | no | – | – | the field + 1 first, then operands − 1 with cascade |
| wrong kind | no | – | – | operands − 1 with cascade; the none has no count |
| `case_of`, branch | no | – | – | payload + 1 first, then subject − 1 with cascade |
| `case_of`, else or none | no | – | – | subject − 1 with cascade |
| ordinary call | V + R + room ≤ L | – | + room at Commit | the arguments' owners become the parameters' |
| rule chosen | no | – | – | each variable + 1, or nothing (section 1) |
| jump | no | – | – | arguments keep their owners. Old bindings − 1, innermost first, then parameters, last first, with cascades |
| end of a let or branch | no | – | – | the result has its owner; the binding − 1 with cascade |
| return | no | – | − room | the result has its owner; variables and parameters − 1 with cascade |
| refusal or stop | – | – | – | no check follows, so V is no longer asked for |
| **a death** in a cascade | no | − c | – | − 1 for **each slot**, so 2 for `(t,t)` |

**The questions of the task**

- *Shared parts.* Easy. `(t,t)` gives t two owners, and its death takes two. In five rounds of `t := (t,t)` V grows by 3 for each living tuple and not by doubling.
- *Values of the document inside formed ones.* They need one bit "not counted". They never have a formed part, so a cascade stops there.
- *Borrowed reads.* A read needs no owner as long as its binding lives. An owner must be made at four places: where a value goes into a slot; where it is the result of a scope that ends; a field or payload whose container goes; and **every argument of a jump** before the old bindings go. The *borrow* way does so.
- *Late releases.* V may lag behind only in one direction. If some releases are still due, the counter V′ is at least V. So a check with V′ + R + g ≤ L passes rightly. The due ones must be worked off if V′ + R + g is above the largest amount so far: the exact number is then needed, for `largest_alive` or for a refusal. The record shows V itself, so a build that writes records works off before each check. INFERENCE · The gain is small: it had to work off at 24,161 of 27,619 checks.
- *A cascade has no price.* True, and it is bounded. Every formed value dies at most once, and its slots were paid in C. So all cascades of a run together release at most C slots. One alone can be nearly that long (21 deaths in the example of 20 rounds). It needs no extra room: SOURCE, `compiler/m2/runtime/a1.h` and `a1_runtime.c`, the runtime of edition 3 already uses the owner count of a dying block as the next slot and one link as a stack.

## 3. RUNTIME.md, point by point

| Claim | Judgement |
|---|---|
| 2. The cost is read off the header, so no value needs a new field | **Right** for the runtime of edition 3: a block has `width`, `arity`, `kind`, `pool`, `refs`. It fails for a build that keeps small numbers in the slot itself, without a block. Two references to one formed number then look like two formed numbers. Such a build has to know their owners from the text |
| 2. A late release must be subtracted when it is due | Right for the record. For the check alone a weaker rule is enough (above) |
| 3. A build that shares needs "a count of costs for each formation" | **Fault, small: not enough.** Each reference must say which formation it means. Let a = (x) and b = (x) share one storage. A jump that hands on (a, a) leaves one value alive, a jump that hands on (a, b) leaves two. The storage sees the same thing in both: two formations, and two owners left |
| 3. The size of the difference | a = (x), b = (x), (a, b): largest is 13; with one shared count 11. So L = 12 refuses, and the sharing build would finish |
| 5. A build may let go earlier, but subtracts as if it hadn't | **True, but it isn't free, and the page doesn't say how.** See below |
| 4, 6. Rooms, record | Right. R is the sum of constants of the text |
| Cost: "one subtraction for each death and return" | Right for V. The owners' counts come on top; edition 3 has them already |

**Letting go early.** The smallest case, run: `let a = ((x)) in add(length(let b = get(a, 0) in b), x)`. The last read of a is the one in `get`. The record says V = 5 at `add`: 2 for a, 2 for its field, 1 for the length. A build that frees a after `get`, remembers its cost 2, and lets the field die with b would have V = 3. So a credit for the freed value isn't enough. What works (PROPOSED): in place of a, the scope keeps the sum of the costs of all that really died, **and an owner of each part that lived on**. At the end of a's scope both go.

**Writing a result over an operand.** `sub(n, 1)` could reuse the digits of n if no one else has n. Under L-b the binding n still holds it to the end of its scope, so V counts both. A build may still reuse the storage. It must keep the old width as such a credit, taken **before** it writes the new header. The page does not mention this; it is the most common way to let go early.

PROPOSED, for RUNTIME.md:

> 3. … If a build shares equal contents, each reference must also say which formation it stands for. The storage alone can't tell which formation has lost its last owner.
>
> 5. … If a value is let go before its scope ends, the scope keeps in its place the costs of all values that died with it, and an owner of each part that lived on. Both go when the scope ends. This holds also where a result is written over an operand; the old width is read first.
>
> The releases of a whole run together take a number of steps bounded by a constant times W + C: each formed value dies once, and its slots were paid.

(INFERENCE for the last: a holder comes from a paid event, or from a let, selection or rule variable, of which the text allows a fixed number for each paid event; and there are at most C slots. The constant depends on the text and was not worked out.)

## Files and what is NOT RUN

`gen.py` draws the starts, `run_replay.py 120` gives `replay-results.txt`, `counter.py 120` gives `counter-results.txt`, `examples.py` and `early.py` are the small starts by hand. NOT RUN: any compiled Loom program; the observer `linked-exact`; the way *share* with a formation number in each reference; the scheme for letting go early.
