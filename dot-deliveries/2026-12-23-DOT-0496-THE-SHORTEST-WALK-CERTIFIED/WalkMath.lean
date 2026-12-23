import Init
import Lean.Elab.Tactic.Omega
namespace CertifiedWalk
structure Edge where
  u : Nat
  v : Nat
  w : Int
inductive Walk (G : List Edge) : Nat → Nat → List Edge → Prop
  | nil (v : Nat) : Walk G v v []
  | cons {e : Edge} {t : Nat} {es : List Edge} :
      e ∈ G → Walk G e.v t es → Walk G e.u t (e :: es)
def cost : List Edge → Int
  | [] => 0
  | e :: es => e.w + cost es
theorem forward (S : Nat → Prop) {G : List Edge}
    (cl : ∀ e ∈ G, S e.u → S e.v) {s t es}
    (h : Walk G s t es) : S s → S t := by
  induction h with
  | nil => exact id
  | cons he _ ih => exact fun hs => ih (cl _ he hs)
theorem backward (T : Nat → Prop) {G : List Edge}
    (cl : ∀ e ∈ G, T e.v → T e.u) {s t es}
    (h : Walk G s t es) : T t → T s := by
  induction h with
  | nil => exact id
  | cons he _ ih => exact fun ht => cl _ he (ih ht)
theorem lower {G : List Edge} {S T : Nat → Prop} {P : Nat → Int}
    (f : ∀ e ∈ G, S e.u → S e.v)
    (b : ∀ e ∈ G, T e.v → T e.u)
    (ine : ∀ e ∈ G, S e.u → T e.u → S e.v → T e.v → P e.v - P e.u ≤ e.w)
    {s t es} (h : Walk G s t es) (hs : S s) (ht : T t) :
    P t - P s ≤ cost es := by
  induction h with
  | nil => simp [cost]
  | @cons e t es he hw ih =>
    have hv := f e he hs
    have tv := backward T b hw ht
    have tu := b e he tv
    have h1 := ine e he hs tu hv tv
    have h2 := ih hv ht
    simp only [cost]; omega
theorem shortest {G : List Edge} {S T : Nat → Prop} {P : Nat → Int}
    (f : ∀ e ∈ G, S e.u → S e.v)
    (b : ∀ e ∈ G, T e.v → T e.u)
    (ine : ∀ e ∈ G, S e.u → T e.u → S e.v → T e.v → P e.v - P e.u ≤ e.w)
    {s t es} (h : Walk G s t es) (hs : S s) (ht : T t)
    (tight : cost es = P t - P s) :
    ∀ other, Walk G s t other → cost es ≤ cost other := by
  intro other hw
  rw [tight]
  exact lower f b ine hw hs ht
theorem ineqEncoding (aa ab ba bb wa wb : Nat) :
    ba + ab + wb ≤ aa + wa + bb ↔
    ( (↑ba : Int) -  (↑bb : Int)) - ( (↑aa : Int) -  (↑ab : Int)) ≤  (↑wa : Int) -  (↑wb : Int) := by omega
theorem eqEncoding (a b c d : Nat) :
    a + d = b + c ↔ ( (↑a : Int) -  (↑b : Int)) = ( (↑c : Int) -  (↑d : Int)) := by omega
#print axioms shortest
#print axioms ineqEncoding
#print axioms eqEncoding
end CertifiedWalk
