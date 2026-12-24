import SquaresProgram
namespace LoomE4.Squares625
set_option maxRecDepth 10000
set_option maxHeartbeats 400000
def field (x : Value) (i : Nat) := (getEvent x (.nat i)).2
def fieldPrice (x : Value) (i : Nat) := localQuote.price + literalQuote.price + (getEvent x (.nat i)).1.price
def sq (x : Value) (i : Nat) := (primEvent .mul (field x i) (field x i)).2
def sqPrice (x : Value) (i : Nat) := fieldPrice x i + fieldPrice x i + (primEvent .mul (field x i) (field x i)).1.price
def rhs (x : Value) := (primEvent .add (field x 0) (sq x 2)).2
def rhsPrice (x : Value) := fieldPrice x 0 + sqPrice x 2 + (primEvent .add (field x 0) (sq x 2)).1.price
def check (x : Value) := (primEvent .compare (sq x 1) (rhs x)).2
def checkPrice (x : Value) := sqPrice x 1 + rhsPrice x + (primEvent .compare (sq x 1) (rhs x)).1.price
def lenTag (x : Value) := (primEvent .compare (lengthEvent x).2 (.nat 3)).2
def lenPrice (x : Value) := (localQuote.price + (lengthEvent x).1.price) + literalQuote.price + (primEvent .compare (lengthEvent x).2 (.nat 3)).1.price

def bodyPrice (x : Value) : Pair :=
 match x with
 | .tuple xs => lenPrice x + if xs.length = 3 then checkPrice x else literalQuote.price
 | _ => lenPrice x
def price (x : Value) := entryQuote.price + bodyPrice x
def answer (x : Value) : Value :=
 match x with
 | .tuple [.nat n,.nat a,.nat b] => orderOf (a*a) (n+b*b)
 | _ => .none

theorem fieldCompute (x : Value) (i : Nat) (s t u : Site) :
 Computes program [.empty,x] (.get s (.loc t 1) (.lit u (.nat i))) (field x i) (fieldPrice x i) :=
 computes_get (computes_loc rfl) computes_lit

theorem eqCompute (x : Value) : Computes program [.empty,x] eqTest (check x) (checkPrice x) := by
 unfold eqTest check checkPrice sq sqPrice rhs rhsPrice
 exact computes_prim
   (computes_prim (fieldCompute x 1 _ _ _) (fieldCompute x 1 _ _ _))
   (computes_prim (fieldCompute x 0 _ _ _) (computes_prim (fieldCompute x 2 _ _ _) (fieldCompute x 2 _ _ _)))

theorem sizeCompute (x : Value) : Computes program [x] sizeTest (lenTag x) (lenPrice x) := by
 unfold sizeTest lenTag lenPrice
 exact computes_prim (computes_len (computes_loc rfl)) computes_lit

theorem check_exact (n a b : Value) :
 check (.tuple [n,a,b]) = answer (.tuple [n,a,b]) := by
 cases n <;> cases a <;> cases b <;> rfl

theorem length_three (xs : List Value) (h : xs.length = 3) : ∃ n a b, xs = [n,a,b] := by
 cases xs with
 | nil => simp at h
 | cons n xs =>
   cases xs with
   | nil => simp at h
   | cons a xs =>
     cases xs with
     | nil => simp at h
     | cons b xs =>
       cases xs with
       | nil => exact ⟨n,a,b,rfl⟩
       | cons y ys => simp at h

theorem wrong_length (xs : List Value) (h : xs.length ≠ 3) : answer (.tuple xs) = .none := by
 cases xs with
 | nil => rfl
 | cons n xs =>
   cases xs with
   | nil => cases n <;> rfl
   | cons a xs =>
     cases xs with
     | nil => cases n <;> cases a <;> rfl
     | cons b xs =>
       cases xs with
       | nil => exact (h rfl).elim
       | cons y ys => cases n <;> cases a <;> cases b <;> rfl

theorem branchCompute (x : Value) : Computes program [x] body (answer x) (bodyPrice x) := by
 cases x with
 | nat n =>
   exact computes_caseOf_outside (sizeCompute _) rfl
 | case c j v =>
   exact computes_caseOf_outside (sizeCompute _) rfl
 | tuple xs =>
   by_cases h : xs.length = 3
   · have e : analyse [.tuple xs] order [(1,eqTest)] (some invalid) (lenTag (.tuple xs)) = some (.eval [.empty,.tuple xs] eqTest) := by
       simp [lenTag,lengthEvent,h,primEvent,orderOf,analyse,findArm]
     have s : check (.tuple xs) = answer (.tuple xs) := by
       obtain ⟨n,a,b,rfl⟩ := length_three xs h
       exact check_exact n a b
     have hc := computes_caseOf (s:=⟨"main","root"⟩) (sizeCompute (.tuple xs)) e (eqCompute (.tuple xs))
     simpa [body,bodyPrice,h,s] using hc
   · have e : analyse [.tuple xs] order [(1,eqTest)] (some invalid) (lenTag (.tuple xs)) = some (.eval [.tuple xs] invalid) := by
       by_cases hl : xs.length < 3 <;> simp [lenTag,lengthEvent,primEvent,orderOf,analyse,findArm,h,hl]
     have ha := wrong_length xs h
     have hc := computes_caseOf (s:=⟨"main","root"⟩) (sizeCompute (.tuple xs)) e (computes_lit (s:=⟨"main","invalid"⟩) (v:=.none))
     simpa [body,bodyPrice,h,ha,invalid] using hc

theorem whole (x : Value) : Returns program x (answer x) (price x) :=
 program_returns_whole rfl rfl (branchCompute x)

theorem answer_value (x : Value) : program.value 0 [x] = some (answer x) := by
 obtain ⟨o,ho,_,he,_⟩ := whole x (price x)
 exact value_of_run ho (he ⟨Nat.le_refl _,Nat.le_refl _⟩).1

theorem answer_run {σ x k o v} (h : Runs program σ x k o) (hv : o.result=.returned v) : v=answer x :=
 Option.some.inj ((value_of_run h hv).symm.trans (answer_value x))

theorem exact_yes (n a b : Nat) :
 answer (.tuple [.nat n,.nat a,.nat b]) = .case order 1 .empty ↔ a*a = n+b*b := by
 by_cases h : a*a < n+b*b
 · simp [answer,orderOf,h,Nat.ne_of_lt h]
 · by_cases e : a*a = n+b*b <;> simp [answer,orderOf,h,e]

#print axioms whole
#print axioms answer_run
#print axioms exact_yes
end LoomE4.Squares625
