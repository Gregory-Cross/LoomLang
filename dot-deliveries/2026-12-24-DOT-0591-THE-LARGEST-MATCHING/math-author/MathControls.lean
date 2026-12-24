import MatchingMath
namespace Matching15
-- Fault 1: a repeated left endpoint can counterfeit two edges against one
-- cover vertex if left uniqueness is omitted.
example : let es : Graph := [(0,0),(0,1)]
    Cover es [0] [] ∧ (∀ e∈es,e∈es) ∧ (es.map Prod.snd).Nodup ∧
      ¬ (es.map Prod.fst).Nodup ∧ es.length > [0].length := by
  simp [Cover]
-- Fault 2: right endpoint uniqueness independently necessary.
example : let es : Graph := [(0,0),(1,0)]
    Cover es [] [0] ∧ (∀ e∈es,e∈es) ∧ (es.map Prod.fst).Nodup ∧
      ¬ (es.map Prod.snd).Nodup ∧ es.length > [0].length := by
  simp [Cover]
-- Fault 3: equal-cardinality non-edge is not a graph matching.
example : Cover [(0,0)] [0] [] ∧ ([(1,1)]:List Edge).length=[0].length ∧
    ¬ Matching [(0,0)] [(1,1)] := by simp [Cover,Matching]
-- Fault 4: omitting all-edge coverage lets a strictly suboptimal certificate pass.
example : Matching [(0,0),(1,1)] [(0,0)] ∧
    ([(0,0)]:List Edge).length=[0].length ∧
    ¬ Cover [(0,0),(1,1)] [0] [] ∧
    ¬ Maximum [(0,0),(1,1)] [(0,0)] := by
  refine ⟨by simp [Matching],rfl,by simp [Cover],?_⟩
  intro hm
  have hh:=hm.2 [(0,0),(1,1)] (by simp [Matching])
  simp at hh
-- Same label on distinct sides is entirely legal and must not be collapsed.
example : Matching [(0,1),(1,0)] [(0,1),(1,0)] ∧
    Cover [(0,1),(1,0)] [0] [0] ∧
    Maximum [(0,1),(1,0)] [(0,1),(1,0)] := by
  have hm:Matching [(0,1),(1,0)] [(0,1),(1,0)]:=by simp [Matching]
  have hc:Cover [(0,1),(1,0)] [0] [0]:=by simp [Cover]
  exact ⟨hm,hc,optimal hm hc rfl⟩
-- Valid but loose cover is not an optimality certificate.
example : Matching [(0,0)] [] ∧ Cover [(0,0)] [0] [] ∧ ¬ Maximum [(0,0)] [] := by
  refine ⟨by simp [Matching],by simp [Cover],?_⟩
  intro h;have hn:=h.2 [(0,0)] (by simp [Matching]);simp at hn
-- Empty graph: empty matching and empty cover prove maximum zero.
example : Maximum [] [] := optimal (by simp [Matching]) (ls:=[]) (rs:=[]) (by simp [Cover]) rfl
-- A repeated graph edge does not change the maximum; graph encoding may still reject it.
example : Maximum [(0,0),(0,0)] [(0,0)] :=
  optimal (by simp [Matching]) (ls:=[0]) (rs:=[]) (by simp [Cover]) rfl
end Matching15
