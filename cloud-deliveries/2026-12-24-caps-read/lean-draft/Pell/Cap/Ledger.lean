import Init
namespace PellGrant
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
set_option maxRecDepth 50000
set_option maxHeartbeats 20000000
abbrev Counts := Fin 8 → Nat
def zero : Counts := fun _=>0
def one (i : Fin 8) : Counts := fun j=>if j=i then 1 else 0
def add (a b : Counts) : Counts := fun i=>a i+b i
def join (a b : Counts) : Counts := fun i=>max (a i) (b i)
def Le (a b : Counts) : Prop := ∀ i,a i≤b i
inductive Shape where
 | empty
 | event (k:Fin 8)
 | seq (a b:Shape)
 | branch (a b:Shape)
def cap : Shape → Counts
 | .empty=>zero
 | .event k=>one k
 | .seq a b=>add (cap a) (cap b)
 | .branch a b=>join (cap a) (cap b)
def bits (n:Nat):Nat:=n.log2+1
-- Mathematical price caps for the seven operation classes and the
-- zero-price row/finish-transfer marker. These are assumptions about an
-- ordinary paid source path; their E4 quote-level discharge is separate.
/-- Two widths: `wide` holds every number of an operation, and of the two factors of a product one is no longer than `small`. -/
structure Size where
 small : Nat
 wide : Nat
instance : CoeOut Size Nat := ⟨Size.wide⟩
def W (H:Size)(i:Fin 8):Nat:=match i.val with
 | 0=>1
 | 1=>H.small*H+5*(H.small+H)+8*bits (4*H+4)
 | 2=>5*H+4*bits (4*H+4)+3
 | 3=>4*H+4*bits (4*H+4)+4
 | 4=>H+2
 | 5=>H+1
 | 6=>H+2
 | _=>0
def C (H:Size)(i:Fin 8):Nat:=match i.val with
 | 0=>0
 | 1=>H.small+H
 | 2=>H+1
 | 3=>2
 | 4=>0
 | 5=>H
 | 6=>2
 | _=>0
def bill (a q:Counts):Nat:=a 0*q 0+a 1*q 1+a 2*q 2+a 3*q 3+a 4*q 4+a 5*q 5+a 6*q 6+a 7*q 7
theorem eight (i:Fin 8):i=0 ∨ i=1 ∨ i=2 ∨ i=3 ∨ i=4 ∨ i=5 ∨ i=6 ∨ i=7:=by
  rcases i with ⟨i,hi⟩
  have h:i=0 ∨ i=1 ∨ i=2 ∨ i=3 ∨ i=4 ∨ i=5 ∨ i=6 ∨ i=7:=by omega
  rcases h with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl
  · exact Or.inl rfl
  · exact Or.inr (Or.inl rfl)
  · exact Or.inr (Or.inr (Or.inl rfl))
  · exact Or.inr (Or.inr (Or.inr (Or.inl rfl)))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inl rfl))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl rfl)))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl rfl))))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr rfl))))))
theorem bill_zero (q:Counts):bill zero q=0:=by simp [bill,zero]
theorem bill_one (q:Counts)(i:Fin 8):bill (one i) q=q i:=by
  rcases eight i with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> simp [bill,one]
theorem bill_add (a b q:Counts):bill (add a b) q=bill a q+bill b q:=by
  simp only [bill,add,Nat.add_mul]
  omega
theorem bill_mono {a b:Counts}(h:Le a b)(q:Counts):bill a q≤bill b q:=by
  have h0:=Nat.mul_le_mul_right (q 0) (h 0)
  have h1:=Nat.mul_le_mul_right (q 1) (h 1)
  have h2:=Nat.mul_le_mul_right (q 2) (h 2)
  have h3:=Nat.mul_le_mul_right (q 3) (h 3)
  have h4:=Nat.mul_le_mul_right (q 4) (h 4)
  have h5:=Nat.mul_le_mul_right (q 5) (h 5)
  have h6:=Nat.mul_le_mul_right (q 6) (h 6)
  have h7:=Nat.mul_le_mul_right (q 7) (h 7)
  unfold bill
  omega
-- A charged path follows all sequence children and exactly one branch.
-- Each event carries a nonnegative price within its stated class cap.
inductive Route (H:Size) : Shape → Counts → Nat → Nat → Prop
 | empty : Route H .empty zero 0 0
 | event (k:Fin 8)(w c:Nat)(hw:w≤W H k)(hc:c≤C H k):Route H (.event k) (one k) w c
 | seq {s t a b w c x y} (p:Route H s a w c) (q:Route H t b x y):Route H (.seq s t) (add a b) (w+x) (c+y)
 | left {s t a w c} (p:Route H s a w c):Route H (.branch s t) a w c
 | right {s t a w c} (p:Route H t a w c):Route H (.branch s t) a w c
theorem route_cap {H sh a w c}(h:Route H sh a w c):Le a (cap sh) ∧ w≤bill a (W H) ∧ c≤bill a (C H):=by
  induction h with
  | empty=>exact ⟨fun _=>Nat.le_refl _,by simp [bill_zero],by simp [bill_zero]⟩
  | event k w c hw hc=>exact ⟨fun _=>Nat.le_refl _,by simpa [bill_one] using hw,by simpa [bill_one] using hc⟩
  | seq p q hp hq=>
    refine ⟨?_,?_,?_⟩
    · intro i; exact Nat.add_le_add (hp.1 i) (hq.1 i)
    · rw [bill_add];exact Nat.add_le_add hp.2.1 hq.2.1
    · rw [bill_add];exact Nat.add_le_add hp.2.2 hq.2.2
  | left p hp=>exact ⟨fun i=>Nat.le_trans (hp.1 i) (Nat.le_max_left _ _),hp.2⟩
  | right p hp=>exact ⟨fun i=>Nat.le_trans (hp.1 i) (Nat.le_max_right _ _),hp.2⟩
theorem route_bill {H sh a w c}(h:Route H sh a w c):w≤bill (cap sh) (W H) ∧ c≤bill (cap sh) (C H):=by
  obtain ⟨ha,hw,hc⟩:=route_cap h
  exact ⟨Nat.le_trans hw (bill_mono ha _),Nat.le_trans hc (bill_mono ha _)⟩
inductive Rows (H:Size)(sh:Shape):Nat→Nat→Nat→Prop
 | nil:Rows H sh 0 0 0
 | cons {L a w c x y} (h:Route H sh a w c)(t:Rows H sh L x y):Rows H sh (L+1) (w+x) (c+y)
theorem rows_bill {H sh L w c}(h:Rows H sh L w c):w≤L*bill (cap sh) (W H) ∧ c≤L*bill (cap sh) (C H):=by
  induction h with
  | nil=>simp
  | cons h t ih=>
    have hr:=route_bill h
    simp only [Nat.add_mul,Nat.one_mul]
    omega
end PellGrant
