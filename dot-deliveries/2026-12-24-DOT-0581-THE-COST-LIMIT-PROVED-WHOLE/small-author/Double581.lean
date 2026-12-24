import SmallPrice
namespace LoomE4.Double581
open SmallPrice
set_option maxHeartbeats 5000000

-- The exact constructor graph, copied from the named prime-proof package 02-double.patch;
-- only namespace of the E4 constructors changes.
def at_ (o : String) : Site := ⟨"main", o⟩
def yes : Value := .case truth 1 .empty
def no : Value := .case truth 0 .empty
def look : Expr := .caseOf (at_ "look") (.prim (at_ "test") .compare (.prim (at_ "calc") .add (.loc (at_ "q1") 0) (.loc (at_ "q2") 0))
  (.loc (at_ "n1") 1)) order [(1, .lit (at_ "yes") yes)] (some (.lit (at_ "no") no))
def body : Expr := .letIn (at_ "n") (.get (at_ "readN") (.loc (at_ "p0") 0) (.lit (at_ "idx0") (.nat 0)))
  (.letIn (at_ "q") (.get (at_ "readQ") (.loc (at_ "p1") 1) (.lit (at_ "idx1") (.nat 1))) look)
def program : Program := ⟨[], [⟨"main", 1, .plain body⟩], 0⟩

def tail (a b : Value) : Pair := match a,b with
  | .nat _,.nat _ => one
  | _,_ => ⟨0,0⟩

def result (a b : Value) : Value := match a,b with
  | .nat n,.nat q => if n=q+q then yes else no
  | _,_ => .none

def addVal (b : Value) := pvalue .add b b
def lookPrice (a b : Value) : Pair :=
  ⟨3,0⟩ + pcost .add b b + pcost .compare (addVal b) a + tail a b
def cost (x : Value) : Pair :=
  ⟨8,0⟩ + gcost x 0 + gcost x 1 + pcost .add (field x 1) (field x 1) +
    pcost .compare (addVal (field x 1)) (field x 0) + tail (field x 0) (field x 1)
def answer (x : Value) := result (field x 0) (field x 1)

theorem subjectComputes (a b x : Value) :
   Computes program [b,a,x] (.prim (at_ "test") .compare
     (.prim (at_ "calc") .add (.loc (at_ "q1") 0) (.loc (at_ "q2") 0)) (.loc (at_ "n1") 1))
     (pvalue .compare (addVal b) a) (⟨3,0⟩+pcost .add b b+pcost .compare (addVal b) a) := by
  have hl : Computes program [b,a,x] (.prim (at_ "calc") .add (.loc (at_ "q1") 0) (.loc (at_ "q2") 0))
      (addVal b) (two+pcost .add b b) := computes_prim (computes_loc rfl) (computes_loc rfl)
  have hr : Computes program [b,a,x] (.loc (at_ "n1") 1) a one := computes_loc rfl
  apply (computes_prim (s := at_ "test") hl hr).cast
  apply Pair.ext' <;> simp only [Pair.add_W,Pair.add_C,two,one,pcost] <;> omega

