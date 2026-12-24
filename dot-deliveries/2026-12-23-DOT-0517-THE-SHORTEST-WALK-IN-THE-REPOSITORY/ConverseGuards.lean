import LoomE3.Programs.Shortest.ShelfSound
namespace LoomE3.ShortestShelf
open Edges

/-- Operational forward bridge: if the actual checks and final tail succeed, the actual entry
has an exact covering price.  This lemma does not yet prove the tail or certificate existence. -/
theorem shelfForwardFromTail (q : Input) (a b : Nat)
    (hc : checkOK q = true)
    (hs : ((q.S.length == q.n) && q.S.all maskGood) = true)
    (ht : ((q.T.length == q.n) && q.T.all maskGood) = true)
    (hp : ((q.P.length == q.n) && q.P.all potGood) = true)
    (tail : done finiteTail
      [.empty,.empty,.empty,potsVal q.P,maskVal q.T,maskVal q.S,.empty,
       q.graph,.nat q.n,.nat q.G.length,.nat q.s,.nat q.t,q.cert] (finiteResult a b)) :
    ∃ p, Returns program q.encode (finiteResult a b) p := by
  -- A direct guard chain, with each known passing Boolean rewritten before composition.
  have hmaskS := maskComputes q.S q.n
  have hmaskT := maskComputes q.T q.n
  have hpotP := potComputes q.P q.n
  rw [hs] at hmaskS
  rw [ht] at hmaskT
  rw [hp] at hpotP
  obtain ⟨_,hmaskS⟩ := hmaskS
  obtain ⟨_,hmaskT⟩ := hmaskT
  obtain ⟨_,hpotP⟩ := hpotP
  have hf : done finiteBody q.args (finiteResult a b) := by
    unfold finiteBody
    apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 5 5)⟩
    apply doneLet (v := maskVal q.S)
    · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
    apply doneLet (v := maskVal q.T)
    · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
    apply doneLet (v := potsVal q.P)
    · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
    apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hmaskS⟩
    apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hmaskT⟩
    apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hpotP⟩
    exact tail
  have h := checkForward q (finiteResult a b) (fun _ => dispatchForward q _ hf)
  rw [hc] at h
  obtain ⟨_,h⟩ := h
  exact ⟨_,program_returns_whole rfl rfl h⟩

#print axioms shelfForwardFromTail
end LoomE3.ShortestShelf
