import Lean
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat
namespace SOS662
set_option maxHeartbeats 10000000
abbrev Exp := List Nat
abbrev NP := Nat × Nat
abbrev Term := Exp × NP
abbrev Poly := List Term
abbrev Squares := List (Nat × Poly)
def zeroP : NP := (0,0)
def plusP (x y:NP):NP := (x.1+y.1,x.2+y.2)
def timesP (x y:NP):NP := (x.1*y.1+x.2*y.2,x.1*y.2+x.2*y.1)
def scaleP (w:Nat)(x:NP):NP := (w*x.1,w*x.2)
def valP (x:NP):Int := (x.1:Int)-(x.2:Int)
def sameP (a b:NP):Prop:=a.1+b.2=a.2+b.1
@[simp] theorem valZero:valP zeroP=0:=rfl
@[simp] theorem valPlus (x y:NP):valP (plusP x y)=valP x+valP y:=by
 simp [valP,plusP,Int.natCast_add];omega
@[simp] theorem valTimes (x y:NP):valP (timesP x y)=valP x*valP y:=by
 simp [valP,timesP,Int.natCast_add,Int.natCast_mul];grind
@[simp] theorem valScale (w:Nat)(x:NP):valP (scaleP w x)=(w:Int)*valP x:=by
 simp [valP,scaleP,Int.natCast_mul];grind
theorem sameP_val {a b:NP}(h:sameP a b):valP a=valP b:=by
 unfold sameP at h;unfold valP;omega

def expAdd : Exp→Exp→Exp
 | a::as,b::bs => (a+b)::expAdd as bs
 | _,_=>[]
def productTerm (a b:Term):Term := (expAdd a.1 b.1,timesP a.2 b.2)
def sq (q:Poly):Poly:=q.flatMap fun a=>q.map (productTerm a)
def expand (w:Squares):Poly:=w.flatMap fun (a,q)=>(sq q).map fun t=>(t.1,scaleP a t.2)

def coeffI (p:Poly)(e:Exp):Int:=match p with
 | []=>0
 | a::ps=>(if a.1=e then valP a.2 else 0)+coeffI ps e
def coeffFirst (p:Poly)(e:Exp):NP:=match p with
 | []=>zeroP
 | a::ps=>if a.1=e then a.2 else coeffFirst ps e

def allShape (n:Nat)(p:Poly):Prop:=∀ t∈p,t.1.length=n
def covers (p:Poly)(K:List Exp):Prop:=∀ t∈p,t.1∈K
def weightsShape (n:Nat)(W:Squares):Prop:=∀ r∈W,allShape n r.2
def pairCover (W:Squares)(K:List Exp):Prop:=∀ r∈W,∀ a∈r.2,∀ b∈r.2,expAdd a.1 b.1∈K

theorem coeff_absent (p:Poly)(e:Exp)(h:e∉p.map Prod.fst):coeffI p e=0:=by
 induction p with
 | nil=>rfl
 | cons t ps ih=>
   have hne:t.1≠e:=fun he=>h (by simp [he])
   have ht:e∉ps.map Prod.fst:=fun hh=>h (by simp [hh])
   simp [coeffI,hne,ih ht]
theorem coeffFirst_val (p:Poly)(e:Exp)(h:(p.map Prod.fst).Nodup):valP (coeffFirst p e)=coeffI p e:=by
 induction p with
 | nil=>rfl
 | cons t ps ih=>
   simp only [List.map_cons,List.nodup_cons] at h
   by_cases he:t.1=e
   · have habs:e∉ps.map Prod.fst:=by simpa [he] using h.1
     simp [coeffFirst,coeffI,he,coeff_absent ps e habs]
   · simp [coeffFirst,coeffI,he,ih h.2]

theorem expand_covers {W:Squares}{K:List Exp}(h:pairCover W K):covers (expand W) K:=by
 intro t ht
 simp only [expand,List.mem_flatMap,List.mem_map] at ht
 obtain ⟨r,hr,u,hu,rfl⟩:=ht
 simp only [sq,List.mem_flatMap,List.mem_map] at hu
 obtain ⟨a,ha,b,hb,rfl⟩:=hu
 exact h r hr a ha b hb

