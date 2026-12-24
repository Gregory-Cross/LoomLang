import SmallPrice
import GeneratedSeven
namespace LoomE4.Seven581
open SmallPrice SmallSevenGenerated
set_option maxHeartbeats 5000000
set_option linter.unusedSimpArgs false

def at_ (o : String) : Site := ⟨"main",o⟩
def test : Expr := .prim (at_ "test") .compare (.loc (at_ "a3") 1) (.loc (at_ "b3") 0)
def callArgs : List Expr := [test,.loc (at_ "a4") 1,.loc (at_ "b4") 0]
def ask : Expr := .call (at_ "ask") 1 callArgs
def getA : Expr := .get (at_ "a1") (.loc (at_ "p1") 0) (.lit (at_ "i0") (.nat 0))
def getB : Expr := .get (at_ "b1") (.loc (at_ "p2") 1) (.lit (at_ "i1") (.nat 1))
def same : Expr := .lit ⟨"minus","same"⟩ (.nat 0)
def less : Expr := .prim ⟨"minus","less"⟩ .sub (.loc ⟨"minus","m"⟩ 0) (.loc ⟨"minus","n"⟩ 1)
theorem bodyEq : body_main = .letIn (at_ "a") getA (.letIn (at_ "b") getB ask) := rfl

def argVals (a b : Value) := [pvalue .compare a b,a,b]
def tail (a b : Value) : Pair :=
  match a,b with
  | .nat m,.nat n => if m=n then one else if n<m then two+pcost .sub a b else ⟨0,0⟩
  | _,_ => ⟨0,0⟩
def endAB (a b : Value) : End :=
  match a,b with
  | .nat m,.nat n => if n≤m then .returned (.nat (m-n)) else .failed 1 (argVals a b)
  | _,_ => .failed 1 (argVals a b)
def argsPrice (a b : Value) : Pair := ⟨4,0⟩ + pcost .compare a b
def callPrice (a b : Value) : Pair := argsPrice a b + one + tail a b
def cost (x : Value) : Pair :=
  ⟨10,0⟩ + gcost x 0 + gcost x 1 + pcost .compare (field x 0) (field x 1) + tail (field x 0) (field x 1)
def ending (x : Value) := endAB (field x 0) (field x 1)

/-- A body either returns or fails at an unmatched call, with its exact price. -/
inductive Exact (P : Program) (env : List Value) (e : Expr) : End → Pair → Prop where
  | ret {v p} : Computes P env e v p → Exact P env e (.returned v) p
  | fail {f args p} : Fails P env e f args p → Exact P env e (.failed f args) p

theorem Exact.letIn {P env s a b w p q end_} (h : Computes P env a w p)
    (ht : Exact P (w::env) b end_ q) : Exact P env (.letIn s a b) end_ (p+q) := by
  cases ht with
  | ret ht => exact .ret (computes_let h ht)
  | fail ht => exact .fail (fails_let_right h ht)

theorem Exact.whole {P x d e p end_} (hd : P.defs[P.entry]?=some d) (hb : d.body=.plain e)
    (h : Exact P [x] e end_ p) : Behaves P none x end_ (entryQuote.price+p) := by
  cases h with
  | ret h => exact program_returns_whole hd hb h
  | fail h => exact program_fails_whole hd hb h

theorem argsComputed (a b x : Value) :
    Obtains program [b,a,x] callArgs (argVals a b) (argsPrice a b) := by
  have h1 : Computes program [b,a,x] test (pvalue .compare a b) (two+pcost .compare a b) :=
    computes_prim (computes_loc rfl) (computes_loc rfl)
  have h2 : Computes program [b,a,x] (.loc (at_ "a4") 1) a one := computes_loc rfl
  have h3 : Computes program [b,a,x] (.loc (at_ "b4") 0) b one := computes_loc rfl
  have hh := obtains_cons h1 (obtains_two h2 h3)
  have hp : two+pcost .compare a b+(one+one)=argsPrice a b := by
    apply Pair.ext' <;> simp only [argsPrice,Pair.add_W,Pair.add_C,one,two] <;> omega
  rw [hp] at hh
  exact hh

theorem equalMatch (m n : Nat) (h : m=n) :
    firstMatch body_minus (argVals (.nat m) (.nat n))=some ([.nat m,.nat n],same) := by
  subst n
  simp [body_minus,argVals,pvalue,primEvent,orderOf,firstMatch,fitHead,Pattern.fit,order,Value.empty,same]

theorem greaterMatch (m n : Nat) (h : n<m) :
    firstMatch body_minus (argVals (.nat m) (.nat n))=some ([.nat m,.nat n],less) := by
  have h1 : ¬ m<n := by omega
  have h2 : m≠n := by omega
  simp [body_minus,argVals,pvalue,primEvent,orderOf,firstMatch,fitHead,Pattern.fit,order,Value.empty,less,h1,h2]

theorem lessMatch (m n : Nat) (h : m<n) :
    firstMatch body_minus (argVals (.nat m) (.nat n))=none := by
  simp [body_minus,argVals,pvalue,primEvent,orderOf,firstMatch,fitHead,Pattern.fit,order,Value.empty,h]

