import LoomE3.Programs.Shortest.Negative
namespace LoomE3.ShortestShelf
open CertifiedWalk
open LoomE3.ShortestExist

def sameGraph (q : Input) (G : List Edges.Edge) (n s t : Nat) : Prop :=
  q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t

def finiteAnswer (G : List Edges.Edge) (n s t : Nat) : Prop :=
  ∃ (q : Input) (a b : Nat), sameGraph q G n s t ∧ ∃ p, Returns program q.encode (finiteResult a b) p
def noPathAnswer (G : List Edges.Edge) (n s t : Nat) : Prop :=
  ∃ q : Input, sameGraph q G n s t ∧ ∃ p, Returns program (encodeCert q (noPathCert q)) noPathResult p
def negativeAnswer (G : List Edges.Edge) (n s t : Nat) : Prop :=
  ∃ (q : Input) (v : Nat) (pre cyc post : List Nat), sameGraph q G n s t ∧
    ∃ p, Returns program (encodeCert q (negativeCert v pre cyc post)) unboundedResult p

theorem finiteAnswerMath {G : List Edges.Edge} {n s t : Nat} (h : finiteAnswer G n s t) :
    ∃ es, Walk (mapped G) s t es ∧ ∀ fs, Walk (mapped G) s t fs → cost es ≤ cost fs := by
  obtain ⟨q,a,b,⟨hg,_,hs,ht⟩,p,hr⟩ := h
  obtain ⟨w,pc,hpc⟩ := checkTotal q
  have hret : Returns program q.encode w (entryQuote.price+pc) := program_returns_whole rfl rfl hpc
  rw [(Returns.unique hret hr).1] at hpc
  obtain ⟨hw,_,hbest⟩ := shelfShortestTyped q a b ⟨_,hpc⟩
  change Walk (mapped q.G) q.s q.t q.path at hw
  change ∀ fs, Walk (mapped q.G) q.s q.t fs → cost q.path ≤ cost fs at hbest
  rw [hg,hs,ht] at hw hbest
  exact ⟨_,hw,hbest⟩

theorem noPathAnswerMath {G : List Edges.Edge} {n s t : Nat} (h : noPathAnswer G n s t) :
    ¬ LoomE3.ShortestExist.Reach (mapped G) s t := by
  obtain ⟨q,⟨hg,_,hs,ht⟩,p,hr⟩ := h
  obtain ⟨w,⟨pc,hpc⟩,he⟩ := noPathCheckTotal q
  have hret : Returns program (encodeCert q (noPathCert q)) w (entryQuote.price+pc) := program_returns_whole rfl rfl hpc
  rw [(Returns.unique hret hr).1] at he
  have hbad := noPathEvidenceSound q he
  change ¬ LoomE3.ShortestExist.Reach (mapped q.G) q.s q.t at hbad
  rwa [hg,hs,ht] at hbad

theorem negativeAnswerMath {G : List Edges.Edge} {n s t : Nat} (h : negativeAnswer G n s t) :
    ∀ B : Int, ∃ es, Walk (mapped G) s t es ∧ cost es < B := by
  obtain ⟨q,v,pre,cyc,post,⟨hg,_,hs,ht⟩,p,hr⟩ := h
  obtain ⟨w,⟨pc,hpc⟩,he⟩ := negativeCheckTotal q v pre cyc post
  have hret : Returns program (encodeCert q (negativeCert v pre cyc post)) w (entryQuote.price+pc) := program_returns_whole rfl rfl hpc
  rw [(Returns.unique hret hr).1] at he
  have hh := negEvidenceSound q v pre cyc post he
  change ∀ B : Int, ∃ es, Walk (mapped q.G) q.s q.t es ∧ cost es < B at hh
  rwa [hg,hs,ht] at hh

/-- Exactly one of the three kinds of certificate has a positive return, for a fixed typed graph.
The quantifier is over certificates and exact prices, not one supplied certificate or grant. -/
theorem graphTrichotomy (G : List Edges.Edge) (n s t : Nat)
    (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n)
    (hg : G.all (Edges.Edge.good n) = true) :
    (finiteAnswer G n s t ∧ ¬ noPathAnswer G n s t ∧ ¬ negativeAnswer G n s t) ∨
    (noPathAnswer G n s t ∧ ¬ finiteAnswer G n s t ∧ ¬ negativeAnswer G n s t) ∨
    (negativeAnswer G n s t ∧ ¬ finiteAnswer G n s t ∧ ¬ noPathAnswer G n s t) := by
  classical
  have hfn : finiteAnswer G n s t → ¬ noPathAnswer G n s t := by
    intro hf hn
    obtain ⟨es,hw,_⟩ := finiteAnswerMath hf
    exact noPathAnswerMath hn ⟨es,hw⟩
  have hfu : finiteAnswer G n s t → ¬ negativeAnswer G n s t := by
    intro hf hu
    obtain ⟨es,_,hbest⟩ := finiteAnswerMath hf
    obtain ⟨fs,hw,hl⟩ := negativeAnswerMath hu (cost es)
    exact (Int.not_lt_of_ge (hbest fs hw)) hl
  have hun : negativeAnswer G n s t → ¬ noPathAnswer G n s t := by
    intro hu hn
    obtain ⟨es,hw,_⟩ := negativeAnswerMath hu 0
    exact noPathAnswerMath hn ⟨es,hw⟩
  by_cases hr : LoomE3.ShortestExist.Reach (mapped G) s t
  · by_cases hneg : ∃ v zs, Relevant (mapped G) s t v ∧ Walk (mapped G) v v zs ∧ cost zs < 0
    · obtain ⟨q,v,pre,cyc,post,hg',hn',hs',ht',p,hp⟩ := graphNegative G n s t hs ht hg hneg
      have h : negativeAnswer G n s t := ⟨q,v,pre,cyc,post,⟨hg',hn',hs',ht'⟩,p,hp⟩
      exact .inr (.inr ⟨h,fun hf => hfu hf h,hun h⟩)
    · have hnon : ∀ v xs z ys, Walk (mapped G) s v xs → Walk (mapped G) v v z → Walk (mapped G) v t ys → 0 ≤ cost z := by
        intro v xs z ys hx hz hy
        by_cases h : 0 ≤ cost z
        · exact h
        · exact False.elim (hneg ⟨v,z,⟨⟨xs,hx⟩,⟨ys,hy⟩⟩,hz,by omega⟩)
      obtain ⟨q,a,b,hg',hn',hs',ht',p,hp⟩ := graphEncoding G n s t hs ht hg hr hnon
      have h : finiteAnswer G n s t := ⟨q,a,b,⟨hg',hn',hs',ht'⟩,p,hp⟩
      exact .inl ⟨h,hfn h,hfu h⟩
  · obtain ⟨q,hg',hn',hs',ht',p,hp⟩ := graphNoPath G n s t hs ht hg hr
    have h : noPathAnswer G n s t := ⟨q,⟨hg',hn',hs',ht'⟩,p,hp⟩
    exact .inr (.inl ⟨h,fun hf => hfn hf h,fun hu => hun hu h⟩)

#print axioms graphTrichotomy
end LoomE3.ShortestShelf
