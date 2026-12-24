# Calls in last place without a growing stack: the design

Labels: SOURCE is read in the repository at 4f07c55f or measured here, INFERENCE is my conclusion, PROPOSED is for a decision. Line numbers are those of 4f07c55f.

Words. A call is **in last place** if its value is the value of the whole definition. A **frame** is the memory of one running C function. To **hand a call over** is to end the calling definition first, and to let somebody else make the call. The **driver** is that somebody. A **group** is a set of definitions joined by such calls.

## 1. What the page asks

**When is a call in last place?** SOURCE, EDITION.md line 85: "in whole-result position through the plain root or the root of a rule's body, let bodies and selected continuations with no residual action". So: start at the root, or at the body of a rule. Go down only into the body of a let and into the arms and the else of an analysis. A call met there is in last place. An argument, an operand, a field, the initializer of a let and the subject of an analysis are not.

**The page allows this only for calls to itself.** The same line says "Jump only to self", and "Ordinary calls increase depth". DESIGN.md §10.5 excludes calls between definitions from its stack promise. Its last paragraph, `[proposed]`, has the build report such a call as ordinary with its depth cost. The sentence speaks of compiled programs only: line 178 says that the reference has no limit on frames, and that the compiled limit "is no rule of this edition". No record can show the difference (line 150: "A jump leaves no mark in the record"). Still, the words of a frozen page stand against this patch. **Whoever adopts the patch must decide about that sentence first.**

**What the record says at such a call and after it:**

| Thing | At the call | After it |
|---|---|---|
| Activations | the caller's number at the event, the new one at Stage | only the new one. The old number never comes back in an event |
| Open frames (`pending_…`) | those around the calls that wait | the same. A let and an analysis have no frame (line 235), so the caller never appears |
| Analyses | none of this caller is open: the subject has gone before an arm runs | those of outer callers stay open, and are cut at a stop |
| Holds of the account | taken and given back within the event | none |
| Bindings | the parameters' new ones, with the ordinal of the call | the caller's are never named again. A variable of a head names its argument's payment, which is in the caller's activation: the number stays in the ticket |
| The value | | belongs to the call that waits, "even through jumps" (line 75). Its commit is the first call's, not the last one's |

**Does the page ask anything of a caller after its last call? No** (INFERENCE from the table). At a normal end the value passes through it unchanged, and at a stop no line names it.

**What the evaluator keeps** (SOURCE, `reference/ocaml/src/program.ml`): `jump_sites` (4270) finds calls to the definition itself. For those, `leave_activation` (4219) drops the caller's holders, and the caller's way back is used again (6412). For a call to another definition it keeps the caller's holders until the value is back, and one more step on the way back, which sets the value's payer to that call. The step outside it then sets the payer again. So all of it may be forgotten except where the value goes and which call pays for it. The evaluator's own memory grows with such a loop. That shows in no record.

## 2. How a self call jumps today, and what of it needs the same definition

SOURCE: `lower_body` in `calls.py`, `a1_tail` and `a1_jump` in `a1_runtime.c`.

| Step | Needs the same definition? |
|---|---|
| The arguments are computed into temporary cells | no |
| `a1_tail`: the paid event, without the test of the depth | no |
| Release of the binders, inner first, then of the parameters, last first | no |
| `a1_jump`: every check of every argument, before the first move | no |
| The moves from the temporaries into the parameters' cells of the same frame | **yes**: the frame has this definition's size |
| New number and new `bound`. `origin`, `caller`, `call` and `level` stay | **partly**: `call` tells the record the names of the parameters and tells the return where the value goes. For a self call both come from one site |
| `goto body` | **yes**: a label of the same C function |
| The tables for tickets, sets and subjects count the largest sum over 64 frames | **yes**: a frame counts with its own definition's needs |

## 3. Four designs

`n` is the number of definitions in a group.

| | A. One loop for the whole program | **B. A driver for each group** | C. One C function for each group | D. GCC's `musttail` |
|---|---|---|---|---|
| How | all bodies in one C function, `switch` in a loop | a definition ends and leaves the site of the next call; the driver calls it | the bodies of a group in one function, `goto` between them | `return definition_k(...)` as a true jump |
| Emitted text | each body once, but all text changes, also of programs without such calls | each body as before, plus one line for each call into the group. Measured: 2.3% of the text of 300 drawn programs | each body once. `root` returns another type, so an entry in the group is printed twice, with all it reaches | smallest |
| Depth check | must be rebuilt: one function holds waiting calls too | unchanged: a call that waits pays with `a1_step`, one that is handed over with `a1_tail` | as today | unchanged |
| Stack for each waiting call | the frame of the largest or of all definitions together: at -O0 GCC gives every variable its place | the definition's own frame, and 48 bytes for the driver (measured, mingw) | the sum over the group at -O0, or one array of the largest size with all numbers of cells redone | the definition's own frame |
| A stop at a boundary | one sweep must know which definition runs | unchanged: the definition that stops sweeps its own cells and returns "no", and the driver returns "no" | as for A, in the group | unchanged |
| Out of storage in the middle | as today | as today. Handing over asks for no memory | as today | as today |
| The gate | loses "one function, one definition" for everything | keeps it. New: a driver may only call, and a definition must end after handing over | loses it for groups | would have to follow a `jmp` between functions |

