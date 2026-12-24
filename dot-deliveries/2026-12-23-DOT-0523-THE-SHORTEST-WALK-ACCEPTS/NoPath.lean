import LoomE3.Programs.Shortest.DataBridge
namespace LoomE3.ShortestShelf
open Edges

def encodeCert (q : Input) (cert : Value) : Value := .tuple [.nat q.n,.nat q.s,.nat q.t,q.graph,cert]
def argsCert (q : Input) (cert : Value) : List Value := [q.graph,.nat q.n,.nat q.G.length,.nat q.s,.nat q.t,cert]
theorem checkWithCert (q : Input) (cert v : Value)
    (hd : checkOK q = true → done dispatchBody (argsCert q cert) v) :
    done checkBody [encodeCert q cert] (if checkOK q then v else Edges.no) := by
  unfold checkBody
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit)
      rfl rfl (eq_computes 5 5)⟩
  apply doneLet (v := .nat q.n)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := .nat q.s)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := .nat q.t)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := q.graph)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := cert)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := .nat q.G.length)
  · refine ⟨localQuote.price + lenOf q.G.length,?_⟩
    simpa [Input.graph] using
      (computes_len_tuple (P := program) (s := ⟨"check","s027"⟩)
        (computes_loc (s := ⟨"check","s028"⟩) (i := 1) (v := q.graph) (env := [cert,q.graph,.nat q.t,.nat q.s,.nat q.n,.empty,encodeCert q cert]) rfl))
  unfold checkOK at *
  by_cases hn : 1 ≤ q.n
  · simp only [decide_eq_true hn, Bool.true_and] at hd ⊢
    apply guardTrue
    · have hh := le_computes (P := program) 1 q.n
      rw [show decide (1 ≤ q.n) = true by simp [hn]] at hh
      exact ⟨_,computes_call (obtains_two computes_lit (computes_loc rfl)) rfl rfl hh⟩
    cases hs : isVertex q.n q.s
    · simp only [Bool.false_and]
      apply guardNoOnFalse
      have hh := vertex_computes edges_has q.n q.s
      rw [hs] at hh
      exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
    · simp only [hs,Bool.true_and] at hd ⊢
      apply guardTrue
      · have hh := vertex_computes edges_has q.n q.s
        rw [hs] at hh
        exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
      cases ht : isVertex q.n q.t
      · simp only [Bool.false_and]
        apply guardNoOnFalse
        have hh := vertex_computes edges_has q.n q.t
        rw [ht] at hh
        exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
      · simp only [ht,Bool.true_and] at hd ⊢
        apply guardTrue
        · have hh := vertex_computes edges_has q.n q.t
          rw [ht] at hh
          exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
        apply guardTrue
        · exact ⟨_,computes_call (obtains_one (computes_loc rfl)) rfl rfl (natok_computes edges_has q.G.length)⟩
        apply guardForward
        · exact ⟨_,computes_call (obtains_cons (computes_loc rfl)
              (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) computes_lit))) rfl rfl
              (edgesValid_computes edges_has q.n q.G)⟩
        intro hg
        obtain ⟨_,hh⟩ := hd hg
        exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
          (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
          (obtains_two (computes_loc rfl) (computes_loc rfl)))))) rfl rfl hh⟩
  · simp only [show decide (1 ≤ q.n) = false by simp [hn],Bool.false_and]
    apply guardNoOnFalse
    have hh := le_computes (P := program) 1 q.n
    rw [show decide (1 ≤ q.n) = false by simp [hn]] at hh
    exact ⟨_,computes_call (obtains_two computes_lit (computes_loc rfl)) rfl rfl hh⟩

def forwardEnv (q : Input) (i : Nat) := [q.graph,.nat q.G.length,.nat i,maskVal q.S]

