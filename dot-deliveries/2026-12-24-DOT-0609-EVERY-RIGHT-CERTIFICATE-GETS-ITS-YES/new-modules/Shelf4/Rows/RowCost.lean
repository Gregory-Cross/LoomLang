import Shelf4.Rows.Converse
import Shelf4.Rows.ParityCost
namespace LoomE4.ShelfRows.Price
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
open LoomE4 RowsMath

def readRow (rs:List Nat) (i:Nat):Pair:=(getEvent (nrows rs) (.nat i)).1.price
def vguard (m i:Nat):Pair:=rd+rd+call+scalarPrice i m
def rowTest (rs:List Nat) (i lim r:Nat):Pair:=(rd+rd+readRow rs i)+rd+call+scalarPrice r lim
def validateTurn (i:Nat):Pair:=rd+rd+(rd+lit+cp .add i 1)+rd+call
def rowsPrice (rs:List Nat) (lim i:Nat):Pair:=
 if h:i<rs.length then vguard rs.length i+rowTest rs i lim rs[i]+validateTurn i+rowsPrice rs lim (i+1)
 else vguard rs.length i+lit
termination_by rs.length-i
decreasing_by omega

theorem rowsCompute (rs:List Nat) (n i:Nat) (_hi:i≤rs.length) (hv:Valid n rs):
    Computes program [nrows rs,.nat rs.length,.nat i,.nat (2^(n+1))] body_rowsValid (tr 1) (rowsPrice rs (2^(n+1)) i) := by
  rw [body_rowsValid,rowsPrice]
  have a := computes_loc (P:=program) (env:=[nrows rs,.nat rs.length,.nat i,.nat (2^(n+1))]) (s:=⟨"rowsValid","s2"⟩) (i:=2) rfl
  have b := computes_loc (P:=program) (env:=[nrows rs,.nat rs.length,.nat i,.nat (2^(n+1))]) (s:=⟨"rowsValid","s3"⟩) (i:=1) rfl
  have g := computes_call (s:=⟨"rowsValid","s1"⟩) (f:=2) (obtains_two a b) (d:=def_lt) rfl rfl (ltCompute i rs.length)
  by_cases h:i<rs.length
  · simp only [h,dite_eq_left] at g ⊢
    have hr:=hv rs[i] (List.getElem_mem h)
    let env := [Value.tuple [],nrows rs,.nat rs.length,.nat i,.nat (2^(n+1))]
    have h8:=computes_loc (P:=program) (env:=env) (s:=⟨"rowsValid","s8"⟩) (i:=1) rfl
    have h9:=computes_loc (P:=program) (env:=env) (s:=⟨"rowsValid","s9"⟩) (i:=3) rfl
    have get:=computes_get (s:=⟨"rowsValid","s7"⟩) h8 h9
    change Computes program env _ (getEvent (nrows rs) (.nat i)).2 _ at get
    rw [get_nrows rs i h] at get
    have h10:=computes_loc (P:=program) (env:=env) (s:=⟨"rowsValid","s10"⟩) (i:=4) rfl
    have g2:=computes_call (s:=⟨"rowsValid","s6"⟩) (f:=2) (obtains_two get h10) (d:=def_lt) rfl rfl (ltCompute rs[i] (2^(n+1)))
    simp only [hr,ite_true] at g2
    let env2 := Value.tuple []::env
    have h13:=computes_loc (P:=program) (env:=env2) (s:=⟨"rowsValid","s13"⟩) (i:=2) rfl
    have h14:=computes_loc (P:=program) (env:=env2) (s:=⟨"rowsValid","s14"⟩) (i:=3) rfl
    have h16:=computes_loc (P:=program) (env:=env2) (s:=⟨"rowsValid","s16"⟩) (i:=4) rfl
    have h17:=computes_lit (P:=program) (env:=env2) (s:=⟨"rowsValid","s17"⟩) (v:=.nat 1)
    have h15:=computes_add (s:=⟨"rowsValid","s15"⟩) h16 h17
    have h18:=computes_loc (P:=program) (env:=env2) (s:=⟨"rowsValid","s18"⟩) (i:=5) rfl
    have hc:=computes_call (s:=⟨"rowsValid","s12"⟩) (f:=3) (obtains_cons h13 (obtains_cons h14 (obtains_two h15 h18))) (d:=def_rowsValid) rfl rfl (rowsCompute rs n (i+1) (by omega) hv)
    refine Computes.cast (computes_caseOf g rfl (computes_caseOf g2 rfl hc)) ?_
    apply Pair.ext' <;> simp [vguard,rowTest,validateTurn,rd,lit,call,cp,readRow,env,env2,primEvent,Nat.add_assoc] <;> omega
  · simp only [h,dite_eq_right] at g ⊢
    refine Computes.cast (computes_caseOf g rfl computes_lit) ?_
    rfl
termination_by rs.length-i
decreasing_by omega
#print axioms rowsCompute
end LoomE4.ShelfRows.Price