def mono (xs:List Rat)(e:Exp):Rat:=match xs,e with
 | x::ys,k::ks=>x^k*mono ys ks
 | _,_=>1
def eval (xs:List Rat)(p:Poly):Rat:=match p with
 | []=>0
 | t::ps=>(valP t.2:Rat)*mono xs t.1+eval xs ps
def evalK (xs:List Rat)(p:Poly)(K:List Exp):Rat:=match K with
 | []=>0
 | e::ks=>(coeffI p e:Rat)*mono xs e+evalK xs p ks

theorem pow_add_nat (x:Rat)(a b:Nat):x^(a+b)=x^a*x^b:=by
 induction b with
 | zero=>simp
 | succ b ih=>rw [Nat.add_succ,Rat.pow_succ,ih,Rat.pow_succ,Rat.mul_assoc]
theorem mono_add (xs:List Rat)(a b:Exp)(h:a.length=b.length):mono xs (expAdd a b)=mono xs a*mono xs b:=by
 induction xs generalizing a b with
 | nil=>simp [mono]
 | cons x xs ih=>
   cases a with
   | nil=>cases b <;> simp_all [expAdd,mono]
   | cons a as=>
     cases b with
     | nil=>simp at h
     | cons b bs=>
       have hl:as.length=bs.length:=by simpa using h
       simp only [mono,expAdd,pow_add_nat,ih as bs hl]
       grind

theorem evalK_nil (xs:List Rat)(K:List Exp):evalK xs [] K=0:=by
 induction K <;> simp_all [evalK,coeffI,Rat.add_zero]
theorem evalK_cons_absent (xs:List Rat)(p:Poly)(K:List Exp)(t:Term)(h:t.1∉K):evalK xs (t::p) K=evalK xs p K:=by
 induction K with
 | nil=>rfl
 | cons e ks ih=>
   have hn:t.1≠e:=fun he=>h (by simp [he])
   have ht:t.1∉ks:=fun hh=>h (by simp [hh])
   simp [evalK,coeffI,hn,ih ht]
theorem evalK_cons (xs:List Rat)(p:Poly)(K:List Exp)(t:Term)(hn:K.Nodup)(ht:t.1∈K):
 evalK xs (t::p) K=(valP t.2:Rat)*mono xs t.1+evalK xs p K:=by
 induction K with
 | nil=>simp at ht
 | cons e ks ih=>
   simp only [List.nodup_cons] at hn
   by_cases he:t.1=e
   · have habs:t.1∉ks:=by simpa [he] using hn.1
     simp only [evalK,coeffI,he,ite_true,Rat.intCast_add,evalK_cons_absent xs p ks t habs]
     grind
   · have hh:t.1∈ks:=by simpa [List.mem_cons,he] using ht
     simp only [evalK,coeffI,he,ite_false,Int.zero_add,ih hn.2 hh]
     grind
theorem eval_by_coeff (xs:List Rat)(p:Poly)(K:List Exp)(hn:K.Nodup)(hc:covers p K):eval xs p=evalK xs p K:=by
 induction p with
 | nil=>simp [eval,evalK_nil]
 | cons t ps ih=>
   have htc:t.1∈K:=hc t (by simp)
   have hps:covers ps K:=fun q hq=>hc q (by simp [hq])
   rw [eval,ih hps,evalK_cons xs ps K t hn htc]
theorem evalK_eq (xs:List Rat)(p q:Poly)(K:List Exp)(h:∀ e∈K,coeffI p e=coeffI q e):evalK xs p K=evalK xs q K:=by
 induction K with
 | nil=>rfl
 | cons e ks ih=>
   have he:=h e (by simp)
   have hh:∀ k∈ks,coeffI p k=coeffI q k:=fun k hk=>h k (by simp [hk])
   simp [evalK,he,ih hh]
theorem eval_append (xs:List Rat)(p q:Poly):eval xs (p++q)=eval xs p+eval xs q:=by
 induction p with
 | nil=>simp [eval,Rat.zero_add]
 | cons t ps ih=>simp only [List.cons_append,eval,ih];grind
