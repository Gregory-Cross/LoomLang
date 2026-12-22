# 0223 — Frozen source inventory and experiment
PROPOSED; read-only desk study. Technical pin 1ed640407fbb42eec97961bb06c82008104670e8. SOURCE line numbers are in the listed public files. This is a grammar of printed **tokens and line forms**, not a characterization of all C accepted by a host compiler. The two different emitter paths and optional developer instrumentation must not be conflated.

## Printed-source inventory (including forms beyond the implemented reader)
Abbreviations E=compiler/m2/machine/a1_emit.py, C=compiler/m2/machine/calls.py, A=compiler/m2/machine/arms.py, B=compiler/m2/machine/a1_bundle.py, H=compiler/m2/runtime/a1.h.

| Production | SOURCE printer lines | Standing |
|---|---|---|
| Bundle prefix `#define LOOM_A1 1`, flag lines, A1_FILL, A1_DEPTH; generated program unit is prefix + generated | B9–25 | build data (other units are named source files, not generated grammar); imported flags/digests are opaque. |
| Includes, zero-initialized ticket/visit/projection declarations; legacy root node table / image initializer | E345–365 | A-1 no-call path, E310–330 selects; node extra fields appended E356–360. |
| Identifiers `[A-Za-z_][A-Za-z_0-9-]*`, resolved qualified names, canonical decimal, JSON string or NULL, octal profile bytes | E159–167,196,214–218,351–360; C739–757,943–947,1197,1224 | Data in strings, not necessarily a valid C identifier; subject digest from opaque exporter, no signature by reading. String grammar is limited by admitted names and profile; not arbitrary JSON escapes. |
| Call path preamble + optional argument_set/producer arrays | C1198–1204 | ordinary route; each size a finite decimal, not a value of Loom. |
| `static const char *const formals_F[]={S,...};`; `static const size_t args_I[]={N,...};` | C1205–1212; C743–745 | formal list for actual call targets; E2 named argument arrays for nonzero arity; empty tuple has NULL args. |
| E2 `static const size_t written[]={N,...,0};` | C1227–1232,913–935 | literal sites in source-written definition/site order, not postorder; sentinel. |
| `static const node nodes[]={...` 16 positional fields (listed below), image (14 fields + 4 E2 fields), const image *a1_image(void) | E345–361, C748–757,1224–1235; H100–125 | reading gives index-bearing graph, not the original program/offer. |
| Optional stack guard helper, noinline function, volatile byte array, size_t loop, byte assignment | E362–363, C1236–1237; H7–11 | actual guard depends on specialized header; not logical fuel. |
| Forward prototypes, root body start, other function body start with C designated initializer; optionally void pass use | C1047–1058,1238–1245; C946–947 | root activation fields initially zero except cells; ordinary frame metadata from run, caller and call witness. |
| a1_open/step/return/move/bind/tail/jump in guarded conditional; jump followed by goto body; receive/close | C1076–1083 | fixed direct calls; false routes to stop, receive false returns false. |
| a1_release normal, reverse sweep cleanup; pass block aggregate copies, source clear, stack guard, target invocation | C1084–1094 | separate statements, transfer after paid call. |
| Legacy ordinary step/release, move/release pair, projection and stop, sweep and root wrapper | E366,369–371,383,385,387,389–395 | E1 no-call route. |
| Labels body/stop; normal project, release projection, finish; fault return; abandon; interrupted projection or false | C1059–1071,417–422 | if path never returns, ordinary end is absent. |
| Analysis enter/select, branches and join; optional int b | A289–303; C1072–1075 | future form of printer but **not reachable** through current check_profile (C342–350); runtime header H214–239 has no enter/select declaration. |
| Diagnostics empty/full, conditional selection by i; projection fallback; wrappers and switch(call) | E396–406, C1117–1146 | lexical names and call indices; no logical operation. |
| Root a1_root wrapper | E395, C1245 | A1_GUARD(stack_entry,fill();) then root. |
| Development-only alternate/extra expressions, assignments, observations, temporary scopes, alternate release/finish forms | E367–394,407–421 | inventoried only as class; not part of healthy subset; unlisted call_twins route E319–322 opaque. Do not expand/exercise planted unsafe paths. |
| source export, subject and configuration | C1182,1194–1197,1247–1258; E344,422–426 | code plus digests; a2_export/a2_subject unlisted, not executed or reconstructed. |

## Grammar implemented in the independent reader

A **fragment** is the contiguous metadata, node array and function-body lines of a healthy no-plant E2 call-route example, deliberately omitting ordinary bundle/image/prefix/helper/diagnostics/prototypes wrapper. It is text evidence, not a complete C unit, not an image, and is not compiled. This limits the card's exact-grammar goal. No claimed access to the actual emitted bytes. Earliest version is frozen before implementing the reader, fixture grammar or controls. All names/integers are small and ASCII; max 1200 lines, 120000 characters, max integer 1000000, 100 nodes/functions/frame entries, only one node array. The reader accepts token-equivalent whitespace within one nonblank line, except strings. It refuses comments, strange lexemes, noncanonical decimal, escapes, unexpected/outside forms, unsafe/unavailable constructs. It does not certify dynamic ownership/metering merely from grammar acceptance.