theorem forwardLoop (q : Input) (k i : Nat) (hl : i+k=q.G.length)
    (fields : ∀ e ∈ q.G, ∃ u v, ck q.S e.u u ∧ ck q.S e.v v) :
    ∃ yesno : Bool, done edgesForwardBody (forwardEnv q i) (Edges.bool yesno) ∧
    (yesno = true ↔ ∀ e ∈ q.G.drop i, ∀ u v, ck q.S e.u u → ck q.S e.v v → markedForward u v = true) := by
  induction k generalizing i with
  | zero =>
    have he : i = q.G.length := by omega
    subst i
    have hc : Computes program (forwardEnv q q.G.length)
        (.prim ⟨"edgesForward","s001"⟩ .compare (.loc ⟨"edgesForward","s002"⟩ 2) (.loc ⟨"edgesForward","s003"⟩ 1))
        (orderOf q.G.length q.G.length) _ := computes_compare (computes_loc rfl) (computes_loc rfl)
    rw [orderOf_eq] at hc
    exact ⟨true,⟨_,computes_caseOf hc rfl computes_lit⟩,by simp⟩
  | succ k ih =>
    have hi : i < q.G.length := by omega
    let e := q.G[i]
    have hem : e ∈ q.G := List.getElem_mem _
    have he : q.G[i]? = some e := List.getElem?_eq_getElem hi
    have hg : (q.G.map Edges.Edge.value)[i]? = some e.value := by simp [he]
    obtain ⟨u,v,hu,hv⟩ := fields e hem
    obtain ⟨b,hb,hrest⟩ := ih (i+1) (by omega)
    obtain ⟨_,hf⟩ := forward_computes q.S e.u e.v u v hu hv
    have hc : Computes program (forwardEnv q i)
        (.prim ⟨"edgesForward","s001"⟩ .compare (.loc ⟨"edgesForward","s002"⟩ 2) (.loc ⟨"edgesForward","s003"⟩ 1))
        (orderOf i q.G.length) _ := computes_compare (computes_loc rfl) (computes_loc rfl)
    rw [orderOf_lt hi] at hc
    have hlist : q.G.drop i = e :: q.G.drop (i+1) := List.drop_eq_getElem_cons hi
    by_cases hgood : markedForward u v = true
    · rw [hgood] at hf
      obtain ⟨_,hb⟩ := hb
      refine ⟨b,⟨_,computes_caseOf hc rfl (computes_let (computes_get_inside (computes_loc rfl) (computes_loc rfl) hg)
        (computes_caseOf (computes_call (obtains_cons (computes_loc rfl)
           (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl)
             (computes_get_inside (computes_loc rfl) computes_lit rfl))) rfl rfl hf) rfl
        (computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
          (obtains_two (computes_add (computes_loc rfl) computes_lit) (computes_loc rfl)))) rfl rfl hb)))⟩,?_⟩
      rw [hrest,hlist]
      constructor
      · intro h f hm x y hx hy
        rcases List.mem_cons.mp hm with eq | hm
        · subst f
          have hxu : x=u := by unfold ck at hx hu; rw [hu] at hx; simpa using hx.symm
          have hyv : y=v := by unfold ck at hy hv; rw [hv] at hy; simpa using hy.symm
          simpa [hxu,hyv] using hgood
        · exact h f hm x y hx hy
      · intro h f hm
        exact h f (List.mem_cons_of_mem _ hm)
    · have hfalse : markedForward u v = false := by cases hh : markedForward u v <;> simp_all
      rw [hfalse] at hf
      refine ⟨false,⟨_,computes_caseOf hc rfl (computes_let (computes_get_inside (computes_loc rfl) (computes_loc rfl) hg)
        (computes_caseOf (computes_call (obtains_cons (computes_loc rfl)
           (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl)
             (computes_get_inside (computes_loc rfl) computes_lit rfl))) rfl rfl hf) rfl computes_lit))⟩,?_⟩
      rw [hlist]
      constructor
      · simp
      · intro h
        have hh := h e (by simp) u v hu hv
        simp [hfalse] at hh

def noPathCert (q : Input) : Value := .tuple [.nat 1,maskVal q.S]
def noPathResult : Value := .case ⟨"no-path",1⟩ 0 .empty
def noPathEvidence (q : Input) (v : Value) : Prop :=
  v = noPathResult → q.markS q.s ∧ ck q.S q.t 0 ∧
    (∀ e ∈ q.G, ∀ u v, ck q.S e.u u → ck q.S e.v v → markedForward u v = true) ∧
    (∀ e ∈ q.G, ∃ u v, ck q.S e.u u ∧ ck q.S e.v v)

