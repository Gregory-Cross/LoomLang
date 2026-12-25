import PellCaps673
namespace PellGrant673
set_option maxHeartbeats 10000000
inductive VarRows (s:Shape):List Nat→Nat→Nat→Prop
 | nil:VarRows s [] 0 0
 | cons {H hs a w c u v} (h:Route H s a w c)(t:VarRows s hs u v):VarRows s (H::hs) (w+u) (c+v)
def rowsWork (hs:List Nat):Nat:=(hs.map fun H=>bill loopCap (W H)).sum
def rowsCons (hs:List Nat):Nat:=(hs.map fun H=>bill loopCap (C H)).sum
theorem rows_local {hs w c}(h:VarRows loopShape hs w c):w≤rowsWork hs ∧ c≤rowsCons hs:=by
  induction h with
  | nil=>simp [rowsWork,rowsCons]
  | cons h t ih=>
    have h':=route_bill h
    rw [loop_cap] at h'
    simp only [rowsWork,rowsCons,List.map_cons,List.sum_cons] at ih ⊢
    exact ⟨Nat.add_le_add h'.1 ih.1,Nat.add_le_add h'.2 ih.2⟩
def localWork (Hmain Hfinish:Nat)(hs:List Nat):Nat:=1+bill mainCap (W Hmain)+rowsWork hs+bill finishCap (W Hfinish)
def localCons (Hmain Hfinish:Nat)(hs:List Nat):Nat:=bill mainCap (C Hmain)+rowsCons hs+bill finishCap (C Hfinish)
theorem local_whole {Hmain Hfinish hs a b wm cm wl cl wf cf}
    (hm:Route Hmain mainShape a wm cm)(hl:VarRows loopShape hs wl cl)
    (hf:Route Hfinish finishShape b wf cf):
    1+wm+wl+wf≤localWork Hmain Hfinish hs ∧ cm+cl+cf≤localCons Hmain Hfinish hs:=by
  have hm':=route_bill hm
  have hl':=rows_local hl
  have hf':=route_bill hf
  rw [main_cap] at hm'
  rw [finish_cap] at hf'
  unfold localWork localCons
  omega
#print axioms local_whole
end PellGrant673
