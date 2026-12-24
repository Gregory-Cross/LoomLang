import Shelf4.Matching.Whole
namespace LoomE4.MatchingShelf.Cost
open LoomE4 MatchingGenerated Matching15
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def rd : Pair := localQuote.price
def lit : Pair := literalQuote.price
def call : Pair := callQuote.price
def cp (op:PrimOp) (x y:Value) : Pair := (primEvent op x y).1.price

def scalarCost (op:PrimOp) (x y:Value) : Pair := rd + rd + cp op x y + call + lit

theorem eqCost (a b:Value) :
  Computes program [a,b] body_eq (flag (eqB a b)) (scalarCost .compare a b) := by
  rw [body_eq]
  have hc := computes_prim (P:=program) (env:=[a,b]) (s:=⟨"eq","s1"⟩) (op:=.compare)
    (computes_loc (s:=⟨"eq","s2"⟩) (i:=0) rfl)
    (computes_loc (s:=⟨"eq","s3"⟩) (i:=1) rfl)
  cases a <;> cases b <;>
    simp only [primEvent,eqB,flag,scalarCost,rd,lit,call,cp] at hc ⊢
  all_goals try (exact computes_call_ruled (obtains_one hc) (d:=definition_eqResult) rfl rfl rfl computes_lit)
  rename_i a b
  by_cases h:a=b
  · subst b
    simp [orderOf,order,eqB,flag] at hc ⊢
    exact computes_call_ruled (obtains_one hc) (d:=definition_eqResult) rfl rfl rfl computes_lit
  · have he:(a==b)=false := by simpa [beq_iff_eq] using h
    by_cases hl:a<b <;> simp [orderOf,order,hl,h,he,eqB,flag] at hc ⊢ <;>
      exact computes_call_ruled (obtains_one hc) (d:=definition_eqResult) rfl rfl rfl computes_lit

theorem eqCall {env s e f a b p q} (ha:Computes program env e a p) (hb:Computes program env f b q) :
  Computes program env (.call s 4 [e,f]) (flag (eqB a b)) (p+q+call+scalarCost .compare a b) :=
  computes_call (obtains_two ha hb) (d:=definition_eq) rfl rfl (eqCost a b)

theorem ltCost (a b:Value) :
  Computes program [a,b] body_lt (flag (ltB a b)) (scalarCost .compare a b) := by
  rw [body_lt]
  have hc := computes_prim (P:=program) (env:=[a,b]) (s:=⟨"lt","s1"⟩) (op:=.compare)
    (computes_loc (s:=⟨"lt","s2"⟩) (i:=0) rfl)
    (computes_loc (s:=⟨"lt","s3"⟩) (i:=1) rfl)
  cases a <;> cases b <;>
    simp only [primEvent,ltB,flag,scalarCost,rd,lit,call,cp] at hc ⊢
  all_goals try (exact computes_call_ruled (obtains_one hc) (d:=definition_ltResult) rfl rfl rfl computes_lit)
  rename_i a b
  by_cases h:a=b
  · subst b
    simp [orderOf,order,ltB,flag] at hc ⊢
    exact computes_call_ruled (obtains_one hc) (d:=definition_ltResult) rfl rfl rfl computes_lit
  · have he:(a==b)=false := by simpa [beq_iff_eq] using h
    by_cases hl:a<b <;> simp [orderOf,order,hl,h,he,ltB,flag] at hc ⊢ <;>
      exact computes_call_ruled (obtains_one hc) (d:=definition_ltResult) rfl rfl rfl computes_lit

theorem ltCall {env s e f a b p q} (ha:Computes program env e a p) (hb:Computes program env f b q) :
  Computes program env (.call s 5 [e,f]) (flag (ltB a b)) (p+q+call+scalarCost .compare a b) :=
  computes_call (obtains_two ha hb) (d:=definition_lt) rfl rfl (ltCost a b)


#print axioms eqCost
#print axioms ltCost


def subP (n:Nat) : Pair := rd + lit + cp .sub (.nat (n+1)) (.nat 1)
def cmpP (n:Nat) : Pair := rd + lit + cp .compare (.nat n) (.nat 0)
def getP (x:Value)(n:Nat) : Pair := rd + subP n + (getEvent x (.nat n)).1.price

def hasNatPrice (x a:Value) : Nat → Pair
  | 0 => cmpP 0 + lit
  | n+1 => cmpP (n+1) +
      ((getP x n + rd + call + scalarCost .compare (get x n) a) +
      (rd + (subP n + rd) + call + hasNatPrice x a n) +
      cp .bor (flag (eqB (get x n) a)) (flag (anyN (fun i=>eqB (get x i) a) n)))

