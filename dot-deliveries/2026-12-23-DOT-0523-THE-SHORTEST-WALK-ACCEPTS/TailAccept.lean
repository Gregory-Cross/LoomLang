import LoomE3.Programs.Shortest.ConverseGuards
namespace LoomE3.ShortestShelf
open Edges

def TailEnv (q : Input) := [.empty,.empty,.empty,potsVal q.P,maskVal q.T,maskVal q.S,.empty,
    q.graph,.nat q.n,.nat q.G.length,.nat q.s,.nat q.t,q.cert]

def FiniteRowsGood (q : Input) : Prop :=
  ∀ e ∈ q.G, ∃ (su sv tu tv : Nat) (u v : Nat × Nat),
    ck q.S e.u su ∧ ck q.S e.v sv ∧ ck q.T e.u tu ∧ ck q.T e.v tv ∧
    q.P[e.u-1]? = some u ∧ q.P[e.v-1]? = some v ∧ localBool su sv tu tv u v e = true

theorem edgeRowsPass (q : Input) (h : FiniteRowsGood q) :
    done edgesFiniteBody q.edgeArgs Edges.yes := by
  classical
  have hprice : ∀ e : Edges.Edge, ∃ p : Pair, e ∈ q.G →
      Computes program (localEnv q e) finiteEdgeBody Edges.yes p := by
    intro e
    by_cases he : e ∈ q.G
    · obtain ⟨su,sv,tu,tv,u,v,hsu,hsv,htu,htv,hpu,hpv,hgood⟩ := h e he
      obtain ⟨p,hp⟩ := localFiniteComputes q e su sv tu tv u v hsu hsv htu htv hpu hpv
      rw [hgood] at hp
      exact ⟨p,fun _ => hp⟩
    · exact ⟨⟨0,0⟩,fun hx => False.elim (he hx)⟩
  let pc := fun e => Classical.choose (hprice e)
  have hh := finiteLoopComputes q (fun _ => true) pc (fun e he => Classical.choose_spec (hprice e) he)
  have ha : q.G.all (fun _ => true) = true := List.all_eq_true.2 (fun _ _ => rfl)
  rw [ha] at hh
  exact ⟨_,hh⟩

theorem eqYes (a b : Nat) (h : a = b) : Computes program [.nat a,.nat b] eqBody Edges.yes (cmpPrice a b) := by
  subst b
  have h := eq_computes (P := program) a a
  rw [show (a == a) = true by simp] at h
  exact h

theorem finiteTailAccepts (q : Input) (ho : checkOK q = true)
    (hS : done maskBody [maskVal q.S,.nat q.n] Edges.yes)
    (hT : done maskBody [maskVal q.T,.nat q.n] Edges.yes)
    (hP : done potBody [potsVal q.P,.nat q.n] Edges.yes)
    (hsS : q.markS q.s) (htS : q.markS q.t)
    (hsT : q.markT q.s) (htT : q.markT q.t)
    (hz : q.P[q.s-1]? = some (0,0))
    (hptv : q.P[q.t-1]? = some (ap,bp))
    (hr : FiniteRowsGood q)
    (hw : done boundedWalkBody q.walkArgs (.tuple [.nat q.t,.nat x,.nat y]))
    (heq : x+bp=y+ap) :
    done finiteTail (TailEnv q) (finiteResult ap bp) := by
  have hsl := maskYesLength _ _ hS
  have htl := maskYesLength _ _ hT
  have hpl := potYesLength _ _ hP
  have hs : 1 ≤ q.s ∧ q.s ≤ q.n := by simp [checkOK,isVertex] at ho; exact ho.2.1
  have ht : 1 ≤ q.t ∧ q.t ≤ q.n := by simp [checkOK,isVertex] at ho; exact ho.2.2.1
  have hss : q.s-1 < q.S.length := by omega
  have hst : q.t-1 < q.S.length := by omega
  have hts : q.s-1 < q.T.length := by omega
  have htt : q.t-1 < q.T.length := by omega
  have hps : q.s-1 < q.P.length := by omega
  have hpt : q.t-1 < q.P.length := by omega
  let ss := q.S[q.s-1]
  let st := q.S[q.t-1]
  let ts := q.T[q.s-1]
  let tt := q.T[q.t-1]
  let ps := q.P[q.s-1]
  let pt := q.P[q.t-1]
  have hss' : (q.S.map Value.nat)[q.s-1]? = some (.nat ss) := by simp [ss,List.getElem?_eq_getElem hss]
  have hst' : (q.S.map Value.nat)[q.t-1]? = some (.nat st) := by simp [st,List.getElem?_eq_getElem hst]
  have hts' : (q.T.map Value.nat)[q.s-1]? = some (.nat ts) := by simp [ts,List.getElem?_eq_getElem hts]
  have htt' : (q.T.map Value.nat)[q.t-1]? = some (.nat tt) := by simp [tt,List.getElem?_eq_getElem htt]
  have hps' : (q.P.map pairVal)[q.s-1]? = some (pairVal ps) := by simp [ps,List.getElem?_eq_getElem hps]
  have hpt' : (q.P.map pairVal)[q.t-1]? = some (pairVal pt) := by simp [pt,List.getElem?_eq_getElem hpt]
  have h_ss : ss = 1 := by simpa [Input.markS,List.getElem?_eq_getElem hss,ss] using hsS
  have h_st : st = 1 := by simpa [Input.markS,List.getElem?_eq_getElem hst,st] using htS
  have h_ts : ts = 1 := by simpa [Input.markT,List.getElem?_eq_getElem hts,ts] using hsT
  have h_tt : tt = 1 := by simpa [Input.markT,List.getElem?_eq_getElem htt,tt] using htT
  have h_ps : ps = (0,0) := by simpa [ps,List.getElem?_eq_getElem hps] using hz
  have h_pt : pt = (ap,bp) := by simpa [pt,List.getElem?_eq_getElem hpt] using hptv
  unfold finiteTail TailEnv
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hss') computes_lit) rfl rfl (eqYes ss 1 h_ss)⟩
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hst') computes_lit) rfl rfl (eqYes st 1 h_st)⟩
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hts') computes_lit) rfl rfl (eqYes ts 1 h_ts)⟩
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) htt') computes_lit) rfl rfl (eqYes tt 1 h_tt)⟩
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hps') computes_lit rfl) computes_lit) rfl rfl (eqYes ps.1 0 (by simp [h_ps]))⟩
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hps') computes_lit rfl) computes_lit) rfl rfl (eqYes ps.2 0 (by simp [h_ps]))⟩
  apply guardTrue
  · obtain ⟨_,hloop⟩ := edgeRowsPass q hr
    exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) (obtains_cons computes_lit (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_loc rfl)))))) rfl rfl hloop⟩
  apply doneLet (v := pairVal pt)
  · exact ⟨_,computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hpt'⟩
  apply doneLet (v := .tuple [.nat q.t,.nat x,.nat y])
  · obtain ⟨_,hw⟩ := hw
    exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
      (obtains_two (computes_sub (computes_loc rfl) computes_lit) (computes_loc rfl))))) rfl rfl hw⟩
  apply guardTrue
  · apply guardTrue
    · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 3 3)⟩
    exact ⟨_,computes_caseOf (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl)) rfl rfl (eqYes q.t q.t rfl)) rfl computes_lit⟩
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two
      (computes_add (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl))
      (computes_add (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl))) rfl rfl (eqYes (x+pt.2) (y+pt.1) (by simpa [h_pt] using heq))⟩
  have hp : pairVal pt = signedPair ap bp := by simp [h_pt,pairVal]
  exact ⟨_,computes_cas (computes_loc (by simpa [signedPair] using hp))⟩


