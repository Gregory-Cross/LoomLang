# 1. Blind: what a reader of the runtime alone would suppose

Written by a subagent that saw the C sources and one text, and no Lean file, no report and no other branch. I had already read `Assumed.lean` when I noticed that the card asks to write first, so I had it written by someone who had not. Comparison: [02-reading.md](02-reading.md).
R=a1_runtime.c, A=a1_analysis.h, K=a1_records.c, H=a1.h, C=child.c, W=ways.c.txt. "fault"=r->fault set, "res"=r->resource set, "tr"=r->transport_stop set. Flags are write-once in effect: never cleared.
Not seen (outside the files I may read): the value of A1_DEPTH, live.h, a1_rules.h, a1_order.h, and any emitted callee; W has no CALL. What I say of callee text is INFERENCE (marked I).
Build: A1_GUARD(...) vanishes unless A1_DEVELOPMENT (H:7-11). A supposition must say which build; [DEV] = tested only there.

## 1. The brace chain
1. `b=a1_select(..); if(b<0) goto stop;` b is one function-wide int, reused by nested analyses (W:51,79,86). Conditions are read at once after the assignment; the inner assignment overwrites b, harmless since the outer `if(b==0)` is already decided and `else` arms aren't re-tested.
2. `if(b==0){P0} else if(b==1){P1} .. }`: exactly the lines of P_b run, in order; at the end of P_b control goes to the first line after the WHOLE chain, not to P_(b+1).
3. No match (b>=number of blocks): no line runs, control goes to the line after the chain. This is normal, not an error: b=paths means "none was put in s->dest" (A:154-169).
4. No path at all (args only the subject): select returns 0 for a none; there must be no block, so control goes straight on. A block for b==0 would be wrong here.
5. Nested: the end of an inner chain is inside the outer block; its `}` then ends the outer path (W:95-96). `else` binds to its bracketed chain; blocks are always braced.
6. `goto stop` leaves any nesting to the single label in the same function (W:103), same frame[] and f. `return` leaves at once, WITHOUT the sweep (W:57). Nothing in blocks is declared, so no scope or initialiser issue.
7. A line `if(!g) goto stop` runs g once; true => next line. The stop part runs all its releases from the last cell down to 0, then a1_abandon (W:103-108).

## 2. Path number and cell from the arrays
s=nodes[i]; args_i=[subject, body_0..body_(n-1), else?]; n=s->alternative=number of arms; paths=arity-1, in {n,n+1} (A:180-189); from=nodes[args_i[0]].dest. v=block in cell `from`. arms_i[k]={number,cell,name} (H:71).
1. v is no case, or a case of ANOTHER choice: result paths; r->none goes to s->dest; no block runs; the else does NOT run (A:137,145,154).
2. v a case of this choice (v.tag.choice==s->choice): k=least index with arms[k].number==v.tag.number.
   a. found: result k, v.slot[0] goes to arms[k].cell; s->dest stays empty until the body fills it.
   b. not found, else exists (paths=n+1): result n, no cell filled. With n=0 the else is block 0 (W:20, node 19).
   c. not found, no else: fault "an analysis without a path for this case", -1, exit 2 (A:139). valid_analysis does not test coverage, so the theorem needs coverage as a property of the text, or this counts as "not exit 0".
3. Duplicate alternative: the first written arm wins; the later one is dead. The runtime does not refuse duplicates.
4. Path number is the written position, not the alternative: arms_11={{1,..},{0,..}} so alternative 1 is block 0 (W:11).
5. s->choice indexes `choices` (option,order,truth,then own by bytes), not `declared` (W:18-19: mark is declared[0] but choices[3]). Two choices with one count remain different: compare the index only.
6. arm number >= the choice's count, choice >= choice_count: a1_root never starts (A:183-186 via R:1834), exit 2.
7. Arms may share a cell (arms_11 both cell 1); each body's own lines must empty it, or a later bind/arm meets a full cell.
8. dest of each body's last event = s->dest must hold in the text (node 7/10/11 all 8), so both "path ran" and "none" leave the value in the same cell.

