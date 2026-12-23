import Std
namespace Card470Math
/-- A walk in a finite or infinite graph, represented by finite steps. -/
inductive Walk (edge : Nat → Nat → Int → Prop) : Nat → Nat → Int → Prop where
 | nil (v) : Walk edge v v 0
 | cons {u v t w c} : edge u v w → Walk edge v t c → Walk edge u t (w+c)

theorem forward {edge : Nat → Nat → Int → Prop} (S : Nat → Prop)
    (closed : ∀ u v w, edge u v w → S u → S v)
    {s t c} (path : Walk edge s t c) (hs : S s) : S t := by
 induction path with
 | nil v => exact hs
 | @cons u v t w c he hp ih => exact ih (closed u v w he hs)

theorem backward {edge : Nat → Nat → Int → Prop} (T : Nat → Prop)
    (closed : ∀ u v w, edge u v w → T v → T u)
    {s t c} (path : Walk edge s t c) (ht : T t) : T s := by
 induction path with
 | nil v => exact ht
 | @cons u v t w c he hp ih => exact closed u v w he (ih ht)

theorem lower {edge : Nat → Nat → Int → Prop} (S T : Nat → Prop) (P : Nat → Int)
    (sclosed : ∀ u v w, edge u v w → S u → S v)
    (tclosed : ∀ u v w, edge u v w → T v → T u)
    (ineq : ∀ u v w, edge u v w → S u → T u → S v → T v → P v - P u ≤ w)
    {s t c} (path : Walk edge s t c) (hs : S s) (ht : T t) : P t - P s ≤ c := by
 induction path with
 | nil v => omega
 | @cons u v t w c he hp ih =>
   have hsv := sclosed u v w he hs
   have htv := backward T tclosed hp ht
   have htu := tclosed u v w he htv
   have h1 := ineq u v w he hs htu hsv htv
   have h2 := ih hsv ht
   omega

theorem minimum {edge : Nat → Nat → Int → Prop} (S T : Nat → Prop) (P : Nat → Int)
    (sclosed : ∀ u v w, edge u v w → S u → S v)
    (tclosed : ∀ u v w, edge u v w → T v → T u)
    (ineq : ∀ u v w, edge u v w → S u → T u → S v → T v → P v - P u ≤ w)
    {s t} (hs : S s) (ht : T t)
    (attains : Walk edge s t (P t - P s)) :
    Walk edge s t (P t - P s) ∧ ∀ c, Walk edge s t c → P t - P s ≤ c :=
  ⟨attains,fun _ h => lower S T P sclosed tclosed ineq h hs ht⟩

def plantGraph (u v : Nat) (w : Int) : Prop := u=1 ∧ v=2 ∧ (w=1 ∨ w=2)
theorem plantWrong : ¬ (Walk plantGraph 1 2 2 ∧ ∀ c, Walk plantGraph 1 2 c → 2 ≤ c) := by
 intro h
 have hcheap : Walk plantGraph 1 2 (1+0) := Walk.cons (⟨rfl, rfl, Or.inl rfl⟩ : plantGraph 1 2 1) (.nil 2)
 have hc := h.2 _ hcheap
 omega

#print axioms forward
#print axioms backward
#print axioms minimum
#print axioms plantWrong
end Card470Math
