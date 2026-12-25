import Shelf4.Code.Proved
/-
What the program of edition 4 accepts, step by step, in both directions: `Same.lean` compares it with that of edition 3 (`Old.lean`).
-/
namespace LoomE4.ShelfCode
open LoomE3 (loop_run loop_end loop_all sumTo sumTo_succ sumTo_congr sumTo_eq_zero)
open LoomE3.ShelfCode (Binary binary_of part part_lt part_succ ones word Least least_of_ones row_binary)
set_option maxRecDepth 100000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
set_option maxHeartbeats 20000000

theorem vec_good {n:Nat} {w:List Nat} (hw:Binary n w) :
    Is Yes (program.value 6 [row w,.nat n]) := by
  open_body vecBody
  have hl:(lengthEvent (row w)).2=.nat n:=by simp [row,lengthEvent,hw.1]
  rw [hl,eq_ask]
  simp only [Option.bind_some,if_known,ite_true]
  apply (loop_all (n:=n) (G:=fun i=>at_ w i≤1) (F:=fun i=>Is Yes (program.value 5 [row w,.nat n,.nat i])) ?_).2
  · intro i hi;change LoomE3.at_ w i≤1;have hh:=hw.at_lt i;omega
  · intro i
    open_body vecScanBody
    judge
    by_cases hi:i<n
    · simp only [hi,get_row (hw.1 ▸ hi),Value.nat.injEq,exists_eq_left',and_true,true_and]
    · simp [hi]

theorem vec_spec {X:Value} {n:Nat} : Is Yes (program.value 6 [X,.nat n]) ↔ ∃ w,X=row w∧Binary n w :=
  ⟨vec_yes,fun ⟨w,e,h⟩=>e ▸ vec_good h⟩

theorem matrix_good {n:Nat} {G:List (List Nat)} (hG:∀ w∈G,Binary n w) :
    Is Yes (program.value 8 [rows G,.nat G.length,.nat n]) := by
  open_body matrixBody
  have hl:(lengthEvent (rows G)).2=.nat G.length:=by simp [rows,lengthEvent]
  rw [hl,eq_ask]
  simp only [Option.bind_some,if_known,ite_true]
  apply (loop_all (n:=G.length) (G:=fun i=>Binary n (G[i]?.getD []))
    (F:=fun i=>Is Yes (program.value 7 [rows G,.nat G.length,.nat n,.nat i])) ?_).2
  · intro i hi;exact row_binary hG hi
  · intro i
    open_body matrixScanBody
    judge
    by_cases hi:i<G.length
    · simp only [hi,Nat.ne_of_lt hi,get_rows hi,vec_spec,true_and,or_false]
      constructor
      · rintro ⟨⟨w,he,hw⟩,h⟩
        rw [←row_inj he] at hw;exact ⟨hw,h⟩
      · rintro ⟨hw,h⟩;exact ⟨⟨_,rfl,hw⟩,h⟩
    · simp [hi]

theorem matrix_spec {X:Value} {n m:Nat} :
    Is Yes (program.value 8 [X,.nat m,.nat n]) ↔ ∃ G,X=rows G∧G.length=m∧∀ w∈G,Binary n w := by
  constructor
  · exact matrix_yes
  · rintro ⟨G,rfl,rfl,hG⟩;exact matrix_good hG


theorem wordScan_spec {n t:Nat} {G:List (List Nat)} {c x:List Nat}
    (hG:∀ w∈G,Binary n w) (hc:Binary G.length c) (hx:Binary n x) :
    program.value 12 [rows G,row c,row x,.nat G.length,.nat n,.nat 0,.nat 0]=some (.nat t) ↔
      sumTo (at_ x) n=t ∧ ∀ i,i<n→part G (fun r=>at_ c r=1) i G.length=at_ x i := by
  have hn:¬ (Value.none=.nat t):=nofun
  have key := (loop_end (n := n) (E := fun i => sumTo (at_ x) i = t)
    (F := fun i => Is (· = .nat t) (program.value 12 [rows G, row c, row x, .nat G.length, .nat n, .nat i, .nat (sumTo (at_ x) i)]))
    (G := fun i => part G (fun r => at_ c r = 1) i G.length = at_ x i) (fun i => by
      open_body wordScanBody
      simp only [is_cmp (S := (· = .nat t)) hn, is_if (S := (· = .nat t)) hn, is_some, reduceCtorEq, and_false, false_or, Value.nat.injEq,
        exists_and_left, exists_eq_left', add_nat]
      by_cases hi : i < n
      · simp only [get_row (hx.1 ▸ hi), colParity_value hG hc.1 hi, Option.bind_some, eq_value, eq_yes, Value.nat.injEq, exists_eq_left', add_nat, ← sumTo_succ,or_false]
      · simp only [hi, false_and,or_false]) 0)
  simpa [Is,sumTo] using key

theorem wordProof_spec {n t:Nat} {G:List (List Nat)} {W:Value} (hG:∀ w∈G,Binary n w) :
    program.value 13 [rows G,.nat G.length,.nat n,W]=some (.nat t) ↔
      ∃ c x,W=rows [c,x] ∧ Binary G.length c ∧ Binary n x ∧ sumTo (at_ x) n=t ∧
       ∀ i,i<n→part G (fun r=>at_ c r=1) i G.length=at_ x i := by
  have h0:¬ (Value.none=.nat t):=nofun
  have heq : program.value 13 [rows G,.nat G.length,.nat n,W]=some (.nat t) ↔ Is (· = .nat t) (program.value 13 [rows G,.nat G.length,.nat n,W]) := by simp [Is]
  rw [heq]
  open_body wordProofBody
  simp only [is_if (S := (· = .nat t)) h0, is_some, reduceCtorEq, and_false, false_or, eq_yes,length_nat,vec_spec]
  cases W with
  | nat a=>simp [rows]
  | case ch j v=>simp [rows]
  | tuple vs=>
    simp only [lengthEvent,Value.nat.injEq]
    by_cases hlen:vs.length=2
    · obtain ⟨a,b,rfl⟩:∃ a b,vs=[a,b] := by
        rcases vs with _|⟨a,_|⟨b,_|⟨z,zs⟩⟩⟩ <;> simp at hlen ⊢
      simp only [List.length_cons,List.length_nil,Nat.reduceAdd,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ]
      constructor
      · rintro ⟨_,⟨c,rfl,hc⟩,⟨x,rfl,hx⟩,h⟩
        have hh:program.value 12 [rows G,row c,row x,.nat G.length,.nat n,.nat 0,.nat 0]=some (.nat t):=by simpa [Is] using h
        obtain ⟨ht,hs⟩:=(wordScan_spec hG hc hx).1 hh
        exact ⟨c,x,rfl,hc,hx,ht,hs⟩
      · rintro ⟨c,x,e,hc,hx,ht,hs⟩
        simp only [rows,List.map_cons,List.map_nil,Value.tuple.injEq,List.cons.injEq,and_true] at e
        rcases e with ⟨rfl,rfl⟩
        exact ⟨⟨_,⟨_,rfl,rfl⟩,rfl⟩,⟨c,rfl,hc⟩,⟨x,rfl,hx⟩,by simpa [Is] using (wordScan_spec hG hc hx).2 ⟨ht,hs⟩⟩
    · constructor
      · rintro ⟨⟨_,⟨_,e,hl⟩,he⟩,_⟩;cases e;omega
      · rintro ⟨c,x,e,_⟩;have hz:=congrArg (fun v=> (lengthEvent v).2) e;simp [rows,lengthEvent] at hz;omega

theorem plainWord_good {n:Nat} {x y z:List Nat} (hx:Binary n x) (hy:Binary n y) (hz:z.length=n)
    (he:∀ i,i<n→at_ z i=(at_ x i+at_ y i)%2) :
    program.value 15 [row x,row y,row z,.nat n,.nat 0,.nat 0]=some (.nat (sumTo (at_ z) n)) := by
  have h:=loop_run (n:=n) (F:=fun i p=>program.value 15 [row x,row y,row z,.nat n,.nat i,.nat p])
    (st:=sumTo (at_ z)) (fun i hi=>by
      open_body plainWordBody
      simp only [cmp_nat,hi,ite_true, get_row (hx.1 ▸ hi),get_row (hy.1 ▸ hi),get_row (hz ▸ hi),xor_value (hx.at_lt i) (hy.at_lt i),
        Option.bind_some,eq_value,eq_ask,he i hi,ite_true,if_known,add_nat,sumTo_succ]
      rfl)
  refine h.trans ?_
  open_body plainWordBody
  simp only [cmp_nat,Nat.lt_irrefl,ite_false,ite_true]

theorem plainPair_good {n d:Nat} {x y z:List Nat} (hx:Binary n x) (hy:Binary n y) (hz:z.length=n)
    (he:∀ i,i<n→at_ z i=(at_ x i+at_ y i)%2)
    (hd:sumTo (at_ z) n=0∨d≤sumTo (at_ z) n) :
    Is Yes (program.value 16 [row x,row y,row z,.nat n,.nat d]) := by
  open_body plainPairBody
  have hlen:(lengthEvent (row z)).2=.nat n:=by simp [row,lengthEvent,hz]
  rw [hlen,eq_ask]
  simp only [Option.bind_some,if_known,ite_true,plainWord_good hx hy hz he]
  have hd0:0≤sumTo (at_ z) n:=Nat.zero_le _
  rcases hd with h|h
  · simp [eq_value,le_value,ask,cmp,tr,Is,Yes,onCase,h]
  · by_cases h0:sumTo (at_ z) n=0
    · simp [eq_value,le_value,ask,cmp,tr,Is,Yes,onCase,h0]
    · simp [eq_value,le_value,ask,cmp,tr,Is,Yes,onCase,h0,show 0<sumTo (at_ z) n by omega,show ¬ sumTo (at_ z) n < 0 by omega]
      have hcase:d<sumTo (at_ z) n∨d=sumTo (at_ z) n:=by omega
      rcases hcase with he|he <;> simp [he,onCase,tr,Yes]

theorem plainPair_spec {n d:Nat} {x y:List Nat} {Z:Value}
    (hx:Binary n x) (hy:Binary n y) :
    Is Yes (program.value 16 [row x,row y,Z,.nat n,.nat d]) ↔
    ∃ z,Z=row z ∧ z.length=n ∧ (∀ i,i<n→at_ z i=(at_ x i+at_ y i)%2) ∧
      (sumTo (at_ z) n=0∨d≤sumTo (at_ z) n) :=
    ⟨plainPair_yes hx hy,fun ⟨z,e,hz,he,hd⟩=>e ▸ plainPair_good hx hy hz he hd⟩

theorem pairLoop_spec {n d p:Nat} {W Y:Value} :
    Is Yes (program.value 17 [W,Y,.nat p,.nat p,.nat n,.nat d,.nat 0]) ↔
    ∀ k,k<p→Is Yes (program.value 16 [W⟦k⟧,Y,W⟦p+k⟧,.nat n,.nat d]) := by
  exact (loop_all (n := p) (F := fun k => Is Yes (program.value 17 [W, Y, .nat p, .nat p, .nat n, .nat d, .nat k])) fun k => by
    open_body pairLoopBody; judge)

theorem blocks_step {n d j p:Nat} {G:List (List Nat)} {W:Value} :
    Is Yes (program.value 18 [W,rows G,.nat n,.nat G.length,.nat d,.nat j,.nat p]) ↔
      (j<G.length ∧ Is Yes (program.value 17 [W,row (G[j]?.getD []),.nat p,.nat p,.nat n,.nat d,.nat 0]) ∧
        Is Yes (program.value 18 [W,rows G,.nat n,.nat G.length,.nat d,.nat (j+1),.nat (p+p)])) ∨ (j=G.length ∧ (lengthEvent W).2=.nat p) := by
  open_body blocksBody; judge
  by_cases hj:j<G.length
  · simp [hj,Nat.ne_of_lt hj,get_rows hj]
  · simp [hj,length_nat]

theorem plain_spec {n d:Nat} {G:List (List Nat)} {W:Value} :
    Is Shown (program.value 19 [rows G,.nat n,.nat G.length,.nat d,W]) ↔
      ((lengthEvent W).2=.nat (2^G.length)) ∧
      (∃ z,W⟦0⟧=row z ∧ Binary n z ∧ sumTo (at_ z) n=0) ∧
      Is Yes (program.value 18 [W,rows G,.nat n,.nat G.length,.nat d,.nat 0,.nat 1]) := by
  open_body plainBody
  simp only [pow2_value,Option.bind_some,is_if not_shown_none,is_some,not_shown_no,and_false,false_or,shown,vec_spec,eq_yes,exists_eq_left',exists_and_left]
  constructor
  · rintro ⟨hlen,⟨z,hz,hbz⟩,hw,hb,_⟩
    rw [hz,weight_value hbz.1,Option.bind_some,Option.bind_some,eq_value,eq_yes] at hw
    obtain ⟨_,h,h'⟩:=hw
    cases h';injection h with h
    obtain ⟨_,he,hp⟩:=hlen;cases hp;exact ⟨he,⟨z,hz,hbz,h⟩,hb⟩
  · rintro ⟨hlen,⟨z,hz,hbz,hw⟩,hb⟩
    refine ⟨⟨_,hlen,rfl⟩,⟨z,hz,hbz⟩,?_,hb,?_⟩
    · rw [hz,weight_value hbz.1,Option.bind_some,Option.bind_some,eq_value,eq_yes,hw]
      exact ⟨_,rfl,rfl⟩
    · simp

theorem check_extract {v:Value} (h:program.value 37 [v]=some yes) :
    ∃ n G d w l,v=question n G d w l ∧ 0<n ∧ 0<d ∧
      (∀ r∈G,Binary n r) ∧ program.value 13 [rows G,.nat G.length,.nat n,w]=some (.nat d) ∧
      Is Shown (program.value 19 [rows G,.nat n,.nat G.length,.nat d,l]) := by
  have h : Is Shown (program.value 37 [v]) := ⟨_, h, rfl⟩
  revert h
  open_body checkBody
  simp only [is_if not_shown_none, is_bind, is_some, not_shown_no, shown, strong_not, Nat.add_one_ne_zero, false_and, and_false, false_or, or_false,
    eq_yes, le_yes, lt_yes, eq_no, length_nat]
  rintro ⟨⟨_, ⟨vs, rfl, hl⟩, h6⟩, ⟨_, n, _, hn, _⟩, -, ⟨_, d, _, hd, _⟩, -, hG, -, ⟨_, _, h0, hd', hp⟩, w, hw, -, -, ⟨t, rfl, ht⟩, ⟨_, hk, h'⟩, h''⟩
  cases h6; cases h'; cases h0
  obtain ⟨a, b, c, k, e, f, rfl⟩ : ∃ a b c k e f, vs = [a, b, c, k, e, f] := by
    rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨k, _ | ⟨e, _ | ⟨f, _ | ⟨g, vs⟩⟩⟩⟩⟩⟩⟩ <;> simp at hl ⊢
  simp only [getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ] at hn hd hd' hG hw ht hk h''
  subst hn hd hk
  cases hd'; cases ht
  cases b with
  | nat _ | «case» _ _ _ =>
    revert hG; open_body matrixBody; judge
    rintro ⟨⟨_, ⟨_, h, _⟩, _⟩, _⟩; cases h
  | tuple vs =>
    obtain ⟨G, h, hl, hb⟩ := matrix_yes hG
    rw [h] at hw h''
    simp only [rows, lengthEvent, List.length_map] at hw h''
    have hn:0<n := by
      by_cases hn0:n=0
      · obtain ⟨c,x,_,_,_,he,_⟩:=(wordProof_spec hb).1 hw
        rw [hn0] at he
        simp [sumTo] at he
        omega
      · omega
    exact ⟨n,G,d,e,f,by rw [h];rfl,hn,hp,hb,hw,h''⟩

theorem check_accept {n d:Nat} {G:List (List Nat)} {w l:Value}
    (hn:0<n) (hd:0<d) (hG:∀ r∈G,Binary n r)
    (hw:program.value 13 [rows G,.nat G.length,.nat n,w]=some (.nat d))
    (hl:Is Shown (program.value 19 [rows G,.nat n,.nat G.length,.nat d,l])) :
    program.value 37 [question n G d w l]=some yes := by
  have heq : program.value 37 [question n G d w l]=some yes ↔ Is Shown (program.value 37 [question n G d w l]) := by simp [Is,Shown]
  rw [heq]
  open_body checkBody
  simp only [is_if not_shown_none, is_bind, is_some, not_shown_no, shown, strong_not, Nat.add_one_ne_zero, false_and, and_false, false_or, or_false,
    eq_yes, le_yes, lt_yes, eq_no, length_nat, question,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,rows,lengthEvent,List.length_map,
    Value.nat.injEq,exists_eq_left',exists_eq_left]
  -- explicit condition witnesses after the existing source contraction
  simp [hn,hd]
  exact ⟨matrix_good hG,_,hw,⟨_,rfl,hd⟩,rfl,hl⟩
end LoomE4.ShelfCode
