import LoomE3
namespace Dot0399
open LoomE3
-- Draft kernel tests; NOT RUN (exact toolchain archive does not safely fit).
def at_ (s : String) : Site := ⟨"main", s⟩
def prog (e : Expr) : Program := ⟨[], [⟨"main", 1, .plain e⟩], 0⟩
def ident := prog (.loc (at_ "r") 0)
def wrong := prog (.lit (at_ "z") (.nat 0))
def loop := prog (.call (at_ "call") 0 [.loc (at_ "r") 0])
def extra := prog (.letIn (at_ "let") (.loc (at_ "init") 0) (.loc (at_ "r") 0))
def invalid := prog (.loc (at_ "r") 1)
def held : Schedule := some ⟨ident.entrySite, 1, .hold, "test"⟩
def before : Schedule := some ⟨ident.entrySite, 1, .beforeQuote, "test"⟩
def committed : Schedule := some ⟨ident.entrySite, 1, .commit, "test"⟩

example : Returns ident (.nat 1) (.nat 1) ⟨2,0⟩ :=
  returns_of_computed (n := 20) (k := ⟨2,0⟩) rfl
example : Returns wrong (.nat 1) (.nat 0) ⟨2,0⟩ :=
  returns_of_computed (n := 20) (k := ⟨2,0⟩) rfl
example : ¬ Returns wrong (.nat 1) (.nat 1) ⟨2,0⟩ := by
  intro h
  have h0 : Returns wrong (.nat 1) (.nat 0) ⟨2,0⟩ :=
    returns_of_computed (n := 20) (k := ⟨2,0⟩) rfl
  obtain ⟨hbad, _⟩ := Returns.unique h h0
  cases hbad
example : ¬ Returns loop (.nat 1) (.nat 1) ⟨2,0⟩ :=
  not_returns_of_cut (n := 30) (k := ⟨2,0⟩) ⟨Nat.le_refl _, Nat.le_refl _⟩ rfl
example : ¬ Returns extra (.nat 1) (.nat 1) ⟨2,0⟩ :=
  not_returns_of_cut (n := 30) (k := ⟨2,0⟩) ⟨Nat.le_refl _, Nat.le_refl _⟩ rfl
example : Returns extra (.nat 1) (.nat 1) ⟨3,0⟩ :=
  returns_of_computed (n := 30) (k := ⟨3,0⟩) rfl
-- Exact finite traces can be separately displayed, without native_decide.
#eval runFor invalid none 30 (start (.nat 1) ⟨1,0⟩)
#eval runFor ident held 30 (start (.nat 1) ⟨0,0⟩)
#eval runFor ident held 30 (start (.nat 1) ⟨1,0⟩)
#eval runFor ident before 30 (start (.nat 1) ⟨0,0⟩)
#eval runFor ident committed 30 (start (.nat 1) ⟨1,0⟩)
#print axioms LoomE3.Behaves
#print axioms LoomE3.behaves_of_price
#print axioms LoomE3.behaves_of_finished
#print axioms LoomE3.Behaves.unique
#print axioms LoomE3.returns_of_computed
#print axioms LoomE3.not_returns_of_cut
end Dot0399
