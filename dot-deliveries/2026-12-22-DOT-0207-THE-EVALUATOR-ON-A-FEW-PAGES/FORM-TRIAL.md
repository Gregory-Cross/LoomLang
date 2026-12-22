# Form trial (before opening the frozen starts)

SOURCE: E3/EDITION.md 19–54, 57–71 and TUPLE.md 11–21, LET.md 5–13.
The paper start is an admitted unary top(x), with x the pooled natural 1, and
a pooled tuple T=(1,). Body let y=tuple(local x) in local y. The tuple already
has a logical name T in the admitted pool. Grant (4,1). No interruption.
Entry pays (1,0); local x pays (1,0); tuple formation asks (3,2), so with
(2,1) remaining it is one short on both axes, work primary. For a one-unit
construction shortfall alone use (5,1); after entry and x read the pair is
(3,1). Quote=(3,2), work sufficient, construction short by one. The existing
name T does not help: no Commit, no newly bound y, no body read. Paid prefix
two events; remainder (3,1), selected tuple debit (0,0).

1. Small steps: (let y=tuple(x) in y, env, (4,1)) after paid entry;
   push let-init continuation; push tuple field continuation; paid x gives
   1 at (3,1); collect field (1) and pop field frame; attempt tuple Quote;
   PairCheck fails -> discard pending let-init, end original cut.
   Explicit intermediate phases help an interruption and exact observation;
   but every structural push/pop needs rules (no events), and every stop
   needs a continuation unwinder. The printed transitions can obscure the
   governing charge.
2. Big evaluation with state: E(let y=e in b,σ) first E(e,σ); E(tuple(x),σ)
   first E(x,σ), then Q; Q returns Cut(c,tuple,σ′), not a value. Bind and body
   are conditional on Return. E forwards precisely that Cut, with σ′'s two
   commits. Cost/account induction is easy; to record partial child lists,
   hang an explicit pending-work parameter on E. Without it, two different
   child positions could give the same stopped record. General big-step
   proof of termination also needs a separate measure.
3. Stack of open work: top, Let(init), Tuple(field 0), Local(x); replace local
   frame by returned 1 with origin #2; close child frame, keep let pending;
   attempt tuple, mark refused; unwind to top without binding y. Loop
   semantics naturally describes exact phase and ownership at stop. It is
   precise but invites a lot of implementation-specific moves.
INFERENCE: 2 with explicit *logical* pending continuations and a phased event
kernel fits this slice best. It preserves compositional equations, while a
phase interruption can see the same state as a small-step trace. A machine
model still needed separately to demonstrate physical stack/capacity and
delivery. Numbering, record field spellings and JSON are separate projection
rules rather than premises of meaning.
