import Shelf4.Colours.Price.PlainCE
import Shelf4.Colours.Price.ColourBound
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
theorem bodyBound {f d e env v p}(hd:program.defs[f]?=some d)(hb:d.body=.plain e)
 (h:Bound program (.eval env e) v p):Bound program (.transfer f env) v p := by
 obtain ⟨q,hq,hb'⟩:=h;exact ⟨q,.plain hd hb hq,hb'⟩
theorem rows_zero (n N:Nat)(g:Value):Bound program (.transfer 3 [g,.nat N,.nat 0]) (.nat 1) (rowsBill n 0) := by
 obtain ⟨a,ha,hv,hp,hc⟩:=zero_rows_eval n N g
 have hh:=readSound ha hc
 rw [hv,hp] at hh
 exact bodyBound rfl rfl (hh.weaken (by simp [rowsBill,sc];exact ple_refl _))
theorem small_bits (n x:Nat)(h:x≤max 5 n):bits x≤bits (max 5 n):=bits_mono h
theorem row_width (n r:Nat)(h:r<2^n):bits r≤max 1 n := by
 apply (lt_two_pow_iff_bits_le (by omega)).1
 exact Nat.lt_of_lt_of_le h (Nat.pow_le_pow_right (by decide) (by omega))
theorem row_shift_zero (n r:Nat)(h:r<2^n):r>>>n=0 := by
 rw [Nat.shiftRight_eq_div_pow]
 exact (Nat.div_eq_zero_iff).2 (Or.inr h)
theorem eqOut_cmp (a b:Nat):eqOut (primEvent .compare (.nat a) (.nat b)).2=flag626 (eq626 (.nat a) (.nat b)) := by
 by_cases h:a<b
 · simp [eqOut,primEvent,orderOf,order,Value.empty,eq626,flag626,h,show a≠b by omega]
 · by_cases he:a=b <;> simp [eqOut,primEvent,orderOf,order,Value.empty,eq626,flag626,h,he]
theorem ltOut_cmp (a b:Nat):ltOut (primEvent .compare (.nat a) (.nat b)).2=flag626 (lt626 (.nat a) (.nat b)) := by
 by_cases h:a<b
 · simp [ltOut,primEvent,orderOf,order,Value.empty,lt626,flag626,h]
 · by_cases he:a=b <;> simp [ltOut,primEvent,orderOf,order,Value.empty,lt626,flag626,h,he]
theorem row_step_data (n:Nat)(rs:List Nat)(hL:rs.length=n)(hR:∀r∈rs,r<2^n)(i:Nat)(hi:i<n)
 (hq:rowsCode (graphVal rs) n i=1)
 (ih:Bound program (.transfer 3 [graphVal rs,.nat n,.nat i]) (.nat 1) (rowsBill n i)):
 ∃ a,rawEval n (oracle n) [graphVal rs,.nat n,.nat (i+1)] body_rows=some a ∧ a.v=.nat 1 ∧
 a.p≤rowsBill n (i+1) ∧ Checks program a.asks := by
 have hi':i<rs.length:=by omega
 have hr:=hR (rs.getD i 0) ((mem_iff_getD rs _).2 ⟨i,hi',rfl⟩)
 have hg:(getEvent (graphVal rs) (.nat i)).2=.nat (rs.getD i 0):=row_get rs i hi'
 have hz:=row_shift_zero n (rs.getD i 0) hr
 simp only [body_rows,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Option.map_some,Option.some.injEq,fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,
   oracle,eqOut,primEvent,orderOf,order,Value.empty,eq626,flag626,Nat.not_lt_zero,Nat.succ_ne_zero,ite_true,ite_false,decide_true,decide_false,Nat.succ_sub_one,hg,hz,hq]
 simp [hg,hz,hq,eqOut,primEvent,orderOf,order,Value.empty,eq626,flag626,Op.event,Op.priced,oracle,bid,Out.seq,argsCons,argsNil,emitOp,emit,callEmit,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map]
 constructor
 · simp [rowsBill,rowSeg,base,unit,U,G,X,Y,S,H,sc,Pair.le_def,Nat.succ_mul]
   omega
 · simp only [checks_cons, checks_nil, Ask.ok, quotePrice_ext]
   have hw:bits (rs[i]?.getD 0)≤max 1 n:=row_width n _ (by simpa [List.getD_eq_getElem?_getD] using hr)
   have hget:(getEvent (graphVal rs) (.nat i)).1.price ≤ nKTariffs n .get := by
     have hidx:i<(rs.map Value.nat).length:=by simpa using hi'
     have hb:=get_inside_bound (xs:=rs.map Value.nat) (i:=i) (l:=bits (max 5 n)) (small_bits n i (by omega)) hidx
     exact ⟨hb.1,by simp [graphVal,Quote.price,nKTariffs,hb.2]⟩
   repeat' first
     | exact ih
     | exact eqOut_ok (.case order 1 .empty)
     | exact ple_refl _
     | exact True.intro
     | (apply cmp_bound <;> first | exact hw | (apply small_bits; omega))
     | (apply sub_bound <;> apply small_bits <;> omega)
     | (apply shr_bound;exact hw;apply small_bits;omega)
     | exact hget
     | apply And.intro
theorem rows_bound (n:Nat)(rs:List Nat)(hL:rs.length=n)(hR:∀r∈rs,r<2^n)(i:Nat)(hi:i≤n):
 Bound program (.transfer 3 [graphVal rs,.nat n,.nat i]) (.nat 1) (rowsBill n i) := by
 induction i with
 | zero=>exact rows_zero n n (graphVal rs)
 | succ i ih=>
   have hq:rowsCode (graphVal rs) n i=1:=by
     apply (rows_good _ _ _).2
     intro j hj
     have hj':j<rs.length:=by omega
     exact ⟨rs.getD j 0,row_get rs j hj',hR _ ((mem_iff_getD rs _).2 ⟨j,hj',rfl⟩)⟩
   obtain ⟨a,ha,hv,hp,hc⟩:=row_step_data n rs hL hR i (by omega) hq (ih (by omega))
   have hb:=raw_sound ha hc
   rw [hv] at hb
   exact bodyBound rfl rfl (hb.weaken hp)
end LoomE4.ColourBound639
