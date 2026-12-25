import Group689
namespace Poly689
open Poly685
def padd (a b:Poly):Poly:=fun i=>a i+b i
def pneg (a:Poly):Poly:=fun i=>-a i
def psub (a b:Poly):Poly:=fun i=>a i-b i
def pscale (k:Int)(a:Poly):Poly:=fun i=>k*a i
def tail (a:Poly):Poly:=fun i=>a (i+1)
def zeroPoly:Poly:=fun _=>0

theorem prod_zero_coef (a b:Poly):prodCoeff a b 0=a 0*b 0:=by simp [prodCoeff,List.range_succ_eq_map]
theorem prod_succ (a b:Poly)(n:Nat):
 prodCoeff a b (n+1)=a 0*b (n+1)+prodCoeff (tail a) b n:=by
 unfold prodCoeff
 rw [List.range_succ_eq_map]
 simp only [List.map_cons,List.sum_cons,List.map_map,Function.comp_def,tail]
 congr 2
 apply List.map_congr_left
 intro i hi
 have h:(n+1)-(i+1)=n-i:=by omega
 simp [h]
theorem prod_add_left (a b c:Poly):prodCoeff (padd a b) c=padd (prodCoeff a c) (prodCoeff b c):=by
 funext i
 simp [prodCoeff,padd,Int.add_mul,sum_map_add]
theorem prod_add_right (a b c:Poly):prodCoeff a (padd b c)=padd (prodCoeff a b) (prodCoeff a c):=by
 funext i
 simp [prodCoeff,padd,Int.mul_add,sum_map_add]
theorem prod_scale_left (k:Int)(a b:Poly):prodCoeff (pscale k a) b=pscale k (prodCoeff a b):=by
 funext i
 simp [prodCoeff,pscale,Int.mul_assoc,sum_map_scale]
theorem prod_scale_right (k:Int)(a b:Poly):prodCoeff a (pscale k b)=pscale k (prodCoeff a b):=by
 funext i
 have h (j:Nat):a j*(k*b (i-j))=k*(a j*b (i-j)):=by grind
 simp [prodCoeff,pscale,h,sum_map_scale]
theorem prod_assoc (a b c:Poly):prodCoeff (prodCoeff a b) c=prodCoeff a (prodCoeff b c):=by
 funext n
 induction n generalizing a b c with
 | zero=>simp [prod_zero_coef,Int.mul_assoc]
 | succ n ih=>
   rw [prod_succ,prod_succ,prod_succ b c n,prod_zero_coef]
   have ht:tail (prodCoeff a b)=padd (pscale (a 0) (tail b)) (prodCoeff (tail a) b):=by
     funext i
     exact prod_succ a b i
   rw [ht,prod_add_left,prod_scale_left]
   simp only [padd,pscale,ih]
   grind

theorem prod_comm (a b:Poly):prodCoeff a b=prodCoeff b a:=by
 funext n
 -- reverse finite range; reverse range is mapped subtraction from n.
 have hr : (List.range (n+1)).reverse = (List.range (n+1)).map (fun i=>n-i) := by
   apply List.ext_getElem
   · simp
   · intro i hi hj
     simp [List.getElem_reverse,List.getElem_map,List.getElem_range]
 have hs:((List.range (n+1)).map (fun i=>a i*b (n-i))).sum =
   (((List.range (n+1)).reverse).map (fun i=>a i*b (n-i))).sum:=by
   rw [List.map_reverse,List.sum_reverse_int]
 rw [prodCoeff,prodCoeff,hs,hr,List.map_map]
 congr 1
 apply List.map_congr_left
 intro i hi
 have hni:=List.mem_range.mp hi
 simp only [Function.comp_apply]
 rw [show n-(n-i)=i by omega,Int.mul_comm]

theorem prod_one_left (a:Poly):prodCoeff onePoly a=a:=by
 funext n
 unfold prodCoeff
 rw [sum_single _ _ 0 List.nodup_range (List.mem_range.mpr (by omega))]
 · simp [onePoly]
 · intro i hi hne;simp [onePoly,hne]
theorem prod_one_right (a:Poly):prodCoeff a onePoly=a:=by rw [prod_comm,prod_one_left]

theorem prod_sub_left (a b c:Poly):prodCoeff (psub a b) c=psub (prodCoeff a c) (prodCoeff b c):=by
 funext i
 let xs:=List.range (i+1)
 let f:=fun j=>a j*c (i-j)
 let g:=fun j=>b j*c (i-j)
 have hsum:(xs.map (fun j=>f j-g j)).sum=(xs.map f).sum-(xs.map g).sum:=by
   induction xs with
   | nil=>simp
   | cons j xs ih=>simp [ih];omega
 simpa [prodCoeff,psub,Int.sub_mul,f,g,xs] using hsum

theorem prod_sub_right (a b c:Poly):prodCoeff a (psub b c)=psub (prodCoeff a b) (prodCoeff a c):=by
 rw [prod_comm a _,prod_sub_left,prod_comm b a,prod_comm c a]

theorem cong_add {p:Int}{a b A B:Poly}(ha:Cong p a A)(hb:Cong p b B):
 Cong p (padd a b) (padd A B):=by
 intro i
 have h:=Int.dvd_add (ha i) (hb i)
 have he:(a i-A i)+(b i-B i)=padd a b i-padd A B i:=by simp [padd];omega
 exact he ▸ h
theorem cong_sub {p:Int}{a b A B:Poly}(ha:Cong p a A)(hb:Cong p b B):
 Cong p (psub a b) (psub A B):=by
 intro i
 have h:=Int.dvd_sub (ha i) (hb i)
 have he:(a i-A i)-(b i-B i)=psub a b i-psub A B i:=by simp [psub];omega
 exact he ▸ h
theorem prod_zero_left (a:Poly):prodCoeff zeroPoly a=zeroPoly:=by
 funext i
 apply sum_zero_of_all
 intro j hj;simp [zeroPoly]
theorem prod_zero_right (a:Poly):prodCoeff a zeroPoly=zeroPoly:=by rw [prod_comm,prod_zero_left]
theorem add_sub_cancel (a b:Poly):psub (padd a b) a=b:=by funext i;simp [padd,psub];omega
theorem sub_zero (a:Poly):psub a zeroPoly=a:=by funext i;simp [psub,zeroPoly]
theorem add_zero (a:Poly):padd a zeroPoly=a:=by funext i;simp [padd,zeroPoly]
theorem zero_sub (a:Poly):psub zeroPoly a=pneg a:=by funext i;simp [psub,zeroPoly,pneg]
theorem add_comm (a b:Poly):padd a b=padd b a:=by funext i;simp [padd,Int.add_comm]
theorem lin_rearrange (a b c d:Poly):
 padd (prodCoeff a b) (prodCoeff c d)=padd (prodCoeff c d) (prodCoeff a b):=add_comm _ _

theorem tailzero_prod {a b:Poly}{N M:Nat}(ha:TailZero N a)(hb:TailZero M b):
 TailZero (N+M) (prodCoeff a b):=by
 intro n hn
 apply sum_zero_of_all
 intro i hi
 have hii:=List.mem_range.mp hi
 by_cases h:N≤i
 · simp [ha i h]
 · simp [hb (n-i) (by omega)]
theorem tailzero_sub {a b:Poly}{N M:Nat}(ha:TailZero N a)(hb:TailZero M b):
 TailZero (N+M) (psub a b):=by intro i hi;simp [psub,ha i (by omega),hb i (by omega)]
#print axioms prod_assoc
#print axioms prod_comm
#print axioms prod_sub_left
#print axioms tailzero_prod
end Poly689
