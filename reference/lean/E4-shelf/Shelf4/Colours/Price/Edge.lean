import Shelf4.Colours.Price.Rows
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
theorem edge_bound (n:Nat)(rs:List Nat)(hL:rs.length=n)(hR:∀r∈rs,r<2^n)(i j:Nat)(hi:i<n)(hj:j<n):
 Bound program (.transfer 2 [graphVal rs,.nat i,.nat j]) (.nat (if bit rs i j then 1 else 0)) (edgeBill n) := by
 have hi':i<rs.length:=by omega
 have hr:=hR (rs.getD i 0) ((mem_iff_getD rs _).2 ⟨i,hi',rfl⟩)
 have hg:(getEvent (graphVal rs) (.nat i)).2=.nat (rs.getD i 0):=row_get rs i hi'
 have hb:=edge_bit rs i j hi'
 unfold edgeVal at hb
 rw [hg] at hb
 have he:∃ a,rawEval n (oracle n) [graphVal rs,.nat i,.nat j] body_edge=some a ∧
    a.v=.nat (if bit rs i j then 1 else 0) ∧ a.p≤edgeBill n ∧ Checks program a.asks := by
   simp [body_edge,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map,List.getElem?_cons_zero,List.getElem?_cons_succ,
     fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,hg]
   have hw:bits (rs[i]?.getD 0)≤max 1 n:=row_width n _ (by simpa [List.getD_eq_getElem?_getD] using hr)
   have hget:(getEvent (graphVal rs) (.nat i)).1.price ≤ nKTariffs n .get := by
     have hidx:i<(rs.map Value.nat).length:=by simpa using hi'
     have hb:=get_inside_bound (xs:=rs.map Value.nat) (i:=i) (l:=bits (max 5 n)) (small_bits n i (by omega)) hidx
     exact ⟨hb.1,by simp [graphVal,Quote.price,nKTariffs,hb.2]⟩
   refine ⟨?_,?_,?_⟩
   · simp [bit,Nat.testBit,List.getD_eq_getElem?_getD]; split <;> omega
   · simp [edgeBill,unit,U,G,H,D,sc,Pair.le_def]
     omega
   · simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
     have hshift:bits (rs[i]?.getD 0 >>> j)≤max 1 n:=Nat.le_trans (bits_mono (by rw [Nat.shiftRight_eq_div_pow]; exact Nat.div_le_self _ _)) hw
     repeat' first
       | exact hget
       | exact ple_refl _
       | exact True.intro
       | (apply shr_bound;exact hw;apply small_bits;omega)
       | (apply and_one_bound;exact hshift)
       | apply And.intro
 obtain ⟨a,ha,hv,hp,hc⟩:=he
 have h:=raw_sound ha hc
 rw [hv] at h
 exact bodyBound rfl rfl (h.weaken hp)
end LoomE4.ColourBound639
