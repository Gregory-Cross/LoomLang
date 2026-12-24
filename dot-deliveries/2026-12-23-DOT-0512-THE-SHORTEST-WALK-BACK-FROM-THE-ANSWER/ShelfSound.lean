import FiniteGuards
import JoinR2
namespace LoomE3.ShortestShelf
open CertifiedWalk
theorem shelfShortestTyped (q : Input) (a b : Nat)
    (accepts : done checkBody [q.encode] (finiteResult a b)) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (↑a : Int)-(↑b : Int) ∧
    ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := by
  have hc := checkYesOK q a b accepts
  obtain ⟨v,hv,hev⟩ := finiteTotalEvidence q hc
  have hd := dispatchForward q v hv
  have hcheck := checkForward q v (fun _ => hd)
  rw [hc] at hcheck
  obtain ⟨_,hcheck⟩ := hcheck
  obtain ⟨_,ha⟩ := accepts
  have he : v = finiteResult a b := computesValueUnique hcheck ha
  obtain ⟨hS,hT,hP,hs,ht,hg,hw⟩ := hev a b he
  rw [he] at hv hd
  have fields := fieldsFromPrechecks q (acceptedEdgesYes q a b ⟨_,ha⟩) hS hT hP
  exact conditional_sound_r2 q a b (fun _ => hd) (fun _ => hv)
    (fun _ => ⟨hs,ht⟩) (fun _ => hg) (fun _ => hw) fields (boundedWalkSoundTyped q) ⟨_,ha⟩
#print axioms shelfShortestTyped
end LoomE3.ShortestShelf
namespace LoomE3.ShortestShelf
open CertifiedWalk

theorem checkTotal (q : Input) : ∃ v, done checkBody [q.encode] v := by
  cases hc : checkOK q
  · have h := checkForward q Edges.no (fun hh => by rw [hc] at hh; cases hh)
    rw [hc] at h
    exact ⟨_,h⟩
  · obtain ⟨v,hv,_⟩ := finiteTotalEvidence q hc
    have h := checkForward q v (fun _ => dispatchForward q v hv)
    rw [hc] at h
    exact ⟨_,h⟩

/-- Whole-reference-program result, not only the entry body: every run on the typed finite
encoding that returns shortest.0 has a shortest actual indexed walk. Includes arbitrary grants
and any schedule that actually returns (interrupted runs do not return). -/
theorem shelfShortestRun (q : Input) (a b : Nat) {σ : Schedule} {k : Pair} {o : Outcome}
    (hr : Runs program σ q.encode k o)
    (hy : o.result = .returned (finiteResult a b)) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (↑a : Int)-(↑b : Int) ∧
    ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := by
  rcases runs_without_schedule hr with ⟨i,out,hi⟩ | hr
  · rw [hy] at hi
    cases hi
  obtain ⟨v,p,hp⟩ := checkTotal q
  have hret : Returns program q.encode v (entryQuote.price + p) :=
    program_returns_whole rfl rfl hp
  have hactual : Returns program q.encode (finiteResult a b) (total o.trace) := by
    have h := behaves_of_finished hr (by rw [hy]; rfl)
    rw [hy] at h
    exact h
  have he := (Returns.unique hret hactual).1
  rw [he] at hp
  exact shelfShortestTyped q a b ⟨_,hp⟩
#print axioms shelfShortestRun
end LoomE3.ShortestShelf
