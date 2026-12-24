import Shelf.Walk.ValueWalk
namespace LoomE3.ShortestShelf
open CertifiedWalk
theorem walkAppend {G : List CertifiedWalk.Edge} {s t u es fs} (h₁ : Walk G s t es) (h₂ : Walk G t u fs) :
    Walk G s u (es ++ fs) := by
  induction h₁ with
  | nil => simpa using h₂
  | cons he hw ih => exact .cons he (ih h₂)
theorem costAppend (es fs : List CertifiedWalk.Edge) : cost (es ++ fs) = cost es + cost fs := by
  induction es with
  | nil => simp [cost]
  | cons e es ih => simp [cost,ih,Int.add_assoc]
end LoomE3.ShortestShelf
namespace LoomE3.ShortestExist
open CertifiedWalk

def vertices (s : Nat) (es : List Edge) : List Nat := s :: es.map Edge.v

theorem vertexLength (s : Nat) (es : List Edge) : (vertices s es).length = es.length+1 := by
  simp [vertices]

theorem walkVerticesCons {G : List Edge} {e : Edge} {t : Nat} {es : List Edge}
    (_h : Walk G e.v t es) :
    vertices e.u (e::es) = e.u :: vertices e.v es := rfl

theorem walkSplitVertex {G : List Edge} {s t v : Nat} {es : List Edge}
    (h : Walk G s t es) (hv : v ∈ vertices s es) :
    ∃ xs ys, es = xs ++ ys ∧ Walk G s v xs ∧ Walk G v t ys := by
  induction h with
  | nil k =>
    simp [vertices] at hv
    subst v
    exact ⟨[],[],rfl,.nil _,.nil _⟩
  | @cons e t es he hw ih =>
    rw [walkVerticesCons hw] at hv
    rcases List.mem_cons.mp hv with eq | hv
    · subst v
      exact ⟨[],e::es,rfl,.nil _,.cons he hw⟩
    · obtain ⟨xs,ys,hEq,hx,hy⟩ := ih hv
      exact ⟨e::xs,ys,by simp [hEq],.cons he hx,hy⟩

theorem eraseRepeat {G : List Edge} {s t : Nat} {es : List Edge}
    (h : Walk G s t es)
    (noNeg : ∀ v xs z ys, Walk G s v xs → Walk G v v z → Walk G v t ys → 0 ≤ cost z)
    (hn : ¬ (vertices s es).Nodup) :
    ∃ fs, Walk G s t fs ∧ fs.length < es.length ∧ cost fs ≤ cost es := by
  induction h with
  | nil k => simp [vertices] at hn
  | @cons e t es he hw ih =>
    rw [walkVerticesCons hw,List.nodup_cons] at hn
    by_cases hv : e.u ∈ vertices e.v es
    · obtain ⟨xs,ys,heq,hx,hy⟩ := walkSplitVertex hw hv
      have hz := noNeg e.u [] (e::xs) ys (.nil _) (.cons he hx) hy
      refine ⟨ys,hy,?_,?_⟩
      · simp [heq]; omega
      · rw [heq]
        simp [cost,LoomE3.ShortestShelf.costAppend] at *
        omega
    · have ht : ¬ (vertices e.v es).Nodup := fun hnod => hn ⟨hv,hnod⟩
      have hneg : ∀ v xs z ys, Walk G e.v v xs → Walk G v v z → Walk G v t ys → 0 ≤ cost z :=
        fun v xs z ys hx hz hy => noNeg v (e::xs) z ys (.cons he hx) hz hy
      obtain ⟨fs,hf,hl,hc⟩ := ih hneg ht
      refine ⟨e::fs,.cons he hf,by simp; omega,?_⟩
      simp [cost]; omega

