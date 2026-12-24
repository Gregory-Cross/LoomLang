# Final kernel statement inventory for 07 (statement-only)

All types refer to bound LoomE3 definitions; `P` arbitrary Program and `c`, `k`, `e` are Control, List Frame, End. Intrinsic P c k e is a finite derivation by halt, move and pay using the exact plan P c k; every paid transition proceeds without budget/schedule choice. It is not the finite-budget evaluator.

- Intrinsic.unique: Intrinsic P c k e → Intrinsic P c k e' → e=e'.
- Intrinsic.of_ends: Ends P none a o → o.result.isCut=false → Intrinsic P a.control a.stack o.result.
- Intrinsic.funded: Intrinsic P c k e → ∃ p:Pair, ∀ b t, ∃ t', Ends P none ⟨c,k,b+p,t⟩ ⟨e,b,t'⟩.
- Intrinsic.not_cut, Intrinsic.not_interrupted: finite intrinsic ending cannot be a cut or any interrupted i out.
- Program.ending P f vs : Option End, chooses the unique finite intrinsic ending at transfer f vs with empty pending stack, otherwise none.
- ending_iff_ends: P.ending f vs = some e ↔ e.isCut=false ∧ ∃ b o, Ends P none ⟨transfer f vs, [], b, []⟩ o ∧ o.result=e.
- ending_returned_iff: P.ending f vs = some (returned v) ↔ P.value f vs = some v.
- ending_of_run: Runs P σ x b o → o.result.finished=true → P.ending P.entry [x]=some o.result.
- runs_of_ending: P.ending P.entry [x]=some e → ∃ b o, Runs P none x b o ∧ o.result=e.
- endingAt_move/pay/halt: on exact plan move or pay, P.endingAt current = P.endingAt successor; on halt e, result some e.
- ending_plain: exact definition lookup and plain body e → P.ending f vs = P.endingAt (eval vs e) [].
- ending_ruled: exact definition lookup and ruled rs → P.ending f vs = match firstMatch rs vs with some (bs,e) => P.endingAt (eval bs e) [] | none => some (failed f vs).

Program07 exact source: main index 0, minus 1; first rule matches order.1 with empty payload and two variables then literal zero; second matches order.2 with empty payload and two variables then sub. Exact source term generated independently from bound JSON; source_exact proves equality to proof term.

a(x)=(getEvent x (nat 0)).2; b(x)=(getEvent x (nat 1)).2; cmp(a,b)=(primEvent compare a b).2; request(a,b)=[cmp(a,b),a,b].
answer(x)=match a(x),b(x) with nat m,nat n => if n≤m then returned(nat(m−n)) else failed 1 request | _,_ => failed 1 request.

tail(a,b)=if both natural m,n and m=n then (1,0), else if n<m then (2,0)+sub quote price, otherwise (0,0).
price(x)=(10,0)+get0 quote price+get1 quote price+compare quote price+tail(a(x),b(x)).

ShelfSeven.behaves (x : Value) : Behaves program none x (answer x) (price x).
ShelfSeven.ending (x : Value) : program.ending program.entry [x] = some (answer x).
ShelfSeven.any_run {x σ k o} (h : Runs program σ x k o) :
  (price x ≤ k ∧ o.result = answer x ∧ total o.trace = price x ∧ k = price x + o.bal) ∨
  (¬ price x ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out.
ShelfSeven.answer_finished (x : Value) : (answer x).finished = true.

No adequate allowance, admitted shape, deterministic schedule, or "already returned" hypothesis in whole-run theorem. Program input is an arbitrary finite LoomE3 Value, not raw unadmitted document. With no interrupt and adequate grant it necessarily returns exact natural difference or fails at minus with exact argument vector; no malformed semantic answer. E3's empty held set is the bound failure representation (no held field in Lean End). Exact event records, failure host/transport/accesses, and byte correspondence to actual native evaluator are outside this theorem.
