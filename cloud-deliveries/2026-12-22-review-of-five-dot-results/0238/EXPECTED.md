# 0238 · What I expected before opening the arguments

Read first: AGENTS.md; evaluator pages ENTRY, CALL, LET, OUTCOME; PROGRAM-INPUT; EDITION E3 (E3-a, E3-b);
the definitions (not the proofs, PROOFS.md, REPORT.md or More/Lifting) in the delivered CoreRepaired.lean.
The page "short definition" itself (cards 0207, 0221, 0222) is not in the repository: only its Lean text in the delivery is.

## Statements, as CoreRepaired.lean 707-743 writes them
- ExactlyOne s: some final machine is reached, its control is cut, returned or preEntry (NOT `outside`), and it is the only one.
- SufficientGrant s: if s returns, having spent (w,c), then every grant k >= (w,c) in both parts also returns, with the same
  record up to shifted balances. k may be smaller than, or not comparable with, the grant of s.

## What must hold
1. ExactlyOne is false for an arbitrary Start; it needs premises. Smallest breakers, each needs a premise:
   a. a site that is its own child: `let` at l with init l. Let is unpaid, so the run is silent and endless even with W=0 after entry.
      The same for a tuple or call whose first argument is itself. So the written sites must be acyclic, in every reached definition.
   b. missing root or child site; unbound local; missing literal; literal, offered or none name without a key: `outside`.
   c. arity: no top definition, top not unary, a call of wrong or zero arity: `outside`.
   d. a duplicated origin at a call quote ("assignment premise"): must be shown impossible from the way origins are made.
2. A recursive definition must NOT be excluded: a call costs 1 work, so work bounds the number of bodies entered.
3. Rank: any bound has to pay for the largest body that one paid call can bring in. The bound M must range over all definitions
   (or all reachable from top), counted as an unfolded tree: a site used twice (`add a a`, allowed by E3) counts twice.
   Dead definitions with cycles do not matter if M ranges only over reachable ones; a call target must stay in the range.
4. Steps that pay nothing: let entry, starting an argument list, taking a returned value into a frame, leaving let body, leaving callee,
   the last `ret` with an empty stack. Every one has to lower the structural debt by at least 1; every step ending in a
   stop too, or be treated as final.
5. SufficientGrant should be TRUE FOR EVERY Start, with no admission premise: the returning run itself shows that nothing went outside,
   and the second run copies it as long as spent + price <= k, which follows since spending only grows.
   Exception to look for: a record field that holds a balance but is not erased by `stripBalances` (deficits, widthEvidence.creditC,
   StopInfo). In a paid event deficits are reset to (0,0) and widthEvidence is none, so I expect no exception.
6. Larger grant, earlier record: for a run stopped by an allowance under g, and g <= g', the events paid before the stop are the same
   with shifted balances. The stop row itself is NOT a prefix (its deficits, stop and evidence differ), and the site it stopped at may go on.
   For g and g' not comparable neither record needs to be a prefix of the other as wholes, but the shorter paid prefix is common:
   the two records agree up to the first refusal in either.
   The stop kind can change (work to construction) between comparable grants: g=(0,0), g'=(9,0).
7. A host stop at a scheduled visit is the same under a larger grant only if that visit is reached.

## Smallest cases to try
one-site bodies (local, literal, empty tuple); let; nested let as last body; call in argument; self call `f(x)=f(x)` (endless but for work);
`add a a`; get inside/outside; length of a natural; host stop at each of three phases; grants in a small square, all pairs.

## Vacuity questions for Lifting.lean
Are the hypotheses met by an actual run of the machine (give a witness)? Do they contain the conclusion? Is the step relation Core's `next`?
