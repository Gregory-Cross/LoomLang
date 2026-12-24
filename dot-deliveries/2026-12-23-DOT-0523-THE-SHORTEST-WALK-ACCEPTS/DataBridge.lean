import LoomE3.Programs.Shortest.TailAccept
import LoomE3.Programs.Shortest.GraphMath
namespace LoomE3.ShortestExist
open CertifiedWalk
open LoomE3.ShortestShelf

def mapped (G : List Edges.Edge) : List Edge := G.map mathEdge

theorem indexedWalkExists {G : List Edges.Edge} {s t : Nat} {es : List Edge}
    (h : Walk (mapped G) s t es) :
    ∃ (ids : List Nat) (c a b : Nat → Nat),
      ids.length = es.length ∧ c 0 = s ∧ a 0 = 0 ∧ b 0 = 0 ∧ c ids.length = t ∧
      (↑(a ids.length) : Int) - ↑(b ids.length) = cost es ∧
      ∀ i, i < ids.length →
        ∃ (j : Nat) (e : Edges.Edge), ids[i]? = some j ∧ 1 ≤ j ∧ j ≤ G.length ∧
        G[j-1]? = some e ∧ e.u = c i ∧ c (i+1) = e.v ∧
        a (i+1) = a i + e.a ∧ b (i+1) = b i + e.b := by
  induction h with
  | nil v => exact ⟨[],fun _ => v,fun _ => 0,fun _ => 0,rfl,rfl,rfl,rfl,rfl,rfl,by simp⟩
  | @cons e t es he hw ih =>
    obtain ⟨g,hg,hge⟩ := List.mem_map.mp he
    obtain ⟨k,hk,heq⟩ := List.mem_iff_getElem.mp hg
    obtain ⟨ids,c,a,b,hl,hc,ha,hb,ht,hcost,hstep⟩ := ih
    let c' := fun i => if i = 0 then e.u else c (i-1)
    let a' := fun i => if i = 0 then 0 else g.a + a (i-1)
    let b' := fun i => if i = 0 then 0 else g.b + b (i-1)
    have hu : g.u = e.u := by rw [← hge]; rfl
    have hv : g.v = e.v := by rw [← hge]; rfl
    have hweight : (↑g.a : Int) - ↑g.b = e.w := by rw [← hge]; rfl
    refine ⟨(k+1)::ids,c',a',b',by simp [hl],by simp [c'],by simp [a'],by simp [b'],?_,?_,?_⟩
    · simpa [c'] using ht
    · simp [a',b',cost]
      omega
    · intro i hi
      cases i with
      | zero =>
        exact ⟨k+1,g,rfl,by omega,by omega,by simpa [List.getElem?_eq_getElem hk] using heq,
          by simpa [c'] using hu,by simpa [c',hc] using hv.symm,by simp [a',ha],by simp [b',hb]⟩
      | succ i =>
        obtain ⟨j,f,hj,hlo,hhi,hf,hfu,hfv,hfa,hfb⟩ := hstep i (by simp at hi; omega)
        refine ⟨j,f,by simpa using hj,hlo,hhi,hf,?_,?_,?_,?_⟩
        · simpa [c'] using hfu
        · simpa [c'] using hfv
        · simp [a',hfa]; omega
        · simp [b',hfb]; omega

#print axioms indexedWalkExists
end LoomE3.ShortestExist

namespace LoomE3.ShortestExist
open CertifiedWalk
open LoomE3.ShortestShelf
open Edges hiding cost

def signed (z : Int) : Nat × Nat := (z.toNat,(-z).toNat)
theorem signedGood (z : Int) : potGood (signed z) = true := by
  by_cases h : z ≤ 0
  · simp [potGood,signed,Int.toNat_of_nonpos h]
  · have hh : -z ≤ 0 := by omega
    simp [potGood,signed,Int.toNat_of_nonpos hh]

theorem signedInt (z : Int) : (↑(signed z).1 : Int) - ↑(signed z).2 = z := Int.toNat_sub_toNat_neg z

noncomputable def bit (p : Prop) : Nat := by classical exact if p then 1 else 0
theorem bitGood (p : Prop) : maskGood (bit p) = true := by
  classical
  by_cases h : p <;> simp [bit,h,maskGood]
theorem bitMark (p : Prop) : bit p = 1 ↔ p := by
  classical
  by_cases h : p <;> simp [bit,h]

def array (n : Nat) (f : Nat → α) := (List.range n).map (fun i => f (i+1))
theorem arrayLength (n : Nat) (f : Nat → α) : (array n f).length = n := by simp [array]
theorem arrayAt (f : Nat → α) (hv : 1 ≤ v ∧ v ≤ n) :
    (array n f)[v-1]? = some (f v) := by
  have hi : v-1 < n := by omega
  simp [array,List.getElem?_range hi,show v-1+1=v by omega]
theorem arrayAll (f : Nat → α) (good : α → Bool) (h : ∀ v, good (f v) = true) :
    (array n f).all good = true := by
  apply List.all_eq_true.mpr
  intro x hx
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp hx
  exact h _

theorem graphEncoding (G : List Edges.Edge) (n s t : Nat)
    (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n)
    (hg : G.all (Edges.Edge.good n) = true) (reachable : Reach (mapped G) s t)
    (noNeg : ∀ v xs z ys, Walk (mapped G) s v xs → Walk (mapped G) v v z → Walk (mapped G) v t ys → 0 ≤ cost z) :
    ∃ (q : Input) (ap bp : Nat), q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t ∧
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
  refine ⟨q,ap,bp,rfl,rfl,rfl,rfl,?_⟩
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

#print axioms graphEncoding
end LoomE3.ShortestExist
