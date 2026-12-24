import SOSMath662
namespace SOS662
set_option maxHeartbeats 10000000

def innerPair (a:Term)(q:Poly)(e:Exp)(s:NP):NP:=match q with
 | []=>s
 | b::bs=>innerPair a bs e (if expAdd a.1 b.1=e then plusP s (timesP a.2 b.2) else s)
def outerPair (q:Poly)(outer:Poly)(e:Exp)(s:NP):NP:=match outer with
 | []=>s
 | a::as=>outerPair q as e (innerPair a q e s)
def weightedPair (W:Squares)(e:Exp)(s:NP):NP:=match W with
 | []=>s
 | (w,q)::rs=>weightedPair rs e (plusP s (scaleP w (outerPair q q e zeroP)))

theorem coeff_append (p q:Poly)(e:Exp):coeffI (p++q) e=coeffI p e+coeffI q e:=by
 induction p with
 | nil=>simp [coeffI]
 | cons a as ih=>simp only [List.cons_append,coeffI,ih];omega
theorem coeff_scale (p:Poly)(e:Exp)(w:Nat):coeffI (p.map fun t=>(t.1,scaleP w t.2)) e=(w:Int)*coeffI p e:=by
 induction p with
 | nil=>simp [coeffI]
 | cons a as ih=>
   simp only [List.map_cons,coeffI,ih,valScale]
   split <;> simp [Int.mul_add]
theorem innerPair_val (a:Term)(q:Poly)(e:Exp)(s:NP):valP (innerPair a q e s)=valP s+coeffI (q.map (productTerm a)) e:=by
 induction q generalizing s with
 | nil=>simp [innerPair,coeffI]
 | cons b bs ih=>
   simp only [innerPair,ih,List.map_cons,coeffI,productTerm]
   split <;> simp [Int.add_assoc]
theorem outerPair_val (q outer:Poly)(e:Exp)(s:NP):valP (outerPair q outer e s)=valP s+coeffI (outer.flatMap fun a=>q.map (productTerm a)) e:=by
 induction outer generalizing s with
 | nil=>simp [outerPair,coeffI]
 | cons a as ih=>simp only [outerPair,ih,innerPair_val,List.flatMap_cons,coeff_append];omega
theorem weightedPair_val (W:Squares)(e:Exp)(s:NP):valP (weightedPair W e s)=valP s+coeffI (expand W) e:=by
 induction W generalizing s with
 | nil=>simp [weightedPair,expand,coeffI]
 | cons r rs ih=>
   rcases r with ⟨w,q⟩
   simp [weightedPair,ih,outerPair_val,expand,coeff_append,coeff_scale,sq,Int.add_assoc]
theorem pair_match_coeff {P:Poly}{W:Squares}{e:Exp}(hn:(P.map Prod.fst).Nodup)(h:sameP (coeffFirst P e) (weightedPair W e zeroP)):
 coeffI P e=coeffI (expand W) e:=by
 have hEq:=sameP_val h
 simpa [coeffFirst_val P e hn,weightedPair_val] using hEq
#print axioms pair_match_coeff
end SOS662