theorem lookComputes (a b x : Value) :
    Computes program [b,a,x] look (result a b) (lookPrice a b) := by
  have hs := subjectComputes a b x
  cases a <;> cases b
  case nat.nat n q =>
    simp only [pvalue,addVal,primEvent] at hs
    by_cases hlt : q+q<n
    · have he : n≠q+q := by omega
      have h := computes_caseOf (s := at_ "look") hs
        (c := order) (arms := [(1,.lit (at_ "yes") yes)]) (els := some (.lit (at_ "no") no))
        (env' := [.nat q,.nat n,x]) (e' := .lit (at_ "no") no)
        (by simp [analyse,orderOf,hlt,findArm]) computes_lit
      simpa [look,result,lookPrice,tail,he,one,addVal,pvalue,primEvent,literalQuote,Quote.known,Quote.price] using h
    · by_cases he : q+q=n
      · have h := computes_caseOf (s := at_ "look") hs
          (c := order) (arms := [(1,.lit (at_ "yes") yes)]) (els := some (.lit (at_ "no") no))
          (env' := [.empty,.nat q,.nat n,x]) (e' := .lit (at_ "yes") yes)
          (by simp [analyse,orderOf,hlt,he,findArm]) computes_lit
        simpa [look,result,lookPrice,tail,←he,one,addVal,pvalue,primEvent,literalQuote,Quote.known,Quote.price] using h
      · have hne : n≠q+q := by omega
        have h := computes_caseOf (s := at_ "look") hs
          (c := order) (arms := [(1,.lit (at_ "yes") yes)]) (els := some (.lit (at_ "no") no))
          (env' := [.nat q,.nat n,x]) (e' := .lit (at_ "no") no)
          (by simp [analyse,orderOf,hlt,he,findArm]) computes_lit
        simpa [look,result,lookPrice,tail,hne,one,addVal,pvalue,primEvent,literalQuote,Quote.known,Quote.price] using h
  all_goals
    have h := computes_caseOf_outside (s := at_ "look") hs
      (c := order) (arms := [(1,.lit (at_ "yes") yes)]) (els := some (.lit (at_ "no") no))
      (by rfl)
    have hz (p : Pair) : p + ⟨0,0⟩ = p := by cases p; rfl
    simpa [look,result,lookPrice,tail,hz] using h

theorem whole (x : Value) : Returns program x (answer x) (cost x) := by
  have hn : Computes program [x] (.get (at_ "readN") (.loc (at_ "p0") 0) (.lit (at_ "idx0") (.nat 0)))
      (field x 0) (two+gcost x 0) := getRead x 0 rfl
  have hq : Computes program [field x 0,x] (.get (at_ "readQ") (.loc (at_ "p1") 1) (.lit (at_ "idx1") (.nat 1)))
      (field x 1) (two+gcost x 1) := getRead x 1 rfl
  have hh : Computes program [x] body (answer x) _ :=
    computes_let hn (computes_let hq (lookComputes (field x 0) (field x 1) x))
  have hr := program_returns_whole rfl rfl hh
  have he : entryQuote.price + (two+gcost x 0+(two+gcost x 1+lookPrice (field x 0) (field x 1)))=cost x := by
    apply Pair.ext' <;> simp only [cost,lookPrice,Pair.add_W,Pair.add_C,two,entryQuote,Quote.known,Quote.price] <;> omega
  rw [he] at hr
  exact hr

theorem naturalCost (n q : Nat) (more : List Value) :
    cost (.tuple (.nat n::.nat q::more)) =
    ⟨15 + (addQuote q q).work + (compareQuote (q+q) n).work, bits (q+q)+2⟩ := by
  apply Pair.ext'
  · simp [cost,field,gcost,getEvent,pcost,primEvent,addVal,pvalue,tail,one,Quote.price,Quote.known,show bits 0=1 from rfl,show bits 1=1 from rfl]
    omega
  · simp [cost,field,gcost,getEvent,pcost,primEvent,addVal,pvalue,tail,one,Quote.price,Quote.known,addQuote,compareQuote]
    split <;> simp <;> omega

theorem naturalWhole (n q : Nat) (more : List Value) :
    Returns program (.tuple (.nat n::.nat q::more)) (if n=q+q then yes else no)
    ⟨15+(addQuote q q).work+(compareQuote (q+q) n).work,bits (q+q)+2⟩ := by
  have h := whole (.tuple (.nat n::.nat q::more))
  rw [naturalCost] at h
  exact h

example : Returns program (.tuple [.nat 6,.nat 3]) yes ⟨80,5⟩ := naturalWhole 6 3 []
example : Returns program (.tuple [.nat 6,.nat 2]) no ⟨80,5⟩ := naturalWhole 6 2 []
#print axioms whole
#print axioms naturalWhole
end LoomE4.Double581
