import Shelf.Walk.Trichotomy
namespace LoomE3.ShortestExist
open CertifiedWalk
open LoomE3.ShortestShelf
open Edges hiding cost
theorem graphEncodingSized674 (G : List Edges.Edge) (n s t : Nat)
    (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n)
    (hg : G.all (Edges.Edge.good n) = true) (reachable : Reach (mapped G) s t)
    (noNeg : ∀ v xs z ys, Walk (mapped G) s v xs → Walk (mapped G) v v z → Walk (mapped G) v t ys → 0 ≤ cost z) :
    ∃ (q : Input) (ap bp : Nat), q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t ∧
      q.S.length = n ∧ q.T.length = n ∧ q.P.length = n ∧ q.ids.length ≤ n-1 ∧ (ap=0 ∨ bp=0) ∧
      ∃ p, Returns ShortestShelf.program q.encode (finiteResult ap bp) p := by
  classical
  have hgg : ∀ e ∈ G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n := by
    intro e he
    have h := List.all_eq_true.mp hg e he
    simp [Edges.Edge.good,isVertex] at h
    exact ⟨h.1.1,h.1.2,h.2.1.1,h.2.1.2⟩
  have hmg : ∀ e ∈ mapped G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n := by
    intro e he
    obtain ⟨g,hg',rfl⟩ := List.mem_map.mp he
    exact hgg g hg'
  obtain ⟨P,es,hzero,hw,hl,hcost,hineq⟩ := potentialsExist (mapped G) s t n hs hmg reachable noNeg
  obtain ⟨ids,c,a,b,hLen,hc,ha,hb,hend,hcost',hsteps⟩ := indexedWalkExists hw
  let S := fun v => bit (Reach (mapped G) s v)
  let T := fun v => bit (Reach (mapped G) v t)
  let q : Input := ⟨n,s,t,G,array n S,array n T,array n (fun v => signed (P v)),ids⟩
  have hsS : q.markS s := by
    unfold Input.markS
    change (array n S)[s-1]? = some 1
    rw [arrayAt S hs]
    simp [S,bitMark,Reach]
    exact ⟨[],.nil s⟩
  have htS : q.markS t := by
    unfold Input.markS
    change (array n S)[t-1]? = some 1
    rw [arrayAt S ht]
    simpa [S,bitMark] using reachable
  have hsT : q.markT s := by
    unfold Input.markT
    change (array n T)[s-1]? = some 1
    rw [arrayAt T hs]
    simpa [T,bitMark] using reachable
  have htT : q.markT t := by
    unfold Input.markT
    change (array n T)[t-1]? = some 1
    rw [arrayAt T ht]
    simp [T,bitMark,Reach]
    exact ⟨[],.nil t⟩
  have hrows : FiniteRowsGood q := by
    intro e he
    have ⟨h1,h2,h3,h4⟩ := hgg e he
    have hu : 1 ≤ e.u ∧ e.u ≤ n := ⟨h1,h2⟩
    have hv : 1 ≤ e.v ∧ e.v ≤ n := ⟨h3,h4⟩
    refine ⟨S e.u,S e.v,T e.u,T e.v,signed (P e.u),signed (P e.v),
        arrayAt S hu,arrayAt S hv,arrayAt T hu,arrayAt T hv,
        arrayAt (fun v => signed (P v)) hu,arrayAt (fun v => signed (P v)) hv,?_⟩
    have hm : mathEdge e ∈ mapped G := List.mem_map.mpr ⟨e,he,rfl⟩
    have hw' : Reach (mapped G) e.u e.v := ⟨[mathEdge e],.cons hm (.nil e.v)⟩
    have hf : S e.u = 1 → S e.v = 1 := fun hh => (bitMark _).mpr (reach_trans ((bitMark _).mp hh) hw')
    have hback : T e.v = 1 → T e.u = 1 := fun hh => (bitMark _).mpr (reach_trans hw' ((bitMark _).mp hh))
    simp only [localBool,Bool.and_eq_true,markedForward,Bool.or_eq_true,Bool.not_eq_true',beq_iff_eq,decide_eq_true_eq]
    constructor
    · by_cases hh : S e.u = 1
      · exact Or.inr (hf hh)
      · exact Or.inl (by simpa using hh)
    constructor
    · by_cases hh : T e.v = 1
      · exact Or.inr (hback hh)
      · exact Or.inl (by simpa using hh)
    by_cases hsu : S e.u = 1
    · by_cases htu : T e.u = 1
      · by_cases hsv : S e.v = 1
        · by_cases htv : T e.v = 1
          · refine Or.inr (Or.inr (Or.inr (Or.inr ?_)))
            apply (CertifiedWalk.ineqEncoding _ _ _ _ _ _).mpr
            rw [signedInt,signedInt]
            exact hineq _ hm ⟨(bitMark _).mp hsu,(bitMark _).mp htu⟩ ⟨(bitMark _).mp hsv,(bitMark _).mp htv⟩
          · exact Or.inr (Or.inr (Or.inr (Or.inl (by simpa using htv))))
        · exact Or.inr (Or.inr (Or.inl (by simpa using hsv)))
      · exact Or.inr (Or.inl (by simpa using htu))
    · exact Or.inl (by simpa using hsu)
  let ap := (signed (P t)).1
  let bp := (signed (P t)).2
  refine ⟨q,ap,bp,rfl,rfl,rfl,rfl,?_,?_,?_,?_,?_,?_⟩
  · change (array n S).length = n; exact arrayLength n S
  · change (array n T).length = n; exact arrayLength n T
  · change (array n (fun v => signed (P v))).length = n; exact arrayLength n (fun v => signed (P v))
  · change ids.length ≤ n-1; omega
  · simpa [ap,bp,potGood] using signedGood (P t)
  apply finiteCertificateAccepts q ap bp c a b
  · simp [checkOK,q,isVertex,hs,ht,hg]; omega
  · change ((array n S).length == n && (array n S).all maskGood) = true
    rw [arrayLength,arrayAll S maskGood (fun _ => bitGood _)]
    simp
  · change ((array n T).length == n && (array n T).all maskGood) = true
    rw [arrayLength,arrayAll T maskGood (fun _ => bitGood _)]
    simp
  · simp [q,arrayLength,arrayAll _ _ (fun v => signedGood _)]
  · exact hsS
  · exact htS
  · exact hsT
  · exact htT
  · change (array n (fun v => signed (P v)))[s-1]? = some (0,0)
    rw [arrayAt _ hs,hzero]; rfl
  · change (array n (fun v => signed (P v)))[t-1]? = some (ap,bp)
    exact arrayAt _ ht
  · exact hrows
  · exact ⟨hc,ha,hb,hend,by change ids.length ≤ n-1; omega,hsteps⟩
  · have hh := signedInt (P t)
    change a ids.length + bp = b ids.length + ap
    change (↑ap : Int) - ↑bp = P t at hh
    omega

end LoomE3.ShortestExist

namespace LoomE3.ShortestExist
open CertifiedWalk
open LoomE3.ShortestShelf
theorem trueFinite674 (G : List Edges.Edge) (n s t : Nat) (d : Int)
    (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n)
    (hg : G.all (Edges.Edge.good n) = true)
    (hmin : ∃ es, Walk (mapped G) s t es ∧ cost es=d ∧ ∀ fs, Walk (mapped G) s t fs → d ≤ cost fs) :
    ∃ q : Input, q.G=G ∧ q.n=n ∧ q.s=s ∧ q.t=t ∧
      q.S.length=n ∧ q.T.length=n ∧ q.P.length=n ∧ q.ids.length≤n-1 ∧
      ∃ p, Returns ShortestShelf.program q.encode (finiteResult d.toNat (-d).toNat) p := by
  obtain ⟨es,he,hd,hmin⟩ := hmin
  have hn : ∀ v xs z ys, Walk (mapped G) s v xs → Walk (mapped G) v v z → Walk (mapped G) v t ys → 0 ≤ cost z := by
    intro v xs z ys hx hz hy
    by_cases h : 0 ≤ cost z
    · exact h
    · obtain ⟨fs,hf,hlt⟩ := unboundedMath hx hz hy (by omega) d
      have := hmin fs hf
      omega
  obtain ⟨q,a,b,hG,hN,hS,hT,hSL,hTL,hPL,hIL,hcanon,p,hret⟩ :=
    graphEncodingSized674 G n s t hs ht hg ⟨es,he⟩ hn
  obtain ⟨o,hr,_,hv0,_⟩ := hret p
  have hv := (hv0 ⟨Nat.le_refl _,Nat.le_refl _⟩).1
  obtain ⟨hw,hc,hopt⟩ := shelfShortestRun q a b hr hv
  change Walk (mapped q.G) q.s q.t q.path at hw
  change ∀ fs, Walk (mapped q.G) q.s q.t fs → cost q.path ≤ cost fs at hopt
  rw [hG,hS,hT] at hw hopt
  have hlow := hmin q.path hw
  have hhigh := hopt es he
  have hab : (a:Int)-b=d := by omega
  have ha : a=d.toNat := by
    rcases hcanon with h|h
    · have hdn : d ≤ 0 := by omega
      simp [h,Int.toNat_of_nonpos hdn]
    · have heq : d = (a:Int) := by omega
      simp [heq]
  have hb : b=(-d).toNat := by
    rcases hcanon with h|h
    · have heq : -d = (b:Int) := by omega
      simp [heq]
    · have hdn : -d ≤ 0 := by omega
      simp [h,Int.toNat_of_nonpos hdn]
  exact ⟨q,hG,hN,hS,hT,hSL,hTL,hPL,hIL,p,by simpa [←ha,←hb] using hret⟩
#print axioms graphEncodingSized674
#print axioms trueFinite674
end LoomE3.ShortestExist