theorem simplifyWalk {G : List Edge} {s t : Nat} {es : List Edge}
    (h : Walk G s t es)
    (noNeg : ∀ v xs z ys, Walk G s v xs → Walk G v v z → Walk G v t ys → 0 ≤ cost z) :
    ∃ fs, Walk G s t fs ∧ (vertices s fs).Nodup ∧ cost fs ≤ cost es := by
  by_cases hn : (vertices s es).Nodup
  · exact ⟨es,h,hn,Int.le_refl _⟩
  · obtain ⟨fs,hf,hl,hc⟩ := eraseRepeat h noNeg hn
    obtain ⟨gs,hg,hnd,hgc⟩ := simplifyWalk hf noNeg
    exact ⟨gs,hg,hnd,Int.le_trans hgc hc⟩
termination_by es.length
/-- Upper length from the actual one-based finite vertex domain. -/
theorem verticesIn {G : List Edge} {s t : Nat} {es : List Edge}
    (h : Walk G s t es) (hs : 1 ≤ s ∧ s ≤ n)
    (hg : ∀ e ∈ G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n) :
    ∀ v ∈ vertices s es, v ∈ (List.range n).map (·+1) := by
  induction h with
  | nil k =>
    intro v hv
    simp [vertices] at hv
    subst v
    exact List.mem_map.mpr ⟨k-1,List.mem_range.mpr (by omega),by omega⟩
  | @cons e t es he hw ih =>
    intro v hv
    rw [walkVerticesCons hw] at hv
    rcases List.mem_cons.mp hv with eq | hv
    · subst v
      exact List.mem_map.mpr ⟨e.u-1,List.mem_range.mpr (by omega),by omega⟩
    · obtain ⟨_,_,h1,h2⟩ := hg e he
      exact ih ⟨h1,h2⟩ v hv

theorem simplifyBound {G : List Edge} {s t : Nat} {es : List Edge}
    (h : Walk G s t es) (hs : 1 ≤ s ∧ s ≤ n)
    (hg : ∀ e ∈ G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n)
    (noNeg : ∀ v xs z ys, Walk G s v xs → Walk G v v z → Walk G v t ys → 0 ≤ cost z) :
    ∃ fs, Walk G s t fs ∧ fs.length ≤ n-1 ∧ cost fs ≤ cost es := by
  obtain ⟨fs,hf,hn,hc⟩ := simplifyWalk h noNeg
  have hh := hn.length_le_of_subset (verticesIn hf hs hg)
  simp [vertexLength] at hh
  exact ⟨fs,hf,by omega,hc⟩

def words (G : List Edge) : Nat → List (List Edge)
  | 0 => [[]]
  | k+1 => [] :: G.flatMap (fun e => (words G k).map (e::·))

theorem walkMemWords {G : List Edge} {s t : Nat} {es : List Edge}
    (h : Walk G s t es) (hl : es.length ≤ k) : es ∈ words G k := by
  induction k generalizing s t es with
  | zero =>
    have hn : es = [] := List.eq_nil_of_length_eq_zero (by omega)
    simp [hn,words]
  | succ k ih =>
    cases h with
    | nil => simp [words]
    | @cons e t es he hw =>
      simp only [words,List.mem_cons]
      right
      exact List.mem_flatMap.mpr ⟨e,he,List.mem_map.mpr ⟨es,ih hw (by simp at hl; omega),rfl⟩⟩

theorem bestInList (G : List Edge) (s t : Nat) (ls : List (List Edge))
    (existsGood : ∃ es ∈ ls, Walk G s t es) :
    ∃ es ∈ ls, Walk G s t es ∧ ∀ fs ∈ ls, Walk G s t fs → cost es ≤ cost fs := by
  classical
  induction ls with
  | nil => simp at existsGood
  | cons x xs ih =>
    by_cases h : ∃ es ∈ xs, Walk G s t es
    · obtain ⟨es,hm,hw,hbest⟩ := ih h
      by_cases hx : Walk G s t x ∧ cost x < cost es
      · refine ⟨x,by simp,hx.1,?_⟩
        intro fs hf hfw
        rcases List.mem_cons.mp hf with eq | hf
        · subst fs; omega
        · have := hbest fs hf hfw
          omega
      · refine ⟨es,List.mem_cons_of_mem _ hm,hw,?_⟩
        intro fs hf hfw
        rcases List.mem_cons.mp hf with eq | hf
        · subst fs
          by_cases hb : cost es ≤ cost x
          · exact hb
          · apply False.elim
            exact hx ⟨hfw,by omega⟩
        · exact hbest fs hf hfw
    · obtain ⟨es,he,hw⟩ := existsGood
      have eq : es = x := (List.mem_cons.mp he).resolve_right (fun hm => h ⟨es,hm,hw⟩)
      subst es
      refine ⟨x,by simp,hw,?_⟩
      intro fs hf hfw
      rcases List.mem_cons.mp hf with eq | hf
      · subst fs; omega
      · exact False.elim (h ⟨fs,hf,hfw⟩)

