import Shelf.Table.Typed
namespace LoomE3.TableShelf
open LoomE3 Table14
set_option maxHeartbeats 10000000
set_option maxRecDepth 10000
private theorem width_pos (x : Nat) : 0 < bits x := by
  unfold bits; split <;> omega
private theorem width_pow (x : Nat) : x < 2 ^ bits x := by
  by_cases h:x=0
  · subst x; decide
  · simp [bits,h]; exact Nat.lt_log2_self
private theorem width_upper {x b : Nat} (hb:0<b) (h:x < 2^b) : bits x ≤ b := by
  by_cases hz : x=0
  · subst x; simp [bits]; omega
  · have := (Nat.log2_lt hz).2 h
    simp [bits,hz]; omega
private theorem width_mono {x y:Nat} (h:x≤y) : bits x ≤ bits y :=
  width_upper (width_pos y) (Nat.lt_of_le_of_lt h (width_pow y))
private theorem of_width {x b:Nat} (h:bits x≤b) : x<2^b :=
  Nat.lt_of_lt_of_le (width_pow x) (Nat.pow_le_pow_right (by decide) h)
def pw1 (L:Nat) : Nat := bits (4*L+4)
private theorem pw_upper {a b L : Nat} (ha:a≤L) (hb:b≤L) : pw a b ≤ pw1 L := by
  unfold pw pw1
  apply width_mono
  omega
private theorem cmpBound {x y L : Nat} (hx:bits x≤L) (hy:bits y≤L) :
    (compareQuote x y).price ≤ ⟨4*L+4+4*pw1 L,2⟩ := by
  have hp:=pw_upper hx hy
  have hm:max (bits x) (bits y)≤L:= by omega
  by_cases he:bits x=bits y
  · simp [he] at hp
    simp [compareQuote,he,Pair.le_def,Quote.price,Quote.known]
    omega
  · simp [compareQuote,he,Pair.le_def,Quote.price,Quote.known]
    omega
private theorem subBound {x y L : Nat} (hx:bits x≤L) (hy:bits y≤L) :
    (subQuote x y).price ≤ ⟨5*L+2+4*pw1 L,L⟩ := by
  have hp:=pw_upper hx hy
  have hm:max (bits x) (bits y)≤L:= by omega
  have hs:bits (x-y) ≤ bits x:=width_mono (Nat.sub_le x y)
  simp [Pair.le_def,subQuote,Quote.price]
  omega
private theorem addBound {x y L : Nat} (hx:bits x≤L) (hy:bits y≤L) (hs:bits (x+y)≤L) :
    (addQuote x y).price ≤ ⟨5*L+3+4*pw1 L,L⟩ := by
  have hp:=pw_upper hx hy
  have hm:max (bits x) (bits y)≤L:= by omega
  simp [Pair.le_def,addQuote,Quote.price]
  omega
def zeroW (L:Nat) := 9*L+24+8*pw1 L
private theorem zerosBound (d L:Nat) (hL:bits d≤L) :
    zerosPrice d ≤ ⟨27+d*zeroW L,2+d*(7+L)⟩ := by
  induction d with
  | zero=>
    have hz:zerosPrice 0=⟨27,2⟩:=by decide
    rw [hz]
    simp [Pair.le_def]
  | succ d ih=>
    have hL':bits d≤L:=Nat.le_trans (width_mono (Nat.le_succ d)) hL
    have hc := cmpBound hL (Nat.le_trans (width_mono (Nat.zero_le (d+1))) hL)
    have hs := subBound hL (Nat.le_trans (width_mono (show 1 ≤ d+1 by omega)) hL)
    have h:=ih hL'
    simp [Pair.le_def] at hc hs h
    simp only [zerosPrice,Pair.add_W,Pair.add_C,Pair.le_def]
    simp [Nat.add_mul,zeroW] at h ⊢
    omega

private theorem sum_widths_bound (xs:List (Key×Nat)) (b:Nat)
    (hb:∀ kv∈xs, bits kv.2≤b) :
    ((valChanges xs).map fun kv=>kv.2.h).sum ≤ xs.length*b := by
  induction xs with
  | nil=>simp [valChanges]
  | cons x xs ih=>
    have hx:=hb x (by simp)
    have ht:=ih (fun v hv=>hb v (List.mem_cons_of_mem _ hv))
    simp [valChanges,Value.h,Nat.add_mul] at ht ⊢
    omega