theorem wrongMatch (a b : Value) (h : ¬ ∃ m n, a=.nat m ∧ b=.nat n) :
    firstMatch body_minus (argVals a b)=none := by
  cases a <;> cases b <;> simp [body_minus,argVals,pvalue,primEvent,firstMatch,fitHead,Pattern.fit,order,Value.none,option,Value.empty] at *

theorem pairZero (p : Pair) : p + ⟨0,0⟩ = p := by cases p; rfl
theorem pairTwo : (⟨1,0⟩:Pair) + ⟨1,0⟩ = ⟨2,0⟩ := rfl

theorem callExact (a b x : Value) : Exact program [b,a,x] ask (endAB a b) (callPrice a b) := by
  have hargs := argsComputed a b x
  cases a <;> cases b
  case nat.nat m n =>
    by_cases he : m=n
    · have h := computes_call_ruled (s := at_ "ask") (f := 1) hargs (d := definition_minus) rfl rfl
        (equalMatch m n he) (computes_lit (s := ⟨"minus","same"⟩) (v := .nat 0))
      have hle : n≤m := by omega
      have hz : m-n=0 := by omega
      simp only [endAB,if_pos hle,hz]
      exact Exact.ret (by simpa [ask,callPrice,tail,he,one,callQuote,literalQuote,Quote.known,Quote.price] using h)
    · by_cases hg : n<m
      · have h := computes_call_ruled (s := at_ "ask") (f := 1) hargs (d := definition_minus) rfl rfl
          (greaterMatch m n hg)
          (computes_sub (s := ⟨"minus","less"⟩) (l := .loc ⟨"minus","m"⟩ 0)
            (r := .loc ⟨"minus","n"⟩ 1) (computes_loc rfl) (computes_loc rfl))
        have hle : n≤m := by omega
        simp only [endAB,if_pos hle]
        exact Exact.ret (by simpa [ask,callPrice,tail,he,hg,one,two,pcost,primEvent,callQuote,localQuote,Quote.known,Quote.price,pairTwo] using h)
      · have hlt : m<n := by omega
        have hle : ¬ n≤m := by omega
        have h := fails_call (s := at_ "ask") (f := 1) hargs (d := definition_minus) rfl rfl (lessMatch m n hlt)
        simp only [endAB,if_neg hle]
        exact Exact.fail (by simpa [ask,callPrice,tail,he,hg,one,callQuote,Quote.known,Quote.price,pairZero] using h)
  all_goals
    have h := fails_call (s := at_ "ask") (f := 1) hargs (d := definition_minus) rfl rfl (wrongMatch _ _ (by simp))
    simp only [endAB]
    exact Exact.fail (by simpa [ask,callPrice,tail,one,callQuote,Quote.known,Quote.price,pairZero] using h)

theorem whole (x : Value) : Behaves program none x (ending x) (cost x) := by
  have ha : Computes program [x] getA (field x 0) (two+gcost x 0) := getRead x 0 rfl
  have hb : Computes program [field x 0,x] getB (field x 1) (two+gcost x 1) := getRead x 1 rfl
  have h : Exact program [x] body_main (ending x) (two+gcost x 0+(two+gcost x 1+callPrice (field x 0) (field x 1))) := by
    rw [bodyEq]
    exact Exact.letIn ha (Exact.letIn hb (callExact (field x 0) (field x 1) x))
  have he : entryQuote.price + (two+gcost x 0+(two+gcost x 1+callPrice (field x 0) (field x 1)))=cost x := by
    apply Pair.ext' <;> simp only [cost,callPrice,argsPrice,Pair.add_W,Pair.add_C,two,one,entryQuote,Quote.price,Quote.known] <;> omega
  have hr := h.whole rfl rfl
  rw [he] at hr
  exact hr

theorem naturalCost (m n : Nat) (more : List Value) :
    cost (.tuple (.nat m::.nat n::more)) =
    ⟨16+(compareQuote m n).work,2⟩ + tail (.nat m) (.nat n) := by
  apply Pair.ext'
  · simp [cost,field,gcost,getEvent,pcost,primEvent,Quote.price,Quote.known,show bits 0=1 from rfl,show bits 1=1 from rfl]
  · simp [cost,field,gcost,getEvent,pcost,primEvent,Quote.price,Quote.known,compareQuote]
    split <;> simp <;> omega

theorem naturalWhole (m n : Nat) (more : List Value) :
    Behaves program none (.tuple (.nat m::.nat n::more))
      (if n≤m then .returned (.nat (m-n)) else .failed 1 [orderOf m n,.nat m,.nat n])
      (⟨16+(compareQuote m n).work,2⟩+tail (.nat m) (.nat n)) := by
  have h := whole (.tuple (.nat m::.nat n::more))
  rw [naturalCost] at h
  exact h

#print axioms argsComputed
#print axioms callExact
#print axioms whole
#print axioms naturalWhole
end LoomE4.Seven581