/-- The trajectory carries only natural endpoint and two sums, not operational premises.
Each row identifies its indexed edge and transfers the endpoint and accumulators. -/
def ValidTrajectory (q : Input) (c a b : Nat → Nat) : Prop :=
  c 0 = q.s ∧ a 0 = 0 ∧ b 0 = 0 ∧ c q.ids.length = q.t ∧
  q.ids.length ≤ q.n-1 ∧
  ∀ i, i < q.ids.length → ∃ (j : Nat) (e : Edges.Edge),
    q.ids[i]? = some j ∧ 1 ≤ j ∧ j ≤ q.G.length ∧
    q.G[j-1]? = some e ∧ e.u = c i ∧ c (i+1) = e.v ∧
    a (i+1) = a i + e.a ∧ b (i+1) = b i + e.b

theorem trajectoryAccepts (q : Input) (c a b : Nat → Nat) (h : ValidTrajectory q c a b) :
    done boundedWalkBody q.walkArgs (.tuple [.nat q.t,.nat (a q.ids.length),.nat (b q.ids.length)]) := by
  obtain ⟨hc,ha,hb,ht,hl,hturn⟩ := h
  have hw := walkAllTurnsViaLoop q c a b hturn
  rw [hc,ha,hb,ht] at hw
  exact boundedComputes q _ hl hw

/-- A complete typed finite certificate returns shortest at an exact price.
All premises are finite arithmetic/data tests, with no Returns/Computes/Passes assumptions. -/
theorem finiteCertificateAccepts (q : Input) (ap bp : Nat) (c a b : Nat → Nat)
    (hc : checkOK q = true)
    (hs : ((q.S.length == q.n) && q.S.all maskGood) = true)
    (ht : ((q.T.length == q.n) && q.T.all maskGood) = true)
    (hp : ((q.P.length == q.n) && q.P.all potGood) = true)
    (hsS : q.markS q.s) (htS : q.markS q.t)
    (hsT : q.markT q.s) (htT : q.markT q.t)
    (hz : q.P[q.s-1]? = some (0,0))
    (hpt : q.P[q.t-1]? = some (ap,bp))
    (hr : FiniteRowsGood q) (hw : ValidTrajectory q c a b)
    (heq : a q.ids.length + bp = b q.ids.length + ap) :
    ∃ p, Returns program q.encode (finiteResult ap bp) p := by
  apply shelfForwardFromTail q ap bp hc hs ht hp
  have hS := maskComputes q.S q.n
  have hT := maskComputes q.T q.n
  have hP := potComputes q.P q.n
  rw [hs] at hS
  rw [ht] at hT
  rw [hp] at hP
  obtain ⟨_,hS⟩ := hS
  obtain ⟨_,hT⟩ := hT
  obtain ⟨_,hP⟩ := hP
  exact finiteTailAccepts q hc ⟨_,hS⟩ ⟨_,hT⟩ ⟨_,hP⟩ hsS htS hsT htT hz hpt hr
    (trajectoryAccepts q c a b hw) heq
#print axioms finiteTailAccepts
#print axioms trajectoryAccepts
#print axioms finiteCertificateAccepts
end LoomE3.ShortestShelf
