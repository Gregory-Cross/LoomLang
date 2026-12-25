import SourceEval689
import PolyConvolution685
namespace LoomE4.Poly682.Appearance689
open LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Missing LoomE4.Poly682.Subsets LoomE4.Poly682.Packed LoomE4.Poly682.CenterJoin
open LoomE4.Poly682.Arithmetic LoomE4.Poly682
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def castL (xs:List Nat):List Int:=xs.map Int.ofNat

theorem cast_add (xs ys:List Nat):castL (addPoly xs ys)=addI (castL xs) (castL ys):=by
 induction xs generalizing ys with
 | nil=>rfl
 | cons x xs ih=>
   cases ys with
   | nil=>rfl
   | cons y ys=>
     change (↑(x+y):Int)::castL (addPoly xs ys)=((x:Int)+(y:Int))::addI (castL xs) (castL ys)
     simp [ih]

theorem cast_scale (c:Nat)(xs:List Nat):castL (scale c xs)=scaleI c (castL xs):=by
 simp [castL,scale,scaleI,List.map_map,Function.comp_def]

theorem cast_product (xs ys:List Nat):castL (product xs ys)=mulI (castL xs) (castL ys):=by
 induction xs with
 | nil=>rfl
 | cons x xs ih=>
   rw [product,cast_add,cast_scale]
   change addI (scaleI x (castL ys)) (0::castL (product xs ys))=
     addI (scaleI x (castL ys)) (0::mulI (castL xs) (castL ys))
   rw [ih]

theorem add_length (xs ys:List Nat):(addPoly xs ys).length=max xs.length ys.length:=by
 induction xs generalizing ys with
 | nil=>simp [addPoly]
 | cons x xs ih=>
   cases ys with
   | nil=>simp [addPoly]
   | cons y ys=>simp [addPoly,ih]

theorem product_length (xs ys:List Nat)(hy:0<ys.length)(hx:0<xs.length):
    (product xs ys).length=xs.length+ys.length-1:=by
 induction xs with
 | nil=>simp at hx
 | cons x xs ih=>
   simp only [product,add_length,List.length_cons,scale,List.length_map]
   cases xs with
   | nil=>simp [product];omega
   | cons y xs=>
     rw [ih (by simp)]
     simp
     omega

theorem low_cast (P T k:Nat):lowDigits P T k=castL (lower P T k):=by
 induction k generalizing P with
 | zero=>rfl
 | succ k ih=>
   change (↑(P%T):Int)::lowDigits (P/T) T k = (↑(P%T):Int)::castL (lower (P/T) T k)
   rw [ih]

theorem norm_zero (P T M k:Nat)(hM:0<M):
    subCode P 0 T M k=pack T ((lower P T k).map (· % M)) :=by
 induction k generalizing P with
 | zero=>rfl
 | succ k ih=>
   simp [subCode,lower,pack,ih]

theorem coeff_cast_mod (M:Nat)(xs:List Nat) :
    Poly685.Cong M (Poly685.coeffs (castL ((xs.map (· % M)))))
      (Poly685.coeffs (castL xs)):=by
 intro i
 unfold Poly685.coeffs castL
 simp only [List.getElem?_map]
 cases h:xs[i]? with
 | none=>simp
 | some x=>
   simp only [Option.map_some,Option.getD_some]
   refine ⟨-(↑(x/M):Int),?_⟩
   have hh:=Nat.mod_add_div x M
   have he : (x%M:Nat)+(M*(x/M))=x:=hh
   have he' : (x%M:Nat)+(M*(x/M))=x:=he
   have hcast:=congrArg Int.ofNat he'
   change ((x%M:Nat):Int)+(M:Int)*((x/M:Nat):Int)=(x:Int) at hcast
   rw [Int.mul_neg]
   change ((x%M:Nat):Int)-(x:Int)=-((M:Int)*((x/M:Nat):Int))
   omega

/-- Exact congruence of one selected packed product, from canonical input digits,
no carries, and coefficient reduction. -/
theorem productStep (P Q T M d e:Nat)(hM:0<M)(hMT:M≤T)
    (hP:pack T (lower P T (d+1))=P)(hQ:pack T (lower Q T (e+1))=Q)
    (hPx:∀ c∈lower P T (d+1),c<M)(hQx:∀ c∈lower Q T (e+1),c<M)
    (hsize:(d+1)*(M*M)<T):
    let R:=subCode (P*Q) 0 T M (d+e+1)
    pack T (lower R T (d+e+1))=R ∧
    Poly685.Cong M (Poly685.coeffs (lowDigits R T (d+e+1)))
       (Poly685.prodCoeff (Poly685.coeffs (lowDigits P T (d+1)))
                         (Poly685.coeffs (lowDigits Q T (e+1)))):=by
 dsimp
 let xs:=lower P T (d+1)
 let ys:=lower Q T (e+1)
 let zs:=product xs ys
 have hx:xs.length=d+1:=lower_length _ _ _
 have hy:ys.length=e+1:=lower_length _ _ _
 have hz:zs.length=d+e+1:=by
   dsimp [zs];rw [product_length _ _ (by omega) (by omega),hx,hy];omega
 have hT:0<T:=by omega
 have hd:=decodeProduct T M M xs ys hT (by simpa [hx] using hsize)
   (fun c hc=>Nat.le_of_lt (hPx c hc))
   (fun c hc=>Nat.le_of_lt (hQx c hc))
 have hdec:lower (P*Q) T (d+e+1)=zs:=by rw [←hP,←hQ,←hz]; exact hd
 rw [norm_zero _ _ _ _ hM,hdec]
 have hlen:(zs.map (· % M)).length=d+e+1:=by simpa
 have hp:lower (pack T (zs.map (· % M))) T (d+e+1)=zs.map (· % M):=by
   rw [←hlen]
   exact lowerPack _ hT _ (by intro c hc; obtain ⟨x,hx,rfl⟩:=List.mem_map.mp hc;exact Nat.lt_of_lt_of_le (Nat.mod_lt _ hM) hMT)
 refine ⟨by rw [hp],?_⟩
 rw [low_cast,hp,low_cast,low_cast]
 have hcalc:Poly685.coeffs (castL zs)=Poly685.prodCoeff (Poly685.coeffs (castL xs)) (Poly685.coeffs (castL ys)):=by
   funext i
   change coeff (castL zs) i=convCoeff (castL xs) (castL ys) i
   unfold zs
   rw [cast_product,coeff_mul]
 rw [←hcalc]
 exact coeff_cast_mod M zs

#print axioms cast_product
#print axioms product_length
#print axioms norm_zero
#print axioms coeff_cast_mod
#print axioms productStep
end LoomE4.Poly682.Appearance689
