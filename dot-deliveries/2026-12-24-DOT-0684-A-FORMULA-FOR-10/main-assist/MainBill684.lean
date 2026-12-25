import PellMainEarly681
namespace LoomE4.PellMainBill684
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681 LoomE4.PellRoute681 LoomE4.PellQuote676 LoomE4.PellHelpers681 LoomE4.PellMainEarly681
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem cmpL_bound {H x z:Nat}(hx:LoomE4.bits x≤H)(hz:LoomE4.bits z≤H):
    cmpL x z≤⟨2+W H 3,C H 3⟩:=by
  have h:=cmp_cap hx hz
  rw [Pair.le_def] at h ⊢
  change (compareQuote x z).work≤W H 3 ∧ (compareQuote x z).cons≤C H 3 at h
  change 2+(compareQuote x z).work≤2+W H 3 ∧ 0+(compareQuote x z).cons≤C H 3
  omega

theorem lenP_bound {H:Nat}{xs:List Value}(hx:LoomE4.bits xs.length≤H):
    lenP xs≤⟨1+W H 5,C H 5⟩:=by
  have h:=len_cap (vs:=xs) hx
  rw [Pair.le_def] at h ⊢
  simp only [lenP,Pair.add_W,Pair.add_C,lr,localQuote,Quote.price,Quote.known] at *
  omega

theorem getP_bound {H i:Nat}{xs:List Value}(hi:i<xs.length)(hx:LoomE4.bits i≤H):
    getP xs i≤⟨2+W H 4,C H 4⟩:=by
  have h:=get_cap hi hx
  rw [Pair.le_def] at h ⊢
  simp only [getP,Pair.add_W,Pair.add_C,lr,li,localQuote,literalQuote,Quote.price,Quote.known] at *
  omega

theorem natP_bound {H x:Nat}(hH:1≤H)(hx:LoomE4.bits x≤H):
    natP x≤⟨7+2*W H 3,2*C H 3⟩:=by
  have h1: LoomE4.bits 1≤H:=hH
  have h0: LoomE4.bits 0≤H:=hH
  have hc:=cmp_cap hx h0
  have hd:=cmp_cap h1 h1
  rw [Pair.le_def] at hc hd ⊢
  simp only [natP,isp,primEvent,Pair.add_W,Pair.add_C,lr,li,ca,localQuote,literalQuote,callQuote,Quote.price,Quote.known] at *
  omega

theorem mainInit_bound {H d x y mode a0:Nat}{per:List Value}(hH:3≤H)
    (hd:LoomE4.bits d≤H)(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H)
    (hm:LoomE4.bits mode≤H)(ha:LoomE4.bits a0≤H):
    mainInit d x y mode a0 per≤⟨54+13*W H 3+6*W H 4+W H 5,13*C H 3+6*C H 4+C H 5⟩:=by
  let xs:=inputFields d x y mode a0 per
  have h1:1≤H:=by omega
  have hlen:LoomE4.bits xs.length≤H:=by
    rw [show xs.length=6 from rfl]
    exact hH
  have hl:=lenP_bound hlen
  have b0:LoomE4.bits 0≤H:=h1
  have b1:LoomE4.bits 1≤H:=h1
  have b2:LoomE4.bits 2≤H:=by change 2≤H;omega
  have b3:LoomE4.bits 3≤H:=by change 2≤H;omega
  have b4:LoomE4.bits 4≤H:=hH
  have b5:LoomE4.bits 5≤H:=hH
  have b6:LoomE4.bits 6≤H:=hH
  have g0:=getP_bound (xs:=xs) (i:=0) (by simp [xs,inputFields]) b0
  have g1:=getP_bound (xs:=xs) (i:=1) (by simp [xs,inputFields]) b1
  have g2:=getP_bound (xs:=xs) (i:=2) (by simp [xs,inputFields]) b2
  have g3:=getP_bound (xs:=xs) (i:=3) (by simp [xs,inputFields]) b3
  have g4:=getP_bound (xs:=xs) (i:=4) (by simp [xs,inputFields]) b4
  have g5:=getP_bound (xs:=xs) (i:=5) (by simp [xs,inputFields]) b5
  have nD:=natP_bound h1 hd
  have nX:=natP_bound h1 hx
  have nY:=natP_bound h1 hy
  have nM:=natP_bound h1 hm
  have nA:=natP_bound h1 ha
  have cM:=cmpL_bound hm b2
  have c6:=cmp_cap b6 b6
  have c1:=cmp_cap b1 b1
  rw [Pair.le_def] at hl g0 g1 g2 g3 g4 g5 nD nX nY nM nA cM c6 c1 ⊢
  simp only [mainInit,lr,li,ca,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.add_W,Pair.add_C] at *
  dsimp only [xs] at *
  omega

theorem lowP_bound {H a0 d:Nat}(ha:LoomE4.bits a0≤H)(hd:LoomE4.bits d≤H)
    (haa:LoomE4.bits (a0*a0)≤H):
  lowP a0 d≤⟨6+W H 1+W H 3,C H 1+C H 3⟩:=by
  have hM:=mul_cap ha ha
  have hC:=cmp_cap haa hd
  rw [Pair.le_def] at hM hC ⊢
  simp only [lowP,mulP,mp,lr,ca,localQuote,callQuote,Quote.price,Quote.known,Pair.add_W,Pair.add_C] at *
  omega

theorem highP_bound {H a0 d:Nat}(hH:1≤H)(ha:LoomE4.bits a0≤H)(hd:LoomE4.bits d≤H)
    (ha1:LoomE4.bits (a0+1)≤H)(haa:LoomE4.bits ((a0+1)*(a0+1))≤H):
  highP d a0≤⟨8+2*W H 2+W H 1+W H 3,2*C H 2+C H 1+C H 3⟩:=by
  have hA:=add_cap ha (show LoomE4.bits 1≤H from hH)
  have hM:=mul_cap ha1 ha1
  have hC:=cmp_cap hd haa
  rw [Pair.le_def] at hA hM hC ⊢
  simp only [highP,add1P,mp,lr,li,ca,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.add_W,Pair.add_C] at *
  omega

#print axioms mainInit_bound
#print axioms lowP_bound
#print axioms highP_bound
end LoomE4.PellMainBill684
