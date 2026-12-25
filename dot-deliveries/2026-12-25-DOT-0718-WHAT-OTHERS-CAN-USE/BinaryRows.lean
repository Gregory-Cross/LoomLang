import Init
/- Source: pinned LoomLang 453d10caa73a59fa16b893730e28b30c877635e7; see extraction map.
Rows/Math.lean
Standalone mathematical port; original mathematical definitions/proofs retained. -/
/- Pure GF(2) rows, no Loom, no evaluator. A row is a natural whose
   low n bits are coefficients and bit n is its augmented right side. -/
namespace RowsMath
def bitNat (b:Bool) : Nat := if b then 1 else 0
def dot : Nat→Nat→Nat→Bool
  | 0,_,_=>false
  | n+1,r,x=>dot n r x ^^ (r.testBit n && x.testBit n)
def parity : Nat→Nat→Bool
  | 0,_=>false
  | n+1,z=>parity n z ^^ z.testBit n
def combine : List Nat→Nat→Nat
  | [],_=>0
  | r::rs,y=>(if y.testBit 0 then r else 0) ^^^ combine rs (y >>> 1)
def Solves (n:Nat) (rs:List Nat) (x:Nat) : Prop :=
  x<2^n ∧ ∀ r∈rs,dot n r x=r.testBit n
def Inconsistent (n:Nat) (rs:List Nat) : Prop := ¬∃ x,Solves n rs x

theorem bitNat_inj {a b:Bool} (h:bitNat a=bitNat b) : a=b := by
  cases a <;> cases b <;> simp [bitNat] at h ⊢
theorem bitNat_low (z:Nat) : bitNat (z.testBit 0)=z&&&1 := by
  by_cases h:z%2=1 <;> simp [bitNat,Nat.testBit_zero,Nat.and_one_is_mod,h] <;> omega
theorem bitNat_rhs (r n:Nat) : bitNat (r.testBit n)=(r>>>n)&&&1 := by
  rw [← bitNat_low,Nat.testBit_shiftRight,Nat.add_zero]

theorem dot_parity (n r x:Nat) : dot n r x=parity n (r&&&x) := by
  induction n with
  | zero=>rfl
  | succ n ih=>simp only [dot,parity,ih,Nat.testBit_and]
theorem xor_bool_assoc (a b c:Bool) : ((a^^b)^^c)=(a^^(b^^c)) := by cases a <;> cases b <;> cases c <;> decide
/-- XOR distributes over a selected coordinate dot product. -/
theorem dot_xor (n a b x:Nat) : dot n (a^^^b) x=(dot n a x ^^ dot n b x) := by
  induction n with
  | zero=>rfl
  | succ n ih=>
    simp only [dot,ih,Nat.testBit_xor]
    cases dot n a x <;> cases dot n b x <;> cases a.testBit n <;> cases b.testBit n <;> cases x.testBit n <;> decide

theorem dot_zero (n x:Nat) : dot n 0 x=false := by
  induction n with
  | zero=>rfl
  | succ n ih=>simp [dot,ih]
theorem dot_powBelow (n k x:Nat) (h:n≤k) : dot n (2^k) x=false := by
  induction n with
  | zero=>rfl
  | succ n ih=>
    simp [dot,ih (by omega),Nat.testBit_two_pow_of_ne (by omega : k≠n)]
theorem combine_agrees (n:Nat) (rs:List Nat) (x y:Nat)
    (h:∀ r∈rs,dot n r x=r.testBit n) :
    dot n (combine rs y) x=(combine rs y).testBit n := by
  induction rs generalizing y with
  | nil=>simp [combine,dot_zero]
  | cons r rs ih=>
    have hr:=h r (by simp)
    have ht:∀ r'∈rs,dot n r' x=r'.testBit n:=fun r' hm=>h r' (by simp [hm])
    have hk:=ih (y>>>1) ht
    simp only [combine]
    by_cases hb:y.testBit 0=true
    · simp [hb,dot_xor,hr,hk,Nat.testBit_xor]
    · have hbf:y.testBit 0=false:=by cases hs:y.testBit 0 <;> simp_all
      simp [hbf,hk]
/-- One row-selection contradiction excludes every solution, not just tested x. -/
theorem contradiction_sound (n:Nat) (rs:List Nat) (y:Nat)
    (h:combine rs y=2^n) : Inconsistent n rs := by
  rintro ⟨x,hx,he⟩
  have hh:=combine_agrees n rs x y he
  rw [h,dot_powBelow n n x (Nat.le_refl _),Nat.testBit_two_pow_self] at hh
  contradiction