```
dec := 0 | [1-9][0-9]* ; name := ASCII-name ( . ASCII-name )*
quoted := "name" ; nullable := quoted | NULL
formal := static const char * const formals_N [ ] = { quoted (, quoted)* } ;
children := static const size_t args_N [ ] = { dec (, dec)* } ;
written := static const size_t written [ ] = { [ dec , ]* 0 } ;
node-array := static const node nodes [ ] = { node-row+ } ;
node-row := { quoted, quoted, nullable, op, dec, dec, dec, dec,
              quoted, nullable, dec, dec, dec, args-N-or-NULL,
              formals-N-or-NULL, dec },
op := ENTRY | LOCAL | LITERAL | CALL | LET | ADD | SUB | TUPLE | GET | LENGTH
fragment := formal* children* written node-array function+
function := root-open | callee-open, frame-init, [callee-activation], actions, end
root-open := static __attribute__((noinline)) m1_status root(run *r) {
callee-open := static __attribute__((noinline,unused)) bool definition_N
             (run *r,activation *caller,size_t call,cell *pass) {
root-frame := cell frame[N]={0}; activation f={.cells=frame};
callee-frame := cell frame[N]={0};
callee-activation := activation f={.cells=frame,.number=r->activation,
  .origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,
  .bound=r->prefix,.level=caller->level+1};
actions := entry or receives+close, [body:], ordinary-route, stop-tail
```
Node columns in order H100–109/C748–757: occ, qualified site, literal label or NULL, op, left,right (both 0 for E2), parent, 1-based position (0 at root), definition, callee or NULL, arity, binding, dest, args-ref, formals-ref, binder_site. Index position is a natural, not address. Entry index 0. Parse arrays independently before checking count, name, parent/child and destination consistency. The reader has no source AST input. It reconstructs per-function action lists, call passage cells in order and jump target. The result is a static event/structural/control-flow description, not an evaluated result value.

Action grammar: use fixed delimiters and keywords: `if(!a1_HELPER(r,&f,N)) goto stop;` (open,step,return,move,bind,tail,jump); `if(!a1_receive(r,&f,N,pass+N)) return false;`; `a1_close(r,&f);`; `if(!a1_release(r,&f,N,false)) return BAD;`; `for(size_t i=N;i-->0;) if(!a1_release(r,&f,i,true)) return BAD;`. Call transfer is one contiguous block with a positive-size pass array of frame cells (written order), corresponding `frame[N]=(cell){0};` statements, `A1_GUARD(stack_call,fill();)` then one `if(!definition_F(r,&f,N,pass)) goto stop; }`. If tail jump appears follow it with `goto body;`. Normal root project uses the one guard/return statement from C1060; its release is `SIZE_MAX` and finish is M1_DONE. Callee success uses `return true;`. Stop tail = `stop:`, if fault return BAD, reverse sweep, `a1_abandon(r,&f);`, then root cleanup projection and stopped projection C1067–1068, else `return false;`, closing brace. No analysis branch, zero-arity callee, wrapper definition_0, developer variants or exotic C; mention rather than claim supported. Root and callees both bound by healthy frame checks in the independent expected plan. Reader checks syntax and basic graph/phase relationships and separates relation to expected source plan; no proof of actual host access semantics.

## Tests and independent oracle, frozen before construction
Twenty manually specified ordinary source-shaped cases: leaf local/literal, add/sub, nested arithmetic, empty/single/multiple tuple, get/length, let / shadow-like distinct binder names, let capturing tuple once, two defs with unary and two arguments, nested call, callee returning let, direct self-tail and through-let self-tail (only one static iteration; no actual recursive run). Each example uses source-selected identifiers and hard-written row fields, array/effect indices and action ordering; common header/footer templates merely abbreviate repeated lines. For each, a separate recursive plan derivation from a small hand notation assigns postorder indices, binder order, shared let body destination, left-to-right visits, reverse releases, ordinary callee/argument vectors and self-tail jump. No using the actual printer or its plan. Compare the full parsed fragment descriptor (array rows, children, formals, written indices, functions/frame sizes/action and pass payload). Expected source text generated neither from reader nor printed fixture data. Exactly 20 positives. Report differences, not tune. For each positive add one benign textual grammar-refusal control (invalid closing punctuation or lexical token on declaration only; never execute/compile) and one comparison to next separately valid fixture (returns a different static plan); count 40. Keep ordinary controls (text fragments only). No unsafe C, abnormal pointer/release or malformed execution-image cases; abstract safety obligations are discussed only as invariants, not executable faults. Classify the 20 E3 starts after freeze by profile; C347–348 withholds E3 so no actual E3 printed source/fixture run. No claims from reference capture.
