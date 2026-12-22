# Function and relation trial

SOURCE: prior 0207 FORM-TRIAL.md at its sealed delivery; its corrected
definition R8–17 and original E3/EDITION.md L25–26,38,46–47,49,51,59,65,67.
LET.md L5–13, TUPLE.md L9–21. The price profile has standing as a trial,
not newly adopted law. The additional exact arity condition is explicit
in E3 L15 and CALL.md L3,11; entry is unary (ENTRY.md L3,7–13).

## Try the direct evaluation function

Write E(e, ctx, H, s) = (Return(x) or Cut(t), s'). Use a disjoint value/stop
result, not an arbitrary failure. For Let b := e in v:
1. Evaluate e in (ctx, H + Let(init)).
2. On Cut return the original Cut and s', no extension.
3. On Return(x), append the one structural extension at the same activation;
   evaluate v under ctx[b↦x.name], H + Let(body,x). Forward its result and
   restore the outer scope. Its origin is the body's actual origin.

For Tuple es:
1. Evaluate its finite list of operands consecutively, each in H + Tuple(j,
   completed) with increasing j. On Cut forward without another Quote.
2. On completed vector xs, call Q with quote
   (sum(h(xs)) + |xs| + 1, |xs| + 1), using the same shared kernel; on a
   successful formation use existing name or create one on committed miss.

This is the short prior shape, but a direct Lean function needs a well-founded
termination argument not simply structural recursion on e: CALL can revisit
a definition. Two nested recursive functions (expression and list) each
also need to account for paid events and pending state. A proof of the
bound should *not* multiply W by a guessed host instruction price.

## Try the transition relation

A complete start is a machine state. Its transition either (i) reaches an
event, (ii) pushes/pops/updates a continuation, or (iii) finishes. For a let,
push Let(init); on a returned initializer pop it, append the extension and
push Let(body,x); on returned body pop and forward. For tuple, push the
ordered collector; each returning child either visits the next or closes the
collector and puts the completed vector at the ready state. Only the ready
state invokes Q. A cut itself is a terminal state and needs no unwinding
events; its saved pending snapshot remains observable. This is not a
runtime stack or a physical cleanup assertion.

Choose the deterministic transition function next, and the inductive graph
Runs as its mathematical execution relation. The function is total because
it performs **one** transition, not unbounded evaluator recursion.
runFor has metalevel transition fuel; insufficient fuel returns none, which
is never a program result. A relation remains useful for theorem induction.
Candidate Lean proofs let_install and last_field are definitional reductions.
They assert the transition's result control on two syntax forms, not
all bytes of all runs.

## Same case, both readings

Carry the prior let/tuple shape but assume the tuple T=(1,) is a legitimate
rooted seed (for example admitted through the builtin pool). This extra
premise is essential; an unrelated unrooted compound label is not silently
inserted. Body let y=tuple(local x) in local y; input x is natural 1, initial
grant (5,1), no marker. Selection tuple. Site ids entry/init-read/tuple/body
are distinct. Work paid at entry and x read, both (1,0), leaving (3,1).
The tuple quote (3,2) refuses construction with deficits (0,1), no hold,
no debit, no new name, no extension or body read. The previous interned
name T cannot change its quote. Terminal log is exactly two committed
events plus one refused tuple event; cumulative (2,0), remaining (3,1),
sample debit (0,0), available (3,1). The refused event's pending snapshot
has let-initializer open; tuple's field vector is complete and its own
collector closed. With (4,1) the same quote has deficits (1,1) and work
primary. With (5,2) tuple commits, but body local would still cut for work;
(6,2) returns T.

**Correspondence proof on let.** In the direct function the call of the
initializer is a prefix evaluation with H extended. In the transition
presentation it is the same evaluation with Let(init) frame on stack;
pendingFrame reads that as the same H token. By definition of next the
first returned initializer reaches returnTo, whose initLet clause:
(1) appends the same binding record; (2) sets context [binder↦name]; (3)
enters the same body with the Let(body,x) frame; no changed allowances,
paid counters, names or sample. On return its bodyLet clause forwards the
same pair name/origin. If cut in either sub-run, final ctrl is cut and there
is no continuation step. Thus for every admitted pair of initializer/body
traces in this form, structural composition and all records agree; no base
formula need be duplicated. Tuple uses last_field similarly: argument
collection pops before Q and preserves ordered operands; no hold until
the full pair is affordable. This proof is by decomposition of the
single-step definition, not a checked Lean theorem or proof of E3 bytes.

More generally, for runFor start f m = some n, induction on f gives Runs
start m n. If final already, halt constructor; else f>0 and next reduces
one transition, apply induction hypothesis and advance. Conversely for a
finite Runs derivation of length r (number of advance nodes), runFor on
fuel ≥r equals some n by induction on that derivation. Fuel counts transitions
only, so changing it above r cannot affect any recorded W/C or name.
The Lean file supplies the forward proof candidate; the converse is a
paper result. Lean NOT RUN.