**Chosen: B.** The reasons, in order of weight:
1. Every check that exists keeps its unit: one definition, one function, one frame. The body's grammar gets two lines (`a1_hand` and `return true;`).
2. Text and manifest of programs without such calls stay the same bytes.
3. Its price is small: 48 bytes of stack for each waiting call into a group, and a chain of comparisons before a call that writes 3 KB of record anyway.

**What would make me choose otherwise**
- **D, if the pinned compiler takes `musttail` at -O0** and the gate's reader learns a jump into another function. D needs no driver at all. I couldn't try it: GCC 13 here doesn't have it. NOT RUN.
- **C, if the speed of the calls ever counted**, that is, without records. Then moving the arguments twice and the comparisons would be seen.
- **A, never** for this compiler: it gives up unchanged text for nothing that C doesn't also give.

## 4. How B works

~~~c
/* in definition f, at site 17, which calls g in last place */
if(!a1_tail(r,&f,17)) goto stop;                       /* paid, no test of the depth */
if(!a1_release(r,&f,3,false)) return false;            /* binders, then parameters */
...
if(!a1_hand(r,&f,17,pass)) goto stop;                  /* the arguments go into the caller's array */
return true;

/* the driver of the group */
do {
if(call==3) { if(!definition_1(r,caller,3,pass)) return false; }
else if(call==17) { if(!definition_2(r,caller,17,pass)) return false; }
else if(call==23) { if(!definition_1(r,caller,23,pass)) return false; }
else return a1_lost(r);
} while((call=r->handed));
return true; }
~~~

- **Who goes through a driver.** Only a waiting call of a definition that itself hands over. All other calls stay direct.
- **The array** lies in the frame of the caller that waits, so it outlives the definition that fills it. It has room for the widest call of the group, and at least one empty place.
- **`a1_hand`** makes every check before the first move. Between the last release and the receipt by the next definition there is no event, so no stop can fall there.
- **The origin goes along** (`r->waiting`), and the new frame takes it in place of its own. So the value returns to the first call and names that one. `call` is now the latest call, which has the right names of the parameters. The two uses that mean the waiting call (the return, and the list of open frames) read the origin (`A1_WAITING`).
- **The set of arguments** of the call that is handed over stays open until the next definition closes it, as with any call.
- **A definition refuses another site's call** (`a1_receive` compares with the last paid call). So exchanged ways of a driver end the run at once.
- **A development build** also checks at each hand over that the frame holds nothing but the arguments.
- **The tables.** A frame counts with the largest needs of all definitions that can take its place. The stack bound adds the driver to the frame of the definition, and counts both as one level.
- **The run's first frame stays.** `root` returns another type and ends with the projection. If the entry ends with a call, that is an ordinary call from `root`: one frame for each run, never more. When the entry is itself called, it is printed as `definition_0`, and that one hands over like any other.
- **Editions 1 and 2 stay as they are**: same text, same machine code of the runtime.

## 5. How the gate checks it

| Check | What it now asks |
|---|---|
| Lower, Form | after the payment exactly the releases that the tree gives, then the hand over with only the arguments left |
| Print | the definition's text line by line; every way of every driver against the sites, looked up in the program anew; the room of the arrays |
| Image, `checked_sites` | the site pays with `a1_tail`, releases these cells in this order, hands over, and then **no call at all** until the return |
| Image, `checked_driver` | only calls of the planned definitions, each with its own site's number and only after a comparison with that very number; after a "no" only the end, with "no"; "yes" only after a 0 was found in that same variable; no way round without a call; the stack pointer stays |
| Image, bound | the frames of image and driver, with the walk that counts a driver to its definition's level |

**What the image check doesn't say** (found by a second reader): that the driver's variable comes from `r->handed` and not from another member, that `caller` and `pass` are handed on unchanged, and that a definition which has paid never returns without handing over. The text check covers all three exactly, so only a wrong compilation could get so far. A wrong site is then met by the test in `a1_receive`.
