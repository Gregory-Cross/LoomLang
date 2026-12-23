import ShortestShelf
import WalkMath
import Join
namespace LoomE3.ShortestShelf
open Edges

def loopEnv (q : Input) (i : Nat) : List Value :=
 [q.graph, .nat q.G.length, .nat i, maskVal q.S, maskVal q.T, potsVal q.P]
def localEnv (q : Input) (e : Edges.Edge) :=
 [e.value, maskVal q.S, maskVal q.T, potsVal q.P]
def firstBadF (q : Input) (good : Edges.Edge → Bool) :=
 q.G.findIdx fun e => !good e
def testF (q : Input) (j : Nat) := read + read + (compareQuote j q.G.length).price
def checkF (q : Input) (pc : Edges.Edge → Pair) (j : Nat) :=
 read + read + getAt j + (read + (read + read)) + call + (q.G[j]?.map pc).getD ⟨0,0⟩
def turnF (q : Input) (pc : Edges.Edge → Pair) (j : Nat) :=
 testF q j + checkF q pc j + (read + (read + ((read + lit + (addQuote j 1).price) + (read + (read + read))))) + call
def lastF (q : Input) (good : Edges.Edge → Bool) (pc : Edges.Edge → Pair) :=
 testF q (firstBadF q good) + if firstBadF q good < q.G.length then checkF q pc (firstBadF q good) + lit else lit

def testExpr : Expr := .prim ⟨"edgesFinite","s001"⟩ .compare (.loc ⟨"edgesFinite","s002"⟩ 2) (.loc ⟨"edgesFinite","s003"⟩ 1)
def checkExpr : Expr := .call ⟨"edgesFinite","s005"⟩ 10
 [ .get ⟨"edgesFinite","s006"⟩ (.loc ⟨"edgesFinite","s007"⟩ 1) (.loc ⟨"edgesFinite","s008"⟩ 3),
   .loc ⟨"edgesFinite","s009"⟩ 4,.loc ⟨"edgesFinite","s010"⟩ 5,.loc ⟨"edgesFinite","s011"⟩ 6]
theorem test_computesF (q : Input) (j : Nat) :
 Computes program (loopEnv q j) testExpr (orderOf j q.G.length) (testF q j) :=
 computes_compare (computes_loc rfl) (computes_loc rfl)
theorem check_computesF (q : Input) (good : Edges.Edge → Bool) (pc : Edges.Edge → Pair)
    (hc : ∀ e ∈ q.G, Computes program (localEnv q e) finiteEdgeBody (bool (good e)) (pc e))
    (j : Nat) (hj : j < q.G.length) :
 Computes program (.empty :: loopEnv q j) checkExpr (bool (good q.G[j])) (checkF q pc j) := by
  rw [checkF,List.getElem?_eq_getElem hj]
  exact computes_call (obtains_cons (computes_get_inside (computes_loc rfl) (computes_loc rfl)
    (by simp [loopEnv,Input.graph,List.getElem?_map,List.getElem?_eq_getElem hj]))
    (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_loc rfl)))) rfl rfl
    (hc _ (List.getElem_mem hj))
theorem turn_computesF (q : Input) (good : Edges.Edge → Bool) (pc : Edges.Edge → Pair)
    (hc : ∀ e ∈ q.G, Computes program (localEnv q e) finiteEdgeBody (bool (good e)) (pc e))
    (j : Nat) (hj : j < firstBadF q good) :
 Passes program (loopEnv q j) edgesFiniteBody (loopEnv q (j+1)) edgesFiniteBody (turnF q pc j) := by
  have hl : j < q.G.length := Nat.lt_of_lt_of_le hj List.findIdx_le_length
  have hg : good q.G[j] = true := by simpa using List.not_of_lt_findIdx hj
  have ht := test_computesF q j
  have he := check_computesF q good pc hc j hl
  rw [orderOf_lt hl] at ht
  rw [hg] at he
  exact ((passes_caseOf ht rfl).trans (passes_caseOf he rfl)).trans
    (passes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_cons (computes_add (computes_loc rfl) computes_lit)
      (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_loc rfl)))))) rfl rfl)
