import Final689
namespace LoomE4.Poly682.Canon692
open LoomE4.Poly682.Packed LoomE4.Poly682.Missing LoomE4.Poly682.Final LoomE4.Poly682.Appearance689 LoomE4.Poly682.Arithmetic
open Poly685 Poly689
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def poly (P T k:Nat):Poly:=coeffs (lowDigits P T k)
def Canon (P T p k:Nat):Prop:=pack T (lower P T k)=P ∧ ∀ c∈lower P T k,c<p

theorem low_len (P T k:Nat):(lowDigits P T k).length=k:=by rw [low_cast];simp [castL,lower_length]

theorem poly_tail (P T k:Nat):TailZero k (poly P T k):=by
 intro i hi
 unfold poly coeffs
 rw [List.getElem?_eq_none (by simpa [low_len] using hi)]
 rfl

theorem poly_digit (P T k i:Nat)(hi:i<k):
    poly P T k i=((P/T^i)%T:Nat):=by
 induction k generalizing P i with
 | zero=>omega
 | succ k ih=>
   cases i with
   | zero=>simp [poly,coeffs,lowDigits]
   | succ i=>
     change poly (P/T) T k i=((P/T^(i+1))%T:Nat)
     rw [ih _ _ (by omega),Nat.div_div_eq_div_mul,Nat.pow_succ,Nat.mul_comm T]

theorem poly_of_pack (T p:Nat)(xs:List Nat)(hT:0<T)(h:∀ c∈xs,c<T):
    poly (pack T xs) T xs.length=coeffs (castL xs):=by
 unfold poly
 rw [low_cast,lowerPack _ hT _ h]

theorem canon_zero (P T p k:Nat)(hc:Canon P T p k)(hn:0<p)(hT:0<T)
    (h:∀ i,(p:Int)∣poly P T k i):P=0:=by
 induction k generalizing P with
 | zero=>simpa [Canon,lower,pack] using hc.1.symm
 | succ k ih=>
   obtain ⟨hpack,hbounds⟩:=hc
   have hc0:P%T<p:=hbounds _ (by simp [lower])
   have hd:(p:Int)∣(P%T:Nat):=by simpa [poly,coeffs,lowDigits] using h 0
   have hnat:p∣P%T:=Int.natCast_dvd_natCast.mp hd
   have hz:P%T=0:=by
     by_cases hp:P%T=0
     · exact hp
     · have :=Nat.le_of_dvd (by omega:P%T>0) hnat
       omega
   have htail:Canon (P/T) T p k:=by
     constructor
     · have he: T*pack T (lower (P/T) T k)=T*(P/T):=by
         have hp:=Nat.mod_add_div P T
         simp [lower,pack,hz] at hpack hp
         omega
       exact Nat.eq_of_mul_eq_mul_left hT he
     · intro c hmem;exact hbounds c (by simp [lower,hmem])
   have hh:∀ i,(p:Int)∣poly (P/T) T k i:=by
     intro i;exact h (i+1)
   have hp0:=ih _ htail hh
   have he:=Nat.mod_add_div P T
   simp [hz,hp0] at he
   exact he.symm

theorem canon_pack (P T p k:Nat)(hM:0<p)(hMT:p≤T):
    Canon (subCode P 0 T p k) T p k:=by
  rw [norm_zero _ _ _ _ hM]
  let xs:=(lower P T k).map (· % p)
  have hl:xs.length=k:=by simp [xs,lower_length]
  have hx:∀ c∈xs,c<p:=by
    intro c hc;obtain ⟨x,hx,rfl⟩:=List.mem_map.mp hc
    exact Nat.mod_lt _ hM
  have he:lower (pack T xs) T k=xs:=by
    rw [←hl];exact lowerPack _ (by omega) _ (fun c hc=>Nat.lt_of_lt_of_le (hx c hc) hMT)
  change Canon (pack T xs) T p k
  unfold Canon;rw [he];exact ⟨rfl,hx⟩
#print axioms poly_tail
#print axioms poly_digit
#print axioms canon_zero
#print axioms canon_pack
end LoomE4.Poly682.Canon692
