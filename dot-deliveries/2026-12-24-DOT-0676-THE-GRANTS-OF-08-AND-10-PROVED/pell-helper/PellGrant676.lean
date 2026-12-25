import PellBody676
import PellLocal673
import Shelf4.Pell.Program
namespace LoomE4.PellGrant676
open LoomE4.PellBody676 PellGrant673
abbrev prog:=PellGenerated.program
def grant (H0 Hf:Nat)(hs:List Nat):Pair:=⟨localWork H0 Hf hs,localCons H0 Hf hs⟩
/-- The missing program-specific proof obligation is existence of this mathematical
    route decomposition for the calculated width list and the body result. -/
def RouteCertificate (H0 Hf:Nat)(hs:List Nat)(x v:Value)(p:Pair):Prop:=
  ∃ sf cf a b wm cm wl cl wf cf',
    close prog sf cf prog.entry [x]=some (v,p) ∧
    Route H0 mainShape a wm cm ∧ VarRows loopShape hs wl cl ∧
    Route Hf finishShape b wf cf' ∧ p=⟨wm+wl+wf,cm+cl+cf'⟩
/-- Exact E4 consequence of the remaining route correspondence. -/
theorem grant_of_route {H0 Hf:Nat}{hs:List Nat}{x v:Value}{p:Pair}
    (hc:RouteCertificate H0 Hf hs x v p):
    Finishes prog none x (grant H0 Hf hs) ∧
    ∀ o,Runs prog none x (grant H0 Hf hs) o →
      o.result=.returned v ∧ total o.trace=entryQuote.price+p := by
  obtain ⟨sf,cf,a,b,wm,cm,wl,cl,wf,cf',hclose,hm,hl,hf,rfl⟩:=hc
  have hh:=local_whole hm hl hf
  apply entry_covered hclose ⟨_,_,rfl,rfl⟩
  rw [Pair.le_def]
  change 1+(wm+wl+wf)≤localWork H0 Hf hs ∧ 0+(cm+cl+cf')≤localCons H0 Hf hs
  omega
#print axioms grant_of_route
end LoomE4.PellGrant676
