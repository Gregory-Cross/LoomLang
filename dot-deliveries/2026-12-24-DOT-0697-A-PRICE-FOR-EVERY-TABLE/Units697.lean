import Price693
import Row693
namespace Cover697
open LoomE4 Cover693
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def cap (H n:Nat):Pair:=⟨n*maxWork H,n*maxCons H⟩
def BC (H n:Nat)(env:List Value)(e:Expr)(v:Value):Prop:=
 ∃ p,Computes program env e v p ∧ p≤cap H n
def BA (H n:Nat)(env:List Value)(es:List Expr)(vs:List Value):Prop:=
 ∃ p,Obtains program env es vs p ∧ p≤cap H n
def BCall (H n f:Nat)(vs:List Value)(v:Value):Prop:=
 ∃ d e p,program.defs[f]?=some d ∧ d.body=.plain e ∧ Computes program vs e v p ∧ p≤cap H n

theorem cap1 (H:Nat):cap H 1=⟨maxWork H,maxCons H⟩:=by simp [cap]
theorem unit_mono {H n m:Nat}{p:Pair}(hn:n≤m)(hp:p≤cap H n):p≤cap H m:=by
 rw [Pair.le_def] at hp ⊢
 exact ⟨Nat.le_trans hp.1 (Nat.mul_le_mul_right _ hn),Nat.le_trans hp.2 (Nat.mul_le_mul_right _ hn)⟩
theorem unit_add {H n m:Nat}{p q:Pair}(hp:p≤cap H n)(hq:q≤cap H m):p+q≤cap H (n+m):=by
 rw [Pair.le_def] at hp hq ⊢
 simp only [Pair.add_W,Pair.add_C,cap,Nat.add_mul] at *
 omega
theorem bc_mono {H n m env e v}(hn:n≤m)(h:BC H n env e v):BC H m env e v:=by
 obtain ⟨p,hp,hc⟩:=h
 exact ⟨p,hp,unit_mono hn hc⟩
theorem ba_mono {H n m env es vs}(hn:n≤m)(h:BA H n env es vs):BA H m env es vs:=by
 obtain ⟨p,hp,hc⟩:=h
 exact ⟨p,hp,unit_mono hn hc⟩
theorem one_quote {H:Nat}: (⟨1,0⟩:Pair)≤cap H 1:=by
 rw [cap1,Pair.le_def]
 change 1≤maxWork H ∧ 0≤maxCons H
 unfold maxWork maxCons;omega
theorem bLoc {H env s i v}(h:env[i]?=some v):BC H 1 env (.loc s i) v:=
 ⟨_,computes_loc h,one_quote⟩
theorem bLit {H env s v}:BC H 1 env (.lit s v) v:=
 ⟨_,computes_lit,one_quote⟩
theorem bPrim {H n m env s o l r x y}
 (hl:BC H n env l x)(hr:BC H m env r y)
 (hq:(primEvent o x y).1.price≤cap H 1):
 BC H (n+m+1) env (.prim s o l r) (primEvent o x y).2:=by
 obtain ⟨p,hp,hpc⟩:=hl;obtain ⟨q,hq',hqc⟩:=hr
 exact ⟨_,computes_prim hp hq',unit_add (unit_add hpc hqc) hq⟩

theorem bAdd {H n m env s l r x y}
 (hl:BC H n env l (.nat x))(hr:BC H m env r (.nat y))(hx:bits x≤H)(hy:bits y≤H):
 BC H (n+m+1) env (.prim s .add l r) (.nat (x+y)):=by
 apply bPrim hl hr
 rw [cap1];exact add_cap hx hy
theorem bSub {H n m env s l r x y}
 (hl:BC H n env l (.nat x))(hr:BC H m env r (.nat y))(hx:bits x≤H)(hy:bits y≤H):
 BC H (n+m+1) env (.prim s .sub l r) (.nat (x-y)):=by
 apply bPrim hl hr
 rw [cap1];exact sub_cap hx hy
theorem bCmp {H n m env s l r x y}
 (hl:BC H n env l (.nat x))(hr:BC H m env r (.nat y))(hx:bits x≤H)(hy:bits y≤H):
 BC H (n+m+1) env (.prim s .compare l r) (orderOf x y):=by
 apply bPrim hl hr
 rw [cap1];exact cmp_cap hx hy
theorem bDiv {H n m env s l r x y}
 (hl:BC H n env l (.nat x))(hr:BC H m env r (.nat y))(hx:bits x≤H)(hy:bits y≤H):
 BC H (n+m+1) env (.prim s .divmod l r) (.tuple [.nat (x/y),.nat (x%y)]):=by
 apply bPrim hl hr
 rw [cap1];exact divmod_cap hx hy
