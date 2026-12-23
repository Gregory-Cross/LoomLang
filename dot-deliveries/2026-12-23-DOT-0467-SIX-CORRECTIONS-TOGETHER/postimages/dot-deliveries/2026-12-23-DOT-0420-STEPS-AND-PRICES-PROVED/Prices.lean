import ShiftSteps
import ColumnCount
import DivSizing
namespace Digit
namespace PriceRows

-- Exact width-only candidate rows, not an adopted E3/E4 descriptor.
def bits (n : Nat) := n.log2+1
structure Price where
  alpha : Nat
  room : Nat
  temp : Nat
  gamma : Nat
  deriving Repr
def total (p : Price) := p.alpha+p.room+p.temp+p.gamma
def booleanRoom (andOp : Bool) (a b : Nat) := if andOp then min a b else max a b
def booleanOld (andOp : Bool) (a b : Nat) : Price :=
  ⟨a+b,booleanRoom andOp a b,4*bits (2*(a+b+2)),2*(max a b+1)⟩
def booleanReview (andOp : Bool) (a b : Nat) : Price :=
  ⟨a+b,booleanRoom andOp a b,4*bits (2*(a+b+2)),booleanRoom andOp a b+1⟩
def shlReview (a b : Nat) : Price :=
  let R:=a+2^b-1
  ⟨a+b,R,4*bits (2*(R+2)),b+1+R⟩
def shrReview (a b : Nat) : Price :=
  let R:=if a<2^(b-1) then 1 else max 1 (a-(if b=1 then 0 else 2^(b-1)))
  ⟨a+b,R,4*bits (2*(a+2)),if a<2^(b-1) then 1 else b+R⟩
-- In every row gamma and room are tied to a counted run below. alpha and temp
-- are copied from the price pages: no theorem derives them.
def mulRoom (a b : Nat) := a+b
def mulGamma (a b : Nat) := 2*(a*b+(a+b))
def mulReview (a b : Nat) : Price :=
  ⟨a+b,mulRoom a b,8*bits (2*(a+b+2)),mulGamma a b⟩
def divRoom (a b : Nat) := 3+max 1 (a-b+1)+min a b
def divLongReview (a b : Nat) : Price :=
  let B:=b+1
  let K:=a-b+1
  ⟨a+b,divRoom a b,B+8*bits (2*(a+b+2)),2*B+2*K*(3*B+1)+2*b+3⟩
def divShortOld (a b : Nat) : Price :=
  ⟨a+b,a+4,8*bits (2*(a+b+2)),2*(a+4)⟩
def divShortReview (a b : Nat) : Price :=
  ⟨a+b,a+4,8*bits (2*(a+b+2)),a+4⟩
def divZero (a b : Nat) : Price := ⟨a+b,3,0,1⟩

theorem boolean_prices (andOp : Bool) (a b : Nat) :
    (booleanReview andOp a b).gamma≤(booleanOld andOp a b).gamma := by
  cases andOp <;> simp [booleanReview,booleanOld,booleanRoom] <;> omega
