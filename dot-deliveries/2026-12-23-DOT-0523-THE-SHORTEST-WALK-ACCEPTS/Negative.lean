import LoomE3.Programs.Shortest.NoPath
namespace LoomE3.ShortestShelf
open Edges

def negativeCert (v : Nat) (pre cyc post : List Nat) : Value :=
  .tuple [.nat 2,.nat v,maskVal pre,maskVal cyc,maskVal post]
def unboundedResult : Value := .case ⟨"unbounded",1⟩ 0 .empty

theorem dispatchNegative (q : Input) (v : Nat) (pre cyc post : List Nat) (w : Value)
    (h : done negativeBody (argsCert q (negativeCert v pre cyc post)) w) :
    done dispatchBody (argsCert q (negativeCert v pre cyc post)) w := by
  unfold dispatchBody
  apply doneLet (v := .nat 2)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl (le_computes 2 2)⟩
  obtain ⟨_,h⟩ := h
  exact ⟨_,computes_caseOf (computes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl (eq_computes 2 0)) rfl
    (computes_caseOf (computes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl (eq_computes 2 1)) rfl
     (computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_two (computes_loc rfl) (computes_loc rfl)))))) rfl rfl h))⟩

theorem negativeBodyAccepts (q : Input) (v : Nat) (pre cyc post : List Nat)
    (hv : isVertex q.n v = true) (hn : 0 < cyc.length)
    (hpre : done boundedWalkBody ({q with t := v, ids := pre} : Input).walkArgs (.tuple [.nat v,.nat a,.nat b]))
    (hcyc : done boundedWalkBody ({q with n := q.n+1, s := v,t := v, ids := cyc} : Input).walkArgs (.tuple [.nat v,.nat c,.nat d]))
    (hpost : done boundedWalkBody ({q with s := v, ids := post} : Input).walkArgs (.tuple [.nat q.t,.nat x,.nat y]))
    (hneg : c < d) :
    done negativeBody (argsCert q (negativeCert v pre cyc post)) unboundedResult := by
  unfold negativeBody
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 5 5)⟩
  apply doneLet (v := .nat v)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply guardTrue
  · have hh := vertex_computes edges_has q.n v
    rw [hv] at hh
    exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
  apply guardTrue
  · have hh := lt_computes program 0 cyc.length
    rw [show decide (0 < cyc.length) = true by simp [hn]] at hh
    exact ⟨_,computes_call (obtains_two computes_lit (computes_len_tuple (computes_get_inside (computes_loc rfl) computes_lit rfl))) rfl rfl (by rw [List.length_map]; exact hh)⟩
  apply doneLet (v := .tuple [.nat v,.nat a,.nat b])
  · obtain ⟨_,hpre⟩ := hpre
    exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
        (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
        (obtains_two (computes_sub (computes_loc rfl) computes_lit) (computes_loc rfl))))) rfl rfl hpre⟩
  apply guardTrue
  · apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 3 3)⟩
    exact ⟨_,computes_caseOf (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl)) rfl rfl (eqYes v v rfl)) rfl computes_lit⟩
  apply doneLet (v := .tuple [.nat v,.nat c,.nat d])
  · obtain ⟨_,hcyc⟩ := hcyc
    simp [Input.walkArgs] at hcyc
    exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
      (obtains_two (computes_loc rfl) (computes_loc rfl))))) rfl rfl hcyc⟩
  apply guardTrue
  · apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 3 3)⟩
    exact ⟨_,computes_caseOf (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl)) rfl rfl (eqYes v v rfl)) rfl computes_lit⟩
  apply guardTrue
  · have hh := lt_computes program c d
    rw [show decide (c < d) = true by simp [hneg]] at hh
    exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl)) rfl rfl hh⟩
  apply doneLet (v := .tuple [.nat q.t,.nat x,.nat y])
  · obtain ⟨_,hpost⟩ := hpost
    exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
        (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
        (obtains_two (computes_sub (computes_loc rfl) computes_lit) (computes_loc rfl))))) rfl rfl hpost⟩
  apply guardTrue
  · apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 3 3)⟩
    exact ⟨_,computes_caseOf (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl)) rfl rfl (eqYes q.t q.t rfl)) rfl computes_lit⟩
  exact ⟨_,computes_lit⟩
#print axioms negativeBodyAccepts

theorem negativeCertificateAccepts (q : Input) (v : Nat) (pre cyc post : List Nat)
    (hc : checkOK q = true) (hv : isVertex q.n v = true) (hn : 0 < cyc.length)
    (hpre : ValidTrajectory ({q with t := v, ids := pre} : Input) cp ap bp)
    (hcyc : ValidTrajectory ({q with n := q.n+1,s := v,t := v, ids := cyc} : Input) cc ac bc)
    (hpost : ValidTrajectory ({q with s := v, ids := post} : Input) cq aq bq)
    (hneg : ac cyc.length < bc cyc.length) :
    ∃ p, Returns program (encodeCert q (negativeCert v pre cyc post)) unboundedResult p := by
  have hh := negativeBodyAccepts q v pre cyc post hv hn
    (trajectoryAccepts _ cp ap bp hpre) (trajectoryAccepts _ cc ac bc hcyc)
    (trajectoryAccepts _ cq aq bq hpost) hneg
  have h := checkWithCert q (negativeCert v pre cyc post) unboundedResult (fun _ => dispatchNegative q v pre cyc post _ hh)
  rw [hc] at h
  obtain ⟨_,hh⟩ := h
  exact ⟨_,program_returns_whole rfl rfl hh⟩

