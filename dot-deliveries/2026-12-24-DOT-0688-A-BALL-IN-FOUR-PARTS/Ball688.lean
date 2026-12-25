import Init.Data.Rat.Lemmas
import Lean

namespace Ball688
set_option maxHeartbeats 3000000

def gram (a b c : Rat) : Rat :=
  3*(a*a+b*b+c*c)-2*(a*b+b*c+c*a)

theorem sq_nonneg (a:Rat) : 0≤a*a := by
  by_cases h:0≤a
  · exact Rat.mul_nonneg h h
  · have ha : 0≤-a := by grind
    have h' := Rat.mul_nonneg ha ha
    grind

theorem sq_le {a b:Rat}(ha:0≤a)(hab:a≤b):a*a≤b*b := by
  have hb:0≤b:=Rat.le_trans ha hab
  have h1:=Rat.mul_le_mul_of_nonneg_left hab ha
  have h2:=Rat.mul_le_mul_of_nonneg_right hab hb
  grind

theorem gram_nonneg (a b c:Rat):0≤gram a b c:=by
  have h1:=sq_nonneg (a+b-c)
  have h2:=sq_nonneg (a-b+c)
  have h3:=sq_nonneg (-a+b+c)
  unfold gram
  grind

theorem box_sq {d s:Rat}(h1:-s≤d)(h2:d≤s): d*d≤s*s:=by
  have h:=Rat.mul_nonneg (show 0≤s-d by grind) (show 0≤s+d by grind)
  grind

theorem corner_first (d e f s:Rat)(h1:-s≤d)(h2:d≤s):
    gram d e f≤gram s e f ∨ gram d e f≤gram (-s) e f := by
  have hs:=box_sq h1 h2
  by_cases h:0≤e+f
  · right
    have h':=Rat.mul_nonneg (show 0≤d+s by grind) h
    unfold gram
    grind
  · left
    have h':=Rat.mul_nonneg (show 0≤s-d by grind) (show 0≤-(e+f) by grind)
    unfold gram
    grind

theorem gram_rotate (a b c:Rat):gram a b c=gram b c a:=by unfold gram; grind

theorem gram_swap (a b c:Rat):gram a b c=gram b a c:=by unfold gram; grind

theorem gram_neg (a b c:Rat):gram (-a) (-b) (-c)=gram a b c:=by unfold gram; grind

theorem corner_second (d e f s:Rat)(h1:-s≤e)(h2:e≤s):
    gram d e f≤gram d s f ∨ gram d e f≤gram d (-s) f := by
  simpa only [gram_swap d e f,gram_swap d s f,gram_swap d (-s) f] using corner_first e d f s h1 h2

theorem corner_third (d e f s:Rat)(h1:-s≤f)(h2:f≤s):
    gram d e f≤gram d e s ∨ gram d e f≤gram d e (-s) := by
  simpa only [gram_rotate d e f,gram_rotate d e s,gram_rotate d e (-s),
    gram_rotate e f d,gram_rotate e s d,gram_rotate e (-s) d] using corner_first f d e s h1 h2

theorem exists_corner (d e f a b c:Rat)
    (hd:-a≤d ∧ d≤a)(he:-b≤e ∧ e≤b)(hf:-c≤f ∧ f≤c):
    ∃ x y z, (x=a ∨ x= -a) ∧ (y=b ∨ y= -b) ∧ (z=c ∨ z= -c) ∧ gram d e f≤gram x y z := by
  obtain ⟨x,hx,hx'⟩ : ∃ x,(x=a ∨ x= -a) ∧ gram d e f≤gram x e f := by
    rcases corner_first d e f a hd.1 hd.2 with h|h
    · exact ⟨a,Or.inl rfl,h⟩
    · exact ⟨-a,Or.inr rfl,h⟩
  obtain ⟨y,hy,hy'⟩ : ∃ y,(y=b ∨ y= -b) ∧ gram x e f≤gram x y f := by
    rcases corner_second x e f b he.1 he.2 with h|h
    · exact ⟨b,Or.inl rfl,h⟩
    · exact ⟨-b,Or.inr rfl,h⟩
  rcases corner_third x y f c hf.1 hf.2 with h|h
  · exact ⟨x,y,c,hx,hy,Or.inl rfl,Rat.le_trans hx' (Rat.le_trans hy' h)⟩
  · exact ⟨x,y,-c,hx,hy,Or.inr rfl,Rat.le_trans hx' (Rat.le_trans hy' h)⟩