theorem wordsLength {G : List Edge} {es : List Edge} (h : es ∈ words G k) : es.length ≤ k := by
  induction k generalizing es with
  | zero => simp [words] at h; simp [h]
  | succ k ih =>
    simp only [words,List.mem_cons] at h
    rcases h with eq | hm
    · simp [eq]
    · obtain ⟨e,_,hh⟩ := List.mem_flatMap.mp hm
      obtain ⟨xs,hxs,hEq⟩ := List.mem_map.mp hh
      rw [← hEq]; simp
      exact ih hxs

theorem shortestExists (G : List Edge) (s t n : Nat)
    (hs : 1 ≤ s ∧ s ≤ n)
    (hg : ∀ e ∈ G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n)
    (reachable : ∃ es, Walk G s t es)
    (noNeg : ∀ v xs z ys, Walk G s v xs → Walk G v v z → Walk G v t ys → 0 ≤ cost z) :
    ∃ es, Walk G s t es ∧ es.length ≤ n-1 ∧ ∀ fs, Walk G s t fs → cost es ≤ cost fs := by
  obtain ⟨xs,hx⟩ := reachable
  obtain ⟨ys,hy,hl,_⟩ := simplifyBound hx hs hg noNeg
  obtain ⟨es,hm,hw,hbest⟩ := bestInList G s t (words G (n-1)) ⟨ys,walkMemWords hy hl,hy⟩
  refine ⟨es,hw,wordsLength hm,?_⟩
  intro fs hf
  obtain ⟨gs,hg',hl',hc⟩ := simplifyBound hf hs hg noNeg
  exact Int.le_trans (hbest gs (walkMemWords hg' hl') hg') hc

def Reach (G : List Edge) (s t : Nat) : Prop := ∃ es, Walk G s t es
def Relevant (G : List Edge) (s t v : Nat) : Prop := Reach G s v ∧ Reach G v t

theorem reach_trans {G : List Edge} {a b c : Nat} (h : Reach G a b) (h' : Reach G b c) : Reach G a c := by
  obtain ⟨es,he⟩ := h
  obtain ⟨fs,hf⟩ := h'
  exact ⟨_,LoomE3.ShortestShelf.walkAppend he hf⟩

theorem potentialsExist (G : List Edge) (s t n : Nat)
    (hs : 1 ≤ s ∧ s ≤ n)
    (hg : ∀ e ∈ G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n)
    (reachable : Reach G s t)
    (noNeg : ∀ v xs z ys, Walk G s v xs → Walk G v v z → Walk G v t ys → 0 ≤ cost z) :
    ∃ (P : Nat → Int) (es : List Edge), P s = 0 ∧ Walk G s t es ∧ es.length ≤ n-1 ∧
      cost es = P t ∧
      (∀ e ∈ G, Relevant G s t e.u → Relevant G s t e.v → P e.v - P e.u ≤ e.w) := by
  classical
  have hmin : ∀ v : Nat, Relevant G s t v →
      ∃ es, Walk G s v es ∧ es.length ≤ n-1 ∧ ∀ fs, Walk G s v fs → cost es ≤ cost fs := by
    intro v hv
    obtain ⟨ys,hy⟩ := hv.2
    exact shortestExists G s v n hs hg hv.1 (fun w xs z zs hx hz hzs =>
      noNeg w xs z (zs++ys) hx hz (LoomE3.ShortestShelf.walkAppend hzs hy))
  let pick := fun v => if h : Relevant G s t v then Classical.choose (hmin v h) else []
  have prop (v : Nat) (hv : Relevant G s t v) :
      Walk G s v (pick v) ∧ (pick v).length ≤ n-1 ∧ ∀ fs, Walk G s v fs → cost (pick v) ≤ cost fs := by
    simp [pick,hv]
    exact Classical.choose_spec (hmin v hv)
  have hsrel : Relevant G s t s := ⟨⟨[],.nil s⟩,reachable⟩
  have htrel : Relevant G s t t := ⟨reachable,⟨[],.nil t⟩⟩
  have hzero : cost (pick s) = 0 := by
    have h1 := (prop s hsrel).2.2 [] (.nil s)
    have h2 := noNeg s [] (pick s) (Classical.choose reachable) (.nil s) (prop s hsrel).1 (Classical.choose_spec reachable)
    simp [cost] at h1
    omega
  refine ⟨fun v => cost (pick v),pick t,hzero,(prop t htrel).1,(prop t htrel).2.1,rfl,?_⟩
  intro e he hu hv
  have hw : Walk G s e.v (pick e.u ++ [e]) :=
    LoomE3.ShortestShelf.walkAppend (prop _ hu).1 (.cons he (.nil _))
  have h := (prop _ hv).2.2 _ hw
  rw [LoomE3.ShortestShelf.costAppend] at h
  simp [cost] at h
  change cost (pick e.v) - cost (pick e.u) ≤ e.w
  omega

#print axioms potentialsExist
#print axioms shortestExists
end LoomE3.ShortestExist

namespace LoomE3.ShortestExist
open CertifiedWalk
/-- A reachable closed negative walk yields walks of arbitrarily low cost. -/
theorem repeatClosed {G : List Edge} {v : Nat} {zs : List Edge} (hz : Walk G v v zs) (k : Nat) :
    ∃ ws, Walk G v v ws ∧ cost ws = (k : Int)*cost zs := by
  induction k with
  | zero => exact ⟨[],.nil _,by simp [cost]⟩
  | succ k ih =>
    obtain ⟨ws,hw,hc⟩ := ih
    exact ⟨zs++ws,LoomE3.ShortestShelf.walkAppend hz hw,by rw [LoomE3.ShortestShelf.costAppend,hc]; simp [Int.add_mul]; omega⟩

theorem unboundedMath {G : List Edge} {s t v : Nat} {xs zs ys : List Edge}
    (hx : Walk G s v xs) (hz : Walk G v v zs) (hy : Walk G v t ys)
    (hn : cost zs < 0) : ∀ B : Int, ∃ ws, Walk G s t ws ∧ cost ws < B := by
  intro B
  let k := (cost xs + cost ys - B).natAbs + 1
  obtain ⟨ws,hw,hc⟩ := repeatClosed hz k
  have hk : ((cost xs + cost ys - B).natAbs : Int) ≥ cost xs + cost ys - B := Int.le_natAbs
  have hm : (k : Int)*cost zs ≤ -(k : Int) := by
    have h := Int.mul_le_mul_of_nonneg_left (show cost zs ≤ -1 by omega) (show (0:Int) ≤ k by omega)
    simpa using h
  refine ⟨xs++ws++ys,LoomE3.ShortestShelf.walkAppend (LoomE3.ShortestShelf.walkAppend hx hw) hy,?_⟩
  rw [LoomE3.ShortestShelf.costAppend,LoomE3.ShortestShelf.costAppend,hc]
  dsimp [k] at hm ⊢
  omega

#print axioms unboundedMath
end LoomE3.ShortestExist

namespace LoomE3.ShortestExist
open CertifiedWalk

theorem splitCycle {G : List Edge} {s t : Nat} {es : List Edge}
    (h : Walk G s t es) (hn : ¬ (vertices s es).Nodup) :
    ∃ v xs z ys, Walk G s v xs ∧ Walk G v v z ∧ Walk G v t ys ∧
      0 < z.length ∧ z.length ≤ es.length ∧
      (xs++ys).length < es.length ∧ cost es = cost (xs++ys) + cost z := by
  induction h with
  | nil k => simp [vertices] at hn
  | @cons e t es he hw ih =>
    rw [walkVerticesCons hw,List.nodup_cons] at hn
    by_cases hv : e.u ∈ vertices e.v es
    · obtain ⟨xs,ys,heq,hx,hy⟩ := walkSplitVertex hw hv
      refine ⟨e.u,[],e::xs,ys,.nil _,.cons he hx,hy,by simp,?_,?_,?_⟩
      · simp [heq]
      · simp [heq]; omega
      · rw [heq]; simp [cost,LoomE3.ShortestShelf.costAppend]; omega
    · obtain ⟨v,xs,z,ys,hx,hz,hy,hnz,hlz,hl,hc⟩ := ih (fun hnd => hn ⟨hv,hnd⟩)
      refine ⟨v,e::xs,z,ys,.cons he hx,hz,hy,hnz,by simp; omega,by simp at *; omega,?_⟩
      simp [cost]; omega

theorem simplifyUnweighted {G : List Edge} {s t : Nat} {es : List Edge}
    (h : Walk G s t es) : ∃ fs, Walk G s t fs ∧ (vertices s fs).Nodup := by
  by_cases hn : (vertices s es).Nodup
  · exact ⟨es,h,hn⟩
  · obtain ⟨v,xs,z,ys,hx,_,hy,_,_,hl,_⟩ := splitCycle h hn
    exact simplifyUnweighted (LoomE3.ShortestShelf.walkAppend hx hy)
termination_by es.length
decreasing_by simpa using hl

theorem shortUnweighted {G : List Edge} {s t : Nat} {es : List Edge}
    (h : Walk G s t es) (hs : 1 ≤ s ∧ s ≤ n)
    (hg : ∀ e ∈ G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n) :
    ∃ fs, Walk G s t fs ∧ fs.length ≤ n-1 := by
  obtain ⟨fs,hf,hn⟩ := simplifyUnweighted h
  have hh := hn.length_le_of_subset (verticesIn hf hs hg)
  simp [vertexLength] at hh
  exact ⟨fs,hf,by omega⟩

theorem smallNegativeCycleBound {G : List Edge} {s t v : Nat} {es : List Edge} (k : Nat) (hk : es.length ≤ k)
    (h : Walk G v v es) (hn : cost es < 0)
    (reach : Relevant G s t v)
    (hg : ∀ e ∈ G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n) :
    ∃ u zs, Relevant G s t u ∧ Walk G u u zs ∧ zs.length ≤ n ∧ cost zs < 0 ∧ 1 ≤ u ∧ u ≤ n := by
  induction k generalizing v es with
  | zero =>
    have he : es = [] := List.eq_nil_of_length_eq_zero (by omega)
    simp [he,cost] at hn
  | succ k ih =>
    cases h with
    | nil => simp [cost] at hn
    | @cons e t es he hw =>
      by_cases hnd : (vertices e.v es).Nodup
      · obtain ⟨h1,h2,h3,h4⟩ := hg e he
        have hlen := hnd.length_le_of_subset (verticesIn hw ⟨h3,h4⟩ hg)
        simp [vertexLength] at hlen
        exact ⟨e.u,e::es,reach,.cons he hw,by simp; omega,hn,h1,h2⟩
      · obtain ⟨u,xs,z,ys,hx,hz,hy,_,hlz,hl,hc⟩ := splitCycle hw hnd
        by_cases hneg : cost z < 0
        · have hre : Relevant G s t u := ⟨reach_trans reach.1 ⟨e::xs,.cons he hx⟩,reach_trans ⟨ys,hy⟩ reach.2⟩
          exact ih (by simp at hk; omega) hz hneg hre
        · have hn' : cost (e::(xs++ys)) < 0 := by simp [cost] at *; omega
          exact ih (by simp at hk ⊢; simp at hl; omega) (.cons he (LoomE3.ShortestShelf.walkAppend hx hy)) hn' reach
#print axioms smallNegativeCycleBound
end LoomE3.ShortestExist