## 3. a1_enter (A:112), a1_select (A:127)
enter pre: open<subject_count; visits[FIRST(i)]<A1_LIMIT; f->number set (entry paid). Effect: ++visits[FIRST(i)] ONLY (visits[i] not synchronised, unlike a step, R:1528); subjects[open]={i,f->number,visit,prefix}; one line "analysis-enter"; ++open; true. No cell, ticket, balance, prefix, formed, stop change.
enter fails: table full or visit limit => fault, exit 2; line not storable/too long => res, exit 3; not sendable => tr, exit 3; printer refusal => fault. On failure visits is already counted, open is not. Never false without a flag.
select pre: open>0, top={i,f->number}; cell `from` owned: box, index<capacity, ticket box/gen/holder/activation agree, live (R:765); payload live; r->none non-NULL (always in E3: R:647,683); refs<SIZE_MAX; target cell EMPTY (tested in both builds, A:150); a free ticket WHILE the subject still has its own; to!=from.
select effect: line "analysis-select" sent first; --open; if a cell is filled: first free ticket at, refs+1, tickets[at] = {holder=to, activation=f->number, gen kept, assigned=0}:
 - arm: site=i, visit=q.visit, ordinal=0, bound=prefix, origin=A1_SOURCE(subject), subject=v's name;
 - none: site/visit/ordinal copied from the SUBJECT's ticket, origin={i,q.visit,0}, bound 0. No payment is made.
 Then the subject cell is released: cell zero, ticket zero with gen+1, refs-1, and the block may die and release its slots. So payload net +1 if v survives, 0 if v dies.
 spent, latest, prefix, activation, formed, sets, stop, controlled: unchanged. Returns k>=0.
select fails (-1): any precondition => fault, exit 2 (nothing changed); line => res/tr, exit 3, open NOT popped; release fault => fault after the line, open popped, new cell filled. Always with a flag, so -1 never yields exit 0, and no "cut" line follows (only a step sends those, R:1691).
Neither is affected by the schedule: a stop aimed at an ANALYSIS or LET is refused before entry (R:1843-1859), exit 2.

## 4. "stack guard", exits, whole runs
1. Only source: event_step on op CALL with tail=false and f->level==A1_DEPTH of the CALLER (equality, R:1579). Never a1_tail, never enter/select/open/primitive, never the callee.
2. Order before it: visit++ ; schedule before-quote (HOST, planned cause, no check_call); check_call (fault); work short by 1 => WORK stop; only then deep. prepare_stop then may fail: res "record bytes"/"stop record storage" => exit 3.
3. A schedule "hold" at that very visit overwrites the cause: line says stop_cause, not "stack guard" (R:1217 after 1580). A schedule "commit" there loses (due only if PAID, R:1606).
4. Effects: no commit, no debit, prefix/activation unchanged; visit counted, args marked assigned; stop=HOST, cause=stack_guard, controlled=true; fallback line, then a cut line per open subject (of ALL frames, r->open is global); step false with NO fault/res/tr.
5. Each frame sweeps, abandons, and passes the stop up (I); root projects the stop; M1_DONE; R:2012 passes since controlled; exit 0 (C:578). So a stack guard run is an exit-0 run that must report the language's stop, or be excluded by a depth hypothesis.
6. "memory guard": HOST and !controlled (allocation failure in a primitive, or a paid record that could not be stored while the ready line could, R:1619-1637). It also prints its stop line AND the projection, but exit is 3 (R:2012). Printed lines don't show wholeness.
7. Exit: DONE/REPORT 0; INVALID 2; INCOMPLETE 3; INJECTED 4 (C:575-583). fault beats res/tr (R:2005). close_run runs before the verdict and may raise the first fault (R:2004).
8. Whole = exit 0 from a1_root = no fault/res/tr at the end including close, and stop in {PAID, WORK, CONSTRUCTION, AFTER, HOST with controlled}. AFTER (schedule "commit") is paid and counted, returns false, projects a stop.
9. Exit 0 also comes from M1_REPORT, where root never ran (R:2000: no grant, unadmitted handle, unknown selection..). The theorem must assume no pre-entry ground, or speak only of runs that enter root.
10. C itself: A1_DEPTH frames plus printer fit the machine stack; else the process dies, not exit 0. Never confuse that with "stack guard".

