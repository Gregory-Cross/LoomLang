import Shelf.Walk.ValueEncoding
namespace LoomE3.ShortestShelf
open Edges
theorem graphNoPath (G : List Edges.Edge) (n s t : Nat)
    (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n)
    (hg : G.all (Edges.Edge.good n) = true)
    (hn : ¬ LoomE3.ShortestExist.Reach (LoomE3.ShortestExist.mapped G) s t) :
    ∃ q : Input, q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t ∧
      ∃ p, Returns program (encodeCert q (noPathCert q)) noPathResult p := by
  classical
  let S := fun v => LoomE3.ShortestExist.bit (LoomE3.ShortestExist.Reach (LoomE3.ShortestExist.mapped G) s v)
  let q : Input := ⟨n,s,t,G,LoomE3.ShortestExist.array n S,[],[],[]⟩
  refine ⟨q,rfl,rfl,rfl,rfl,?_⟩
  apply noPathCertificateAccepts
  · simp [checkOK,q,isVertex,hs,ht,hg]; omega
  · change ((LoomE3.ShortestExist.array n S).length == n && (LoomE3.ShortestExist.array n S).all maskGood) = true
    rw [LoomE3.ShortestExist.arrayLength,LoomE3.ShortestExist.arrayAll S maskGood (fun _ => LoomE3.ShortestExist.bitGood _)]
    simp
  · change (LoomE3.ShortestExist.array n S)[s-1]? = some 1
    rw [LoomE3.ShortestExist.arrayAt S hs]
    simp [S,LoomE3.ShortestExist.bitMark,LoomE3.ShortestExist.Reach]
    exact ⟨[],CertifiedWalk.Walk.nil s⟩
  · change (LoomE3.ShortestExist.array n S)[t-1]? = some 0
    rw [LoomE3.ShortestExist.arrayAt S ht]
    simp [S,LoomE3.ShortestExist.bit,hn]
  · intro e he
    have hh := List.all_eq_true.mp hg e he
    simp [Edges.Edge.good,isVertex] at hh
    exact ⟨S e.u,S e.v,LoomE3.ShortestExist.arrayAt S hh.1,LoomE3.ShortestExist.arrayAt S hh.2.1⟩
  · intro e he u v hu hv
    have hh := List.all_eq_true.mp hg e he
    simp [Edges.Edge.good,isVertex] at hh
    have hsu : u=S e.u := by
      unfold ck at hu; change (LoomE3.ShortestExist.array n S)[e.u-1]? = some u at hu
      rw [LoomE3.ShortestExist.arrayAt S hh.1] at hu
      simpa using hu.symm
    have hsv : v=S e.v := by
      unfold ck at hv; change (LoomE3.ShortestExist.array n S)[e.v-1]? = some v at hv
      rw [LoomE3.ShortestExist.arrayAt S hh.2.1] at hv
      simpa using hv.symm
    rw [hsu,hsv]
    by_cases hsu' : S e.u = 1
    · have h1 := (LoomE3.ShortestExist.bitMark _).mp hsu'
      have hm : mathEdge e ∈ LoomE3.ShortestExist.mapped G := List.mem_map.mpr ⟨e,he,rfl⟩
      have h2 : LoomE3.ShortestExist.Reach (LoomE3.ShortestExist.mapped G) e.u e.v := ⟨[mathEdge e],.cons hm (.nil e.v)⟩
      have hv' : S e.v = 1 := (LoomE3.ShortestExist.bitMark _).mpr (LoomE3.ShortestExist.reach_trans h1 h2)
      simp [markedForward,hsu',hv']
    · simp [markedForward,hsu']
#print axioms graphNoPath

theorem graphNegative (G : List Edges.Edge) (n s t : Nat)
    (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n)
    (hg : G.all (Edges.Edge.good n) = true)
    (hneg : ∃ v zs, LoomE3.ShortestExist.Relevant (LoomE3.ShortestExist.mapped G) s t v ∧
      CertifiedWalk.Walk (LoomE3.ShortestExist.mapped G) v v zs ∧ CertifiedWalk.cost zs < 0) :
    ∃ (q : Input) (v : Nat) (pre cyc post : List Nat), q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t ∧
      ∃ p, Returns program (encodeCert q (negativeCert v pre cyc post)) unboundedResult p := by

  have hmg : ∀ e ∈ LoomE3.ShortestExist.mapped G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n := by
    intro e he
    obtain ⟨g,hg',rfl⟩ := List.mem_map.mp he
    have hh := List.all_eq_true.mp hg g hg'
    simp [Edges.Edge.good,isVertex] at hh
    exact ⟨hh.1.1,hh.1.2,hh.2.1.1,hh.2.1.2⟩
  obtain ⟨w,zs,hr,hw,hc⟩ := hneg
  obtain ⟨v,cyc,hvrel,hcycle,hcl,hn,hv1,hv2⟩ :=
    LoomE3.ShortestExist.smallNegativeCycleBound zs.length (by omega) hw hc hr hmg
  obtain ⟨⟨xs,hx⟩,⟨ys,hy⟩⟩ := hvrel
  obtain ⟨pre,hpre,hpl⟩ := LoomE3.ShortestExist.shortUnweighted hx hs hmg
  obtain ⟨post,hpost,hol⟩ := LoomE3.ShortestExist.shortUnweighted hy ⟨hv1,hv2⟩ hmg
  obtain ⟨preids,cp,ap,bp,hplen,hpc,hpa,hpb,hpt,_,hpstep⟩ := LoomE3.ShortestExist.indexedWalkExists hpre
  obtain ⟨cycids,cc,ac,bc,hclen,hcc,hca,hcb,hct,hccost,hcstep⟩ := LoomE3.ShortestExist.indexedWalkExists hcycle
  obtain ⟨postids,cq,aq,bq,holen,hqc,hqa,hqb,hqt,_,hqstep⟩ := LoomE3.ShortestExist.indexedWalkExists hpost
  let q : Input := ⟨n,s,t,G,[],[],[],[]⟩
  refine ⟨q,v,preids,cycids,postids,rfl,rfl,rfl,rfl,?_⟩
  apply negativeCertificateAccepts q v preids cycids postids
  · simp [checkOK,q,isVertex,hs,ht,hg]; omega
  · simp [q,isVertex,hv1,hv2]
  · by_cases h0 : cyc.length = 0
    · have hh : cyc = [] := List.eq_nil_of_length_eq_zero h0
      simp [hh,CertifiedWalk.cost] at hn
    · omega
  · exact ⟨hpc,hpa,hpb,hpt,by change preids.length ≤ n-1; omega,hpstep⟩
  · exact ⟨hcc,hca,hcb,hct,by change cycids.length ≤ n+1-1; omega,hcstep⟩
  · exact ⟨hqc,hqa,hqb,hqt,by change postids.length ≤ n-1; omega,hqstep⟩
  · omega
#print axioms graphNegative


end LoomE3.ShortestShelf
