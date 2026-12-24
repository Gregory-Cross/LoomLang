# What edition 4's C text has that edition 3's doesn't

Made from the printer and the runtime of `ed4` alone. C = `compiler/m2/machine/calls.py`, A = `arms.py`, B = `a1_bundle.py`, R = `runtime/a1_runtime.c`, H = `a1.h`, V = `a4_event.h`, W = `a1_records.c`.
**SOURCE** read in the code. **RUN** seen by emitting in python. **INFERENCE** follows from the code, not run. No C was compiled or run. **Where a line has no label:** what the printer prints and the runtime tests, with its file:line, is SOURCE; what a wrong word then leads to is INFERENCE.
Effects: **MEM** memory unsafety, **REF** refusal (fault, exit 2), **REC** silent wrong record. "dev" = only in development builds, since `A1_GUARD` is empty in production (H:10-14).

How it was found (RUN): each start was emitted as `a4-pair` and again as `a3b-pair`.
* 194 starts of the E4 test set without an E4 operation: the same lines everywhere except `image program`, which differs in `subject`, `profile` and `edition` alone.
* All 101 starts of `development/a1_hand.json`, which hand calls over: new line forms are exactly F1 to F12 below. All node rows and all diagnostics functions are equal to E3's.
* **No start of `editions/E4/tests/starts.jsonl` has a hand-over** (0 of 725 emitted). A checker tried on that set alone never sees F1 to F14.
## 1. Function text
| # | printed form | where | the word, and what a wrong one does |
|---|---|---|---|
| F1 | `static __attribute__((noinline,unused)) bool group_G(run *r,activation *caller,size_t call,cell *given) {`, one per group, after all prototypes and before the first body; no prototype of its own | C:1191, 1645; A:294 | G = smallest definition number that is joined by hand-overs. A wrong G that agrees everywhere is harmless. A call of another group's driver: `a1_lost`, REF (R:1145) |
| F2 | `cell pass[ROOM];` without initializer | C:1191, 1197 | ROOM = most arguments of any way's call (A:317). Too small: `a1_hand` writes `pass[j]` for j<arity without a bound (R:1128-1131), **MEM**. Too large: harmless if F3 agrees; if F3 is smaller, the rest is uninitialised, and `a1_receive` indexes `tickets[]` with it unchecked (R:1020-1026), **MEM** if a definition reads there |
| F3 | `a1_carry(r,call,given,pass,ROOM);` once, before `do` | C:1191; R:1141 | arguments: run, site, **from**, **to**, room. room > array: writes past it, **MEM**. room < arity: argument uninitialised, **MEM**. `call` gives the arity from the node row: a wrong site reads past `given` (**MEM**) or leaves cells empty (REF later, "empty ..."). `given`/`pass` exchanged: `to` has garbage (**MEM**), and `given` is overwritten. Inside the loop: overwrites what was handed over, REF or REC |
| F4 | `do {` ... `} while((call=r->handed));` | C:1191-1192 | the only reader of `handed` as the next site. Left out or not assigned: the value never arrives, REF at the next read ("record cell"), or, if the caller reads nothing first, the next `a1_receive` refuses (R:1015) |
| F5 | `if(call==S) { if(!definition_K(r,caller,S,pass)) return false; }`, then the same with `else ` before it, in order of S | C:1205 | S twice: test and argument. If they differ: REF "a definition entered for another call" (R:1015), as `r->called` is the last paid site (R:1193). K must be the callee of S: **nothing in the runtime compares K with the row's `callee`**. Same number of parameters: **REC**. More parameters than ROOM: reads past `pass`, **MEM**. More, but within ROOM: an empty or stale cell; it writes `tickets[index]` of a ticket it doesn't own before a later REF. Fewer: an argument's ticket stays, REC or REF "ticket table". `caller`: must be the driver's own, the waiting frame |
| F6 | the set of ways: every site that hands over to a member, and every waiting call of a member that itself hands over | A:316; C:1121-1143 | missing: `a1_lost`, REF. One too many: harmless (INFERENCE) |
| F7 | `else return a1_lost(r);` | C:1192 | `return true` there: a call without its value, REF later. Left out: with no way for the site it would loop on the same `handed`; when `handed` is 0 it answers yes without a call |
| F8 | `return true; }` on one line | C:1192 | `false` without a fault: the caller sweeps and the run ends early; a truncated record without a fault, REC (INFERENCE) |
| F9 | waiting call: `if(!group_G(r,&f,S,pass)) goto stop; }` in place of `definition_K`, iff K hands a call over **itself** | C:1209, 1377 | a member that only receives is still called directly (RUN: `entry-in-it`, `half`). `definition_K` printed where K hands over: `pass` is then the caller's array of arity (+1) places, and `a1_hand` can write past it, **MEM**; else the run goes on without the value, REF. `group_G` where K hands over none: no way for S, REF |
| F10 | `if(!a1_tail(r,&f,S)) goto stop;` for a last call of **another** definition; in E3 only self calls | C:559; R:1831 | `a1_step` here: differs only by the depth test (R:1681): a wrong `stack guard` at level = A1_DEPTH, **REC**, and no effect below it. `a1_tail` for a waiting call: no depth test, so more frames than D: REF from the tables, or stack overflow, **MEM**. Wrong S: REF "argument set closed", or a wrong event if S is another primitive or leaf (REC) |
| F11 | then `a1_release(r,&f,c,false)` for the live binders, inner first (one head's from last to first), then parameters N-1..0 | C:540-545; A:333 | the same list as at a self jump. One missing: dev REF "a frame handed over with a value" (R:1125). **Production has no test**: the ticket stays full until the end; REF "ticket table" if it recurs. An argument's cell in the list: REF "empty read source". Twice: REF "empty". Before `a1_tail`: REF, or a wrong pending list (INFERENCE) |
| F12 | `if(!a1_hand(r,&f,S,pass)) goto stop;` + `return true;` | C:1357; R:1115 | arguments: run, frame, site, the array that **came in as the parameter** `pass`. S wrong: REF (its set isn't open, R:894). `pass+k` or a local array: **MEM**, and the driver then reads stale cells. `return false`: early end without fault, REC. No `return`: runs on into the next statements with an empty frame, REF |
| F13 | a path that ends so has no `a1_return`, no release after it and no join; if every path does, the body has no normal end: straight to `stop:` | C:512, 561-564; A:322 | an extra `a1_return`: REF "empty read source" |
| F14 | `a1_return(r,&f,cell)`: spelled as in E3, **reads another word** | R:1030 (`A1_WAITING`, H:98) | destination = `caller->cells + nodes[f.origin.site].dest`; in E3 it was `f.call`. See F15 |
| F15 | `activation f={...,.origin={call,r->im->visits[call],r->prefix},...,.call=call,...}`: spelled as in E3 | C:1331 | E4 reads them differently. `.origin`'s first word now picks the cell that the value is written to: wrong: **MEM** (no bound on the cell; the "full destination" test is dev only, R:1041), or REC. It is replaced by the saved origin when the call was handed over (R:1016). `.call` is tested at parameter 0 (REF, R:1015) and then serves the names in faults and the formals of a read (W:778) |
| F16 | `a1_receive(r,&f,0,pass+0)`: spelled as in E3, with a new duty at j=0 | C:1359; R:1014-1018 | j=0 is the one place that tests the site, takes the saved origin and clears `handed`. Left out: no test, and the driver loops or the next hand-over is refused "twice" (R:1119). `pass+j` past ROOM: **MEM** |

Unchanged, with the same line forms: self jump (`a1_tail`, releases, `a1_jump(r,&f,S)`, `goto body;`), `a1_close`, `a1_open(r,&f,S)`, `a1_step`, `a1_bind`, enter/select/match/arm, the copy `{ cell pass[n+spare]={...}` with its clears, `fill()`, sweep, `a1_abandon`, `a1_root` (RUN). A body can have both a self jump and hand-overs (RUN: `by-rules`).
A handed-over call prints its `a1_open` as before and **no** `{ cell pass[...]`, no clears, no `fill()`. Its set stays open across the change of frame; the next definition's `a1_close` pops the **top** set without looking whose it is (R:912-930), so a missing or doubled `a1_close` hits another call: REF "argument set closed", or `sets[-1]` at depth 0, **MEM**.
## 2. The entry
| point | where | consequence |
|---|---|---|
| `root` never hands over. Its last calls are waiting calls: `a1_step`, copy, `group_G`/`definition_K`, then `a1_move` | C:515; A:273 | `a1_hand` in root: no `pass` there, doesn't compile |
| `definition_0` (printed iff some call that is no self tail call opens a frame for the entry) does hand over, so the two texts of one body now differ in more than the frame's edges | C:1537, 1606-1608 | the same site S is a waiting call in `root` and a hand-over in `definition_0`; one way in the driver serves both (RUN: `entry-in-it`, site 8) |
| the driver is then `group_0` if the entry is in the group | A:306 | |
| the order check of the wrapper takes `hand` in place of `jump` for these sites | C:935-946, 1015 | |
## 3. Storage: same spelling, other numbers
E3: longest sum over at most D frames, each call that isn't a self tail call an edge (C:846-850). E4: a handed-over call is no edge; each definition stands for the largest among those that its frame can go on to (`after`, C:858-866; `settled`, C:830); one more row for the entry as `definition_0`, since `root`'s last calls do count (C:851-857).
RUN, E4 against E3 for (T, sets, positions, subjects): `pass-on` 20,2,5,1 against 609,64,160,32. **E4 can also be larger**: `half` 574 against 510 tickets. D = 100 in place of 64 changes `deep` from 763 to 1195 tickets and leaves `pass-on` as it is.

| declaration, with its image column | array shorter than the column | both too small | both too large |
|---|---|---|---|
| `loom_a1_tickets[T]`, `capacity` | **MEM** (R:1164, 1211) | REF "ticket table" (R:1169) | harmless |
| `loom_a1_sets[n]`, `set_count` | **MEM** (R:907) | REF "argument set table" (R:906) | harmless |
| `loom_a1_positions[n]`, `position_count` | **MEM** (R:909) | REF "argument set width" (R:905) | harmless |
| `loom_a1_subjects[n]`, `subject_count` | **MEM** (`a1_analysis.h`:118) | REF "open subject table" (:115) | harmless |
| `loom_a1_visits[count]` (as in E3) | **MEM** (R:1626) | - | harmless |

D is not in this text: it is `A1_DEPTH`, put before the other units (B:20). In a bundle it is the image's own and at least 64, in E3 too (B:156, 226), so a checker must take D from the manifest. A1_DEPTH above the D of the tables gives REF from the tables, not MEM.
## 4. Tables: `node`
| column | in E4 | validated? (`valid`, R:1865) | wrong word |
|---|---|---|---|
| `op` | seven new names: MUL DIVMOD SHL SHR AND OR XOR (H:122; `choices.py`:23), printed by `node.op.upper()` (C:928). They stand before TUPLE, so TUPLE..RULES have other numbers than in E3; the text has names | range, and the number of children: 2 for all seven (R:1840) | any of the ten binary number operations for another (also GET and TUPLE): **REC**. DIVMOD also decides whether the standing zero is made (R:681) |
| `args` of the seven | two, in written order (C:21) | `args[j]`'s `parent` and `position`, and that the last child is node i-1 (R:1896-1900) | consistent exchange of the two subtrees: **REC** for DIVMOD, SHL, SHR, SUB; for MUL the record's operand members (INFERENCE) |
| `dest` | of a handed-over call no longer read by a return; that of the **waiting** call is (R:1038) | **never** | any other site: cell outside the frame, **MEM**; inside it, REF or REC |
| `arity` of a call | also read by `a1_carry` (R:1142) and `a1_hand` (R:1120, 1128), against ROOM | equals `children`, which for a call is itself; checked through `args`; not against ROOM or the definition's parameters | above ROOM: **MEM** |
| `callee` | read by the record only, never to choose the function | not NULL iff CALL; no such definition need exist | **REC**. Now three words must agree: `callee`, the way's `definition_K`, `group_G` |
| `formals` | of the **last** call that entered (`nodes[f.call]`, W:778), not of the waiting one | not NULL iff CALL; length not checked | names: **REC**. Too short: **MEM** (read) |
| `choice`, `alternative`, `arms`, `heads` | 0, 0, NULL, NULL for the seven | `valid_tag`, `valid_analysis`, `valid_rules` | REF "Admission shape" |
| `binding`, `binder_site` | as in E3 | **never** | **MEM** or REC, as in E3 |
| the other columns | as in E3 (RUN: rows equal in all 101 pairs) | as in E3 | |
## 5. Tables: `image`
| column | in E4 | what the runtime does |
|---|---|---|
| `profile` | `a4-pair`: every byte in octal in an image that runs (C:1575), plain in one that only reports (C:1509) | only compared with the offer (R:2037). `valid` doesn't tie it to edition 4 |
| `edition` | 4 | must be 4 (R:1940), else REF. Read nowhere else: `third()` is constant (W:334). With a text for E3 under `-DLOOM_A4`: REF |
| `capacity`, `sets`, `positions`, `set_count`, `position_count`, `subjects`, `subject_count` | numbers of section 3 | `valid` asks only `capacity`>0 and `subjects`=NULL iff count=0. `sets`=NULL with a count: NULL write, **MEM** (INFERENCE) |
| `screened` | also for an analysis that is an operand of one of the seven (A:44, 573) | not validated. NULL where it is due: the run goes on that the edition refuses, **REC**. RUN: set in 45 starts |
| `choice_faults`, `report` | a program with a ground: list of sites, now with the seven names (C:1504) and edition 4 (C:1511) | with a ground `valid` tests of a row only the op range, `literal`, tag and heads (R:1877, 1957). RUN: 22 starts, 14 rows DIVMOD |
| `subject` | digest of the E4 record of the program | compared with the offer (R:2037) |
| `written`, `declared`, `choices`, `spoiled`, `first`, `ruled` | as in E3 | as in E3 |

`valid` runs before anything else. It never looks at an array's length, a cell number, D, ROOM, the ways or the bodies: these are the checker's alone.
## 6. The seven operations and the diagnostics
* No new helper: an operation is a plain `a1_step(r,&f,S)` and the releases of its operands, last first. Its price, digits and pair come from `op` and the two operand cells (V:240-275). A DIVMOD fills one cell with a pair, so frame sizes don't change.
* `a1_empty`, `a1_full`, `a1_cell_name(call,i,read)`, `a1_cell_full(call,i)`: printer unchanged (C:1405-1434), text equal (RUN). `call` is `f->call`, so after a hand-over the names are those of the **last** call's callee. A wrong `case` or name: only the words of a fault, but `a1_cell_full` must return text that begins with `full destination ` : its callers add `sizeof` of that to the pointer (R:39, W:166), else **MEM** (read).
* New faults that the text can cause: "a definition entered for another call", "a call handed over twice", "a frame handed over with a value" (dev), "a call without its way"; names with the use "hand".
* Compiler flag: `-DLOOM_A4` after `-DLOOM_A2 -DLOOM_A3` (C:1533). Without it the text doesn't compile (`a1_hand`, `MUL`). A text without either would be REF by `edition`.
## 7. A real example (RUN)
Start `pass-on` of `compiler/m2/development/a1_hand.json` (the E4 test set has no such start), `emit(raw, "development")`. d calls f (site 3). f hands over to g (17), g to f (23).
```c
ticket loom_a1_tickets[20]={0};
argument_set loom_a1_sets[2]={0};
producer loom_a1_positions[5]={0};
open_subject loom_a1_subjects[1]={0};
static __attribute__((noinline,unused)) bool group_1(run *r,activation *caller,size_t call,cell *given) {
cell pass[3];
a1_carry(r,call,given,pass,3);
do {
if(call==3) { if(!definition_1(r,caller,3,pass)) return false; }
else if(call==17) { if(!definition_2(r,caller,17,pass)) return false; }
else if(call==23) { if(!definition_1(r,caller,23,pass)) return false; }
else return a1_lost(r);
} while((call=r->handed));
return true; }
static __attribute__((noinline,unused)) bool definition_2(run *r,activation *caller,size_t call,cell *pass) {
cell frame[6]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
if(!a1_receive(r,&f,1,pass+1)) return false;
if(!a1_receive(r,&f,2,pass+2)) return false;
a1_close(r,&f);
if(!a1_open(r,&f,23)) goto stop;
if(!a1_step(r,&f,21)) goto stop;
if(!a1_step(r,&f,22)) goto stop;
if(!a1_tail(r,&f,23)) goto stop;
if(!a1_release(r,&f,2,false)) return false;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_release(r,&f,0,false)) return false;
if(!a1_hand(r,&f,23,pass)) goto stop;
return true;
stop:
if(r->fault) return false;
for(size_t i=6;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
```
