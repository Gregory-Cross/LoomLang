import Evaluation689
import Join689
namespace LoomE4.Poly682.Appearance689
open LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Missing LoomE4.Poly682.Subsets LoomE4.Poly682.Packed LoomE4.Poly682.CenterJoin
open LoomE4.Poly682.Arithmetic LoomE4.Poly682
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem fcoeff_len (X Y T k:Nat):(fcoeff X Y T k).length=k:=by
 induction k generalizing X Y with
 | zero=>rfl
 | succ k ih=>simp [fcoeff,ih]

theorem fcoeff_eval (X Y T B k:Nat):
    evalI B (fcoeff X Y T k)=(evaluateCode X T B k:Int)-(evaluateCode Y T B k:Int):=by
 induction k generalizing X Y with
 | zero=>simp [fcoeff,evalI,evaluateCode]
 | succ k ih=>
   simp [fcoeff,evalI,evaluateCode,ih,Int.mul_sub]
   omega

theorem source_N (n p a Fp Fm:Nat)(fs:List Value)
    (hm:mainFacts n p a Fp Fm fs) :
    evalI (sourceB n p a Fp Fm) (fcoeff Fp Fm (sourceT n p a) (n+1))=(sourceN n p a Fp Fm:Int):=by
 rw [fcoeff_eval]
 rcases hm with ⟨_,_,_,_,_,_,_,_,_,hxy,_⟩
 unfold sourceN
 have hh : evaluateCode Fm (sourceT n p a) (sourceB n p a Fp Fm) (n+1)≤
    evaluateCode Fp (sourceT n p a) (sourceB n p a Fp Fm) (n+1):=by
   exact Nat.le_of_lt (by simpa [sourceT,sourceM,sourceB,sourceD,sourceH,sourceA] using hxy)
 omega

theorem lower_mod_norm (M:Nat)(xs ys:List Nat)(hM:0<M):∀ c∈subDigits M xs ys,c<M:=by
 induction xs generalizing ys with
 | nil=>simp [subDigits]
 | cons x xs ih=>
   cases ys with
   | nil=>simp [subDigits]
   | cons y ys=>
     intro c hc
     change c∈((x%M+M-y%M)%M)::subDigits M xs ys at hc
     simp only [List.mem_cons] at hc
     rcases hc with rfl|hc
     · exact Nat.mod_lt _ hM
     · exact ih ys c hc

theorem subDigits_length (M:Nat)(xs ys:List Nat)(h:xs.length=ys.length):
    (subDigits M xs ys).length=xs.length:=by
 simp [subDigits,h]

theorem normResidues (P T M k:Nat)(hM:0<M)(hMT:M≤T):
    ∀ c∈lower (subCode P 0 T M k) T k,c<M:=by
 rw [subMeaning]
 let xs:=lower P T k
 let ys:=lower 0 T k
 have hl:(subDigits M xs ys).length=k:=by
   simpa [xs,ys,lower_length] using subDigits_length M xs ys (by simp [xs,ys,lower_length])
 have ht:0<T:=by omega
 have hsmall:=lower_mod_norm M xs ys hM
 have he := lowerPack T ht (subDigits M xs ys) (fun c hc=>Nat.lt_of_lt_of_le (hsmall c hc) hMT)
 change ∀ c∈lower (pack T (subDigits M xs ys)) T k,c<M
 rw [←hl,he]
 exact hsmall

theorem selectedResidues (T M d P:Nat)(xs:List (Nat×Nat))(hM:0<M)(hMT:M≤T)
    (hp:∀ c∈lower P T (d+1),c<M):
    ∀ c∈lower (selected T M d P xs).2 T ((selected T M d P xs).1+1),c<M:=by
 induction xs generalizing d P with
 | nil=>simpa [selected] using hp
 | cons g gs ih=>
   simp only [selected]
   exact ih (d+g.1) (subCode (P*g.2) 0 T M (d+g.1+1))
     (normResidues _ _ _ _ hM hMT)

theorem initialResidues (T M:Nat)(hM:1<M)(hMT:M≤T):
    ∀ c∈lower 1 T 1,c<M:=by
 have h1:1<T:=by omega
 simp [lower,Nat.mod_eq_of_lt h1,hM]

theorem sourceResidues (n p a Fp Fm:Nat)(gs chosen:List (Nat×Nat))
    (hm:mainFacts n p a Fp Fm (gs.map fval)):
    let T:=sourceT n p a
    let M:=sourceM p a
    let z:=selected T M 0 1 chosen
    ∀ c∈lower z.2 T (z.1+1),c<M := by
 dsimp
 rcases hm with ⟨hn,hp,ha,_,_,_,_,_,_,_,_⟩
 have hM:1<sourceM p a:=by
   unfold sourceM
   exact Nat.one_lt_pow (by omega) (by omega)
 have hMT:sourceM p a≤sourceT n p a:=by
   unfold sourceT
   have h1:sourceM p a≤sourceM p a*sourceM p a:=by
     simpa using Nat.mul_le_mul_left (sourceM p a) (show 1≤sourceM p a by omega)
   have h2:sourceM p a*sourceM p a≤(n+1)*(sourceM p a*sourceM p a):=by
     simpa using Nat.mul_le_mul_right (sourceM p a*sourceM p a) (show 1≤n+1 by omega)
   omega
 exact selectedResidues _ _ _ _ chosen (by omega) hMT (initialResidues _ _ hM hMT)

/-- Full prior candidate bridge: source normalization supplies digit residues, actual
centering gives equality with bounded true coefficients, and integer convolution evaluation
gives exactly the source divisibility. -/
theorem candidateBridge : LiftedCandidateBridge :=by
 intro n p a Fp Fm gs chosen q r hm hf hc
 dsimp
 intro hd hbound hcong
 let T:=sourceT n p a
 let M:=sourceM p a
 let H:=sourceH n p a Fp Fm
 let B:=sourceB n p a Fp Fm
 let z:=selected T M 0 1 chosen
 have hlen:z.1+1=q.length:=by
   have hq:=hf.1.1
   change z.1=q.length-1 at hd
   omega
 have hres:=sourceResidues n p a Fp Fm gs chosen hm
 have hres' : ∀ c∈lower z.2 T q.length,c<M:=by
   rw [←hlen]; exact hres
 have hH:2*H<M:=by
   rcases hm with ⟨_,_,_,_,_,_,_,hh,_,_,_⟩
   exact hh
 have hcong' : Poly685.Cong M (Poly685.coeffs q) (Poly685.coeffs (lowDigits z.2 T q.length)):=by
   rw [←hlen]
   exact hcong
 obtain ⟨hg,he⟩:=centered_eval z.2 T M H B q hH hres' hbound hcong'
 have hn:=source_N n p a Fp Fm (gs.map fval) hm
 have hp:=factors_eval (B:Int) _ q r hf
 have hv:evalI B q∣(sourceN n p a Fp Fm:Int):=⟨evalI B r,hn.symm.trans hp⟩
 rw [←he] at hv
 rw [←hlen] at hg hv
 exact ⟨hg,hv⟩
#print axioms fcoeff_eval
#print axioms source_N
#print axioms normResidues
#print axioms selectedResidues
#print axioms sourceResidues
#print axioms candidateBridge
end LoomE4.Poly682.Appearance689