theorem and_price (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    runCount (andRun x y)=(booleanReview true x.length y.length).gamma ∧
    runCount (andRun x y)≤(booleanOld true x.length y.length).gamma := by
  have h := and_run x y hx hy
  exact ⟨h.2.1,h.2.2⟩
theorem or_price (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    runCount (orRun x y)=(booleanReview false x.length y.length).gamma ∧
    runCount (orRun x y)≤(booleanOld false x.length y.length).gamma := by
  have h:=or_run x y hx hy
  exact ⟨h.2.1,h.2.2⟩
theorem xor_price (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    runCount (xorRun x y)=(booleanReview false x.length y.length).gamma ∧
    runCount (xorRun x y)≤(booleanOld false x.length y.length).gamma := by
  have h:=xor_run x y hx hy
  exact ⟨h.2.1,h.2.2⟩
theorem left_price_quote (x y : List Bool) (hx : Canonical x) :
    (leftRun x y).2.length≤(shlReview x.length y.length).gamma ∧
    (leftRun x y).1.length≤(shlReview x.length y.length).room := by
  have h:=left_run x y hx
  exact ⟨h.2.2.2,h.2.1⟩
theorem right_price_quote (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    (rightRun x y).2.length≤(shrReview x.length y.length).gamma ∧
    (rightRun x y).1.length≤(shrReview x.length y.length).room := by
  have h:=right_run x y hx hy
  exact ⟨h.2.2,h.2.1⟩
theorem mul_price_quote (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    (ColumnCount.cTwoPass x y).2=mulGamma x.length y.length := by
  have ha:=canonical_minwidth hx
  have hb:=canonical_minwidth hy
  exact ColumnCount.cTwoPass_price x y (by omega)
theorem div_long_price_quote (x y : List Bool) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length) :
    (CountedDivision.longRun x y).2≤(divLongReview x.length y.length).gamma :=
  CountedDivision.long_price x y hy hd hab
theorem div_short_price_quote (x y : List Bool) (hd : 0<value y) (hab : x.length<y.length) :
    (CountedDivision.shortRun x).2=(divShortReview x.length y.length).gamma ∧
    (CountedDivision.shortRun x).2≤(divShortOld x.length y.length).gamma := by
  have h:=CountedDivision.short_route x y hd hab
  exact ⟨h.2.1,h.2.2⟩
theorem div_zero_price_quote (x y : List Bool) (hz : value y=0) :
    (CountedDivision.zeroRun x).2=(divZero x.length y.length).gamma :=
  (CountedDivision.zero_route x y hz).2
theorem bits_fit (n : Nat) : n<2^bits n := by
  unfold bits
  by_cases h : n=0
  · subst n;decide
  · exact (Nat.log2_lt h).mp (by omega)
theorem bounded_field (n k : Nat) (h:n≤k) : n<2^bits k :=
  Nat.lt_of_le_of_lt h (bits_fit k)
theorem bool_field (a b i : Nat) (h:i≤max a b+1) :
    i<2^bits (2*(a+b+2)) := by
  apply bounded_field
  omega
theorem mul_room_quote (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    (ColumnCount.cTwoPass x y).1.length≤mulRoom x.length y.length := by
  have ha:=canonical_minwidth hx
  have hb:=canonical_minwidth hy
  have h:=ColumnCount.output_room x y
  rw [ColumnCount.cTwoPass_eq x y (by omega)]
  unfold mulRoom
  simpa [Nat.max_eq_right (by omega : 1≤x.length+y.length)] using h
theorem div_room_quote (x y : List Bool) (hx : Canonical x) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length) :
    (CountedDivision.longRun x y).1.1.length+
    (CountedDivision.longRun x y).1.2.length+3≤(divLongReview x.length y.length).room := by
  have hb:=canonical_minwidth hy
  have h:=CountedDivision.output_room x y hx hy hd hab
  unfold divLongReview divRoom
  simp [Nat.max_eq_right (by omega : 1≤x.length-y.length+1),Nat.min_eq_right hab]
  omega

theorem pow_index (n : Nat) : n+1≤2^n := by
  induction n with
  | zero=>decide
  | succ n ih=>rw [Nat.pow_succ];omega
theorem left_fields (a b n i : Nat) (ha:1≤a) (hb:1≤b)
    (hn:n<2^b) (hi:i≤leftReserve a b) :
    n<2^bits (2*(leftReserve a b+2)) ∧
    i<2^bits (2*(leftReserve a b+2)) ∧
    b<2^bits (2*(leftReserve a b+2)) := by
  have h:=pow_index b
  unfold leftReserve at hi ⊢
  refine ⟨bounded_field _ _ (by omega),bounded_field _ _ (by omega),bounded_field _ _ (by omega)⟩
theorem right_fields (a b n i : Nat) (ha:1≤a) (hb:1≤b)
    (h:2^(b-1)≤a) (hn:n<2^b) (hi:i≤a) :
    n<2^bits (2*(a+2)) ∧ i<2^bits (2*(a+2)) ∧ b<2^bits (2*(a+2)) := by
  have hpow:2^b=2^(b-1)*2 := by
    rw [show b=b-1+1 by omega,Nat.pow_succ]
    congr 1
  have hbnd:=pow_index (b-1)
  refine ⟨bounded_field _ _ (by omega),bounded_field _ _ (by omega),bounded_field _ _ (by omega)⟩
theorem far_header (a b : Nat) (ha:0<a) (hb:1≤b) :
    (a<2^(b-1)) ↔ bits a<b := by
  have h:=Nat.log2_lt (n:=a) (k:=b-1) (by omega)
  unfold bits
  rw [←h]
  omega
theorem short_total_difference (a b : Nat) :
    total (divShortOld a b)=total (divShortReview a b)+(a+4) := by
  unfold total divShortOld divShortReview
  simp;omega
theorem boolean_total_difference (andOp : Bool) (a b : Nat) :
    total (booleanOld andOp a b)=total (booleanReview andOp a b)+
      (2*(max a b+1)-(booleanRoom andOp a b+1)) := by
  have h:=boolean_prices andOp a b
  unfold total booleanOld booleanReview at * 
  simp at *
  omega
theorem div_sized_price_quote (x y : List Bool) (hy:Canonical y)
    (hd:0<value y) (hab:y.length≤x.length) :
    (CountedDivision.sizedLongRun x y).2≤(divLongReview x.length y.length).gamma :=
  (CountedDivision.sized_long_result x y hy hd hab).2
-- Meaning, room and gamma of one and the same run, in one statement.
theorem mul_whole (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    value (ColumnCount.cTwoPass x y).1=value x*value y ∧
    (ColumnCount.cTwoPass x y).1.length≤(mulReview x.length y.length).room ∧
    (ColumnCount.cTwoPass x y).2=(mulReview x.length y.length).gamma := by
  have ha:=canonical_minwidth hx
  exact ⟨by rw [ColumnCount.cTwoPass_correct x y (by omega),product_correct],
    mul_room_quote x y hx hy,mul_price_quote x y hx hy⟩
theorem div_long_whole (x y : List Bool) (hx : Canonical x) (hy : Canonical y)
    (hd : 0<value y) (hab : y.length≤x.length) :
    let r:=CountedDivision.sizedLongRun x y
    value x=value y*value r.1.1+value r.1.2 ∧ value r.1.2<value y ∧
    r.1.1.length+r.1.2.length+3≤(divLongReview x.length y.length).room ∧
    r.2≤(divLongReview x.length y.length).gamma := by
  have h:=CountedDivision.sized_long_eq x y (canonical_minwidth hy) hab
  have e:=euclidean x y hy hd
  have hr:=div_room_quote x y hx hy hd hab
  have hp:=div_long_price_quote x y hy hd hab
  rw [←CountedDivision.long_result x y hy hd hab] at e
  simp only [h]
  exact ⟨e.1,e.2,hr,hp⟩
theorem bits_whole (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    value (andRun x y).1=value x &&& value y ∧
    value (orRun x y).1=value x ||| value y ∧
    value (xorRun x y).1=value x ^^^ value y ∧
    value (leftRun x y).1=value x <<< value y ∧
    value (rightRun x y).1=value x >>> value y := by
  rw [(and_run x y hx hy).1,(or_run x y hx hy).1,(xor_run x y hx hy).1,
    (left_run x y hx).1,(right_run x y hx hy).1]
  exact ⟨band_correct x y,bor_correct x y,bxor_correct x y,shl_correct x y,shr_correct x y⟩
end PriceRows
end Digit