theorem bGet {H n m env s l i vs j v}
 (hl:BC H n env l (.tuple vs))(hi:BC H m env i (.nat j))(hj:bits j≤H)(hv:vs[j]?=some v):
 BC H (n+m+1) env (.get s l i) v:=by
 obtain ⟨p,hp,hpc⟩:=hl;obtain ⟨q,hq,hqc⟩:=hi
 have hlt:j<vs.length:=(List.getElem?_eq_some_iff.mp hv).1
 have hcap:=get_cap (H:=H) hlt hj
 rw [getEvent,hv] at hcap
 refine ⟨_,computes_get_inside hp hq hv,unit_add (unit_add hpc hqc) ?_⟩
 rw [cap1];exact hcap
theorem bLen {H n env s t vs}
 (h:BC H n env t (.tuple vs))(hw:bits vs.length≤H):
 BC H (n+1) env (.len s t) (.nat vs.length):=by
 obtain ⟨p,hp,hpc⟩:=h
 refine ⟨_,computes_len hp,unit_add hpc ?_⟩
 rw [cap1];exact len_cap hw
theorem bRem {H n m env f s l r x y}
 (hl:BC H n env l (.nat x))(hr:BC H m env r (.nat y))(hx:bits x≤H)(hy:bits y≤H)(h1:1≤H):
 BC H (n+m+3) env (rem f s l r) (.nat (x%y)):=by
 have hd:=bDiv (s:=at_ f (s++"div")) hl hr hx hy
 have hg:=bGet (s:=at_ f (s++"get")) hd (bLit (s:=at_ f (s++"one")) (v:=.nat 1)) (show bits 1≤H from h1) rfl
 exact hg

theorem bNil {H env}:BA H 0 env [] []:=by
 exact ⟨_,obtains_nil,by rw [Pair.le_def];simp [cap]⟩
theorem bCons {H n m env e es v vs}
 (h:BC H n env e v)(hs:BA H m env es vs):
 BA H (n+m) env (e::es) (v::vs):=by
 obtain ⟨p,hp,hpc⟩:=h;obtain ⟨q,hq,hqc⟩:=hs
 exact ⟨_,obtains_cons hp hq,unit_add hpc hqc⟩
theorem body_call {H n f vs v e d}(h:BC H n vs e v)
 (hd:program.defs[f]?=some d)(hb:d.body=.plain e):
 BCall H n f vs v:=by
 obtain ⟨p,hp,hc⟩:=h
 exact ⟨d,e,p,hd,hb,hp,hc⟩
theorem bCall {H n m env s f es vs v}
 (ha:BA H n env es vs)(hb:BCall H m f vs v):
 BC H (n+1+m) env (.call s f es) v:=by
 obtain ⟨p,hp,hpc⟩:=ha
 obtain ⟨d,e,q,hd,he,hq,hqc⟩:=hb
 exact ⟨_,computes_call hp hd he hq,unit_add (unit_add hpc one_quote) hqc⟩

theorem bGateYes {H n m env f s c j subject succeed fail w v}
 (ha:BC H n env subject (.case c j w))(hb:BC H m (w::env) succeed v):
 BC H (n+m) env (gate f s c j subject succeed fail) v:=by
 obtain ⟨p,hp,hpc⟩:=ha;obtain ⟨q,hq,hqc⟩:=hb
 exact ⟨_,computes_caseOf hp (by simp [analyse,findArm]) hq,unit_add hpc hqc⟩
theorem bGateNo {H n m env f s c j j' subject succeed fail w v}
 (hne:j'≠j)(ha:BC H n env subject (.case c j' w))(hb:BC H m env fail v):
 BC H (n+m) env (gate f s c j subject succeed fail) v:=by
 obtain ⟨p,hp,hpc⟩:=ha;obtain ⟨q,hq,hqc⟩:=hb
 exact ⟨_,computes_caseOf hp (by simp [analyse,findArm,Ne.symm hne]) hq,unit_add hpc hqc⟩

theorem bitsSum {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):bits (x+y)≤B+1:=by
 have hex (z:Nat):z<2^bits z:=by unfold bits;split <;> first | subst z;decide | exact Nat.lt_log2_self
 have h1:x<2^B:=Nat.lt_of_lt_of_le (hex x) (Nat.pow_le_pow_right (by decide) hx)
 have h2:y<2^B:=Nat.lt_of_lt_of_le (hex y) (Nat.pow_le_pow_right (by decide) hy)
 have hsum:x+y<2^(B+1):=by rw [Nat.pow_succ];omega
 unfold bits
 split
 · omega
 · rename_i hn
   have hlog:= (Nat.le_log2 hn).mp (Nat.le_refl _)
   have hlt:=Nat.lt_of_le_of_lt hlog hsum
   have he:= (Nat.pow_lt_pow_iff_right (a:=2) (by decide)).mp hlt
   omega

def modCount (k:Nat):Nat:=16*(k+1)
def rowCount (K:Nat):Nat:=57+32*(K+1)
def allCount (K k:Nat):Nat:=4+(36+rowCount K)*k
def hasCount (k:Nat):Nat:=4+28*k
def coverCount (L M:Nat):Nat:=4+(15+hasCount L)*M
def mainCount (K L M:Nat):Nat:=33+allCount K L+coverCount L M
#print axioms bGateYes
#print axioms bCall
#print axioms bitsSum
end Cover697
