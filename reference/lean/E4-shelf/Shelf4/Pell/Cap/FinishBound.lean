import Shelf4.Pell.Cap.Finish
namespace LoomE4.FinishBound
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
open PellGrant LoomE4.PellBody LoomE4.PellShape LoomE4.PellRoute LoomE4.PellQuote LoomE4.PellHelpers LoomE4.PellPair LoomE4.PellFinish
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000

theorem pair_bound {H:Size}{x y p q mode:Nat}(hH:1≤H.wide)(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H)(hp:LoomE4.bits p≤H)(hq:LoomE4.bits q≤H)(hm:LoomE4.bits mode≤H):
 (pairModel x y p q mode).2≤⟨7+3*W H 3+W H 6,3*C H 3+C H 6⟩:=by
  have hh:=route_price_le (pair_route hH hx hy hp hq hm 0)
  have hc:cap (bodyShape (calls 0) 100 2)=vec [7,0,0,3,0,0,1,0]:=by funext i;rcases eight i with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> rfl
  rw [hc,Pair.le_def] at hh
  rw [Pair.le_def]
  change (pairModel x y p q mode).2.W≤7*W H 0+0*W H 1+0*W H 2+3*W H 3+0*W H 4+0*W H 5+1*W H 6+0*W H 7 ∧ (pairModel x y p q mode).2.C≤7*C H 0+0*C H 1+0*C H 2+3*C H 3+0*C H 4+0*C H 5+1*C H 6+0*C H 7 at hh
  simp only [Nat.zero_mul,Nat.one_mul,Nat.add_zero,Nat.zero_add] at hh
  have hw:W H 0=1:=rfl
  have hco:C H 0=0:=rfl
  rw [hw,hco] at hh
  change (pairModel x y p q mode).2.W≤7+3*W H 3+W H 6 ∧ (pairModel x y p q mode).2.C≤3*C H 3+C H 6
  omega

theorem lit_cmp_bound {H:Size}{x y:Nat}(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H):litCmp x y≤⟨2+W H 3,C H 3⟩:=by
  have h:=cmp_cap hx hy
  rw [Pair.le_def] at h ⊢
  change (compareQuote x y).work≤W H 3 ∧ (compareQuote x y).cons≤C H 3 at h
  change 2+(compareQuote x y).work≤2+W H 3 ∧ 0+(compareQuote x y).cons≤C H 3
  omega
theorem mc_bound {H:Size}{x y:Nat}(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H)(hs:min (LoomE4.bits x) (LoomE4.bits y)≤H.small):mc x y≤⟨5+W H 1,C H 1⟩:=by
  have h:=mul_cap hx hy hs
  rw [Pair.le_def] at h ⊢
  change (mulQuote x y).work≤W H 1 ∧ (mulQuote x y).cons≤C H 1 at h
  change 3+(2+(mulQuote x y).work)≤5+W H 1 ∧ 0+(0+(mulQuote x y).cons)≤C H 1
  omega
theorem sx_bound {H:Size}{p:Nat}(hH:1≤H.wide)(hps:bits p≤H.small)(hp:LoomE4.bits p≤H)(hp2:LoomE4.bits (p*p)≤H)(hs:LoomE4.bits (p*p+p*p)≤H):sxP p≤⟨11+2*W H 1+2*W H 2,2*C H 1+2*C H 2⟩:=by
  have hc:=mc_bound hp hp (Nat.le_trans (Nat.min_le_left _ _) hps)
  have h1:=add_cap hp2 hp2
  have h2:=add_cap hs (show LoomE4.bits 1≤H.wide from hH)
  rw [Pair.le_def] at hc h1 h2 ⊢
  simp only [sxP,Pair.add_W,Pair.add_C,Quote.price] at *
  change ((mc p p).W+(mc p p).W+(addQuote (p*p) (p*p)).work+1+(addQuote (p*p+p*p) 1).work≤_) ∧ ((mc p p).C+(mc p p).C+(addQuote (p*p) (p*p)).cons+0+(addQuote (p*p+p*p) 1).cons≤_)
  omega
theorem sy_bound {H:Size}{p q:Nat}(hps:bits p≤H.small)(hp:LoomE4.bits p≤H)(hq:LoomE4.bits q≤H)(hpq:LoomE4.bits (p*q)≤H):syP p q≤⟨10+2*W H 1+W H 2,2*C H 1+C H 2⟩:=by
  have hc:=mc_bound hp hq (Nat.le_trans (Nat.min_le_left _ _) hps)
  have h1:=add_cap hpq hpq
  rw [Pair.le_def] at hc h1 ⊢
  simp only [syP,Pair.add_W,Pair.add_C,Quote.price] at *
  omega