private theorem writesBound (d b:Nat) (xs:List (Key×Nat))
    (hx:∀ kv∈xs,kv.1.length=d) (hb:∀ kv∈xs,bits kv.2≤b) :
    writesPrice (valChanges xs) ≤ ⟨1+xs.length*(34*d+22+b), xs.length*(5*d+2)⟩ := by
  have h:∀ kv∈valChanges xs,kv.1.length=d := by
    intro kv hm
    change kv ∈ xs.map (fun (k,v) => (k, Value.nat v)) at hm
    have hh : ∃ x ∈ xs, (fun (k,v) => (k, Value.nat v)) x = kv := List.mem_map.mp hm
    obtain ⟨⟨k,v⟩,hmem,heq⟩:=hh
    subst kv
    exact hx (k,v) hmem
  rw [writes_price_fixed d (valChanges xs) h]
  have hh:=sum_widths_bound xs b hb
  simp only [valChanges,List.length_map,List.map_map,Pair.le_def] at hh ⊢
  simp [Nat.mul_add] at *
  omega

private theorem lastNat_bound (xs:List (Key×Nat)) (j:Key) (init b:Nat)
    (hi:init<2^b) (hb:∀ kv∈xs, bits kv.2≤b) : lastNat init j xs < 2^b := by
  induction xs generalizing init with
  | nil=>exact hi
  | cons kv xs ih=>
    rcases kv with ⟨q,v⟩
    rw [lastNat]
    apply ih
    · split
      · exact of_width (hb (q,v) (by simp))
      · exact hi
    · intro w hw; exact hb w (List.mem_cons_of_mem _ hw)
private theorem listSum_bound (f:Key→Nat) (ks:List Key) (b:Nat)
    (hb:∀ j∈ks,f j<2^b) : (ks.map f).sum ≤ ks.length*2^b := by
  induction ks with
  | nil=>simp
  | cons k ks ih=>
    have hx:=hb k (by simp)
    have ht:=ih (fun j hj=>hb j (List.mem_cons_of_mem _ hj))
    simp [Nat.add_mul]
    omega

def rowW (d A:Nat) := 19+8*d+5*A+4*pw1 A
private theorem readsBound (f:Key→Nat) (ks:List Key) (acc d A:Nat)
    (hA:0<A) (hk:∀ j∈ks,j.length=d) (hs:acc+(ks.map f).sum<2^A) :
    readsPrice f ks acc ≤ ⟨1+ks.length*rowW d A,ks.length*A⟩ := by
  induction ks generalizing acc with
  | nil=>simp [readsPrice,Pair.le_def]
  | cons k ks ih=>
    have hk0:=hk k (by simp)
    have ht:=hk
    have heq:(acc+ f k)+(ks.map f).sum<2^A:=by
      simp at hs
      omega
    have ha:acc<2^A:=by omega
    have hf:f k<2^A:=by omega
    have hab:acc+f k<2^A:=by omega
    have hread:=read_price_bound k
    rw [hk0] at hread
    have hreadC:(readPrice k).C=0:=rfl
    have hadd:=addBound (width_upper hA ha) (width_upper hA hf) (width_upper hA hab)
    have hrest:=ih (acc+f k) (fun j hj=>hk j (List.mem_cons_of_mem _ hj)) heq
    simp only [Pair.le_def] at hadd hrest
    simp only [readsPrice, Pair.add_W,Pair.add_C,Pair.le_def,List.length_cons,hreadC]
    simp [Nat.add_mul,rowW] at hrest ⊢
    omega

/-- Uniform finite allowance for successfully encoded table operations with correctly sized keys. -/
def tableAllowance (d u r b:Nat) : Pair :=
  let L := bits d
  let A := b+bits r
  ⟨51+d*zeroW L+u*(34*d+22+b)+r*rowW d A,
    2+d*(7+L)+u*(5*d+2)+r*A⟩

