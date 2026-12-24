import Shelf.Ending
namespace LoomE3.ShelfSeven

def at_ (s : String) : Site := ⟨"main",s⟩
def mt (s : String) : Site := ⟨"minus",s⟩
def readA : Expr := .get (at_ "a1") (.loc (at_ "p1") 0) (.lit (at_ "i0") (.nat 0))
def readB : Expr := .get (at_ "b1") (.loc (at_ "p2") 1) (.lit (at_ "i1") (.nat 1))
def test : Expr := .prim (at_ "test") .compare (.loc (at_ "a3") 1) (.loc (at_ "b3") 0)
def args : List Expr := [test,.loc (at_ "a4") 1,.loc (at_ "b4") 0]
def ask : Expr := .call (at_ "ask") 1 args
def body : Expr := .letIn (at_ "a") readA (.letIn (at_ "b") readB ask)
def equalBody : Expr := .lit (mt "same") (.nat 0)
def greaterBody : Expr := .prim (mt "less") .sub (.loc (mt "m") 0) (.loc (mt "n") 1)
def rules : List Rule := [⟨[.con0 order 1,.var,.var],equalBody⟩,⟨[.con0 order 2,.var,.var],greaterBody⟩]
def program : Program := ⟨[],[⟨"main",1,.plain body⟩,⟨"minus",3,.ruled rules⟩],0⟩

def a (x : Value) : Value := (getEvent x (.nat 0)).2
def b (x : Value) : Value := (getEvent x (.nat 1)).2
def cmp (a b : Value) : Value := (primEvent .compare a b).2
def request (a b : Value) : List Value := [cmp a b,a,b]
def answerAB (a b : Value) : End :=
  match a,b with
  | .nat m,.nat n => if n ≤ m then .returned (.nat (m-n)) else .failed 1 (request a b)
  | _,_ => .failed 1 (request a b)
def answer (x : Value) : End := answerAB (a x) (b x)

def ga (x : Value) : Pair := (⟨2,0⟩ : Pair) + (getEvent x (.nat 0)).1.price
def gb (x : Value) : Pair := (⟨2,0⟩ : Pair) + (getEvent x (.nat 1)).1.price
def ac (a b : Value) : Pair := (⟨2,0⟩ : Pair) + (primEvent .compare a b).1.price + ⟨2,0⟩
def tail (a b : Value) : Pair :=
  match a,b with
  | .nat m,.nat n =>
    if m = n then ⟨1,0⟩
    else if n < m then (⟨2,0⟩ : Pair) + (primEvent .sub a b).1.price
    else ⟨0,0⟩
  | _,_ => ⟨0,0⟩
def price (x : Value) : Pair :=
  (⟨10,0⟩ : Pair) + (getEvent x (.nat 0)).1.price + (getEvent x (.nat 1)).1.price +
    (primEvent .compare (a x) (b x)).1.price + tail (a x) (b x)

theorem readA_computes (x : Value) : Computes program [x] readA (a x) (ga x) := by
  exact computes_get (computes_loc rfl) computes_lit

theorem readB_computes (x : Value) : Computes program [a x,x] readB (b x) (gb x) := by
  exact computes_get (computes_loc rfl) computes_lit

theorem arguments (a b x : Value) : Obtains program [b,a,x] args (request a b) (ac a b) := by
  exact obtains_cons (computes_prim (computes_loc rfl) (computes_loc rfl))
    (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) obtains_nil))

theorem same_match (m n : Nat) (h : m = n) :
    firstMatch rules (request (.nat m) (.nat n)) = some ([.nat m,.nat n],equalBody) := by
  subst n
  simp [rules, request, cmp, primEvent, orderOf, firstMatch, fitHead, Pattern.fit,Value.empty]

theorem greater_match (m n : Nat) (h : n < m) :
    firstMatch rules (request (.nat m) (.nat n)) = some ([.nat m,.nat n],greaterBody) := by
  simp [rules, request, cmp, primEvent, orderOf, firstMatch, fitHead, Pattern.fit,Value.empty,
    show ¬ m < n by omega, show m ≠ n by omega]

theorem less_match (m n : Nat) (h : m < n) :
    firstMatch rules (request (.nat m) (.nat n)) = none := by
  simp [rules, request, cmp, primEvent, orderOf, firstMatch, fitHead, Pattern.fit,Value.empty,h]

theorem wrong_match (a b : Value) (h : ¬ ∃ m n, a = .nat m ∧ b = .nat n) :
    firstMatch rules (request a b) = none := by
  cases a <;> cases b <;> simp_all [rules,request,cmp,primEvent,firstMatch,fitHead,Pattern.fit,Value.none,Value.empty,option,order]

theorem price_eq (x : Value) :
    entryQuote.price + (ga x + (gb x + (ac (a x) (b x) + callQuote.price + tail (a x) (b x)))) = price x := by
  apply Pair.ext' <;> simp [ga,gb,ac,price,entryQuote,callQuote,Quote.price,Quote.known] <;> omega

theorem price_zero_tail (x : Value) (h : tail (a x) (b x) = ⟨0,0⟩) :
    entryQuote.price + (ga x + (gb x + (ac (a x) (b x) + callQuote.price))) = price x := by
  rw [← price_eq, h]
  apply Pair.ext' <;> simp