## 5. Calls
Frame facts: root's f is all 0 but cells until step 0 commits number=1, origin={0,visit,1}, bound=1, level=1 (R:1104). Callee (I): cells zero, number=r->activation, origin={call site, its visit, r->prefix}, caller=&caller f, call=site, bound=r->prefix, level=caller level+1.
- a1_open(f,site) R:872. Pre: depth<set_count, arity<=position_count-used. Effect: push {f->number,site,used}, arity zeroed positions. Before any argument's lines. No line, visit or balance. Fail: fault, exit 2. Tables must suffice for every nesting over A1_DEPTH frames.
- argument values: every commit whose value flows to an argument (up through LET bodies, analysis subject and paths) writes its {site,visit,ordinal} in the set (landing R:930, commit R:1117); last writer wins. A set that is closed => fault.
- a1_step CALL. Pre (check_call R:952): set {f->number,i} open; each arg cell full, index/gen/holder/activation/box right, live, not assigned, ordinal!=0 and == positions[j].ordinal; tickets distinct. Effect: assigned=true on all (before the work check, also if the call then stops); paid: spent.w+1, prefix+1, r->activation+1, r->called=i, own landing position if itself an argument, one line. No ticket, no cell, no refs, no dest; args stay in the CALLER's cells; f->number, f->level unchanged; set still open. True iff PAID and no flag.
  Fail: fault (2); WORK, controlled HOST, AFTER (0 if nothing else fails); res/tr (3); uncontrolled HOST (3). With AFTER or tr the payment and activation count exist but the callee never runs.
- a1_receive(callee f,j,pass) R:980. Pre: pass is a full cell whose ticket is that arg's; cells[j] empty [DEV]; no other check at all. Effect: cells[j]=*pass; ticket payer=old activation, holder=cells+j, activation=f->number; assigned STAYS true; ordinal/site/origin stay. pass is const: it is not cleared, so the text must have emptied the caller's cell (I). Refs same. Production: always true.
- a1_close(callee f) R:888. void. Pre: top set is {caller number, f->call}. Pops the top set WITHOUT looking; used=offset. With depth 0 it underflows: UB.
- a1_return(callee f,i) R:992. Pre: if the call flows to an outer argument, the caller's set for that is open; src cell owned by f->number (new number after jumps); caller cells[dest] empty [DEV]. Effect: value moves to the caller's cells[nodes[f->call].dest]; ticket holder there, activation=caller number, site/visit/ordinal = f->origin (the call's payment, not the last event's), origin=0; src empty. bound, payer, subject, assigned not touched. No line, refs, balance or level change; does not close sets, does not sweep. Fail: fault only.
- a1_tail(f,i): as a CALL step, minus the depth test. Pre same (own set open, args). After it f->number is still old, r->activation is new; the old formals/binders are then released under the OLD number. Tail position only, so no open subject of f.
- a1_jump(f,i) R:1035. Pre: own set found and on TOP; every arg owned under the old number, assigned, producer matches; formals 0..arity-1 empty [DEV]. All checks before the first move. Effect: arg j -> cells[j], payer=old number, activation=r->activation, assigned stays true; arg cells empty; top set popped; f->number=r->activation; bound=prefix. origin, caller, call, level stay. No line. Fail: fault, exit 2.
- a1_abandon(f) R:901. void, never fails. Pops top sets while number==f->number. Not r->open, not cells, not `assigned`. A call's set not yet closed has the CALLER's number, so a callee's abandon leaves it and the caller's takes it.
- Caller after a callee's stop: no a1_step result to read; it must learn the stop from the callee's return and go to its own stop (I). r->stop/cause are those of the innermost event and must not be changed by the sweeps.