theorem noPathBodyTotal (q : Input) (hcheck : checkOK q = true) :
    ∃ v, done noPathBody (argsCert q (noPathCert q)) v ∧ noPathEvidence q v := by
  have hn : noPathEvidence q Edges.no := by simp [noPathEvidence,noPathResult,Edges.no,truth]
  unfold noPathBody
  apply trueExists
  · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 2 2)⟩
  apply letExists (v := maskVal q.S)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  obtain ⟨_,hmask⟩ := maskComputes q.S q.n
  apply gateExists (c := (q.S.length == q.n) && q.S.all maskGood) (hn := hn)
  · exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hmask⟩
  intro hpass
  have hl : q.S.length = q.n := by simpa using (Bool.and_eq_true_iff.mp hpass).1
  have hs : 1 ≤ q.s ∧ q.s ≤ q.n := by simp [checkOK,isVertex] at hcheck; exact hcheck.2.1
  have ht : 1 ≤ q.t ∧ q.t ≤ q.n := by simp [checkOK,isVertex] at hcheck; exact hcheck.2.2.1
  have hg : ∀ e ∈ q.G, 1 ≤ e.u ∧ e.u ≤ q.n ∧ 1 ≤ e.v ∧ e.v ≤ q.n := by
    intro e hm
    have hh := List.all_eq_true.mp (by simp [checkOK] at hcheck; exact List.all_eq_true.mpr hcheck.2.2.2) e hm
    simp [Edges.Edge.good,isVertex] at hh
    exact ⟨hh.1.1,hh.1.2,hh.2.1.1,hh.2.1.2⟩
  have hfields : ∀ e ∈ q.G, ∃ u v, ck q.S e.u u ∧ ck q.S e.v v := by
    intro e hm
    obtain ⟨h1,h2,h3,h4⟩ := hg e hm
    have hu : e.u-1 < q.S.length := by omega
    have hv : e.v-1 < q.S.length := by omega
    exact ⟨q.S[e.u-1],q.S[e.v-1],List.getElem?_eq_getElem hu,List.getElem?_eq_getElem hv⟩
  have hsi : q.s-1 < q.S.length := by omega
  have hti : q.t-1 < q.S.length := by omega
  let ss := q.S[q.s-1]
  let st := q.S[q.t-1]
  have hss : (q.S.map Value.nat)[q.s-1]? = some (.nat ss) := by simp [ss,List.getElem?_eq_getElem hsi]
  have hst : (q.S.map Value.nat)[q.t-1]? = some (.nat st) := by simp [st,List.getElem?_eq_getElem hti]
  apply gateExists (c := ss == 1) (hn := hn)
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hss) computes_lit) rfl rfl (eq_computes ss 1)⟩
  intro hS
  apply gateExists (c := st == 0) (hn := hn)
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hst) computes_lit) rfl rfl (eq_computes st 0)⟩
  intro hT
  obtain ⟨b,⟨_,hloop⟩,hprop⟩ := forwardLoop q q.G.length 0 (by simp) hfields
  apply gateExists (c := b) (hn := hn)
  · exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) (obtains_two computes_lit (computes_loc rfl)))) rfl rfl hloop⟩
  intro he
  refine ⟨noPathResult,⟨_,computes_lit⟩,fun _ => ⟨?_,?_,?_,hfields⟩⟩
  · simpa [Input.markS,ss,List.getElem?_eq_getElem hsi] using hS
  · simpa [ck,st,List.getElem?_eq_getElem hti] using hT
  · simpa using hprop.mp he


theorem dispatchNoPath (q : Input) (v : Value) (h : done noPathBody (argsCert q (noPathCert q)) v) :
    done dispatchBody (argsCert q (noPathCert q)) v := by
  unfold dispatchBody
  apply doneLet (v := .nat 1)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl (le_computes 1 2)⟩
  obtain ⟨_,h⟩ := h
  exact ⟨_,computes_caseOf (computes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl (eq_computes 1 0)) rfl
    (computes_caseOf (computes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl (eq_computes 1 1)) rfl
     (computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_two (computes_loc rfl) (computes_loc rfl)))))) rfl rfl h))⟩

theorem noPathCheckTotal (q : Input) :
    ∃ v, done checkBody [encodeCert q (noPathCert q)] v ∧ noPathEvidence q v := by
  cases hc : checkOK q
  · have h := checkWithCert q (noPathCert q) Edges.no (fun hh => by rw [hc] at hh; cases hh)
    rw [hc] at h
    exact ⟨_,h,by simp [noPathEvidence,noPathResult,Edges.no,truth]⟩
  · obtain ⟨v,hv,he⟩ := noPathBodyTotal q hc
    have h := checkWithCert q (noPathCert q) v (fun _ => dispatchNoPath q v hv)
    rw [hc] at h
    exact ⟨_,h,he⟩