-- The one-versus-two corner has an exact sum-of-squares bound.
theorem one_corner (a b c:Rat):
    3*(gram (-a) b c-gram a b c)*(gram (-a) b c-gram a b c) ≤
      (gram (-a) b c+gram a b c)*(gram (-a) b c+gram a b c) := by
  have h0:=sq_nonneg a
  have h1:=sq_nonneg (b+c)
  have h2:=sq_nonneg (b-c)
  have h3:=sq_nonneg (3*a*a-(b+c)*(b+c))
  have h4 : 0≤2*(3*a*a+(b+c)*(b+c)) := by grind
  have h5 : 2*(3*a*a+(b+c)*(b+c)) ≤ gram (-a) b c+gram a b c := by
    unfold gram
    grind
  have h6:=sq_le h4 h5
  unfold gram at *
  grind

theorem same_corner (a b c:Rat):
    3*(gram a b c-gram a b c)*(gram a b c-gram a b c) ≤
      (gram a b c+gram a b c)*(gram a b c+gram a b c) := by
  have h:=sq_nonneg (gram a b c+gram a b c)
  grind

theorem all_corners (a b c x y z:Rat)
    (hx:x=a ∨ x= -a)(hy:y=b ∨ y= -b)(hz:z=c ∨ z= -c):
    3*(gram x y z-gram a b c)*(gram x y z-gram a b c) ≤
      (gram x y z+gram a b c)*(gram x y z+gram a b c) := by
  rcases hx with hx|hx <;> rcases hy with hy|hy <;> rcases hz with hz|hz <;> rw [hx,hy,hz]
  · exact same_corner a b c
  · simpa only [gram_rotate a b (-c),gram_rotate b (-c) a,gram_rotate a b c,gram_rotate b c a] using one_corner c a b
  · simpa only [gram_swap a (-b) c,gram_swap a b c] using one_corner b a c
  · rw [show gram a (-b) (-c)=gram (-a) b c by simpa only [Rat.neg_neg] using gram_neg (-a) b c]
    exact one_corner a b c
  · exact one_corner a b c
  · rw [show gram (-a) b (-c)=gram a (-b) c by simpa only [Rat.neg_neg] using gram_neg a (-b) c]
    simpa only [gram_swap a (-b) c,gram_swap a b c] using one_corner b a c
  · rw [show gram (-a) (-b) c=gram a b (-c) by simpa only [Rat.neg_neg] using gram_neg a b (-c)]
    simpa only [gram_rotate a b (-c),gram_rotate b (-c) a,gram_rotate a b c,gram_rotate b c a] using one_corner c a b
  · rw [gram_neg]
    exact same_corner a b c

-- Transport the inequality from a larger corner distance D' to D.
theorem shrink (S D E:Rat)(hS:0≤S)(hSD:S≤D)(hDE:D≤E)
    (hE:3*(E-S)*(E-S)≤(E+S)*(E+S)):
    3*(D-S)*(D-S)≤(D+S)*(D+S):=by
  by_cases hzero:E+S=0
  · have hD: D=S := by grind
    rw [hD]
    have h:=sq_nonneg (S+S)
    grind
  · have hpos:0<E+S:=by grind
    have hcross : (D-S)*(E+S)≤(E-S)*(D+S):=by
      have h:=Rat.mul_nonneg hS (show 0≤E-D by grind)
      grind
    have hleft : 0≤(D-S)*(E+S):= Rat.mul_nonneg (by grind) (by grind)
    have hsquare:=sq_le hleft hcross
    have h3 := Rat.mul_le_mul_of_nonneg_left hsquare (show 0≤(3:Rat) by decide)
    have h4 := Rat.mul_le_mul_of_nonneg_right hE (sq_nonneg (D+S))
    have h5: (3*(D-S)*(D-S))*((E+S)*(E+S))≤((D+S)*(D+S))*((E+S)*(E+S)) := by grind
    have hh:0<(E+S)*(E+S):=Rat.mul_pos hpos hpos
    exact Rat.le_of_mul_le_mul_right h5 hh

theorem box_bound (d e f a b c:Rat)
    (hd:-a≤d ∧ d≤a)(he:-b≤e ∧ e≤b)(hf:-c≤f ∧ f≤c)
    (h:gram a b c≤gram d e f):
    3*(gram d e f-gram a b c)*(gram d e f-gram a b c) ≤
      (gram d e f+gram a b c)*(gram d e f+gram a b c):=by
  obtain ⟨x,y,z,hx,hy,hz,hle⟩:=exists_corner d e f a b c hd he hf
  exact shrink _ _ _ (gram_nonneg a b c) h hle (all_corners a b c x y z hx hy hz)

end Ball688