theorem combine_step (r:Nat) (rs:List Nat) (y a:Nat) :
    (a^^^combine (r::rs) y) = ((a^^^(if y.testBit 0 then r else 0))^^^combine rs (y>>>1)) := by
  rw [combine,Nat.xor_assoc]
end RowsMath

example : RowsMath.Inconsistent 1 [1,3] := RowsMath.contradiction_sound 1 [1,3] 3 (by decide)
#print axioms RowsMath.contradiction_sound

namespace RowsMath

def Span (rs : List Nat) (z : Nat) : Prop :=
  ∃ y < 2^rs.length, combine rs y = z

theorem bitNat_bound (b:Bool) : bitNat b < 2 := by cases b <;> decide

theorem selector_cons (r : Nat) (rs : List Nat) (y : Nat) (b : Bool) :
    combine (r::rs) (2*y+bitNat b) = (if b then r else 0) ^^^ combine rs y := by
  have hlow : (2*y+bitNat b).testBit 0 = b := by
    cases b <;> simp [bitNat,Nat.testBit_zero] <;> omega
  have hshr : (2*y+bitNat b) >>> 1 = y := by
    rw [Nat.shiftRight_eq_div_pow]
    simp only [Nat.pow_one]
    have := bitNat_bound b
    omega
  simp [combine,hlow,hshr]

theorem span_cons {rs : List Nat} {z r : Nat} (hz : Span rs z) (b : Bool) :
    Span (r::rs) ((if b then r else 0) ^^^ z) := by
  obtain ⟨y,hy,hz⟩ := hz
  refine ⟨2*y+bitNat b,?_,by rw [selector_cons,hz]⟩
  simp only [List.length_cons,Nat.pow_succ]
  have := bitNat_bound b
  omega

theorem span_zero (rs:List Nat) : Span rs 0 := by
  induction rs with
  | nil => exact ⟨0,by decide,rfl⟩
  | cons r rs ih => simpa using span_cons (r:=r) ih false

theorem span_member (rs:List Nat) (r:Nat) (hr:r∈rs) : Span rs r := by
  induction rs with
  | nil => simp at hr
  | cons q qs ih =>
    simp only [List.mem_cons] at hr
    rcases hr with rfl | hr
    · simpa using span_cons (r:=r) (span_zero qs) true
    · simpa using span_cons (r:=q) (ih hr) false

theorem xor_select (r a b:Nat) (s t:Bool) :
    ((if s then r else 0)^^^a) ^^^ ((if t then r else 0)^^^b) =
    (if s^^t then r else 0)^^^(a^^^b) := by
  apply Nat.eq_of_testBit_eq
  intro i
  cases s <;> cases t <;> simp [Nat.testBit_xor]
  all_goals cases r.testBit i <;> cases a.testBit i <;> cases b.testBit i <;> decide

theorem span_xor (rs:List Nat) {a b:Nat} (ha:Span rs a) (hb:Span rs b) :
    Span rs (a^^^b) := by
  induction rs generalizing a b with
  | nil =>
    obtain ⟨y,_,rfl⟩:=ha
    obtain ⟨z,_,rfl⟩:=hb
    simpa [combine] using span_zero []
  | cons r rs ih =>
    obtain ⟨y,hy,rfl⟩:=ha
    obtain ⟨z,hz,rfl⟩:=hb
    have hy' : y>>>1 < 2^rs.length := by
      rw [Nat.shiftRight_eq_div_pow]
      simp [Nat.pow_succ] at hy
      omega
    have hz' : z>>>1 < 2^rs.length := by
      rw [Nat.shiftRight_eq_div_pow]
      simp [Nat.pow_succ] at hz
      omega
    have hs := ih ⟨_,hy',rfl⟩ ⟨_,hz',rfl⟩
    have he := span_cons (r:=r) hs (y.testBit 0 ^^ z.testBit 0)
    simp only [combine]
    rw [xor_select]
    exact he

theorem span_combine (rs qs:List Nat) (h : ∀ r∈qs, Span rs r) (y:Nat) :
    Span rs (combine qs y) := by
  induction qs generalizing y with
  | nil => exact span_zero rs
  | cons r qs ih =>
    rw [combine]
    apply span_xor
    · split
      · exact h r (by simp)
      · exact span_zero rs
    · exact ih (fun q hq => h q (by simp [hq])) _