## 6. Easy to get wrong
1. "Value fits no arm => else": false for natural, tuple, or case of another choice. State: node 20 (mark, 1 arm+else) fed `order` or 7 => returns 2, none in cell 12, no block.
2. "select returns -1 iff no path fits": none is a success. "returns < number of blocks": false.
3. "select has the payload's cell or s->dest filled": the else fills neither.
4. "none costs / has a fresh ordinal": it reuses the subject's ordinal and site, prefix stays. "An arm variable's ticket has an ordinal>0": it is 0.
5. "Every false step => a flag": false for WORK, CONSTRUCTION, controlled HOST, AFTER, memory guard. The converse for enter, select, bind, open, return, jump, release, move IS true. "False step => nothing paid": false for AFTER and for a failed send (R:1686-1695).
6. "HOST => not exit 0" (false: planned stop, stack guard) and "stop line+projection printed => exit 0" (false: memory guard).
7. "At level A1_DEPTH a call gives stack guard": false if work is out, a before-quote or hold stop is planned at that visit, or the record overflows; false for a1_tail.
8. "Full destination => fault": production steps, receive, return, move and jump overwrite silently and orphan a ticket. Emptiness must be a proved invariant. bind (a1_case.h:45) and select do test it, in both builds.
9. "A step frees its operands": no, separate release lines do; LOCAL adds an owner and leaves the binder full. "release(cleanup=true) always succeeds": only the empty cell is excused, a bad holder still faults.
10. release(false) on an EMPTY cell faults. So per path the release lines must match what that path filled; after a none, no arm cell is full.
11. Release failure line `return M1_INVALID` relies on fault or status; INVALID without fault still exits 2 (C:582).
12. Bookkeeping by site: a shared operand copy (`first`) counts at FIRST(i); a step copies to visits[i], enter does not. State: enter copy i' after copy i: visits[i'] is stale, only q.visit is right.
13. subjects[] is one stack for all frames: a non-tail recursive call inside a subject keeps one open per frame; subject_count must cover the depth, else fault. Likewise tickets, sets, positions. Stated per frame, "open==0 at callee entry" is false.
14. After a jump f->number != origin's activation; number is not monotone in level: a deep callee returning leaves r->activation > every live f->number. "f->number==r->activation" holds only just after entry, receive or jump, never after a callee returned. "level==number" false.
15. After return the ticket's ordinal is SMALLER than the prefix; "newest ticket has ordinal==prefix" is false. Tickets' ordinals may repeat across arm (0) cells.
16. positions[j] holds an intermediate producer while the argument runs (subject's, then the body's). "position==ticket ordinal" only at the call, and for a none it is the subject's.
17. `assigned` stays true on formals in cells 0..n-1. "No assigned ticket outside a call" is false; reads make new tickets, so only moved ones matter.
18. Ticket index = first free, and gen changes at release: don't state select's index after freeing the subject; it is chosen before. gen is 32 bits and wraps.
19. If payload or none is also held elsewhere, refs differ; v itself may BE r->none (analysis of another choice): kept==v, +1 then -1, must stay live.
20. Work 0: step 0 stops WORK with f->number 0, stop code runs on an empty frame, exit 0 and a stop projection. Preconditions "f->number>=1" at `stop` are false.
21. A stop inside a subject leaves r->open>0 to the end, and prints the cuts innermost first; a cut that fails to print turns an exit-0 stop into exit 3.
22. Values after a flag: r->stop may still be PAID (cancel path, enter/select/bind failure), so `stop==PAID` alone is not success; project at `stop` is kept from it only by the res/tr test in the text (W:107).
23. a1_project true, then release of the projection fails => exit 2 with all lines out; close_run likewise. The theorem reads lines only under exit 0.
24. The schedule names ONE (definition, occurrence, visit, boundary); "hold" is reached only if the balance allows it, "commit" only if PAID; a visit never reached means no stop.
25. Suppositions for all states of a runtime function are inconsistent or false; quantify only over states tied to the text (cells, tickets, sets, subjects, C frames alive: ticket.holder points into frame[]).
26. Consistency trap: "a1_step on CALL true => callee result" is not a fact of a1_step; the callee's C call, and its termination, need induction (depth by level, tail loops by work: each a1_tail costs 1, finite only because the grant is a finite decimal and spent.w is checked).