theorem program_same (x : Value) (m n : Nat) (ha : a x = .nat m) (hb : b x = .nat n) (h : m = n) :
    Behaves program none x (answer x) (price x) := by
  have ar := arguments (a x) (b x) x
  have hm : firstMatch rules (request (a x) (b x)) = some ([.nat m,.nat n],equalBody) := by
    rw [ha,hb]; exact same_match m n h
  have hcall : Computes program [b x,a x,x] ask (.nat 0)
      (ac (a x) (b x) + callQuote.price + literalQuote.price) :=
    computes_call_ruled ar rfl rfl hm computes_lit
  have hp := program_returns_whole (P := program) (x := x) rfl rfl
    (computes_let (readA_computes x) (computes_let (readB_computes x) hcall))
  have ht : tail (a x) (b x) = literalQuote.price := by simp [tail,ha,hb,h,literalQuote,Quote.price,Quote.known]
  have he : answer x = .returned (.nat 0) := by simp [answer,answerAB,ha,hb,h]
  rw [he, ← price_eq, ht]
  exact hp

theorem program_greater (x : Value) (m n : Nat) (ha : a x = .nat m) (hb : b x = .nat n) (h : n < m) :
    Behaves program none x (answer x) (price x) := by
  have hm : firstMatch rules (request (a x) (b x)) = some ([.nat m,.nat n],greaterBody) := by
    rw [ha,hb]; exact greater_match m n h
  have hg : Computes program [.nat m,.nat n] greaterBody (.nat (m-n))
      ((⟨2,0⟩ : Pair) + (primEvent .sub (.nat m) (.nat n)).1.price) :=
    computes_prim (computes_loc rfl) (computes_loc rfl)
  have hc := computes_call_ruled (s := at_ "ask") (arguments (a x) (b x) x) (f := 1) rfl rfl hm hg
  have hp := program_returns_whole (P := program) (x := x) rfl rfl
    (computes_let (readA_computes x) (computes_let (readB_computes x) hc))
  have ht : tail (a x) (b x) = (⟨2,0⟩ : Pair) + (primEvent .sub (.nat m) (.nat n)).1.price := by
    simp [tail,ha,hb,h,show m ≠ n by omega]
  have he : answer x = .returned (.nat (m-n)) := by simp [answer,answerAB,ha,hb,show n ≤ m by omega]
  rw [he,← price_eq,ht]
  exact hp

theorem program_failed (x : Value)
    (hm : firstMatch rules (request (a x) (b x)) = none)
    (ht : tail (a x) (b x) = ⟨0,0⟩)
    (he : answer x = .failed 1 (request (a x) (b x))) :
    Behaves program none x (answer x) (price x) := by
  have hc : Fails program [b x,a x,x] ask 1 (request (a x) (b x))
      (ac (a x) (b x)+callQuote.price) := fails_call (arguments (a x) (b x) x) rfl rfl hm
  have hp := program_fails_whole (P := program) (x := x) rfl rfl
    (fails_let_right (readA_computes x) (fails_let_right (readB_computes x) hc))
  rw [he,← price_zero_tail x ht]
  exact hp

theorem behaves (x : Value) : Behaves program none x (answer x) (price x) := by
  cases ha : a x <;> cases hb : b x
  case nat.nat m n =>
    by_cases he : m = n
    · exact program_same x m n ha hb he
    by_cases hg : n < m
    · exact program_greater x m n ha hb hg
    have hl : m < n := by omega
    apply program_failed x
    · rw [ha,hb]; exact less_match m n hl
    · simp [tail,ha,hb,he,hg]
    · simp [answer,answerAB,ha,hb,show ¬ n ≤ m by omega]
  all_goals
    apply program_failed x
    · apply wrong_match; simp [ha,hb]
    · simp [tail,ha,hb]
    · simp [answer,answerAB,ha,hb]

theorem answer_finished (x : Value) : (answer x).finished = true := by
  cases ha : a x <;> cases hb : b x <;> simp [answer,answerAB,ha,hb] <;> try rfl
  split <;> rfl

theorem ending (x : Value) : program.ending program.entry [x] = some (answer x) := by
  obtain ⟨o,ho,_,hh,_⟩ := behaves x (price x)
  have h := (hh ⟨Nat.le_refl _,Nat.le_refl _⟩).1
  rw [← h]; exact ending_of_run ho (h.symm ▸ answer_finished x)

theorem any_run {x σ k o} (h : Runs program σ x k o) :
    (price x ≤ k ∧ o.result = answer x ∧ total o.trace = price x ∧ k = price x + o.bal) ∨
    (¬ price x ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out := by
  rcases runs_without_schedule h with hi | h'
  · exact .inr (.inr hi)
  obtain ⟨o',_,hu,h₁,h₂⟩ := behaves x k
  obtain rfl := hu o h'
  by_cases hk : price x ≤ k
  · exact .inl ⟨hk,h₁ hk⟩
  · obtain ⟨r,hr,_⟩ := h₂ hk
    exact .inr (.inl ⟨hk,r,hr⟩)

end LoomE3.ShelfSeven