#print axioms negativeCertificateAccepts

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

def NegEvidence (q : Input) (v : Nat) (pre cyc post : List Nat) (w : Value) : Prop :=
  w = unboundedResult →
  ∃ a b c d x y : Nat,
    done boundedWalkBody ({q with t := v, ids := pre} : Input).walkArgs (.tuple [.nat v,.nat a,.nat b]) ∧
    done boundedWalkBody ({q with n := q.n+1,s := v,t := v, ids := cyc} : Input).walkArgs (.tuple [.nat v,.nat c,.nat d]) ∧
    done boundedWalkBody ({q with s := v,ids := post} : Input).walkArgs (.tuple [.nat q.t,.nat x,.nat y]) ∧ c < d

theorem negativeTotal (q : Input) (v : Nat) (pre cyc post : List Nat) :
    ∃ w, done negativeBody (argsCert q (negativeCert v pre cyc post)) w ∧ NegEvidence q v pre cyc post w := by
  have hn : NegEvidence q v pre cyc post Edges.no := by simp [NegEvidence,unboundedResult,Edges.no,truth]
  have hnone : NegEvidence q v pre cyc post Value.none := by simp [NegEvidence,unboundedResult,Value.none,option]
  unfold negativeBody
  apply trueExists
  · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 5 5)⟩
  apply letExists (v := .nat v)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply gateExists (c := isVertex q.n v) (hn := hn)
  · exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (vertex_computes edges_has q.n v)⟩
  intro _
  apply gateExists (c := decide (0 < cyc.length)) (hn := hn)
  · exact ⟨_,computes_call (obtains_two computes_lit (computes_len_tuple (computes_get_inside (computes_loc rfl) computes_lit rfl))) rfl rfl (by rw [List.length_map]; exact lt_computes program 0 cyc.length)⟩
  intro _
  rcases boundedTypedCases ({q with t:=v,ids:=pre} : Input) with hbad | ⟨r,a,b,hpre⟩
  · apply letExists (v := Edges.no)
    · obtain ⟨_,hbad⟩ := hbad
      exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
        (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
        (obtains_two (computes_sub (computes_loc rfl) computes_lit) (computes_loc rfl))))) rfl rfl hbad⟩
    obtain ⟨_,hwrong⟩ := eq_wrong_returns_none Value.none (.nat 3) rfl
    exact ⟨Value.none,⟨_,computes_caseOf_outside (computes_caseOf_outside (computes_call
      (obtains_two (computes_len (computes_loc rfl)) computes_lit) rfl rfl hwrong) rfl) rfl⟩,hnone⟩
  · apply letExists (v := .tuple [.nat r,.nat a,.nat b])
    · obtain ⟨_,hpre⟩ := hpre
      exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
        (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
        (obtains_two (computes_sub (computes_loc rfl) computes_lit) (computes_loc rfl))))) rfl rfl hpre⟩
    apply gateExists (c := r == v) (hn := hn)
    · apply guardTrue
      · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 3 3)⟩
      exact ⟨_,computes_last (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl)) rfl rfl (eq_computes r v))⟩
    intro hr
    rcases boundedTypedCases ({q with n:=q.n+1,s:=v,t:=v,ids:=cyc} : Input) with hbad | ⟨w,c,d,hcyc⟩
    · apply letExists (v := Edges.no)
      · obtain ⟨_,hbad⟩ := hbad
        simp [Input.walkArgs] at hbad
        exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
          (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
          (obtains_two (computes_loc rfl) (computes_loc rfl))))) rfl rfl hbad⟩
      obtain ⟨_,hwrong⟩ := eq_wrong_returns_none Value.none (.nat 3) rfl
      exact ⟨Value.none,⟨_,computes_caseOf_outside (computes_caseOf_outside (computes_call
        (obtains_two (computes_len (computes_loc rfl)) computes_lit) rfl rfl hwrong) rfl) rfl⟩,hnone⟩
    · apply letExists (v := .tuple [.nat w,.nat c,.nat d])
      · obtain ⟨_,hcyc⟩ := hcyc
        simp [Input.walkArgs] at hcyc
        exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
          (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
          (obtains_two (computes_loc rfl) (computes_loc rfl))))) rfl rfl hcyc⟩
      apply gateExists (c := w == v) (hn := hn)
      · apply guardTrue
        · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 3 3)⟩
        exact ⟨_,computes_last (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl)) rfl rfl (eq_computes w v))⟩
      intro hw
      apply gateExists (c := decide (c < d)) (hn := hn)
      · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl)) rfl rfl (lt_computes program c d)⟩
      intro hneg
      rcases boundedTypedCases ({q with s:=v,ids:=post} : Input) with hbad | ⟨z,x,y,hpost⟩
      · apply letExists (v := Edges.no)
        · obtain ⟨_,hbad⟩ := hbad
          exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
            (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
            (obtains_two (computes_sub (computes_loc rfl) computes_lit) (computes_loc rfl))))) rfl rfl hbad⟩
        obtain ⟨_,hwrong⟩ := eq_wrong_returns_none Value.none (.nat 3) rfl
        exact ⟨Value.none,⟨_,computes_caseOf_outside (computes_caseOf_outside (computes_call
          (obtains_two (computes_len (computes_loc rfl)) computes_lit) rfl rfl hwrong) rfl) rfl⟩,hnone⟩
      · apply letExists (v := .tuple [.nat z,.nat x,.nat y])
        · obtain ⟨_,hpost⟩ := hpost
          exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
            (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
            (obtains_two (computes_sub (computes_loc rfl) computes_lit) (computes_loc rfl))))) rfl rfl hpost⟩
        apply gateExists (c := z == q.t) (hn := hn)
        · apply guardTrue
          · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 3 3)⟩
          exact ⟨_,computes_last (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl)) rfl rfl (eq_computes z q.t))⟩
        intro hz
        refine ⟨unboundedResult,⟨_,computes_lit⟩,fun _ => ⟨a,b,c,d,x,y,?_,?_,?_,?_⟩⟩
        · simpa [show r=v by simpa using hr] using hpre
        · simpa [show w=v by simpa using hw] using hcyc
        · simpa [show z=q.t by simpa using hz] using hpost
        · simpa using hneg

