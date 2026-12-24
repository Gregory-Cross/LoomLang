import Shelf4
open LoomE4
/- Complete main theorem headers, with literal input/positive result and mathematical meaning. -/
section PrimeClaims
open LoomE4.ShelfPrime LoomE3.ShelfPrime
example (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs LoomE4.ShelfPrime.program σ v k o)
    (hy : o.result = .returned (.case ⟨"prime", 1⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (c : Value), v = .tuple [.nat n, .case ⟨"claim", 3⟩ 0 c] ∧
       2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  LoomE4.ShelfPrime.primeRun σ v k o h hy
example (v : Value) : (∃ σ k o, Runs LoomE4.ShelfPrime.program σ v k o ∧ o.result = .returned LoomE4.ShelfPrime.yes) ↔
    ∃ n c, v = LoomE4.ShelfPrime.question n c ∧ LoomE4.ShelfPrime.Good n c := LoomE4.ShelfPrime.yes_iff_good v
example (n : Nat) (c : Value) (h : LoomE4.ShelfPrime.Good n c) :
    ∃ p : Pair, Returns LoomE4.ShelfPrime.program (LoomE4.ShelfPrime.question n c) LoomE4.ShelfPrime.yes p :=
  LoomE4.ShelfPrime.accepts h
example (x:LoomE3.Value) :
 (∃ σ k o, LoomE3.Runs LoomE3.ShelfPrime.program σ x k o ∧ o.result=.returned LoomE3.ShelfPrime.yes) ↔
 (∃ σ k o, LoomE4.Runs LoomE4.ShelfPrime.program σ (BothEditions.lift x) k o ∧ o.result=.returned LoomE4.ShelfPrime.yes) :=
  BothEditions.same_yes x
-- The mathematical certificate is not an unspecified assumption.
example (n : Nat) (c : Value) : LoomE4.ShelfPrime.Good n c ↔ n = 2 ∧ c = .case ⟨"pcert", 2⟩ 0 (.tuple []) ∨
    ∃ (g : Nat) (fs : List Value), c = .case ⟨"pcert", 2⟩ 1 (.tuple [.nat g, .tuple fs]) ∧ 2 < n ∧ 1 < g ∧ g < n ∧ 0 < fs.length ∧
      LoomE4.ShelfPrime.GoodRows n g fs 0 1 1 ∧ g ^ (n - 1) % n = 1 :=
  ⟨fun h => by cases h with | leaf => exact .inl ⟨rfl,rfl⟩ | node h1 h2 h3 h4 h5 h6 => exact .inr ⟨_,_,rfl,h1,h2,h3,h4,h5,h6⟩,
   fun h => by rcases h with ⟨rfl,rfl⟩ | ⟨g,fs,rfl,h1,h2,h3,h4,h5,h6⟩; exact .leaf; exact .node h1 h2 h3 h4 h5 h6⟩
example (n g : Nat) (fs : List Value) (i prev acc : Nat) :
    LoomE4.ShelfPrime.GoodRows n g fs i prev acc ↔ i = fs.length ∧ acc = n - 1 ∨
      ∃ (q k t : Nat) (c : Value), fs[i]? = some (.tuple [.nat q,.nat k,.nat t,c]) ∧ prev < q ∧ 0 < k ∧ q*t=n-1 ∧
      g^t%n≠1 ∧ LoomE4.ShelfPrime.Good q c ∧ acc*q^k≤n-1 ∧ LoomE4.ShelfPrime.GoodRows n g fs (i+1) q (acc*q^k) :=
  ⟨fun h => by cases h with | done => exact .inl ⟨rfl,rfl⟩ | next h1 h2 h3 h4 h5 h6 h7 h8 => exact .inr ⟨_,_,_,_,h1,h2,h3,h4,h5,h6,h7,h8⟩,
   fun h => by rcases h with ⟨rfl,rfl⟩ | ⟨q,k,t,c,h1,h2,h3,h4,h5,h6,h7,h8⟩; exact .done; exact .next h1 h2 h3 h4 h5 h6 h7 h8⟩
end PrimeClaims

section PellClaims
open LoomE3.Pell LoomE3.Pell501 LoomE4.Pell576
example (v:Value) (σ:Schedule) (k:Pair) (o:Outcome) (hr:Runs program σ v k o)
    (hy:o.result=.returned (.case ⟨"pell",3⟩ 0 .empty)) :
    ∃ d a0 x y rs, v=inputV d a0 x y rs ∧ floorBound d a0 ∧ checkedRows d a0 (LoomE3.Pell.start a0) rs ∧
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧ ∀ X Y:Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X :=
  smallestRun v hr hy
example (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) :
    inputV d a0 x y rs=.tuple [.nat d,.nat x,.nat y,.nat 0,.nat a0,.tuple (rs.map fun r=>.tuple [.nat r.1,.nat r.2.1,.nat r.2.2])] := rfl
example (d a0:Nat) : floorBound d a0 ↔ a0*a0<d ∧ d<(a0+1)*(a0+1) := Iff.rfl
example (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) (hf:floorBound d a0)
    (hc:checkedRows d a0 (LoomE3.Pell.start a0) rs) (hy:0<y) (hs:x*x=d*y*y+1)
    (hl:∀X Y:Nat,0<Y→X*X=d*Y*Y+1→y≤Y∧x≤X) :
    ∃ p, Returns program (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) p :=
  acceptsLeast d a0 x y rs hf hc hy hs hl
example (v:Value) : program.value program.entry [v]=some yes ↔
    ∃ d a0 x y rs, v=inputV d a0 x y rs ∧ 0<a0 ∧ floorBound d a0 ∧ checkedRows d a0 (LoomE3.Pell.start a0) rs ∧ answer d a0 rs.length=(x,y) :=
  positive_iff v
example (v:LoomE3.Value) :
    (∃ σ k o, LoomE3.Runs LoomE3.Pell576.program σ v k o ∧ o.result=.returned LoomE3.Pell576.yes) ↔
    (∃ σ k o, LoomE4.Runs LoomE4.Pell576.program σ (BothEditions.lift v) k o ∧ o.result=.returned LoomE4.Pell576.yes) :=
  PellBoth576.same_yes v
end PellClaims
-- Sufficient exact pair (not sum); price existence, not formula.
example (P:Program) (x v:Value) (p k:Pair) (h:Returns P x v p) (hk:p≤k) :
    ∃ o,Runs P none x k o ∧ (∀ o',Runs P none x k o'→o'=o) ∧
      o.result=.returned v ∧ total o.trace=p ∧ k=p+o.bal := by
  obtain ⟨o,ho,hu,he,_⟩:=h k
  exact ⟨o,ho,hu,he hk⟩
example : Returns LoomE4.ShelfPrime.program (LoomE4.ShelfPrime.question 7 LoomE4.ShelfPrime.cert7) LoomE4.ShelfPrime.yes ⟨5734,383⟩ := LoomE4.ShelfPrime.returns7
example : Returns LoomE4.Pell576.program (LoomE4.Pell576.inputV 2 1 3 2 [(1,1,2)]) LoomE4.Pell576.yes ⟨2355,140⟩ := LoomE4.Pell576.price2
example : Returns LoomE4.Pell576.program (LoomE4.Pell576.inputV 3 1 2 1 [(1,2,1),(1,1,2)]) LoomE4.Pell576.yes ⟨3220,197⟩ := LoomE4.Pell576.price3
example : Returns LoomE4.Pell576.program (LoomE4.Pell576.inputV 13 3 649 180 [(3,4,1),(1,3,1),(2,3,1),(1,4,1),(3,1,6)]) LoomE4.Pell576.yes ⟨8018,539⟩ := LoomE4.Pell576.price13

-- Explicit definition/meaning checks requested by independent reader.
open LoomE3.Pell LoomE3.Pell501 in
example (d a0:Nat) (u:LoomE3.Pell.State) : checkedRows d a0 u [] ↔ False := Iff.rfl
open LoomE3.Pell LoomE3.Pell501 in
example (d a0:Nat) (u:LoomE3.Pell.State) (r:LoomE3.Pell501.Row) :
    checkedRows d a0 u [r] ↔ rowOK d a0 u r ∧ r=(a0,1,2*a0) := Iff.rfl
open LoomE3.Pell LoomE3.Pell501 in
example (d a0:Nat) (u:LoomE3.Pell.State) (r r':LoomE3.Pell501.Row) (rs:List LoomE3.Pell501.Row) :
    checkedRows d a0 u (r::r'::rs) ↔ rowOK d a0 u r ∧ 1<r.2.1 ∧ checkedRows d a0 (next d a0 u) (r'::rs) := Iff.rfl
example (v:LoomE3.Value) : BothEditions.lower (BothEditions.lift v)=v := BothEditions.lower_lift v
example (v:LoomE4.Value) : BothEditions.lift (BothEditions.lower v)=v := BothEditions.lift_lower v
example (n:Nat) : BothEditions.lift (.nat n)=.nat n := BothEditions.lift_nat n
example (vs:List LoomE3.Value) : BothEditions.lift (.tuple vs)=.tuple (vs.map BothEditions.lift) := BothEditions.lift_tuple vs
example (c:LoomE3.Choice) (j:Nat) (v:LoomE3.Value) :
    BothEditions.lift (.case c j v)=.case ⟨c.name,c.count⟩ j (BothEditions.lift v) := BothEditions.lift_case c j v
example (a b:Pair) : a≤b ↔ a.W≤b.W ∧ a.C≤b.C := Iff.rfl
example (P:Program) (x v:Value) (p k:Pair) (h:Returns P x v p) (hk:¬p≤k) :
    ∃ o, Runs P none x k o ∧ ∃ r,o.result=.cut r ∧
       ((r.axis=.work ∧ k.W<p.W) ∨ (r.axis=.construction ∧ k.C<p.C)) := by
  obtain ⟨o,ho,_,_,he⟩:=h k
  exact ⟨o,ho,he hk⟩
open LoomE3.Pell LoomE3.Pell501 in
example (d a0:Nat) (rs:List LoomE3.Pell501.Row) (h:floorBound d a0)
    (hc:checkedRows d a0 (LoomE3.Pell.start a0) rs) :
    0<rs.length ∧ data (state d a0 rs.length)=(a0,1,2*a0) ∧
    ∀ i,0<i → i<rs.length → (state d a0 i).z≠1 :=
  checkedComplete d a0 rs h hc
open LoomE3.Pell LoomE3.Pell501 in
example (d a0 m z a:Nat) (u:LoomE3.Pell.State) :
    rowOK d a0 u (m,z,a) ↔
    m≤a0 ∧ 0<z ∧ 0<a ∧ m+u.m=u.a*u.z ∧ d=m*m+u.z*z ∧ a*z≤a0+m ∧ a0+m<(a+1)*z := Iff.rfl
example (P:Program) (x v v':Value) (p p':Pair) (h:Returns P x v p) (h':Returns P x v' p') :
    v=v' ∧ p=p' := Returns.unique h h'
example (n:Nat) (c:Value) (h:LoomE4.ShelfPrime.Good n c) :
    LoomE4.ShelfPrime.program.enters none (LoomE4.ShelfPrime.question n c)=true := LoomE4.ShelfPrime.enters_good h
example (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) :
    LoomE4.Pell576.program.enters none (LoomE4.Pell576.inputV d a0 x y rs)=true :=
  LoomE4.Pell576.entersPell d a0 x y rs
example : Returns LoomE4.ShelfPrime.program (LoomE4.ShelfPrime.question 7 LoomE4.ShelfPrime.wrong7) (.case truth 0 .empty) ⟨819,61⟩ :=
  LoomE4.ShelfPrime.refuses7
example : Returns LoomE4.Pell576.program (LoomE4.Pell576.inputV 2 1 17 12 [(1,1,2)]) (.case truth 0 .empty) ⟨2311,136⟩ :=
  LoomE4.Pell576.refusesSecond