theorem totalPrice_le_tableAllowance (d b:Nat) (xs:List (Key×Nat)) (ks:List Key)
    (hb:0<b) (hx:∀ kv∈xs,kv.1.length=d) (hk:∀ j∈ks,j.length=d)
    (hv:∀ kv∈xs,bits kv.2≤b) :
    totalPrice d xs ks ≤ tableAllowance d xs.length ks.length b := by
  have hz:=zerosBound d (bits d) (Nat.le_refl _)
  have hw:=writesBound d b xs hx hv
  have h0:0<2^b:=Nat.two_pow_pos _
  have hsum:=listSum_bound (fun j=>lastNat 0 j xs) ks b
    (fun j _=>lastNat_bound xs j 0 b h0 hv)
  have hm:ks.length*2^b < 2^(b+bits ks.length) := by
    rw [Nat.pow_add,Nat.mul_comm (2^b)]
    exact Nat.mul_lt_mul_of_pos_right (width_pow _) h0
  have hr:=readsBound (fun j=>lastNat 0 j xs) ks 0 d (b+bits ks.length)
    (by omega) hk (by simp only [Nat.zero_add]; exact Nat.lt_of_le_of_lt hsum hm)
  simp only [Pair.le_def] at hz hw hr
  simp [totalPrice,tableAllowance,Pair.add_W,Pair.add_C,Pair.le_def]
  omega

theorem typedReturnWithAllowance (d b:Nat) (xs:List (Key×Nat)) (ks:List Key)
    (hb:0<b) (hx:∀ kv∈xs,kv.1.length=d) (hk:∀ j∈ks,j.length=d)
    (hv:∀ kv∈xs,bits kv.2≤b) :
    Returns program (input d xs ks) (.nat ((ks.map fun j=>lastNat 0 j xs).sum)) (totalPrice d xs ks) ∧
    totalPrice d xs ks ≤ tableAllowance d xs.length ks.length b :=
  ⟨typedReturns d xs ks hx hk, totalPrice_le_tableAllowance d b xs ks hb hx hk hv⟩

/-- Every grant covering the size bound has one ordinary run, and that run returns
the actual sum at exactly the intrinsic paired price. -/
theorem tableReturnsForCoveringGrant (d b:Nat) (xs:List (Key×Nat)) (ks:List Key) (k:Pair)
    (hb:0<b) (hx:∀ kv∈xs,kv.1.length=d) (hk:∀ j∈ks,j.length=d)
    (hv:∀ kv∈xs,bits kv.2≤b) (hg:tableAllowance d xs.length ks.length b≤k) :
    ∃ o, Runs program none (input d xs ks) k o ∧
      (∀ o', Runs program none (input d xs ks) k o' → o'=o) ∧
      o.result=.returned (.nat ((ks.map fun j=>lastNat 0 j xs).sum)) ∧
      total o.trace=totalPrice d xs ks ∧ k=totalPrice d xs ks+o.bal := by
  have bound:=totalPrice_le_tableAllowance d b xs ks hb hx hk hv
  have hcover : totalPrice d xs ks ≤ k := ⟨Nat.le_trans bound.1 hg.1,Nat.le_trans bound.2 hg.2⟩
  obtain ⟨o,hr,hu,hret,_⟩:=typedReturns d xs ks hx hk k
  exact ⟨o,hr,hu,hret hcover⟩

/-- Too short or too long positions do not return a value; this is not a
claim about a sufficient paired grant for malformed encodings. -/
theorem malformedPositionNoReturn {d xs ks σ k o v}
    (h:(∃ kv∈xs,kv.1.length≠d) ∨ ∃ j∈ks,j.length≠d)
    (hr:Runs program σ (input d xs ks) k o) : o.result≠.returned v :=
  whole_outside h hr

-- Simple arithmetic size checks on both shelf examples and depth zero.
example : tableAllowance 1 3 3 4=⟨527,49⟩ := by decide
example : tableAllowance 2 16 16 7=⟨3655,404⟩ := by decide
example : totalPrice 0 [] []=⟨51,2⟩ := by decide
-- Intentional accidental counting mistakes are distinguishable.
example : ¬ totalPrice 1 [([1],7),([3],5),([1],9)] [[1],[3],[0]]
    ≤ tableAllowance 1 3 0 4 := by rw [Pair.le_def]; decide
example : ¬ totalPrice 1 [([1],7),([3],5),([1],9)] [[1],[3],[0]]
    ≤ tableAllowance 1 0 3 4 := by rw [Pair.le_def]; decide

#print axioms totalPrice_le_tableAllowance
#print axioms typedReturnWithAllowance
#print axioms tableReturnsForCoveringGrant
#print axioms malformedPositionNoReturn
end LoomE3.TableShelf
