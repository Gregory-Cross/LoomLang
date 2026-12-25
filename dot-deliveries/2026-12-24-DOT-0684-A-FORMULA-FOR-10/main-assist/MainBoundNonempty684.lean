import MainBill684
namespace LoomE4.PellMainBoundNonempty684
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681 LoomE4.PellRoute681 LoomE4.PellQuote676 LoomE4.PellHelpers681 LoomE4.PellMainEarly681 LoomE4.PellMainBill684
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

-- The bill bounds every ordinary mathematical exit, including early no.
theorem mainFormula_bound {H d x y mode a0:Nat}{per:List Value}{o:Oracle}{v:Value}{p K:Pair}
  (hH:3≤H)
  (hd:LoomE4.bits d≤H)(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H)
  (hm:LoomE4.bits mode≤H)(ha:LoomE4.bits a0≤H)
  (hL:LoomE4.bits per.length≤H)
  (haa:LoomE4.bits (a0*a0)≤H)(ha1:LoomE4.bits (a0+1)≤H)
  (haaa:LoomE4.bits ((a0+1)*(a0+1))≤H)
  (ho:0<per.length→∀ v q,o 4 (LoomE4.ShelfPell.loopArgs d a0 per 0 0 1 a0 0 1 1 0 0 mode x y)=some (v,q)→q≤K)
  (hr:mainFormula o d x y mode a0 per=some (v,p)):
  p≤⟨bill mainCap (W H),bill mainCap (C H)⟩+K:=by
  have h1:1≤H:=by omega
  have h0:LoomE4.bits 0≤H:=h1
  have hi:=mainInit_bound (per:=per) hH hd hx hy hm ha
  have hz:=cmpL_bound ha h0
  have hl:=lowP_bound ha hd haa
  have hh:=highP_bound h1 ha hd ha1 haaa
  have he:=lenP_bound hL
  have hn:=natP_bound h1 hL
  have hc:=cmpL_bound hL h0
  have hdone:done≤⟨1+W H 6,C H 6⟩:=by
    change 4≤1+(H+2) ∧ 2≤2
    omega
  rw [Pair.le_def] at hi hz hl hh he hn hc hdone ⊢
  change p.W≤97*W H 0+2*W H 1+2*W H 2+19*W H 3+6*W H 4+2*W H 5+1*W H 6+1*W H 7+K.W ∧ p.C≤97*C H 0+2*C H 1+2*C H 2+19*C H 3+6*C H 4+2*C H 5+1*C H 6+1*C H 7+K.C
  have hw:W H 0=1:=rfl
  have hco:C H 0=0:=rfl
  have hw7:W H 7=0:=rfl
  have hc7:C H 7=0:=rfl
  simp only [hw,hco,hw7,hc7,Nat.zero_mul,Nat.mul_zero,Nat.mul_one,Nat.one_mul,Nat.add_zero,Nat.zero_add]
  by_cases hM:mode≤2
  · by_cases hA:0<a0
    · by_cases hLo:a0*a0<d
      · by_cases hHi:d<(a0+1)*(a0+1)
        · by_cases hPer:0<per.length
          · cases hO:o 4 (LoomE4.ShelfPell.loopArgs d a0 per 0 0 1 a0 0 1 1 0 0 mode x y) with
            | none=>simp [mainFormula,pre,hM,hA,hLo,hHi,hPer,hO] at hr
            | some vp=>
              obtain ⟨v',q⟩:=vp
              have hq:=ho hPer v' q hO
              rw [Pair.le_def] at hq
              simp [mainFormula,pre,hM,hA,hLo,hHi,hPer,hO] at hr
              obtain ⟨_,rfl⟩:=hr
              simp only [Pair.add_W,Pair.add_C] at *
              omega
          · simp [mainFormula,pre,hM,hA,hLo,hHi,hPer,reject] at hr
            obtain ⟨_,rfl⟩:=hr
            simp only [Pair.add_W,Pair.add_C] at *
            omega
        · simp [mainFormula,pre,hM,hA,hLo,hHi,reject] at hr
          obtain ⟨_,rfl⟩:=hr
          simp only [Pair.add_W,Pair.add_C] at *
          omega
      · simp [mainFormula,pre,hM,hA,hLo,reject] at hr
        obtain ⟨_,rfl⟩:=hr
        simp only [Pair.add_W,Pair.add_C] at *
        omega
    · simp [mainFormula,pre,hM,hA,reject] at hr
      obtain ⟨_,rfl⟩:=hr
      simp only [Pair.add_W,Pair.add_C] at *
      omega
  · simp [mainFormula,pre,hM,reject] at hr
    obtain ⟨_,rfl⟩:=hr
    simp only [Pair.add_W,Pair.add_C] at *
    omega
#print axioms mainFormula_bound
end LoomE4.PellMainBoundNonempty684