theorem noPathEvidenceSound (q : Input) (h : noPathEvidence q noPathResult) :
    ¬ LoomE3.ShortestExist.Reach q.edges q.s q.t := by
  obtain ⟨hs,ht,hclose,hfields⟩ := h rfl
  have cl : ∀ e ∈ q.edges, q.markS e.u → q.markS e.v := by
    intro e he hx
    obtain ⟨g,hg,rfl⟩ := List.mem_map.mp he
    obtain ⟨u,v,hu,hv⟩ := hfields g hg
    have h1 : u = 1 := by unfold ck at hu; unfold Input.markS at hx; rw [hx] at hu; simpa using hu.symm
    have hh := hclose g hg u v hu hv
    simp [markedForward,h1] at hh
    simpa [Input.markS,ck,hh] using hv
  intro ⟨es,he⟩
  have hh := CertifiedWalk.forward q.markS cl he hs
  unfold Input.markS at hh
  unfold ck at ht
  rw [ht] at hh
  simp at hh

theorem shelfNoPathRun (q : Input) {σ : Schedule} {k : Pair} {o : Outcome}
    (hr : Runs program σ (encodeCert q (noPathCert q)) k o)
    (hy : o.result = .returned noPathResult) :
    ¬ LoomE3.ShortestExist.Reach q.edges q.s q.t := by
  rcases runs_without_schedule hr with ⟨i,out,hi⟩ | hr
  · rw [hy] at hi; cases hi
  obtain ⟨v,⟨p,hp⟩,he⟩ := noPathCheckTotal q
  have hret : Returns program (encodeCert q (noPathCert q)) v (entryQuote.price + p) := program_returns_whole rfl rfl hp
  have hactual : Returns program (encodeCert q (noPathCert q)) noPathResult (total o.trace) := by
    have h := behaves_of_finished hr (by rw [hy]; rfl)
    rw [hy] at h
    exact h
  rw [(Returns.unique hret hactual).1] at he
  exact noPathEvidenceSound q he
#print axioms shelfNoPathRun

theorem noPathCertificateAccepts (q : Input) (hc : checkOK q = true)
    (hm : ((q.S.length == q.n) && q.S.all maskGood) = true)
    (hs : q.markS q.s) (ht : ck q.S q.t 0)
    (fields : ∀ e ∈ q.G, ∃ u v, ck q.S e.u u ∧ ck q.S e.v v)
    (closure : ∀ e ∈ q.G, ∀ u v, ck q.S e.u u → ck q.S e.v v → markedForward u v = true) :
    ∃ p, Returns program (encodeCert q (noPathCert q)) noPathResult p := by
  have hz : done noPathBody (argsCert q (noPathCert q)) noPathResult := by
    unfold noPathBody
    apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 2 2)⟩
    apply doneLet (v := maskVal q.S)
    · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
    apply guardTrue
    · obtain ⟨_,hh⟩ := maskComputes q.S q.n
      rw [hm] at hh
      exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
    have hs' : (q.S.map Value.nat)[q.s-1]? = some (.nat 1) := by simp [Input.markS] at hs; simp [hs]
    have ht' : (q.S.map Value.nat)[q.t-1]? = some (.nat 0) := by simp [ck] at ht; simp [ht]
    apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hs') computes_lit) rfl rfl (eqYes 1 1 rfl)⟩
    apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) ht') computes_lit) rfl rfl (eqYes 0 0 rfl)⟩
    obtain ⟨b,⟨_,hloop⟩,hprop⟩ := forwardLoop q q.G.length 0 (by simp) fields
    have htrue : b = true := hprop.mpr (by simpa using closure)
    rw [htrue] at hloop
    apply guardTrue
    · exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) (obtains_two computes_lit (computes_loc rfl)))) rfl rfl hloop⟩
    exact ⟨_,computes_lit⟩
  have h := checkWithCert q (noPathCert q) noPathResult (fun _ => dispatchNoPath q _ hz)
  rw [hc] at h
  obtain ⟨_,hh⟩ := h
  exact ⟨_,program_returns_whole rfl rfl hh⟩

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
end LoomE3.ShortestShelf
