import Shelf.Walk.ValueFiniteSound
import Shelf.Walk.ValueNegativeSound
import Shelf.Walk.ValueNoPathSound
namespace LoomE3.ShortestShelf
open Edges
def FiniteRowsGood (q : Input) : Prop :=
  ∀ e ∈ q.G, ∃ (su sv tu tv : Nat) (u v : Nat × Nat),
    ck q.S e.u su ∧ ck q.S e.v sv ∧ ck q.T e.u tu ∧ ck q.T e.v tv ∧
    q.P[e.u-1]? = some u ∧ q.P[e.v-1]? = some v ∧ localBool su sv tu tv u v e = true
def ValidTrajectory (q : Input) (c a b : Nat → Nat) : Prop :=
  c 0 = q.s ∧ a 0 = 0 ∧ b 0 = 0 ∧ c q.ids.length = q.t ∧
  q.ids.length ≤ q.n-1 ∧
  ∀ i, i < q.ids.length → ∃ (j : Nat) (e : Edges.Edge),
    q.ids[i]? = some j ∧ 1 ≤ j ∧ j ≤ q.G.length ∧
    q.G[j-1]? = some e ∧ e.u = c i ∧ c (i+1) = e.v ∧
    a (i+1) = a i + e.a ∧ b (i+1) = b i + e.b
theorem followTrajectory (q:Input) (c a b:Nat→Nat) (h:ValidTrajectory q c a b) (i:Nat) (hi:i≤q.ids.length) :
    followIds q.G (q.ids.drop i) (c i) (a i) (b i)=some (q.t,a q.ids.length,b q.ids.length) := by
  obtain ⟨hc,ha,hb,ht,hl,hstep⟩:=h
  by_cases hh:i<q.ids.length
  · obtain ⟨j,e,hj,hlo,hhi,he,hu,hv,hA,hB⟩:=hstep i hh
    have hje:q.ids[i]=j:=by rw [List.getElem?_eq_getElem hh] at hj; simpa using hj
    have hvalid:isVertex q.G.length j=true:=by simp [isVertex,hlo,hhi]
    have hr:=followTrajectory q c a b ⟨hc,ha,hb,ht,hl,hstep⟩ (i+1) (by omega)
    rw [List.drop_eq_getElem_cons hh,hje]
    simp only [followIds,hvalid,if_true,he,hu,hv,←hA,←hB]
    rw [←hv]; exact hr
  · have hEq:i=q.ids.length:=by omega
    subst i; simp [followIds,ht]
termination_by q.ids.length-i

theorem trajectoryFollow (q:Input) (c a b:Nat→Nat) (h:ValidTrajectory q c a b) :
    boundedFollow q q.ids (q.n-1) q.s=some (q.t,a q.ids.length,b q.ids.length) := by
  have hp:=followTrajectory q c a b h 0 (by omega)
  obtain ⟨hc,ha,hb,ht,hl,hstep⟩:=h
  simpa [boundedFollow,hl,hc,ha,hb] using hp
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
  apply finiteReturns
  refine ⟨hc,?_,?_,?_,by simp [hpt],a q.ids.length,b q.ids.length,trajectoryFollow q c a b hw,heq⟩
  · simp [guardsOK,maskOK,potOK,hs,ht,hp]
  · unfold Input.markS at hsS htS
    unfold Input.markT at hsT htT
    simp [endpointOK,hsS,htS,hsT,htT,hz]
  · apply List.all_eq_true.2
    intro e he
    obtain ⟨su,sv,tu,tv,u,v,hsu,hsv,htu,htv,hpu,hpv,hgood⟩:=hr e he
    unfold ck at hsu hsv htu htv
    simpa [localGoodBool,hsu,hsv,htu,htv,hpu,hpv] using hgood
theorem noPathCertificateAccepts (q : Input) (hc : checkOK q = true)
    (hm : ((q.S.length == q.n) && q.S.all maskGood) = true)
    (hs : q.markS q.s) (ht : ck q.S q.t 0)
    (fields : ∀ e ∈ q.G, ∃ u v, ck q.S e.u u ∧ ck q.S e.v v)
    (closure : ∀ e ∈ q.G, ∀ u v, ck q.S e.u u → ck q.S e.v v → markedForward u v = true) :
    ∃ p, Returns program (encodeCert q (noPathCert q)) noPathResult p := by
  apply noPathReturns q hc
  unfold Input.markS at hs; unfold ck at ht
  have hf:q.G.all (fwdGood q)=true:=by
    apply List.all_eq_true.2
    intro e he
    obtain ⟨u,v,hu,hv⟩:=fields e he
    have h:=closure e he u v hu hv
    unfold ck at hu hv
    simpa [fwdGood,hu,hv] using h
  simp [noPathOK,hs,ht,hm,hf]
theorem negativeCertificateAccepts (q : Input) (v : Nat) (pre cyc post : List Nat)
    (hc : checkOK q = true) (hv : isVertex q.n v = true) (hn : 0 < cyc.length)
    (hpre : ValidTrajectory ({q with t := v, ids := pre} : Input) cp ap bp)
    (hcyc : ValidTrajectory ({q with n := q.n+1, s := v,t := v, ids := cyc} : Input) cc ac bc)
    (hpost : ValidTrajectory ({q with s := v, ids := post} : Input) cq aq bq)
    (hneg : ac cyc.length < bc cyc.length) :
    ∃ p, Returns program (encodeCert q (negativeCert v pre cyc post)) unboundedResult p := by
  apply negativeReturns q v pre cyc post hc
  refine ⟨hv,hn,ap pre.length,bp pre.length,ac cyc.length,bc cyc.length,aq post.length,bq post.length,?_,?_,?_,hneg⟩
  · exact trajectoryFollow _ _ _ _ hpre
  · simpa [boundedFollow,followIds] using trajectoryFollow _ _ _ _ hcyc
  · exact trajectoryFollow _ _ _ _ hpost
end LoomE3.ShortestShelf
