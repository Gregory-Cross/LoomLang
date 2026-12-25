import Centered689
namespace LoomE4.Poly682.Appearance689
open LoomE4.Poly682.Final
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def addI : List Int→List Int→List Int
 | [],ys=>ys
 | x::xs,[]=>x::xs
 | x::xs,y::ys=>(x+y)::addI xs ys
def scaleI (c:Int)(xs:List Int):List Int:=xs.map (fun x=>c*x)
def mulI : List Int→List Int→List Int
 | [],_=>[]
 | x::xs,ys=>addI (scaleI x ys) (0::mulI xs ys)

theorem eval_add (B:Int)(xs ys:List Int):evalI B (addI xs ys)=evalI B xs+evalI B ys:=by
 induction xs generalizing ys with
 | nil=>simp [addI,evalI]
 | cons x xs ih=>
   cases ys with
   | nil=>simp [addI,evalI]
   | cons y ys=>simp [addI,evalI,ih,Int.mul_add];omega

theorem eval_scale (B c:Int)(xs:List Int):evalI B (scaleI c xs)=c*evalI B xs:=by
 induction xs with
 | nil=>simp [scaleI,evalI]
 | cons x xs ih=>
   change evalI B (c*x::scaleI c xs)=c*evalI B (x::xs)
   simp only [evalI,ih,Int.mul_add]
   rw [Int.mul_left_comm B c]

theorem eval_mul (B:Int)(xs ys:List Int):evalI B (mulI xs ys)=evalI B xs*evalI B ys:=by
 induction xs with
 | nil=>simp [mulI,evalI]
 | cons x xs ih=>simp [mulI,eval_add,eval_scale,evalI,ih,Int.add_mul,Int.mul_assoc]

theorem coeff_add (xs ys:List Int)(i:Nat):coeff (addI xs ys) i=coeff xs i+coeff ys i:=by
 induction xs generalizing ys i with
 | nil=>simp [addI,coeff]
 | cons x xs ih=>
   cases ys with
   | nil=>simp [addI,coeff]
   | cons y ys=>
     cases i with
     | zero=>rfl
     | succ i=>exact ih ys i

theorem coeff_scale (c:Int)(xs:List Int)(i:Nat):coeff (scaleI c xs) i=c*coeff xs i:=by
 simp only [coeff,scaleI,List.getElem?_map]
 cases xs[i]? <;> simp

theorem conv_cons_zero (x:Int)(xs ys:List Int):convCoeff (x::xs) ys 0=x*coeff ys 0:=by
 simp [convCoeff,coeff]

theorem conv_cons_succ (x:Int)(xs ys:List Int)(i:Nat):
    convCoeff (x::xs) ys (i+1)=x*coeff ys (i+1)+convCoeff xs ys i:=by
 unfold convCoeff
 rw [List.range_succ_eq_map]
 simp only [List.map_cons,List.sum_cons,List.map_map,Function.comp_apply,coeff,List.getElem?_cons_zero,
   List.getElem?_cons_succ,Nat.sub_zero,Nat.succ_sub_succ_eq_sub]
 congr 1
 apply congrArg List.sum
 apply List.map_congr_left
 intro j hj
 simp [Function.comp_apply]

theorem coeff_mul (xs ys:List Int)(i:Nat):coeff (mulI xs ys) i=convCoeff xs ys i:=by
 induction xs generalizing i with
 | nil=>
   simp [mulI,convCoeff,coeff]
   generalize List.range (i+1) = zs
   induction zs with
   | nil=>rfl
   | cons a as ih=>simpa only [List.map_cons,List.sum_cons,Int.zero_add] using ih
 | cons x xs ih=>
   rw [mulI,coeff_add,coeff_scale]
   cases i with
   | zero=>simp [coeff,conv_cons_zero]
   | succ i=>rw [conv_cons_succ]
             change x*coeff ys (i+1)+coeff (mulI xs ys) i=_
             rw [ih]

theorem coeff_eval_eq (B:Int)(xs ys:List Int)(h:∀ i,coeff xs i=coeff ys i):
    evalI B xs=evalI B ys:=by
 induction xs generalizing ys with
 | nil=>
   induction ys with
   | nil=>rfl
   | cons y ys ih=>
     have hy: y=0:=by simpa [coeff] using (h 0).symm
     have ht:∀ i,coeff [] i=coeff ys i:=by intro i; simpa [coeff] using h (i+1)
     simp [evalI,hy,←ih ht]
 | cons x xs ih=>
   cases ys with
   | nil=>
     have hx:x=0:=by simpa [coeff] using h 0
     have ht:∀ i,coeff xs i=coeff [] i:=by intro i; simpa [coeff] using h (i+1)
     simp [evalI,hx,ih [] ht]
   | cons y ys=>
     have hxy:x=y:=by simpa [coeff] using h 0
     have ht:∀ i,coeff xs i=coeff ys i:=by intro i; simpa [coeff] using h (i+1)
     simp [evalI,hxy,ih ys ht]

/-- Evaluating a genuine coefficientwise product gives multiplication; no converse. -/
theorem factors_eval (B:Int)(f q r:List Int)(h:Factors f q r):
    evalI B f=evalI B q*evalI B r:=by
 rw [←eval_mul]
 apply coeff_eval_eq
 intro i
 rw [coeff_mul,h.2.2]

theorem factors_comm (f q r:List Int)(h:Factors f q r):Factors f r q := by
 refine ⟨h.2.1,h.1,?_⟩
 intro i
 -- Reversing the finite prefix 0..i swaps j and i-j.
 unfold convCoeff
 rw [← List.sum_reverse]
 have hr : (List.range (i+1)).reverse=(List.range (i+1)).map (fun j=>i-j) := by
   apply List.ext_getElem
   · simp
   · intro n h1 h2
     simp [List.getElem_reverse,List.getElem_range]
 rw [←List.map_reverse,hr,List.map_map]
 have he : ∀ j∈List.range (i+1), coeff r (i-j)*coeff q (i-(i-j))=coeff q j*coeff r (i-j):=by
   intro j hj
   have hj':j≤i:=by have := List.mem_range.mp hj; omega
   rw [show i-(i-j)=j by omega,Int.mul_comm]
 change (List.map (fun j=>coeff r (i-j)*coeff q (i-(i-j))) (List.range (i+1))).sum = coeff f i
 rw [List.map_congr_left he]
 exact h.2.2 i

#print axioms eval_mul
#print axioms coeff_mul
#print axioms coeff_eval_eq
#print axioms factors_eval
#print axioms factors_comm
end LoomE4.Poly682.Appearance689