theorem last_computesF (q : Input) (good : Edges.Edge → Bool) (pc : Edges.Edge → Pair)
    (hc : ∀ e ∈ q.G, Computes program (localEnv q e) finiteEdgeBody (bool (good e)) (pc e)) :
 Computes program (loopEnv q (firstBadF q good)) edgesFiniteBody (bool (q.G.all good)) (lastF q good pc) := by
  have ht := test_computesF q (firstBadF q good)
  rw [lastF]
  split
  · rename_i hl
    have hb : good q.G[firstBadF q good] = false := by
      simpa using (show (!good q.G[firstBadF q good]) = true from List.findIdx_getElem (w := hl))
    have he := check_computesF q good pc hc _ hl
    rw [orderOf_lt hl] at ht
    rw [hb] at he
    rw [show q.G.all good = false from List.all_eq_false.2 ⟨_, List.getElem_mem hl, by simp [hb]⟩]
    exact computes_caseOf ht rfl (computes_caseOf he rfl computes_lit)
  · rename_i hl
    have h : firstBadF q good = q.G.length := Nat.le_antisymm List.findIdx_le_length (Nat.le_of_not_lt hl)
    rw [show q.G.all good = true from List.all_eq_true.2 fun e hm => by simpa using List.findIdx_eq_length.1 h e hm]
    rw [h,orderOf_eq] at ht
    rw [h]
    exact computes_caseOf ht rfl computes_lit
theorem finiteLoopComputes (q : Input) (good : Edges.Edge → Bool) (pc : Edges.Edge → Pair)
    (hc : ∀ e ∈ q.G, Computes program (localEnv q e) finiteEdgeBody (bool (good e)) (pc e)) :
 Computes program q.edgeArgs edgesFiniteBody (bool (q.G.all good))
  (upTo (turnF q pc) (firstBadF q good) + lastF q good pc) :=
 loop (turn_computesF q good pc hc) (last_computesF q good pc hc)

#print axioms finiteLoopComputes
end LoomE3.ShortestShelf
namespace LoomE3.ShortestShelf
theorem computesValueUnique {P : Program} {env : List Value} {e : Expr} {v w : Value} {p q : Pair}
    (hv : Computes P env e v p) (hw : Computes P env e w q) : v = w := by
  obtain ⟨t₁,h₁⟩ := hv [] q []
  obtain ⟨t₂,h₂⟩ := hw [] p []
  rw [Pair.add_comm' p q] at h₂
  have a : Ends P none ⟨.eval env e, [], q+p, []⟩ ⟨.returned v,q,t₁⟩ :=
    ⟨_,h₁,rfl⟩
  have b : Ends P none ⟨.eval env e, [], q+p, []⟩ ⟨.returned w,p,t₂⟩ :=
    ⟨_,h₂,rfl⟩
  have h := (ends_iff.1 a).symm.trans (ends_iff.1 b)
  cases h
  rfl

theorem finiteLoopYes (q : Input) (good : Edges.Edge → Bool) (pc : Edges.Edge → Pair)
    (hc : ∀ e ∈ q.G, Computes program (localEnv q e) finiteEdgeBody (Edges.bool (good e)) (pc e))
    (yes : done edgesFiniteBody q.edgeArgs Edges.yes) :
    ∀ e ∈ q.G, good e = true := by
  obtain ⟨p,hp⟩ := yes
  have h := computesValueUnique hp (finiteLoopComputes q good pc hc)
  have h' : q.G.all good = true := by
    cases he : q.G.all good <;> simp [he,Edges.yes,Edges.bool] at h ⊢
  exact List.all_eq_true.1 h'

#print axioms computesValueUnique
#print axioms finiteLoopYes
end LoomE3.ShortestShelf