theorem hasNatCompute (x a:Value)(n:Nat) :
    Computes program [x,.nat n,a] body_hasNat (flag (anyN (fun i=>eqB (get x i) a) n)) (hasNatPrice x a n) := by
  induction n with
  | zero =>
    rw [body_hasNat,hasNatPrice]
    exact computes_caseOf (computes_compare (computes_loc (i:=1) rfl) computes_lit) rfl computes_lit
  | succ n ih =>
    rw [body_hasNat,hasNatPrice]
    have hcmp := computes_prim (P:=program) (env:=[x,.nat (n+1),a]) (s:=⟨"hasNat","s1"⟩) (op:=.compare)
      (computes_loc (s:=⟨"hasNat","s2"⟩) (i:=1) rfl) (computes_lit (s:=⟨"hasNat","s3"⟩) (v:=.nat 0))
    have hsub := computes_prim (P:=program) (env:=[x,.nat (n+1),a]) (s:=⟨"hasNat","s9"⟩) (op:=.sub)
      (computes_loc (s:=⟨"hasNat","s10"⟩) (i:=1) rfl) (computes_lit (s:=⟨"hasNat","s11"⟩) (v:=.nat 1))
    rw [sub_one_succ] at hsub
    have hget := computes_get (s:=⟨"hasNat","s7"⟩)
      (computes_loc (s:=⟨"hasNat","s8"⟩) (i:=0) rfl) hsub
    have he := eqCall (s:=⟨"hasNat","s6"⟩) hget (computes_loc (s:=⟨"hasNat","s12"⟩) (i:=2) rfl)
    have hsub' := computes_prim (P:=program) (env:=[x,.nat (n+1),a]) (s:=⟨"hasNat","s15"⟩) (op:=.sub)
      (computes_loc (s:=⟨"hasNat","s16"⟩) (i:=1) rfl) (computes_lit (s:=⟨"hasNat","s17"⟩) (v:=.nat 1))
    rw [sub_one_succ] at hsub'
    have hrec := computes_call (s:=⟨"hasNat","s13"⟩) (f:=14)
      (obtains_cons (computes_loc (s:=⟨"hasNat","s14"⟩) (i:=0) rfl)
        (obtains_two hsub' (computes_loc (s:=⟨"hasNat","s18"⟩) (i:=2) rfl)))
      (d:=definition_hasNat) rfl rfl ih
    have hbody := computes_prim (s:=⟨"hasNat","s5"⟩) (op:=.bor) he hrec
    rw [bor_flag] at hbody
    exact computes_caseOf hcmp (by simp [analyse,findArm,cmp_zero_succ,order]) hbody

#print axioms hasNatCompute
def edgeOKPrice (e l r:Value) : Pair := ((((rd + (lengthEvent e).1.price) + lit) + call + scalarCost .compare (size e) (.nat (2))) + ((((rd + lit + (getEvent e (.nat (0))).1.price) + rd) + call + scalarCost .compare (get e (0)) l) + (((rd + lit + (getEvent e (.nat (1))).1.price) + rd) + call + scalarCost .compare (get e (1)) r) + cp .band (flag (ltB (get e (0)) l)) (flag (ltB (get e (1)) r))) + cp .band (flag (eqB (size e) (.nat (2)))) (flag ((ltB (get e (0)) l) && (ltB (get e (1)) r))))
theorem edgeOKCompute (e l r:Value) :
  Computes program [e,l,r] body_edgeOK (flag (edgeOK e l r)) (edgeOKPrice e l r) := by
  rw [body_edgeOK,edgeOKPrice]
  have h_s3 := computes_loc (P:=program) (env:=[e,l,r]) (s:=⟨"edgeOK","s3"⟩) (i:=0) rfl
  have h_s2 := computes_len (s:=⟨"edgeOK","s2"⟩) h_s3
  have h_s4 := computes_lit (P:=program) (env:=[e,l,r]) (s:=⟨"edgeOK","s4"⟩) (v:=(.nat (2)))
  have h_s1 := eqCall (s:=⟨"edgeOK","s1"⟩) h_s2 h_s4
  have h_s8 := computes_loc (P:=program) (env:=[e,l,r]) (s:=⟨"edgeOK","s8"⟩) (i:=0) rfl
  have h_s9 := computes_lit (P:=program) (env:=[e,l,r]) (s:=⟨"edgeOK","s9"⟩) (v:=(.nat (0)))
  have h_s7 := computes_get (s:=⟨"edgeOK","s7"⟩) h_s8 h_s9
  have h_s10 := computes_loc (P:=program) (env:=[e,l,r]) (s:=⟨"edgeOK","s10"⟩) (i:=1) rfl
  have h_s6 := ltCall (s:=⟨"edgeOK","s6"⟩) h_s7 h_s10
  have h_s13 := computes_loc (P:=program) (env:=[e,l,r]) (s:=⟨"edgeOK","s13"⟩) (i:=0) rfl
  have h_s14 := computes_lit (P:=program) (env:=[e,l,r]) (s:=⟨"edgeOK","s14"⟩) (v:=(.nat (1)))
  have h_s12 := computes_get (s:=⟨"edgeOK","s12"⟩) h_s13 h_s14
  have h_s15 := computes_loc (P:=program) (env:=[e,l,r]) (s:=⟨"edgeOK","s15"⟩) (i:=2) rfl
  have h_s11 := ltCall (s:=⟨"edgeOK","s11"⟩) h_s12 h_s15
  have h_s5 := computes_prim (s:=⟨"edgeOK","s5"⟩) (op:=.band) h_s6 h_s11
  rw [band_flag] at h_s5
  have h_s0 := computes_prim (s:=⟨"edgeOK","s0"⟩) (op:=.band) h_s1 h_s5
  rw [band_flag] at h_s0
  simpa only [edgeOK,Bool.and_assoc,rd,lit,cp,get,size] using h_s0

def edgeEqPrice (e f:Value) : Pair := ((((rd + lit + (getEvent e (.nat (0))).1.price) + (rd + lit + (getEvent f (.nat (0))).1.price)) + call + scalarCost .compare (get e (0)) (get f (0))) + (((rd + lit + (getEvent e (.nat (1))).1.price) + (rd + lit + (getEvent f (.nat (1))).1.price)) + call + scalarCost .compare (get e (1)) (get f (1))) + cp .band (flag (eqB (get e (0)) (get f (0)))) (flag (eqB (get e (1)) (get f (1)))))
theorem edgeEqCompute (e f:Value) :
  Computes program [e,f] body_edgeEq (flag (pairEq e f)) (edgeEqPrice e f) := by
  rw [body_edgeEq,edgeEqPrice]
  have h_s3 := computes_loc (P:=program) (env:=[e,f]) (s:=⟨"edgeEq","s3"⟩) (i:=0) rfl
  have h_s4 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeEq","s4"⟩) (v:=(.nat (0)))
  have h_s2 := computes_get (s:=⟨"edgeEq","s2"⟩) h_s3 h_s4
  have h_s6 := computes_loc (P:=program) (env:=[e,f]) (s:=⟨"edgeEq","s6"⟩) (i:=1) rfl
  have h_s7 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeEq","s7"⟩) (v:=(.nat (0)))
  have h_s5 := computes_get (s:=⟨"edgeEq","s5"⟩) h_s6 h_s7
  have h_s1 := eqCall (s:=⟨"edgeEq","s1"⟩) h_s2 h_s5
  have h_s10 := computes_loc (P:=program) (env:=[e,f]) (s:=⟨"edgeEq","s10"⟩) (i:=0) rfl
  have h_s11 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeEq","s11"⟩) (v:=(.nat (1)))
  have h_s9 := computes_get (s:=⟨"edgeEq","s9"⟩) h_s10 h_s11
  have h_s13 := computes_loc (P:=program) (env:=[e,f]) (s:=⟨"edgeEq","s13"⟩) (i:=1) rfl
  have h_s14 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeEq","s14"⟩) (v:=(.nat (1)))
  have h_s12 := computes_get (s:=⟨"edgeEq","s12"⟩) h_s13 h_s14
  have h_s8 := eqCall (s:=⟨"edgeEq","s8"⟩) h_s9 h_s12
  have h_s0 := computes_prim (s:=⟨"edgeEq","s0"⟩) (op:=.band) h_s1 h_s8
  rw [band_flag] at h_s0
  simpa only [pairEq,Bool.and_assoc,rd,lit,cp,get,size] using h_s0

def edgeSeparatePrice (e f:Value) : Pair := (((((rd + lit + (getEvent e (.nat (0))).1.price) + (rd + lit + (getEvent f (.nat (0))).1.price)) + call + scalarCost .compare (get e (0)) (get f (0))) + lit + cp .bxor (flag (eqB (get e (0)) (get f (0)))) (.nat (1))) + ((((rd + lit + (getEvent e (.nat (1))).1.price) + (rd + lit + (getEvent f (.nat (1))).1.price)) + call + scalarCost .compare (get e (1)) (get f (1))) + lit + cp .bxor (flag (eqB (get e (1)) (get f (1)))) (.nat (1))) + cp .band (flag (!(eqB (get e (0)) (get f (0))))) (flag (!(eqB (get e (1)) (get f (1))))))
theorem edgeSeparateCompute (e f:Value) :
  Computes program [e,f] body_edgeSeparate (flag (pairSeparate e f)) (edgeSeparatePrice e f) := by
  rw [body_edgeSeparate,edgeSeparatePrice]
  have h_s4 := computes_loc (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s4"⟩) (i:=0) rfl
  have h_s5 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s5"⟩) (v:=(.nat (0)))
  have h_s3 := computes_get (s:=⟨"edgeSeparate","s3"⟩) h_s4 h_s5
  have h_s7 := computes_loc (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s7"⟩) (i:=1) rfl
  have h_s8 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s8"⟩) (v:=(.nat (0)))
  have h_s6 := computes_get (s:=⟨"edgeSeparate","s6"⟩) h_s7 h_s8
  have h_s2 := eqCall (s:=⟨"edgeSeparate","s2"⟩) h_s3 h_s6
  have h_s9 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s9"⟩) (v:=(.nat (1)))
  have h_s1 := computes_prim (s:=⟨"edgeSeparate","s1"⟩) (op:=.bxor) h_s2 h_s9
  rw [bxor_flag] at h_s1
  have h_s13 := computes_loc (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s13"⟩) (i:=0) rfl
  have h_s14 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s14"⟩) (v:=(.nat (1)))
  have h_s12 := computes_get (s:=⟨"edgeSeparate","s12"⟩) h_s13 h_s14
  have h_s16 := computes_loc (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s16"⟩) (i:=1) rfl
  have h_s17 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s17"⟩) (v:=(.nat (1)))
  have h_s15 := computes_get (s:=⟨"edgeSeparate","s15"⟩) h_s16 h_s17
  have h_s11 := eqCall (s:=⟨"edgeSeparate","s11"⟩) h_s12 h_s15
  have h_s18 := computes_lit (P:=program) (env:=[e,f]) (s:=⟨"edgeSeparate","s18"⟩) (v:=(.nat (1)))
  have h_s10 := computes_prim (s:=⟨"edgeSeparate","s10"⟩) (op:=.bxor) h_s11 h_s18
  rw [bxor_flag] at h_s10
  have h_s0 := computes_prim (s:=⟨"edgeSeparate","s0"⟩) (op:=.band) h_s1 h_s10
  rw [band_flag] at h_s0
  simpa only [pairSeparate,Bool.and_assoc,rd,lit,cp,get,size] using h_s0

def allEdgesPrice (x l r:Value) : Nat → Pair
  | 0 => (rd + lit + cp .compare (.nat (0)) (.nat (0))) + lit
  | n+1 => (rd + lit + cp .compare (.nat (n+1)) (.nat (0))) + ((((rd + (rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (getEvent x (.nat (n))).1.price) + (rd + rd)) + call + edgeOKPrice (get x (n)) l r) + ((rd + ((rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (rd + rd))) + call + allEdgesPrice x l r (n)) + cp .band (flag (edgeOK (get x (n)) l r)) (flag (allN (fun i=>edgeOK (get x i) l r) (n))))
theorem allEdgesCompute (x l r:Value) (n:Nat) :
  Computes program [x,(.nat (n)),l,r] body_allEdges (flag (allN (fun i=>edgeOK (get x i) l r) n)) (allEdgesPrice x l r n) := by
  induction n with
  | zero =>
    rw [body_allEdges,allEdgesPrice]
    have h_s2 := computes_loc (P:=program) (env:=[x,(.nat (0)),l,r]) (s:=⟨"allEdges","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[x,(.nat (0)),l,r]) (s:=⟨"allEdges","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"allEdges","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s4 := computes_lit (P:=program) (env:=[Value.empty,x,(.nat (0)),l,r]) (s:=⟨"allEdges","s4"⟩) (v:=(.nat (1)))
    exact computes_caseOf h_s1 rfl h_s4
  | succ n ih =>
    rw [body_allEdges,allEdgesPrice]
    have h_s2 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"allEdges","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s8 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s8"⟩) (i:=0) rfl
    have h_s10 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s10"⟩) (i:=1) rfl
    have h_s11 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s11"⟩) (v:=(.nat (1)))
    have h_s9 := computes_prim (s:=⟨"allEdges","s9"⟩) (op:=.sub) h_s10 h_s11
    rw [sub_one_succ] at h_s9
    have h_s7 := computes_get (s:=⟨"allEdges","s7"⟩) h_s8 h_s9
    have h_s12 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s12"⟩) (i:=2) rfl
    have h_s13 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s13"⟩) (i:=3) rfl
    have h_s6 := computes_call (s:=⟨"allEdges","s6"⟩) (f:=6) (obtains_cons h_s7 (obtains_cons h_s12 (obtains_one h_s13))) (d:=definition_edgeOK) rfl rfl (edgeOKCompute (get x (n)) l r)
    have h_s15 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s15"⟩) (i:=0) rfl
    have h_s17 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s17"⟩) (i:=1) rfl
    have h_s18 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s18"⟩) (v:=(.nat (1)))
    have h_s16 := computes_prim (s:=⟨"allEdges","s16"⟩) (op:=.sub) h_s17 h_s18
    rw [sub_one_succ] at h_s16
    have h_s19 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s19"⟩) (i:=2) rfl
    have h_s20 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),l,r]) (s:=⟨"allEdges","s20"⟩) (i:=3) rfl
    have h_s14 := computes_call (s:=⟨"allEdges","s14"⟩) (f:=7) (obtains_cons h_s15 (obtains_cons h_s16 (obtains_cons h_s19 (obtains_one h_s20)))) (d:=definition_allEdges) rfl rfl ih
    have h_s5 := computes_prim (s:=⟨"allEdges","s5"⟩) (op:=.band) h_s6 h_s14
    rw [band_flag] at h_s5
    exact computes_caseOf h_s1 (by simp [analyse,findArm,cmp_zero_succ,order]) h_s5

def allRangePrice (x a:Value) : Nat → Pair
  | 0 => (rd + lit + cp .compare (.nat (0)) (.nat (0))) + lit
  | n+1 => (rd + lit + cp .compare (.nat (n+1)) (.nat (0))) + ((((rd + (rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (getEvent x (.nat (n))).1.price) + rd) + call + scalarCost .compare (get x (n)) a) + ((rd + ((rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + rd)) + call + allRangePrice x a (n)) + cp .band (flag (ltB (get x (n)) a)) (flag (allN (fun i=>ltB (get x i) a) (n))))
theorem allRangeCompute (x a:Value) (n:Nat) :
  Computes program [x,(.nat (n)),a] body_allRange (flag (allN (fun i=>ltB (get x i) a) n)) (allRangePrice x a n) := by
  induction n with
  | zero =>
    rw [body_allRange,allRangePrice]
    have h_s2 := computes_loc (P:=program) (env:=[x,(.nat (0)),a]) (s:=⟨"allRange","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[x,(.nat (0)),a]) (s:=⟨"allRange","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"allRange","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s4 := computes_lit (P:=program) (env:=[Value.empty,x,(.nat (0)),a]) (s:=⟨"allRange","s4"⟩) (v:=(.nat (1)))
    exact computes_caseOf h_s1 rfl h_s4
  | succ n ih =>
    rw [body_allRange,allRangePrice]
    have h_s2 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"allRange","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s8 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s8"⟩) (i:=0) rfl
    have h_s10 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s10"⟩) (i:=1) rfl
    have h_s11 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s11"⟩) (v:=(.nat (1)))
    have h_s9 := computes_prim (s:=⟨"allRange","s9"⟩) (op:=.sub) h_s10 h_s11
    rw [sub_one_succ] at h_s9
    have h_s7 := computes_get (s:=⟨"allRange","s7"⟩) h_s8 h_s9
    have h_s12 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s12"⟩) (i:=2) rfl
    have h_s6 := ltCall (s:=⟨"allRange","s6"⟩) h_s7 h_s12
    have h_s14 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s14"⟩) (i:=0) rfl
    have h_s16 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s16"⟩) (i:=1) rfl
    have h_s17 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s17"⟩) (v:=(.nat (1)))
    have h_s15 := computes_prim (s:=⟨"allRange","s15"⟩) (op:=.sub) h_s16 h_s17
    rw [sub_one_succ] at h_s15
    have h_s18 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"allRange","s18"⟩) (i:=2) rfl
    have h_s13 := computes_call (s:=⟨"allRange","s13"⟩) (f:=8) (obtains_cons h_s14 (obtains_cons h_s15 (obtains_one h_s18))) (d:=definition_allRange) rfl rfl ih
    have h_s5 := computes_prim (s:=⟨"allRange","s5"⟩) (op:=.band) h_s6 h_s13
    rw [band_flag] at h_s5
    exact computes_caseOf h_s1 (by simp [analyse,findArm,cmp_zero_succ,order]) h_s5

def hasEdgePrice (x a:Value) : Nat → Pair
  | 0 => (rd + lit + cp .compare (.nat (0)) (.nat (0))) + lit
  | n+1 => (rd + lit + cp .compare (.nat (n+1)) (.nat (0))) + ((((rd + (rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (getEvent x (.nat (n))).1.price) + rd) + call + edgeEqPrice (get x (n)) a) + ((rd + ((rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + rd)) + call + hasEdgePrice x a (n)) + cp .bor (flag (pairEq (get x (n)) a)) (flag (anyN (fun i=>pairEq (get x i) a) (n))))
theorem hasEdgeCompute (x a:Value) (n:Nat) :
  Computes program [x,(.nat (n)),a] body_hasEdge (flag (anyN (fun i=>pairEq (get x i) a) n)) (hasEdgePrice x a n) := by
  induction n with
  | zero =>
    rw [body_hasEdge,hasEdgePrice]
    have h_s2 := computes_loc (P:=program) (env:=[x,(.nat (0)),a]) (s:=⟨"hasEdge","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[x,(.nat (0)),a]) (s:=⟨"hasEdge","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"hasEdge","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s4 := computes_lit (P:=program) (env:=[Value.empty,x,(.nat (0)),a]) (s:=⟨"hasEdge","s4"⟩) (v:=(.nat (0)))
    exact computes_caseOf h_s1 rfl h_s4
  | succ n ih =>
    rw [body_hasEdge,hasEdgePrice]
    have h_s2 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"hasEdge","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s8 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s8"⟩) (i:=0) rfl
    have h_s10 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s10"⟩) (i:=1) rfl
    have h_s11 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s11"⟩) (v:=(.nat (1)))
    have h_s9 := computes_prim (s:=⟨"hasEdge","s9"⟩) (op:=.sub) h_s10 h_s11
    rw [sub_one_succ] at h_s9
    have h_s7 := computes_get (s:=⟨"hasEdge","s7"⟩) h_s8 h_s9
    have h_s12 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s12"⟩) (i:=2) rfl
    have h_s6 := computes_call (s:=⟨"hasEdge","s6"⟩) (f:=9) (obtains_cons h_s7 (obtains_one h_s12)) (d:=definition_edgeEq) rfl rfl (edgeEqCompute (get x (n)) a)
    have h_s14 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s14"⟩) (i:=0) rfl
    have h_s16 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s16"⟩) (i:=1) rfl
    have h_s17 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s17"⟩) (v:=(.nat (1)))
    have h_s15 := computes_prim (s:=⟨"hasEdge","s15"⟩) (op:=.sub) h_s16 h_s17
    rw [sub_one_succ] at h_s15
    have h_s18 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"hasEdge","s18"⟩) (i:=2) rfl
    have h_s13 := computes_call (s:=⟨"hasEdge","s13"⟩) (f:=11) (obtains_cons h_s14 (obtains_cons h_s15 (obtains_one h_s18))) (d:=definition_hasEdge) rfl rfl ih
    have h_s5 := computes_prim (s:=⟨"hasEdge","s5"⟩) (op:=.bor) h_s6 h_s13
    rw [bor_flag] at h_s5
    exact computes_caseOf h_s1 (by simp [analyse,findArm,cmp_zero_succ,order]) h_s5

def separatePrice (x a:Value) : Nat → Pair
  | 0 => (rd + lit + cp .compare (.nat (0)) (.nat (0))) + lit
  | n+1 => (rd + lit + cp .compare (.nat (n+1)) (.nat (0))) + ((((rd + (rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (getEvent x (.nat (n))).1.price) + rd) + call + edgeSeparatePrice (get x (n)) a) + ((rd + ((rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + rd)) + call + separatePrice x a (n)) + cp .band (flag (pairSeparate (get x (n)) a)) (flag (allN (fun i=>pairSeparate (get x i) a) (n))))
theorem separateCompute (x a:Value) (n:Nat) :
  Computes program [x,(.nat (n)),a] body_separate (flag (allN (fun i=>pairSeparate (get x i) a) n)) (separatePrice x a n) := by
  induction n with
  | zero =>
    rw [body_separate,separatePrice]
    have h_s2 := computes_loc (P:=program) (env:=[x,(.nat (0)),a]) (s:=⟨"separate","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[x,(.nat (0)),a]) (s:=⟨"separate","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"separate","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s4 := computes_lit (P:=program) (env:=[Value.empty,x,(.nat (0)),a]) (s:=⟨"separate","s4"⟩) (v:=(.nat (1)))
    exact computes_caseOf h_s1 rfl h_s4
  | succ n ih =>
    rw [body_separate,separatePrice]
    have h_s2 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"separate","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s8 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s8"⟩) (i:=0) rfl
    have h_s10 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s10"⟩) (i:=1) rfl
    have h_s11 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s11"⟩) (v:=(.nat (1)))
    have h_s9 := computes_prim (s:=⟨"separate","s9"⟩) (op:=.sub) h_s10 h_s11
    rw [sub_one_succ] at h_s9
    have h_s7 := computes_get (s:=⟨"separate","s7"⟩) h_s8 h_s9
    have h_s12 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s12"⟩) (i:=2) rfl
    have h_s6 := computes_call (s:=⟨"separate","s6"⟩) (f:=10) (obtains_cons h_s7 (obtains_one h_s12)) (d:=definition_edgeSeparate) rfl rfl (edgeSeparateCompute (get x (n)) a)
    have h_s14 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s14"⟩) (i:=0) rfl
    have h_s16 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s16"⟩) (i:=1) rfl
    have h_s17 := computes_lit (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s17"⟩) (v:=(.nat (1)))
    have h_s15 := computes_prim (s:=⟨"separate","s15"⟩) (op:=.sub) h_s16 h_s17
    rw [sub_one_succ] at h_s15
    have h_s18 := computes_loc (P:=program) (env:=[x,(.nat (n+1)),a]) (s:=⟨"separate","s18"⟩) (i:=2) rfl
    have h_s13 := computes_call (s:=⟨"separate","s13"⟩) (f:=12) (obtains_cons h_s14 (obtains_cons h_s15 (obtains_one h_s18))) (d:=definition_separate) rfl rfl ih
    have h_s5 := computes_prim (s:=⟨"separate","s5"⟩) (op:=.band) h_s6 h_s13
    rw [band_flag] at h_s5
    exact computes_caseOf h_s1 (by simp [analyse,findArm,cmp_zero_succ,order]) h_s5

def matchingPrice (gs:List Value)(m:Value) : Nat → Pair
  | 0 => (rd + lit + cp .compare (.nat (0)) (.nat (0))) + lit
  | n+1 => (rd + lit + cp .compare (.nat (n+1)) (.nat (0))) + (((rd + ((rd + (lengthEvent (.tuple (gs))).1.price) + (rd + (rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (getEvent m (.nat (n))).1.price))) + call + hasEdgePrice (.tuple (gs)) (get m (n)) ((gs).length)) + (((rd + ((rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (rd + (rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (getEvent m (.nat (n))).1.price))) + call + separatePrice m (get m (n)) (n)) + ((rd + (rd + (rd + lit + cp .sub (.nat (n+1)) (.nat (1))))) + call + matchingPrice (gs) m (n)) + cp .band (flag (allN (fun i=>pairSeparate (get m i) (get m (n))) (n))) (flag (matchN (.tuple (gs)) m ((gs).length) (n)))) + cp .band (flag (anyN (fun i=>pairEq (get (.tuple (gs)) i) (get m (n))) ((gs).length))) (flag ((allN (fun i=>pairSeparate (get m i) (get m (n))) (n)) && (matchN (.tuple (gs)) m ((gs).length) (n)))))
theorem matchingCompute (gs:List Value)(m:Value) (n:Nat) :
  Computes program [(.tuple (gs)),m,(.nat (n))] body_matching (flag (matchN (.tuple gs) m gs.length n)) (matchingPrice gs m n) := by
  induction n with
  | zero =>
    rw [body_matching,matchingPrice]
    have h_s2 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (0))]) (s:=⟨"matching","s2"⟩) (i:=2) rfl
    have h_s3 := computes_lit (P:=program) (env:=[(.tuple (gs)),m,(.nat (0))]) (s:=⟨"matching","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"matching","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s4 := computes_lit (P:=program) (env:=[Value.empty,(.tuple (gs)),m,(.nat (0))]) (s:=⟨"matching","s4"⟩) (v:=(.nat (1)))
    exact computes_caseOf h_s1 rfl h_s4
  | succ n ih =>
    rw [body_matching,matchingPrice]
    have h_s2 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s2"⟩) (i:=2) rfl
    have h_s3 := computes_lit (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"matching","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s7 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s7"⟩) (i:=0) rfl
    have h_s9 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s9"⟩) (i:=0) rfl
    have h_s8 := computes_len (s:=⟨"matching","s8"⟩) h_s9
    have h_s11 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s11"⟩) (i:=1) rfl
    have h_s13 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s13"⟩) (i:=2) rfl
    have h_s14 := computes_lit (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s14"⟩) (v:=(.nat (1)))
    have h_s12 := computes_prim (s:=⟨"matching","s12"⟩) (op:=.sub) h_s13 h_s14
    rw [sub_one_succ] at h_s12
    have h_s10 := computes_get (s:=⟨"matching","s10"⟩) h_s11 h_s12
    have h_s6 := computes_call (s:=⟨"matching","s6"⟩) (f:=11) (obtains_cons h_s7 (obtains_cons h_s8 (obtains_one h_s10))) (d:=definition_hasEdge) rfl rfl (hasEdgeCompute (.tuple (gs)) (get m (n)) ((gs).length))
    have h_s17 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s17"⟩) (i:=1) rfl
    have h_s19 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s19"⟩) (i:=2) rfl
    have h_s20 := computes_lit (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s20"⟩) (v:=(.nat (1)))
    have h_s18 := computes_prim (s:=⟨"matching","s18"⟩) (op:=.sub) h_s19 h_s20
    rw [sub_one_succ] at h_s18
    have h_s22 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s22"⟩) (i:=1) rfl
    have h_s24 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s24"⟩) (i:=2) rfl
    have h_s25 := computes_lit (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s25"⟩) (v:=(.nat (1)))
    have h_s23 := computes_prim (s:=⟨"matching","s23"⟩) (op:=.sub) h_s24 h_s25
    rw [sub_one_succ] at h_s23
    have h_s21 := computes_get (s:=⟨"matching","s21"⟩) h_s22 h_s23
    have h_s16 := computes_call (s:=⟨"matching","s16"⟩) (f:=12) (obtains_cons h_s17 (obtains_cons h_s18 (obtains_one h_s21))) (d:=definition_separate) rfl rfl (separateCompute m (get m (n)) (n))
    have h_s27 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s27"⟩) (i:=0) rfl
    have h_s28 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s28"⟩) (i:=1) rfl
    have h_s30 := computes_loc (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s30"⟩) (i:=2) rfl
    have h_s31 := computes_lit (P:=program) (env:=[(.tuple (gs)),m,(.nat (n+1))]) (s:=⟨"matching","s31"⟩) (v:=(.nat (1)))
    have h_s29 := computes_prim (s:=⟨"matching","s29"⟩) (op:=.sub) h_s30 h_s31
    rw [sub_one_succ] at h_s29
    have h_s26 := computes_call (s:=⟨"matching","s26"⟩) (f:=13) (obtains_cons h_s27 (obtains_cons h_s28 (obtains_one h_s29))) (d:=definition_matching) rfl rfl ih
    have h_s15 := computes_prim (s:=⟨"matching","s15"⟩) (op:=.band) h_s16 h_s26
    rw [band_flag] at h_s15
    have h_s5 := computes_prim (s:=⟨"matching","s5"⟩) (op:=.band) h_s6 h_s15
    rw [band_flag] at h_s5
    exact computes_caseOf h_s1 (by simp [analyse,findArm,cmp_zero_succ,order]) h_s5

def coveredPrice (g:Value)(ls rs:List Value) : Nat → Pair
  | 0 => (rd + lit + cp .compare (.nat (0)) (.nat (0))) + lit
  | n+1 => (rd + lit + cp .compare (.nat (n+1)) (.nat (0))) + ((((rd + ((rd + (lengthEvent (.tuple (ls))).1.price) + ((rd + (rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (getEvent g (.nat (n))).1.price) + lit + (getEvent (get g (n)) (.nat (0))).1.price))) + call + hasNatPrice (.tuple (ls)) (get (get g (n)) (0)) ((ls).length)) + ((rd + ((rd + (lengthEvent (.tuple (rs))).1.price) + ((rd + (rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (getEvent g (.nat (n))).1.price) + lit + (getEvent (get g (n)) (.nat (1))).1.price))) + call + hasNatPrice (.tuple (rs)) (get (get g (n)) (1)) ((rs).length)) + cp .bor (flag (anyN (fun i=>eqB (get (.tuple (ls)) i) (get (get g (n)) (0))) ((ls).length))) (flag (anyN (fun i=>eqB (get (.tuple (rs)) i) (get (get g (n)) (1))) ((rs).length)))) + ((rd + ((rd + lit + cp .sub (.nat (n+1)) (.nat (1))) + (rd + rd))) + call + coveredPrice g (ls) (rs) (n)) + cp .band (flag ((anyN (fun i=>eqB (get (.tuple (ls)) i) (get (get g (n)) (0))) ((ls).length)) || (anyN (fun i=>eqB (get (.tuple (rs)) i) (get (get g (n)) (1))) ((rs).length)))) (flag (coverN g (.tuple (ls)) (.tuple (rs)) ((ls).length) ((rs).length) (n))))
theorem coveredCompute (g:Value)(ls rs:List Value) (n:Nat) :
  Computes program [g,(.nat (n)),(.tuple (ls)),(.tuple (rs))] body_covered (flag (coverN g (.tuple ls) (.tuple rs) ls.length rs.length n)) (coveredPrice g ls rs n) := by
  induction n with
  | zero =>
    rw [body_covered,coveredPrice]
    have h_s2 := computes_loc (P:=program) (env:=[g,(.nat (0)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[g,(.nat (0)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"covered","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s4 := computes_lit (P:=program) (env:=[Value.empty,g,(.nat (0)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s4"⟩) (v:=(.nat (1)))
    exact computes_caseOf h_s1 rfl h_s4
  | succ n ih =>
    rw [body_covered,coveredPrice]
    have h_s2 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s2"⟩) (i:=1) rfl
    have h_s3 := computes_lit (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s3"⟩) (v:=(.nat (0)))
    have h_s1 := computes_prim (s:=⟨"covered","s1"⟩) (op:=.compare) h_s2 h_s3
    have h_s8 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s8"⟩) (i:=2) rfl
    have h_s10 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s10"⟩) (i:=2) rfl
    have h_s9 := computes_len (s:=⟨"covered","s9"⟩) h_s10
    have h_s13 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s13"⟩) (i:=0) rfl
    have h_s15 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s15"⟩) (i:=1) rfl
    have h_s16 := computes_lit (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s16"⟩) (v:=(.nat (1)))
    have h_s14 := computes_prim (s:=⟨"covered","s14"⟩) (op:=.sub) h_s15 h_s16
    rw [sub_one_succ] at h_s14
    have h_s12 := computes_get (s:=⟨"covered","s12"⟩) h_s13 h_s14
    have h_s17 := computes_lit (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s17"⟩) (v:=(.nat (0)))
    have h_s11 := computes_get (s:=⟨"covered","s11"⟩) h_s12 h_s17
    have h_s7 := computes_call (s:=⟨"covered","s7"⟩) (f:=14) (obtains_cons h_s8 (obtains_cons h_s9 (obtains_one h_s11))) (d:=definition_hasNat) rfl rfl (hasNatCompute (.tuple (ls)) (get (get g (n)) (0)) ((ls).length))
    have h_s19 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s19"⟩) (i:=3) rfl
    have h_s21 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s21"⟩) (i:=3) rfl
    have h_s20 := computes_len (s:=⟨"covered","s20"⟩) h_s21
    have h_s24 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s24"⟩) (i:=0) rfl
    have h_s26 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s26"⟩) (i:=1) rfl
    have h_s27 := computes_lit (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s27"⟩) (v:=(.nat (1)))
    have h_s25 := computes_prim (s:=⟨"covered","s25"⟩) (op:=.sub) h_s26 h_s27
    rw [sub_one_succ] at h_s25
    have h_s23 := computes_get (s:=⟨"covered","s23"⟩) h_s24 h_s25
    have h_s28 := computes_lit (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s28"⟩) (v:=(.nat (1)))
    have h_s22 := computes_get (s:=⟨"covered","s22"⟩) h_s23 h_s28
    have h_s18 := computes_call (s:=⟨"covered","s18"⟩) (f:=14) (obtains_cons h_s19 (obtains_cons h_s20 (obtains_one h_s22))) (d:=definition_hasNat) rfl rfl (hasNatCompute (.tuple (rs)) (get (get g (n)) (1)) ((rs).length))
    have h_s6 := computes_prim (s:=⟨"covered","s6"⟩) (op:=.bor) h_s7 h_s18
    rw [bor_flag] at h_s6
    have h_s30 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s30"⟩) (i:=0) rfl
    have h_s32 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s32"⟩) (i:=1) rfl
    have h_s33 := computes_lit (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s33"⟩) (v:=(.nat (1)))
    have h_s31 := computes_prim (s:=⟨"covered","s31"⟩) (op:=.sub) h_s32 h_s33
    rw [sub_one_succ] at h_s31
    have h_s34 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s34"⟩) (i:=2) rfl
    have h_s35 := computes_loc (P:=program) (env:=[g,(.nat (n+1)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"covered","s35"⟩) (i:=3) rfl
    have h_s29 := computes_call (s:=⟨"covered","s29"⟩) (f:=15) (obtains_cons h_s30 (obtains_cons h_s31 (obtains_cons h_s34 (obtains_one h_s35)))) (d:=definition_covered) rfl rfl ih
    have h_s5 := computes_prim (s:=⟨"covered","s5"⟩) (op:=.band) h_s6 h_s29
    rw [band_flag] at h_s5
    exact computes_caseOf h_s1 (by simp [analyse,findArm,cmp_zero_succ,order]) h_s5

def verifyPrice (l r:Value)(g m ls rs:List Value) : Pair := (((rd + ((rd + (lengthEvent (.tuple (g))).1.price) + (rd + rd))) + call + allEdgesPrice (.tuple (g)) l r ((g).length)) + (((rd + ((rd + (lengthEvent (.tuple (m))).1.price) + (rd + rd))) + call + allEdgesPrice (.tuple (m)) l r ((m).length)) + (((rd + ((rd + (lengthEvent (.tuple (ls))).1.price) + rd)) + call + allRangePrice (.tuple (ls)) l ((ls).length)) + (((rd + ((rd + (lengthEvent (.tuple (rs))).1.price) + rd)) + call + allRangePrice (.tuple (rs)) r ((rs).length)) + (((rd + (rd + (rd + (lengthEvent (.tuple (m))).1.price))) + call + matchingPrice (g) (.tuple (m)) ((m).length)) + (((rd + ((rd + (lengthEvent (.tuple (g))).1.price) + (rd + rd))) + call + coveredPrice (.tuple (g)) (ls) (rs) ((g).length)) + (((rd + (lengthEvent (.tuple (m))).1.price) + ((rd + (lengthEvent (.tuple (ls))).1.price) + (rd + (lengthEvent (.tuple (rs))).1.price) + cp .add (.nat ((ls).length)) (.nat ((rs).length)))) + call + scalarCost .compare (.nat ((m).length)) (.nat (((ls).length) + ((rs).length)))) + cp .band (flag (coverN (.tuple (g)) (.tuple (ls)) (.tuple (rs)) ((ls).length) ((rs).length) ((g).length))) (flag (eqB (.nat ((m).length)) (.nat (((ls).length) + ((rs).length)))))) + cp .band (flag (matchN (.tuple (g)) (.tuple (m)) ((g).length) ((m).length))) (flag ((coverN (.tuple (g)) (.tuple (ls)) (.tuple (rs)) ((ls).length) ((rs).length) ((g).length)) && (eqB (.nat ((m).length)) (.nat (((ls).length) + ((rs).length))))))) + cp .band (flag (allN (fun i=>ltB (get (.tuple (rs)) i) r) ((rs).length))) (flag ((matchN (.tuple (g)) (.tuple (m)) ((g).length) ((m).length)) && ((coverN (.tuple (g)) (.tuple (ls)) (.tuple (rs)) ((ls).length) ((rs).length) ((g).length)) && (eqB (.nat ((m).length)) (.nat (((ls).length) + ((rs).length)))))))) + cp .band (flag (allN (fun i=>ltB (get (.tuple (ls)) i) l) ((ls).length))) (flag ((allN (fun i=>ltB (get (.tuple (rs)) i) r) ((rs).length)) && ((matchN (.tuple (g)) (.tuple (m)) ((g).length) ((m).length)) && ((coverN (.tuple (g)) (.tuple (ls)) (.tuple (rs)) ((ls).length) ((rs).length) ((g).length)) && (eqB (.nat ((m).length)) (.nat (((ls).length) + ((rs).length))))))))) + cp .band (flag (allN (fun i=>edgeOK (get (.tuple (m)) i) l r) ((m).length))) (flag ((allN (fun i=>ltB (get (.tuple (ls)) i) l) ((ls).length)) && ((allN (fun i=>ltB (get (.tuple (rs)) i) r) ((rs).length)) && ((matchN (.tuple (g)) (.tuple (m)) ((g).length) ((m).length)) && ((coverN (.tuple (g)) (.tuple (ls)) (.tuple (rs)) ((ls).length) ((rs).length) ((g).length)) && (eqB (.nat ((m).length)) (.nat (((ls).length) + ((rs).length)))))))))) + cp .band (flag (allN (fun i=>edgeOK (get (.tuple (g)) i) l r) ((g).length))) (flag ((allN (fun i=>edgeOK (get (.tuple (m)) i) l r) ((m).length)) && ((allN (fun i=>ltB (get (.tuple (ls)) i) l) ((ls).length)) && ((allN (fun i=>ltB (get (.tuple (rs)) i) r) ((rs).length)) && ((matchN (.tuple (g)) (.tuple (m)) ((g).length) ((m).length)) && ((coverN (.tuple (g)) (.tuple (ls)) (.tuple (rs)) ((ls).length) ((rs).length) ((g).length)) && (eqB (.nat ((m).length)) (.nat (((ls).length) + ((rs).length)))))))))))
theorem verifyCompute (l r:Value)(g m ls rs:List Value) :
  Computes program [l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))] body_verify (flag (validB l r g m ls rs)) (verifyPrice l r g m ls rs) := by
  rw [body_verify,verifyPrice]
  have h_s2 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s2"⟩) (i:=2) rfl
  have h_s4 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s4"⟩) (i:=2) rfl
  have h_s3 := computes_len (s:=⟨"verify","s3"⟩) h_s4
  have h_s5 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s5"⟩) (i:=0) rfl
  have h_s6 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s6"⟩) (i:=1) rfl
  have h_s1 := computes_call (s:=⟨"verify","s1"⟩) (f:=7) (obtains_cons h_s2 (obtains_cons h_s3 (obtains_cons h_s5 (obtains_one h_s6)))) (d:=definition_allEdges) rfl rfl (allEdgesCompute (.tuple (g)) l r ((g).length))
  have h_s9 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s9"⟩) (i:=3) rfl
  have h_s11 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s11"⟩) (i:=3) rfl
  have h_s10 := computes_len (s:=⟨"verify","s10"⟩) h_s11
  have h_s12 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s12"⟩) (i:=0) rfl
  have h_s13 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s13"⟩) (i:=1) rfl
  have h_s8 := computes_call (s:=⟨"verify","s8"⟩) (f:=7) (obtains_cons h_s9 (obtains_cons h_s10 (obtains_cons h_s12 (obtains_one h_s13)))) (d:=definition_allEdges) rfl rfl (allEdgesCompute (.tuple (m)) l r ((m).length))
  have h_s16 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s16"⟩) (i:=4) rfl
  have h_s18 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s18"⟩) (i:=4) rfl
  have h_s17 := computes_len (s:=⟨"verify","s17"⟩) h_s18
  have h_s19 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s19"⟩) (i:=0) rfl
  have h_s15 := computes_call (s:=⟨"verify","s15"⟩) (f:=8) (obtains_cons h_s16 (obtains_cons h_s17 (obtains_one h_s19))) (d:=definition_allRange) rfl rfl (allRangeCompute (.tuple (ls)) l ((ls).length))
  have h_s22 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s22"⟩) (i:=5) rfl
  have h_s24 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s24"⟩) (i:=5) rfl
  have h_s23 := computes_len (s:=⟨"verify","s23"⟩) h_s24
  have h_s25 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s25"⟩) (i:=1) rfl
  have h_s21 := computes_call (s:=⟨"verify","s21"⟩) (f:=8) (obtains_cons h_s22 (obtains_cons h_s23 (obtains_one h_s25))) (d:=definition_allRange) rfl rfl (allRangeCompute (.tuple (rs)) r ((rs).length))
  have h_s28 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s28"⟩) (i:=2) rfl
  have h_s29 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s29"⟩) (i:=3) rfl
  have h_s31 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s31"⟩) (i:=3) rfl
  have h_s30 := computes_len (s:=⟨"verify","s30"⟩) h_s31
  have h_s27 := computes_call (s:=⟨"verify","s27"⟩) (f:=13) (obtains_cons h_s28 (obtains_cons h_s29 (obtains_one h_s30))) (d:=definition_matching) rfl rfl (matchingCompute (g) (.tuple (m)) ((m).length))
  have h_s34 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s34"⟩) (i:=2) rfl
  have h_s36 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s36"⟩) (i:=2) rfl
  have h_s35 := computes_len (s:=⟨"verify","s35"⟩) h_s36
  have h_s37 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s37"⟩) (i:=4) rfl
  have h_s38 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s38"⟩) (i:=5) rfl
  have h_s33 := computes_call (s:=⟨"verify","s33"⟩) (f:=15) (obtains_cons h_s34 (obtains_cons h_s35 (obtains_cons h_s37 (obtains_one h_s38)))) (d:=definition_covered) rfl rfl (coveredCompute (.tuple (g)) (ls) (rs) ((g).length))
  have h_s41 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s41"⟩) (i:=3) rfl
  have h_s40 := computes_len (s:=⟨"verify","s40"⟩) h_s41
  have h_s44 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s44"⟩) (i:=4) rfl
  have h_s43 := computes_len (s:=⟨"verify","s43"⟩) h_s44
  have h_s46 := computes_loc (P:=program) (env:=[l,r,(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]) (s:=⟨"verify","s46"⟩) (i:=5) rfl
  have h_s45 := computes_len (s:=⟨"verify","s45"⟩) h_s46
  have h_s42 := computes_prim (s:=⟨"verify","s42"⟩) (op:=.add) h_s43 h_s45
  have h_s39 := eqCall (s:=⟨"verify","s39"⟩) h_s40 h_s42
  have h_s32 := computes_prim (s:=⟨"verify","s32"⟩) (op:=.band) h_s33 h_s39
  rw [band_flag] at h_s32
  have h_s26 := computes_prim (s:=⟨"verify","s26"⟩) (op:=.band) h_s27 h_s32
  rw [band_flag] at h_s26
  have h_s20 := computes_prim (s:=⟨"verify","s20"⟩) (op:=.band) h_s21 h_s26
  rw [band_flag] at h_s20
  have h_s14 := computes_prim (s:=⟨"verify","s14"⟩) (op:=.band) h_s15 h_s20
  rw [band_flag] at h_s14
  have h_s7 := computes_prim (s:=⟨"verify","s7"⟩) (op:=.band) h_s8 h_s14
  rw [band_flag] at h_s7
  have h_s0 := computes_prim (s:=⟨"verify","s0"⟩) (op:=.band) h_s1 h_s7
  rw [band_flag] at h_s0
  exact h_s0

def mainPrice (l r:Nat)(g m ls rs:List Value) : Pair := (((((rd + (lengthEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))).1.price) + lit) + call + scalarCost .compare (.nat (6)) (.nat (6))) + ((((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (0))).1.price) + (rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (0))).1.price)) + call + scalarCost .compare (.nat (l)) (.nat (l))) + ((((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (1))).1.price) + (rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (1))).1.price)) + call + scalarCost .compare (.nat (r)) (.nat (r))) + (((((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (2))).1.price) + (lengthEvent (.tuple (g))).1.price) + ((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (2))).1.price) + (lengthEvent (.tuple (g))).1.price)) + call + scalarCost .compare (.nat ((g).length)) (.nat ((g).length))) + (((((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (3))).1.price) + (lengthEvent (.tuple (m))).1.price) + ((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (3))).1.price) + (lengthEvent (.tuple (m))).1.price)) + call + scalarCost .compare (.nat ((m).length)) (.nat ((m).length))) + (((((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (4))).1.price) + (lengthEvent (.tuple (ls))).1.price) + ((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (4))).1.price) + (lengthEvent (.tuple (ls))).1.price)) + call + scalarCost .compare (.nat ((ls).length)) (.nat ((ls).length))) + ((((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (5))).1.price) + (lengthEvent (.tuple (rs))).1.price) + ((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (5))).1.price) + (lengthEvent (.tuple (rs))).1.price)) + call + scalarCost .compare (.nat ((rs).length)) (.nat ((rs).length))) + cp .band (flag (eqB (.nat ((ls).length)) (.nat ((ls).length)))) (flag (eqB (.nat ((rs).length)) (.nat ((rs).length))))) + cp .band (flag (eqB (.nat ((m).length)) (.nat ((m).length)))) (flag ((eqB (.nat ((ls).length)) (.nat ((ls).length))) && (eqB (.nat ((rs).length)) (.nat ((rs).length)))))) + cp .band (flag (eqB (.nat ((g).length)) (.nat ((g).length)))) (flag ((eqB (.nat ((m).length)) (.nat ((m).length))) && ((eqB (.nat ((ls).length)) (.nat ((ls).length))) && (eqB (.nat ((rs).length)) (.nat ((rs).length))))))) + cp .band (flag (eqB (.nat (r)) (.nat (r)))) (flag ((eqB (.nat ((g).length)) (.nat ((g).length))) && ((eqB (.nat ((m).length)) (.nat ((m).length))) && ((eqB (.nat ((ls).length)) (.nat ((ls).length))) && (eqB (.nat ((rs).length)) (.nat ((rs).length)))))))) + cp .band (flag (eqB (.nat (l)) (.nat (l)))) (flag ((eqB (.nat (r)) (.nat (r))) && ((eqB (.nat ((g).length)) (.nat ((g).length))) && ((eqB (.nat ((m).length)) (.nat ((m).length))) && ((eqB (.nat ((ls).length)) (.nat ((ls).length))) && (eqB (.nat ((rs).length)) (.nat ((rs).length))))))))) + cp .band (flag (eqB (.nat (6)) (.nat (6)))) (flag ((eqB (.nat (l)) (.nat (l))) && ((eqB (.nat (r)) (.nat (r))) && ((eqB (.nat ((g).length)) (.nat ((g).length))) && ((eqB (.nat ((m).length)) (.nat ((m).length))) && ((eqB (.nat ((ls).length)) (.nat ((ls).length))) && (eqB (.nat ((rs).length)) (.nat ((rs).length)))))))))) + lit + cp .compare (flag ((eqB (.nat (6)) (.nat (6))) && ((eqB (.nat (l)) (.nat (l))) && ((eqB (.nat (r)) (.nat (r))) && ((eqB (.nat ((g).length)) (.nat ((g).length))) && ((eqB (.nat ((m).length)) (.nat ((m).length))) && ((eqB (.nat ((ls).length)) (.nat ((ls).length))) && (eqB (.nat ((rs).length)) (.nat ((rs).length)))))))))) (.nat (1))) + (((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (0))).1.price) + ((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (1))).1.price) + ((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (2))).1.price) + ((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (3))).1.price) + ((rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (4))).1.price) + (rd + lit + (getEvent (.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))])) (.nat (5))).1.price)))))) + call + verifyPrice (.nat (l)) (.nat (r)) (g) (m) (ls) (rs))
theorem mainCompute (l r:Nat)(g m ls rs:List Value) :
  Computes program [(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))] body_main (flag (validB (.nat l) (.nat r) g m ls rs)) (mainPrice l r g m ls rs) := by
  rw [body_main,mainPrice]
  have h_s5 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s5"⟩) (i:=0) rfl
  have h_s4 := computes_len (s:=⟨"main","s4"⟩) h_s5
  have h_s6 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s6"⟩) (v:=(.nat (6)))
  have h_s3 := eqCall (s:=⟨"main","s3"⟩) h_s4 h_s6
  have h_s10 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s10"⟩) (i:=0) rfl
  have h_s11 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s11"⟩) (v:=(.nat (0)))
  have h_s9 := computes_get (s:=⟨"main","s9"⟩) h_s10 h_s11
  have h_s13 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s13"⟩) (i:=0) rfl
  have h_s14 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s14"⟩) (v:=(.nat (0)))
  have h_s12 := computes_get (s:=⟨"main","s12"⟩) h_s13 h_s14
  have h_s8 := eqCall (s:=⟨"main","s8"⟩) h_s9 h_s12
  have h_s18 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s18"⟩) (i:=0) rfl
  have h_s19 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s19"⟩) (v:=(.nat (1)))
  have h_s17 := computes_get (s:=⟨"main","s17"⟩) h_s18 h_s19
  have h_s21 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s21"⟩) (i:=0) rfl
  have h_s22 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s22"⟩) (v:=(.nat (1)))
  have h_s20 := computes_get (s:=⟨"main","s20"⟩) h_s21 h_s22
  have h_s16 := eqCall (s:=⟨"main","s16"⟩) h_s17 h_s20
  have h_s27 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s27"⟩) (i:=0) rfl
  have h_s28 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s28"⟩) (v:=(.nat (2)))
  have h_s26 := computes_get (s:=⟨"main","s26"⟩) h_s27 h_s28
  have h_s25 := computes_len (s:=⟨"main","s25"⟩) h_s26
  have h_s31 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s31"⟩) (i:=0) rfl
  have h_s32 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s32"⟩) (v:=(.nat (2)))
  have h_s30 := computes_get (s:=⟨"main","s30"⟩) h_s31 h_s32
  have h_s29 := computes_len (s:=⟨"main","s29"⟩) h_s30
  have h_s24 := eqCall (s:=⟨"main","s24"⟩) h_s25 h_s29
  have h_s37 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s37"⟩) (i:=0) rfl
  have h_s38 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s38"⟩) (v:=(.nat (3)))
  have h_s36 := computes_get (s:=⟨"main","s36"⟩) h_s37 h_s38
  have h_s35 := computes_len (s:=⟨"main","s35"⟩) h_s36
  have h_s41 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s41"⟩) (i:=0) rfl
  have h_s42 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s42"⟩) (v:=(.nat (3)))
  have h_s40 := computes_get (s:=⟨"main","s40"⟩) h_s41 h_s42
  have h_s39 := computes_len (s:=⟨"main","s39"⟩) h_s40
  have h_s34 := eqCall (s:=⟨"main","s34"⟩) h_s35 h_s39
  have h_s47 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s47"⟩) (i:=0) rfl
  have h_s48 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s48"⟩) (v:=(.nat (4)))
  have h_s46 := computes_get (s:=⟨"main","s46"⟩) h_s47 h_s48
  have h_s45 := computes_len (s:=⟨"main","s45"⟩) h_s46
  have h_s51 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s51"⟩) (i:=0) rfl
  have h_s52 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s52"⟩) (v:=(.nat (4)))
  have h_s50 := computes_get (s:=⟨"main","s50"⟩) h_s51 h_s52
  have h_s49 := computes_len (s:=⟨"main","s49"⟩) h_s50
  have h_s44 := eqCall (s:=⟨"main","s44"⟩) h_s45 h_s49
  have h_s56 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s56"⟩) (i:=0) rfl
  have h_s57 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s57"⟩) (v:=(.nat (5)))
  have h_s55 := computes_get (s:=⟨"main","s55"⟩) h_s56 h_s57
  have h_s54 := computes_len (s:=⟨"main","s54"⟩) h_s55
  have h_s60 := computes_loc (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s60"⟩) (i:=0) rfl
  have h_s61 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s61"⟩) (v:=(.nat (5)))
  have h_s59 := computes_get (s:=⟨"main","s59"⟩) h_s60 h_s61
  have h_s58 := computes_len (s:=⟨"main","s58"⟩) h_s59
  have h_s53 := eqCall (s:=⟨"main","s53"⟩) h_s54 h_s58
  have h_s43 := computes_prim (s:=⟨"main","s43"⟩) (op:=.band) h_s44 h_s53
  rw [band_flag] at h_s43
  have h_s33 := computes_prim (s:=⟨"main","s33"⟩) (op:=.band) h_s34 h_s43
  rw [band_flag] at h_s33
  have h_s23 := computes_prim (s:=⟨"main","s23"⟩) (op:=.band) h_s24 h_s33
  rw [band_flag] at h_s23
  have h_s15 := computes_prim (s:=⟨"main","s15"⟩) (op:=.band) h_s16 h_s23
  rw [band_flag] at h_s15
  have h_s7 := computes_prim (s:=⟨"main","s7"⟩) (op:=.band) h_s8 h_s15
  rw [band_flag] at h_s7
  have h_s2 := computes_prim (s:=⟨"main","s2"⟩) (op:=.band) h_s3 h_s7
  rw [band_flag] at h_s2
  have h_s62 := computes_lit (P:=program) (env:=[(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s62"⟩) (v:=(.nat (1)))
  have h_s1 := computes_prim (s:=⟨"main","s1"⟩) (op:=.compare) h_s2 h_s62
  have h_s65 := computes_loc (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s65"⟩) (i:=1) rfl
  have h_s66 := computes_lit (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s66"⟩) (v:=(.nat (0)))
  have h_s64 := computes_get (s:=⟨"main","s64"⟩) h_s65 h_s66
  have h_s68 := computes_loc (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s68"⟩) (i:=1) rfl
  have h_s69 := computes_lit (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s69"⟩) (v:=(.nat (1)))
  have h_s67 := computes_get (s:=⟨"main","s67"⟩) h_s68 h_s69
  have h_s71 := computes_loc (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s71"⟩) (i:=1) rfl
  have h_s72 := computes_lit (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s72"⟩) (v:=(.nat (2)))
  have h_s70 := computes_get (s:=⟨"main","s70"⟩) h_s71 h_s72
  have h_s74 := computes_loc (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s74"⟩) (i:=1) rfl
  have h_s75 := computes_lit (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s75"⟩) (v:=(.nat (3)))
  have h_s73 := computes_get (s:=⟨"main","s73"⟩) h_s74 h_s75
  have h_s77 := computes_loc (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s77"⟩) (i:=1) rfl
  have h_s78 := computes_lit (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s78"⟩) (v:=(.nat (4)))
  have h_s76 := computes_get (s:=⟨"main","s76"⟩) h_s77 h_s78
  have h_s80 := computes_loc (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s80"⟩) (i:=1) rfl
  have h_s81 := computes_lit (P:=program) (env:=[Value.empty,(.tuple ([(.nat (l)),(.nat (r)),(.tuple (g)),(.tuple (m)),(.tuple (ls)),(.tuple (rs))]))]) (s:=⟨"main","s81"⟩) (v:=(.nat (5)))
  have h_s79 := computes_get (s:=⟨"main","s79"⟩) h_s80 h_s81
  have h_s63 := computes_call (s:=⟨"main","s63"⟩) (f:=1) (obtains_cons h_s64 (obtains_cons h_s67 (obtains_cons h_s70 (obtains_cons h_s73 (obtains_cons h_s76 (obtains_one h_s79)))))) (d:=definition_verify) rfl rfl (verifyCompute (.nat (l)) (.nat (r)) (g) (m) (ls) (rs))
  exact computes_caseOf h_s1 (by simp [analyse,findArm,eqB,flag,primEvent,orderOf,order,lengthEvent,getEvent]) h_s63


def certificatePrice (l r:Nat)(g m:Graph)(ls rs:List Nat) : Pair :=
  entryQuote.price + mainPrice l r (encEdges g) (encEdges m) (encNats ls) (encNats rs)

theorem canonicalReturns (l r:Nat)(g m:Graph)(ls rs:List Nat) :
    Returns program (input l r g m ls rs)
      (flag (validB (.nat l) (.nat r) (encEdges g) (encEdges m) (encNats ls) (encNats rs)))
      (certificatePrice l r g m ls rs) :=
  program_returns_whole (d:=definition_main) rfl rfl (mainCompute l r (encEdges g) (encEdges m) (encNats ls) (encNats rs))

theorem exactGoodPrice {l r:Nat}{g m:Graph}{ls rs:List Nat}(h:CertGood l r g m ls rs) :
    Returns program (input l r g m ls rs) (.nat 1) (certificatePrice l r g m ls rs) := by
  have hp:=canonicalReturns l r g m ls rs
  rw [(verify_typed l r g m ls rs).2 h] at hp
  exact hp

theorem uniqueGoodPrice {l r:Nat}{g m:Graph}{ls rs:List Nat}(h:CertGood l r g m ls rs) {p:Pair}
    (hr:Returns program (input l r g m ls rs) (.nat 1) p) :
    p=certificatePrice l r g m ls rs := (Returns.unique hr (exactGoodPrice h)).2

#print axioms edgeOKCompute
#print axioms edgeEqCompute
#print axioms edgeSeparateCompute
#print axioms allEdgesCompute
#print axioms allRangeCompute
#print axioms hasEdgeCompute
#print axioms separateCompute
#print axioms matchingCompute
#print axioms coveredCompute
#print axioms verifyCompute
#print axioms mainCompute
#print axioms canonicalReturns
#print axioms exactGoodPrice
#print axioms uniqueGoodPrice
end LoomE4.MatchingShelf.Cost
