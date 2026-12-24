import Shelf.Walk.ValueNoPath
import Shelf.Walk.ValueMath
namespace LoomE3.ShortestShelf
open CertifiedWalk
open LoomE3.ShortestExist
open Edges
set_option linter.unusedSimpArgs false
theorem noPathMath (q:Input) (hc:checkOK q=true) (h:noPathOK q=true) : ¬ LoomE3.ShortestExist.Reach q.edges q.s q.t := by
  have ⟨_,hs,ht,hg⟩ : 1≤q.n ∧ isVertex q.n q.s=true ∧ isVertex q.n q.t=true ∧ q.G.all (Edges.Edge.good q.n)=true := by simpa [checkOK] using hc
  have ⟨hsl,hsu⟩ : 1≤q.s ∧ q.s≤q.n := by simpa [isVertex] using hs
  have ⟨htl,htu⟩ : 1≤q.t ∧ q.t≤q.n := by simpa [isVertex] using ht
  simp only [noPathOK,Bool.and_eq_true,beq_iff_eq] at h
  obtain ⟨⟨⟨⟨hlen,hm⟩,hsx⟩,htx⟩,hcl⟩:=h
  let x:=q.S[q.s-1]'(by omega)
  let y:=q.S[q.t-1]'(by omega)
  have hx:q.S[q.s-1]?=some x:=List.getElem?_eq_getElem (by omega)
  have hy:q.S[q.t-1]?=some y:=List.getElem?_eq_getElem (by omega)
  have hxs:x=1:=by simpa [hx] using hsx
  have hys:y=0:=by simpa [hy] using htx
  have hstart:q.markS q.s:=by simp [Input.markS,hx,hxs]
  have htarget:¬q.markS q.t:=by simp [Input.markS,hy,hys]
  have cl : ∀ e∈q.edges, q.markS e.u → q.markS e.v := by
    intro e he heS
    obtain ⟨g,hmem,rfl⟩:=List.mem_map.mp he
    obtain ⟨⟨hu,hu'⟩,⟨hv,hv'⟩,_⟩:=Edges.Edge.good_iff.1 (List.all_eq_true.1 hg g hmem)
    let x:=q.S[g.u-1]'(by omega)
    let y:=q.S[g.v-1]'(by omega)
    have hx:q.S[g.u-1]?=some x:=List.getElem?_eq_getElem (by omega)
    have hy:q.S[g.v-1]?=some y:=List.getElem?_eq_getElem (by omega)
    have h1:x=1:=by simpa [Input.markS,hx] using heS
    have hh:=List.all_eq_true.1 hcl g hmem
    have h2:y=1:=by simpa [fwdGood,markedForward,hx,hy,h1] using hh
    simp [Input.markS,hy,h2]
  intro ⟨es,hw⟩
  exact htarget (CertifiedWalk.forward q.markS cl hw hstart)
theorem noPathWholeValue (q:Input) :
    program.value program.entry [encodeCert q (noPathCert q)]=some noPathResult ↔ checkOK q=true ∧ noPathOK q=true := by
  change program.value 2 [encodeCert q (noPathCert q)]=_ ↔ _
  rw [check_value,dispatch1_value]
  by_cases hc:checkOK q=true
  · rw [if_pos hc,noPath_value q hc]
    by_cases h:noPathOK q=true <;> simp [h,hc,Edges.no,noPathResult,truth,Value.empty]
  · simp [hc,Edges.no,noPathResult,truth,Value.empty]
theorem shelfNoPathRun (q:Input) {σ:Schedule} {k:Pair} {o:Outcome}
    (hr:Runs program σ (encodeCert q (noPathCert q)) k o) (hy:o.result=.returned noPathResult) :
    ¬ LoomE3.ShortestExist.Reach q.edges q.s q.t := by
  obtain ⟨hc,h⟩:= (noPathWholeValue q).1 (value_of_run hr hy)
  exact noPathMath q hc h
theorem noPathReturns (q:Input) (hc:checkOK q=true) (h:noPathOK q=true) :
    ∃ p, Returns program (encodeCert q (noPathCert q)) noPathResult p :=
  returns_of_value ((noPathWholeValue q).2 ⟨hc,h⟩)
#print axioms shelfNoPathRun
#print axioms noPathReturns
end LoomE3.ShortestShelf