-- The exact finish formula from 0681, bounded by compositional sub-bills.
def cmpB (H:Size):Pair:=⟨2+W H 3,C H 3⟩
def directB (H:Size):Pair:=⟨13+3*W H 3+W H 6,3*C H 3+C H 6⟩
def transformB (H:Size):Pair:=⟨32+4*W H 1+3*W H 2+3*W H 3+W H 6,4*C H 1+3*C H 2+3*C H 3+C H 6⟩
def fullB (H:Size):Pair:=⟨40+4*W H 1+3*W H 2+7*W H 3+W H 6,4*C H 1+3*C H 2+7*C H 3+C H 6⟩
theorem direct_bound {H:Size}{x y p q mode:Nat}(hH:1≤H.wide)(hx:bits x≤H)(hy:bits y≤H)(hp:bits p≤H)(hq:bits q≤H)(hm:bits mode≤H):
 (pairCall x y p q mode localQuote.price localQuote.price).2≤directB H:=by
 have h:=pair_bound hH hx hy hp hq hm
 rw [Pair.le_def] at h ⊢
 change (pairModel x y p q mode).2.W≤7+3*W H 3+W H 6 ∧ (pairModel x y p q mode).2.C≤3*C H 3+C H 6 at h
 change 6+(pairModel x y p q mode).2.W≤13+3*W H 3+W H 6 ∧ 0+(pairModel x y p q mode).2.C≤3*C H 3+C H 6
 omega
theorem transform_bound {H:Size}{x y p q:Nat}(hH:1≤H.wide)(hps:bits p≤H.small)(hx:bits x≤H)(hy:bits y≤H)(hp:bits p≤H)(hq:bits q≤H)(hp2:bits (p*p)≤H)(hpq:bits (p*q)≤H)(hs:bits (p*p+p*p)≤H)(hpx:bits (sx p)≤H)(hpy:bits (sy p q)≤H):
 (pairCall x y (sx p) (sy p q) 0 (sxP p) (syP p q)).2≤transformB H:=by
 have h:=pair_bound hH hx hy hpx hpy (show bits 0≤H from hH)
 have hsx:=sx_bound hH hps hp hp2 hs
 have hsy:=sy_bound hps hp hq hpq
 rw [Pair.le_def] at h hsx hsy ⊢
 change (pairModel x y (sx p) (sy p q) 0).2.W≤7+3*W H 3+W H 6 ∧ (pairModel x y (sx p) (sy p q) 0).2.C≤3*C H 3+C H 6 at h
 change (sxP p).W≤11+2*W H 1+2*W H 2 ∧ (sxP p).C≤2*C H 1+2*C H 2 at hsx
 change (syP p q).W≤10+2*W H 1+W H 2 ∧ (syP p q).C≤2*C H 1+C H 2 at hsy
 change 1+1+(sxP p).W+(syP p q).W+1+1+(pairModel x y (sx p) (sy p q) 0).2.W≤32+4*W H 1+3*W H 2+3*W H 3+W H 6 ∧ 0+0+(sxP p).C+(syP p q).C+0+0+(pairModel x y (sx p) (sy p q) 0).2.C≤4*C H 1+3*C H 2+3*C H 3+C H 6
 omega