#print axioms negativeTotal

theorem negativeCheckTotal (q : Input) (v : Nat) (pre cyc post : List Nat) :
    ∃ w, done checkBody [encodeCert q (negativeCert v pre cyc post)] w ∧ NegEvidence q v pre cyc post w := by
  cases hc : checkOK q
  · have h := checkWithCert q (negativeCert v pre cyc post) Edges.no (fun hh => by rw [hc] at hh; cases hh)
    rw [hc] at h
    exact ⟨_,h,by simp [NegEvidence,unboundedResult,Edges.no,truth]⟩
  · obtain ⟨w,hw,he⟩ := negativeTotal q v pre cyc post
    have h := checkWithCert q (negativeCert v pre cyc post) w (fun _ => dispatchNegative q v pre cyc post w hw)
    rw [hc] at h
    exact ⟨_,h,he⟩

theorem negEvidenceSound (q : Input) (v : Nat) (pre cyc post : List Nat)
    (h : NegEvidence q v pre cyc post unboundedResult) :
    ∀ B : Int, ∃ ws, CertifiedWalk.Walk q.edges q.s q.t ws ∧ CertifiedWalk.cost ws < B := by
  obtain ⟨a,b,c,d,x,y,hpre,hcyc,hpost,hn⟩ := h rfl
  obtain ⟨hp,_⟩ := boundedWalkSoundTyped ({q with t:=v,ids:=pre} : Input) a b hpre
  obtain ⟨hm,hcost⟩ := boundedWalkSoundTyped ({q with n:=q.n+1,s:=v,t:=v,ids:=cyc} : Input) c d hcyc
  obtain ⟨ht,_⟩ := boundedWalkSoundTyped ({q with s:=v,ids:=post} : Input) x y hpost
  exact LoomE3.ShortestExist.unboundedMath hp hm ht (by omega)

theorem shelfNegativeRun (q : Input) (v : Nat) (pre cyc post : List Nat)
    {σ : Schedule} {k : Pair} {o : Outcome}
    (hr : Runs program σ (encodeCert q (negativeCert v pre cyc post)) k o)
    (hy : o.result = .returned unboundedResult) :
    ∀ B : Int, ∃ ws, CertifiedWalk.Walk q.edges q.s q.t ws ∧ CertifiedWalk.cost ws < B := by
  rcases runs_without_schedule hr with ⟨i,out,hi⟩ | hr
  · rw [hy] at hi; cases hi
  obtain ⟨w,⟨p,hp⟩,he⟩ := negativeCheckTotal q v pre cyc post
  have hret : Returns program (encodeCert q (negativeCert v pre cyc post)) w (entryQuote.price+p) := program_returns_whole rfl rfl hp
  have hactual : Returns program (encodeCert q (negativeCert v pre cyc post)) unboundedResult (total o.trace) := by
    have h := behaves_of_finished hr (by rw [hy]; rfl)
    rw [hy] at h
    exact h
  rw [(Returns.unique hret hactual).1] at he
  exact negEvidenceSound q v pre cyc post he

#print axioms shelfNegativeRun
end LoomE3.ShortestShelf