/-- Low coefficient elimination. -/
def elim (p r : Nat) := if r.testBit 0 then r^^^p else r

theorem elim_even (p r:Nat) (hp : r.testBit 0=true → p.testBit 0=true) :
    (elim p r).testBit 0=false := by
  cases h:r.testBit 0
  · simpa only [elim,h,ite_false]
  · simp only [elim,h,ite_true,Nat.testBit_xor,hp h,Bool.xor_self]

theorem shift_combine (rs:List Nat) (y:Nat) :
    combine (rs.map (·>>>1)) y = (combine rs y)>>>1 := by
  induction rs generalizing y with
  | nil => simp [combine]
  | cons r rs ih =>
    simp only [List.map_cons,combine,ih,Nat.shiftRight_xor_distrib]
    split <;> simp

theorem combine_even (rs:List Nat) (h : ∀ r∈rs, r.testBit 0=false) (y:Nat) :
    (combine rs y).testBit 0=false := by
  induction rs generalizing y with
  | nil => simp [combine]
  | cons r rs ih =>
    have hr := h r (by simp)
    have ht := ih (fun q hq => h q (by simp [hq])) (y>>>1)
    cases hb:y.testBit 0
    · rw [combine,hb]
      change (0 ^^^ combine rs (y>>>1)).testBit 0=false
      rwa [Nat.zero_xor]
    · simp only [combine,hb,ite_true,Nat.testBit_xor,hr,ht,Bool.false_xor]

theorem dot_shift (n r z:Nat) (b:Bool) :
    dot (n+1) r (2*z+bitNat b) =
      (dot n (r>>>1) z ^^ (r.testBit 0 && b)) := by
  have hlo : (2*z+bitNat b).testBit 0=b := by
    cases b <;> simp [bitNat,Nat.testBit_zero] <;> omega
  have hshr : (2*z+bitNat b)>>>1=z := by
    rw [Nat.shiftRight_eq_div_pow]
    simp only [Nat.pow_one]
    have := bitNat_bound b
    omega
  induction n with
  | zero => simp [dot,hlo]
  | succ n ih =>
    simp only [dot] at ih ⊢
    rw [ih]
    have hhigh : (2*z+bitNat b).testBit (n+1) = z.testBit n := by
      have hh := congrArg (fun v:Nat=>v.testBit n) hshr
      simpa only [Nat.testBit_shiftRight,Nat.add_comm 1 n] using hh
    simp only [hhigh,Nat.testBit_shiftRight,Nat.add_comm 1 n]
    cases dot n (r>>>1) z <;> cases r.testBit 0 <;> cases b <;>
      cases r.testBit (n+1) <;> cases z.testBit n <;> decide

theorem xor_agrees (n p r x : Nat)
    (hp:dot n p x=p.testBit n) (he:dot n (r^^^p) x=(r^^^p).testBit n) :
    dot n r x=r.testBit n := by
  rw [dot_xor,hp,Nat.testBit_xor] at he
  generalize dot n r x=a at he ⊢
  generalize r.testBit n=b at he ⊢
  generalize p.testBit n=c at he
  cases a <;> cases b <;> cases c <;> simp_all

theorem lift_solution (n:Nat) (rs:List Nat) (p z:Nat)
    (hp : ∀ r∈rs, r.testBit 0=true → p.testBit 0=true)
    (hz : Solves n ((rs.map (elim p)).map (·>>>1)) z) : ∃ x, Solves (n+1) rs x := by
  let b := (p>>>1).testBit n ^^ dot n (p>>>1) z
  let x := 2*z+bitNat b
  have hx : x<2^(n+1) := by
    simp only [x,Nat.pow_succ]
    have := bitNat_bound b
    have hh := hz.1
    omega
  have hpa (hl:p.testBit 0=true) : dot (n+1) p x=p.testBit (n+1) := by
    rw [show x=2*z+bitNat b from rfl,dot_shift,hl]
    simp only [Bool.true_and,b,Nat.testBit_shiftRight,Nat.add_comm 1 n]
    cases dot n (p>>>1) z <;> cases p.testBit (n+1) <;> decide
  refine ⟨x,hx,?_⟩
  intro r hr
  have hmem : elim p r >>>1 ∈ (rs.map (elim p)).map (·>>>1) :=
    List.mem_map.mpr ⟨_,List.mem_map.mpr ⟨_,hr,rfl⟩,rfl⟩
  have he := hz.2 _ hmem
  have heven := elim_even p r (hp r hr)
  have hrow : dot (n+1) (elim p r) x=(elim p r).testBit (n+1) := by
    rw [show x=2*z+bitNat b from rfl,dot_shift,heven,he]
    simp [Nat.testBit_shiftRight,Nat.add_comm 1 n]
  cases hlow:r.testBit 0
  · simpa [elim,hlow] using hrow
  · exact xor_agrees _ p r x (hpa (hp r hr hlow)) (by simpa [elim,hlow] using hrow)

