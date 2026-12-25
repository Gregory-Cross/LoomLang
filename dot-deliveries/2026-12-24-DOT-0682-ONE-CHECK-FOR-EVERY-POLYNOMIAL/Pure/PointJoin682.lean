import Point682
namespace Poly682.Point

theorem point_divisor_remainder_zero (B D H:Int)(hB:0<B)(hD:0≤D)(hH:0≤H)
 (hDsmall:2*D<B)(hHsmall:2*H<B)
 (q r:List Int)(hq:Bounded H q)(hr:Bounded D r)(hlen:r.length≤q.length)
 (f s:Int)(hdiv:f=(B^q.length+eval B q)*s+eval B r)
 (h:(B^q.length+eval B q)∣f):∀ c∈r,c=0:=by
 intro c hc
 apply Classical.byContradiction; intro hn
 have hd:=remainder_separation B D H hB hD hH hDsmall hHsmall q r hq hr hlen ⟨c,hc,hn⟩
 have hmul:(B^q.length+eval B q)∣(B^q.length+eval B q)*s := ⟨s,rfl⟩
 have hh:=Int.dvd_sub h hmul
 rw [hdiv] at hh
 have he:(B^q.length+eval B q)*s+eval B r-(B^q.length+eval B q)*s=eval B r:=by omega
 rw [he] at hh
 exact hd hh

#print axioms point_divisor_remainder_zero
end Poly682.Point