theorem finish_bound {H:Size}{x y p q odd mode:Nat}(hH:3≤H.wide)(hps:bits p≤H.small)(hx:bits x≤H)(hy:bits y≤H)(hp:bits p≤H)(hq:bits q≤H)(ho:bits odd≤H)(hm:bits mode≤H)
 (hp2:bits (p*p)≤H)(hpq:bits (p*q)≤H)(hs:bits (p*p+p*p)≤H)(hpx:bits (sx p)≤H)(hpy:bits (sy p q)≤H):
 (finishModel x y p q odd mode).2≤fullB H:=by
 have h1:1≤H.wide:=by omega
 have hb0:bits 0≤H:=h1
 have hb1:bits 1≤H.wide:=h1
 have hb2:bits 2≤H.wide:=by change 2≤H.wide;omega
 have hc (u v:Nat)(hu:bits u≤H)(hv:bits v≤H): (litCmp u v).W≤2+W H 3 ∧ (litCmp u v).C≤C H 3 := lit_cmp_bound hu hv
 have hM2:=hc mode 2 hm hb2
 have hM1:=hc mode 1 hm hb1
 have hM0:=hc mode 0 hm hb0
 have h00:=hc 0 0 hb0 hb0
 have hO0:=hc odd 0 ho hb0
 have hO1:=hc odd 1 ho hb1
 have hX0:=hc x 0 hx hb0
 have hY0:=hc y 0 hy hb0
 have hP0:=direct_bound h1 hx hy hp hq hb0
 have hP1:=direct_bound h1 hx hy hp hq hb1
 have hPxy:=transform_bound h1 hps hx hy hp hq hp2 hpq hs hpx hpy
 have hd:doneP.W≤1+W H 6 ∧ doneP.C≤C H 6:=by change 4≤1+(H.wide+2) ∧ 2≤2;omega
 rw [Pair.le_def] at hP0 hP1 hPxy ⊢
 change (pairCall x y p q 0 localQuote.price localQuote.price).2.W≤13+3*W H 3+W H 6 ∧ (pairCall x y p q 0 localQuote.price localQuote.price).2.C≤3*C H 3+C H 6 at hP0
 change (pairCall x y p q 1 localQuote.price localQuote.price).2.W≤13+3*W H 3+W H 6 ∧ (pairCall x y p q 1 localQuote.price localQuote.price).2.C≤3*C H 3+C H 6 at hP1
 change (pairCall x y (sx p) (sy p q) 0 (sxP p) (syP p q)).2.W≤32+4*W H 1+3*W H 2+3*W H 3+W H 6 ∧ (pairCall x y (sx p) (sy p q) 0 (sxP p) (syP p q)).2.C≤4*C H 1+3*C H 2+3*C H 3+C H 6 at hPxy
 change (finishModel x y p q odd mode).2.W≤40+4*W H 1+3*W H 2+7*W H 3+W H 6 ∧ (finishModel x y p q odd mode).2.C≤4*C H 1+3*C H 2+7*C H 3+C H 6
 by_cases hm2:mode=2
 · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,finishModel,hm2,ite_true,mode2] at *
   by_cases ho0:odd=0
   · by_cases hx0:x=0
     · by_cases hy0:y=0 <;> simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,ite_eq_left ho0,ite_eq_left hx0,hy0,ite_true,ite_false,prepend,reject,Pair.add_W,Pair.add_C] <;> omega
     · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,ite_eq_left ho0,ite_eq_right hx0,prepend,reject,Pair.add_W,Pair.add_C];omega
   · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,ite_eq_right ho0,prepend,reject,Pair.add_W,Pair.add_C];omega
 · by_cases hm1:mode=1
   · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,finishModel,hm2,hm1,ite_false,ite_true] at *
     by_cases ho1:odd=1
     · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,ite_eq_left ho1,prepend,Pair.add_W,Pair.add_C];omega
     · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,ite_eq_right ho1,prepend,reject,Pair.add_W,Pair.add_C];omega
   · by_cases hm0:mode=0
     · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,finishModel,hm2,hm1,hm0,ite_false,ite_true,mode0] at *
       by_cases ho0:odd=0
       · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,ite_eq_left ho0,prepend,Pair.add_W,Pair.add_C];omega
       · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,ite_eq_right ho0,prepend,Pair.add_W,Pair.add_C];omega
     · simp only [Nat.reduceEqDiff,Nat.reduceLT,ite_true,ite_false,finishModel,hm2,hm1,hm0,ite_false,prepend,reject,Pair.add_W,Pair.add_C];omega

theorem full_bill (H:Size):fullB H=⟨bill finishCap (W H),bill finishCap (C H)⟩:=by
 apply Pair.ext'
 · change 40+4*W H 1+3*W H 2+7*W H 3+W H 6=40*W H 0+4*W H 1+3*W H 2+7*W H 3+0*W H 4+0*W H 5+1*W H 6+0*W H 7
   have hw:W H 0=1:=rfl;rw [hw];omega
 · change 4*C H 1+3*C H 2+7*C H 3+C H 6=40*C H 0+4*C H 1+3*C H 2+7*C H 3+0*C H 4+0*C H 5+1*C H 6+0*C H 7
   have hc:C H 0=0:=rfl;rw [hc];omega
end LoomE4.FinishBound