theorem inconsistent_has_combination (n : Nat) (rs : List Nat)
    (hr : ∀ r ∈ rs, r < 2^(n+1)) (h : Inconsistent n rs) :
    ∃ y < 2^rs.length, combine rs y = 2^n := by
  induction n generalizing rs with
  | zero =>
    by_cases hex:∃ r∈rs, r=1
    · obtain ⟨r,hm,rfl⟩:=hex
      simpa [Span] using span_member rs 1 hm
    · exfalso
      apply h
      refine ⟨0,by decide,?_⟩
      intro r hm
      have h1 := hr r hm
      have h2 : r≠1:=fun hh=>hex ⟨r,hm,hh⟩
      have hr0:r=0:=by simp at h1;omega
      simp [hr0,dot]
  | succ n ih =>
    classical
    have hp : ∃ p, Span rs p ∧ p<2^(n+2) ∧
        ∀ r∈rs,r.testBit 0=true → p.testBit 0=true := by
      by_cases hh:∃ r∈rs,r.testBit 0=true
      · obtain ⟨r,hm,hb⟩:=hh
        exact ⟨r,span_member rs r hm,hr r hm,fun _ _ _=>hb⟩
      · exact ⟨0,span_zero rs,Nat.two_pow_pos _,fun r hm hb=>False.elim (hh ⟨r,hm,hb⟩)⟩
    obtain ⟨p,hsp,hpb,hp⟩:=hp
    let ts := rs.map (elim p)
    have hspan : ∀ t∈ts, Span rs t := by
      intro t ht
      obtain ⟨r,hm,rfl⟩:=List.mem_map.mp ht
      unfold elim
      split
      · exact span_xor rs (span_member rs r hm) hsp
      · exact span_member rs r hm
    have heven : ∀ t∈ts,t.testBit 0=false := by
      intro t ht
      obtain ⟨r,hm,rfl⟩:=List.mem_map.mp ht
      exact elim_even p r (hp r hm)
    have hbound : ∀ t∈ts,t<2^(n+2) := by
      intro t ht
      obtain ⟨r,hm,rfl⟩:=List.mem_map.mp ht
      unfold elim
      split
      · exact Nat.xor_lt_two_pow (hr r hm) hpb
      · exact hr r hm
    have hsmall : ∀ t∈ts.map (·>>>1),t<2^(n+1) := by
      intro t ht
      obtain ⟨r,hm,rfl⟩:=List.mem_map.mp ht
      have hb := hbound r hm
      rw [Nat.shiftRight_eq_div_pow]
      simp [Nat.pow_succ] at hb
      omega
    have hinc : Inconsistent n (ts.map (·>>>1)) := by
      intro hh
      obtain ⟨z,hz⟩:=hh
      exact h (lift_solution n rs p z hp hz)
    obtain ⟨y,hy,he⟩:=ih _ hsmall hinc
    rw [shift_combine] at he
    have hz := span_combine rs ts hspan y
    have hlow := combine_even ts heven y
    have heq : combine ts y=2^(n+1) := by
      apply Nat.eq_of_testBit_eq
      intro i
      cases i with
      | zero => rw [hlow,Nat.testBit_two_pow_of_ne (by omega : n+1≠0)]
      | succ i =>
        have hh := congrArg (fun v:Nat=>v.testBit i) he
        simpa [Nat.testBit_shiftRight,Nat.testBit_two_pow,Nat.add_comm 1 i] using hh
    simpa [Span,heq] using hz

end RowsMath

theorem RowsMath.inconsistent_iff_selector (n : Nat) (rs : List Nat)
    (hr : ∀ r ∈ rs, r < 2^(n+1)) :
    Inconsistent n rs ↔ ∃ y < 2^rs.length, combine rs y = 2^n := by
  constructor
  · exact inconsistent_has_combination n rs hr
  · rintro ⟨y, _, hy⟩
    exact contradiction_sound n rs y hy
#print axioms RowsMath.inconsistent_iff_selector