theorem eval_map_product (xs:List Rat)(a:Term)(q:Poly)(n:Nat)(ha:a.1.length=n)(hq:allShape n q):
 eval xs (q.map (productTerm a))=((valP a.2:Rat)*mono xs a.1)*eval xs q:=by
 induction q with
 | nil=>simp [eval,Rat.zero_add]
 | cons t ps ih=>
   have ht:=hq t (by simp)
   have hh:allShape n ps:=fun u hu=>hq u (by simp [hu])
   have hm:=mono_add xs a.1 t.1 (ha.trans ht.symm)
   simp only [List.map_cons,eval,productTerm,valTimes,Rat.intCast_mul,hm,ih hh]
   grind
theorem eval_square_general (xs:List Rat)(p q:Poly)(n:Nat)(hp:allShape n p)(hq:allShape n q):
 eval xs (p.flatMap fun a=>q.map (productTerm a))=eval xs p*eval xs q:=by
 induction p with
 | nil=>simp [eval,Rat.zero_add]
 | cons t ps ih=>
   have ht:=hp t (by simp)
   have hh:allShape n ps:=fun u hu=>hp u (by simp [hu])
   simp only [List.flatMap_cons,eval_append,eval_map_product xs t q n ht hq,ih hh,eval]
   grind
theorem eval_sq (xs:List Rat)(q:Poly)(n:Nat)(hq:allShape n q):eval xs (sq q)=eval xs q*eval xs q:=eval_square_general xs q q n hq hq
theorem eval_scale (xs:List Rat)(p:Poly)(w:Nat):eval xs (p.map fun t=>(t.1,scaleP w t.2))=(w:Rat)*eval xs p:=by
 induction p with
 | nil=>simp [eval,Rat.zero_add]
 | cons t ps ih=>
   simp only [List.map_cons,eval,valScale,Rat.intCast_mul,Rat.intCast_natCast,ih]
   grind
theorem square_nonneg (x:Rat):0≤x*x:=by
 rcases Rat.le_total (a:=0) (b:=x) with h|h
 · exact Rat.mul_nonneg h h
 · have hneg:0≤-x:=by grind
   have hc:=Rat.mul_nonneg hneg hneg
   simpa [Rat.neg_mul,Rat.mul_neg] using hc
theorem eval_expansion_nonneg (xs:List Rat)(W:Squares)(n:Nat)(h:weightsShape n W):0≤eval xs (expand W):=by
 induction W with
 | nil=>rfl
 | cons r rs ih=>
   have hr:=h r (by simp)
   have hh:weightsShape n rs:=fun u hu=>h u (by simp [hu])
   simp only [expand,List.flatMap_cons,eval_append,eval_scale,eval_sq xs r.2 n hr]
   exact Rat.add_nonneg (Rat.mul_nonneg Rat.natCast_nonneg (square_nonneg _)) (ih hh)

/-- This pure rational theorem needs actual source bridge as a separate obligation. -/
theorem nonnegative (n D:Nat)(P:Poly)(W:Squares)(K:List Exp)(hD:0<D)
 (hshape:weightsShape n W)(hK:K.Nodup)(hp:covers P K)(hw:pairCover W K)
 (he:∀ e∈K,coeffI P e=coeffI (expand W) e):∀ xs:List Rat,0≤eval xs P/(D:Rat):=by
 intro xs
 have hEq:eval xs P=eval xs (expand W):=by
   rw [eval_by_coeff xs P K hK hp,eval_by_coeff xs (expand W) K hK (expand_covers hw)]
   exact evalK_eq xs P (expand W) K he
 rw [hEq,Rat.div_def]
 have hdpos:0<(D:Rat):=by exact_mod_cast hD
 exact Rat.mul_nonneg (eval_expansion_nonneg xs W n hshape) (Rat.le_of_lt (Rat.inv_pos.mpr hdpos))
#print axioms nonnegative
#print axioms coeffFirst_val
#print axioms eval_sq
end SOS662
