import PlanarCertificate
namespace RotationCertificate

def edgesOf (G : Rows) : List Edge :=
  G.map fun row => ((row[0]?).getD 0,(row[1]?).getD 0)

def parentVertex (A G : Rows) (u : Nat) : Nat :=
  if cell G (parentEdge A u) 0=u then cell G (parentEdge A u) 1 else cell G (parentEdge A u) 0

theorem edgeOfLookup {G : Rows} {j u v : Nat} (h:G[j]?=some [u,v]) : (u,v) ∈ edgesOf G := by
  apply List.mem_map.mpr
  exact ⟨[u,v],List.mem_of_getElem? h,rfl⟩

theorem indexedEdge {n G R D H A} (C : Certificate n G R D H A) (e : Edge) (he:e∈edgesOf G) :
    ∃ i, i<G.length ∧ G[i]?=some [e.1,e.2] ∧ e.1<n ∧ e.2<n := by
  obtain ⟨row,hr,he⟩ := List.mem_map.mp he
  obtain ⟨i,hi⟩ := List.mem_iff_getElem?.mp hr
  obtain ⟨hib,_⟩ := List.getElem?_eq_some_iff.mp hi
  obtain ⟨u,v,hi',hu,hv⟩ := C.edges i hib
  have heq := Option.some.inj (hi.symm.trans hi')
  rw [heq] at he
  change (u,v)=e at he
  subst e
  exact ⟨i,hib,hi',hu,hv⟩

theorem parentFirst {A G : Rows} {u r d pe w : Nat}
    (ha:A[u]?=some [r,d,pe]) (hg:G[pe]?=some [u,w]) :
    parentVertex A G u=w := by simp [parentVertex,parentEdge,cell,ha,hg]

theorem parentSecond {A G : Rows} {u r d pe w : Nat}
    (ha:A[u]?=some [r,d,pe]) (hg:G[pe]?=some [w,u]) :
    parentVertex A G u=w := by
  simp [parentVertex,parentEdge,cell,ha,hg]
  intro he
  exact he.symm

/-- Produces a forest witness over the graph whose ordered edges were checked.
    Parent-edge orientation is derived from the checked endpoints. -/
def Certificate.forestWitness {n G R D H A} (C : Certificate n G R D H A) : Forest n (edgesOf G) where
  root := root A
  depth := depth A
  parent := parentVertex A G
  endpoints e he := by obtain ⟨_,_,_,hu,hv⟩ := indexedEdge C e he; exact ⟨hu,hv⟩
  rootBound u hu := by
    obtain ⟨r,d,pe,ha,hr,hd,hpe⟩ := C.forestRows u hu
    simpa [root,cell,ha] using hr
  roots u hu hd := by
    obtain ⟨r,d,pe,ha,hlink⟩ := C.forestLinks u hu
    have hdz : d=0 := by simpa [depth,cell,ha] using hd
    rcases hlink with ⟨_,hr,_⟩ | ⟨w,rw,dw,ew,_,_,_,_,hp⟩
    · simpa [root,cell,ha] using hr
    · omega
  progress u hu hd := by
    obtain ⟨r,d,pe,ha,hlink⟩ := C.forestLinks u hu
    have hdp : d>0 := by simpa [depth,cell,ha] using hd
    rcases hlink with ⟨hd0,_,_⟩ | ⟨w,rw,dw,ew,hpe,hg,hw,hr,hdw⟩
    · omega
    · have hwlt:w<A.length := (List.getElem?_eq_some_iff.mp hw).1
      have hp : parentVertex A G u=w := by
        rcases hg with hg|hg
        · exact parentFirst ha hg
        · exact parentSecond ha hg
      rw [hp]
      refine ⟨by simpa [C.alen] using hwlt,?_,?_,?_⟩
      · simpa [root,cell,ha,hw] using hr
      · simpa [depth,cell,ha,hw] using hdw
      · rcases hg with hg|hg
        · exact Or.inl (edgeOfLookup hg)
        · exact Or.inr (edgeOfLookup hg)
  constantEdge e he := by
    obtain ⟨i,hi,hie,hu,hv⟩ := indexedEdge C e he
    obtain ⟨u,v,he,hr,_,_⟩ := C.edgeDarts i hi
    have h := Option.some.inj (hie.symm.trans he)
    · simp at h
      rw [h.1,h.2]
      exact hr

theorem Certificate.componentsExact {n G R D H A} (C : Certificate n G R D H A) {u v : Nat}
    (hu:u<n) (hv:v<n) : Connected (edgesOf G) u v ↔ root A u=root A v :=
  exactComponents C.forestWitness hu hv
#print axioms Certificate.componentsExact
end RotationCertificate
