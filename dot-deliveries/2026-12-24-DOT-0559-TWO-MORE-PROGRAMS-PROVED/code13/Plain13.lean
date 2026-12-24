import Lower13
namespace LoomE3.ShelfCode
open Invert CodeMath

theorem yesNotFalse : yes≠tv false := by simp [yes,tv,truth]
theorem yesNotNone : yes≠Value.none := by simp [yes,Value.none,option]

theorem plainInv (G:List (List Nat)) (n m d:Nat) (W:Value)
    (hm:G.length=m) (hG:∀ r∈G,Good n r)
    (h:Eval program [encMat G,.nat n,.nat m,.nat d,W] plainBody yes) :
    VLower n d m G := by
  have hf:=yesNotFalse
  have hn:=yesNotNone
  obtain ⟨count,hc,h⟩ := letInv h
  obtain ⟨l,z,hl,hz,he,h⟩ := eqGuard h hf hn
  obtain ⟨vs,hvs,hlen⟩ := lengthNatural hl
  have hW:=knownLoc hvs rfl
  subst W
  -- The length guard is itself useful: W is now an actual tuple.
  obtain ⟨p,hvec,h⟩ := guardInv h hf hn
  have hvec' := callBodyInv (.cons (getAnyVal (.loc rfl) .lit) (.cons (.loc rfl) .nil)) (d:=vecDef) rfl rfl hvec
  obtain ⟨w0,hw0,hwGood,hp⟩ := vecInv _ n p hvec'
  subst p
  obtain ⟨a,b,ha,hb,hab,h⟩ := eqGuard h hf hn
  have hb' := Value.nat.inj (litInv hb)
  subst b
  have hw := callBodyInv (.cons (getAnyVal (.loc rfl) .lit) (.cons (.loc rfl) (.cons .lit (.cons .lit .nil)))) (d:=weightDef) rfl rfl ha
  rw [hw0] at hw
  have he := Value.nat.inj (weightInv w0 n 0 0 hwGood.1 (by omega) hw)
  have hwzero : weight w0=0 := by simpa [weight,hb'] using he.symm
  have hzero := allZeroEq hwGood.1 hwzero
  have hW0 : vs[0]?=some (encVec (zero n)) := by rw [hzero] at hw0; exact atValueSome hw0
  obtain ⟨p,hblocks,h⟩ := guardInv h hf hn
  have hblocks' := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons .lit .nil))))))) (d:=blocksDef) rfl rfl hblocks
  have hcover : VCover n G vs 0 1 := by
    intro w hw
    cases hw
    exact ⟨0,by decide,hW0⟩
  have hlower : VLower n d 0 G := by
    intro w hw hpos
    cases hw
    rw [zeroWeight] at hpos
    omega
  exact blocksInv vs G n m d 0 1 hm hG (by omega) hcover hlower p hblocks'

#print axioms plainInv
end LoomE3.ShelfCode
