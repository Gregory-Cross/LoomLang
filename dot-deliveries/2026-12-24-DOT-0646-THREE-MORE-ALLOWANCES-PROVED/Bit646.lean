import Common646
import LoomE3.Width
import Shelf.Code.Program
namespace LoomE3.Code646
open Common646 ShelfCode
set_option linter.unusedSimpArgs false

def cmpBill (B:Nat):Pair := ⟨4*B+4+4*bits (4*B+4),2⟩
def eqBill (B:Nat):Pair := ⟨5,0⟩ + cmpBill B
def xorBill (B:Nat):Pair := ⟨5,0⟩ + eqBill B
def unitBill : Pair := ⟨1,0⟩

theorem cmpQuote_le {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
    (compareQuote x y).price≤cmpBill B := by
  have hp : pw (bits x) (bits y) ≤ bits (4*B+4) := bits_mono (by omega)
  have hm : max (bits x) (bits y) ≤ B := by omega
  unfold compareQuote cmpBill Quote.price
  dsimp only
  split <;> simp only [Quote.known,Pair.le_def] <;> omega

theorem loc_bound {P:Program}{env:List Value}{s:Site}{i:Nat}{v:Value}(h:env[i]?=some v):
    BExpr P env (.loc s i) v unitBill :=
  ⟨_,computes_loc h,leR _⟩

theorem lit_bound {P:Program}{env:List Value}{s:Site}{v:Value}:
    BExpr P env (.lit s v) v unitBill :=
  ⟨_,computes_lit,leR _⟩

theorem compare_bound {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B)(s l r:Site):
    BExpr program [.nat x,.nat y] (.prim s .compare (.loc l 0) (.loc r 1))
      (orderOf x y) (unitBill+unitBill+cmpBill B) := by
  have hl : BExpr program [.nat x,.nat y] (.loc l 0) (.nat x) unitBill := loc_bound rfl
  have hr : BExpr program [.nat x,.nat y] (.loc r 1) (.nat y) unitBill := loc_bound rfl
  exact BExpr.prim (s:=s) (op:=.compare) hl hr (cmpQuote_le hx hy)

theorem eq_branch_budget (B:Nat):
    (unitBill+unitBill+cmpBill B)+unitBill≤eqBill B := by
  simp [eqBill,unitBill,cmpBill,Pair.le_def]
  omega

theorem xor_branch_budget (B:Nat):
    ((unitBill+(unitBill+⟨0,0⟩))+unitBill+eqBill B)+unitBill≤xorBill B := by
  simp [xorBill,eqBill,unitBill,cmpBill,Pair.le_def]
  omega

theorem eq_call {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
    BCall program 0 [.nat x,.nat y] (.case truth (if x=y then 1 else 0) .empty) (eqBill B) := by
  refine ⟨eqDef,eqBody,[.nat x,.nat y],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
  unfold eqBody
  have h:=compare_bound hx hy ⟨"eq","s1"⟩ ⟨"eq","s2"⟩ ⟨"eq","s3"⟩
  by_cases hlt:x<y
  · have hne:x≠y:=by omega
    rw [ite_eq_right hne]
    apply BExpr.weaken _ (eq_branch_budget B)
    apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
      (e':=.lit ⟨"eq","s4"⟩ (.case truth 0 .empty))
    · simp [orderOf,analyse,findArm,order,Value.empty,hlt,truth]
    · exact lit_bound
  · by_cases heq:x=y
    · rw [ite_eq_left heq]
      apply BExpr.weaken _ (eq_branch_budget B)
      apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
        (e':=.lit ⟨"eq","s5"⟩ (.case truth 1 .empty))
      · simp [orderOf,analyse,findArm,order,Value.empty,hlt,heq,truth]
      · exact lit_bound
    · rw [ite_eq_right heq]
      apply BExpr.weaken _ (eq_branch_budget B)
      apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
        (e':=.lit ⟨"eq","s6"⟩ (.case truth 0 .empty))
      · simp [orderOf,analyse,findArm,order,Value.empty,hlt,heq,truth]
      · exact lit_bound

theorem le_call {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
    BCall program 1 [.nat x,.nat y] (.case truth (if x≤y then 1 else 0) .empty) (eqBill B) := by
  refine ⟨leDef,leBody,[.nat x,.nat y],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
  unfold leBody
  have h:=compare_bound hx hy ⟨"le","s1"⟩ ⟨"le","s2"⟩ ⟨"le","s3"⟩
  by_cases hlt:x<y
  · have hh:x≤y:=by omega
    rw [ite_eq_left hh]
    apply BExpr.weaken _ (eq_branch_budget B)
    apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
      (e':=.lit ⟨"le","s4"⟩ (.case truth 1 .empty))
    · simp [orderOf,analyse,findArm,order,Value.empty,hlt,truth]
    · exact lit_bound
  · by_cases heq:x=y
    · have hh:x≤y:=by omega
      rw [ite_eq_left hh]
      apply BExpr.weaken _ (eq_branch_budget B)
      apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
        (e':=.lit ⟨"le","s5"⟩ (.case truth 1 .empty))
      · simp [orderOf,analyse,findArm,order,Value.empty,hlt,heq,truth]
      · exact lit_bound
    · have hh:¬x≤y:=by omega
      rw [ite_eq_right hh]
      apply BExpr.weaken _ (eq_branch_budget B)
      apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
        (e':=.lit ⟨"le","s6"⟩ (.case truth 0 .empty))
      · simp [orderOf,analyse,findArm,order,Value.empty,hlt,heq,truth]
      · exact lit_bound

theorem lt_call {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
    BCall program 2 [.nat x,.nat y] (.case truth (if x<y then 1 else 0) .empty) (eqBill B) := by
  refine ⟨ltDef,ltBody,[.nat x,.nat y],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
  unfold ltBody
  have h:=compare_bound hx hy ⟨"lt","s1"⟩ ⟨"lt","s2"⟩ ⟨"lt","s3"⟩
  by_cases hlt:x<y
  · rw [ite_eq_left hlt]
    apply BExpr.weaken _ (eq_branch_budget B)
    apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
      (e':=.lit ⟨"lt","s4"⟩ (.case truth 1 .empty))
    · simp [orderOf,analyse,findArm,order,Value.empty,hlt,truth]
    · exact lit_bound
  · rw [ite_eq_right hlt]
    by_cases heq:x=y
    · apply BExpr.weaken _ (eq_branch_budget B)
      apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
        (e':=.lit ⟨"lt","s5"⟩ (.case truth 0 .empty))
      · simp [orderOf,analyse,findArm,order,Value.empty,hlt,heq,truth]
      · exact lit_bound
    · apply BExpr.weaken _ (eq_branch_budget B)
      apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
        (e':=.lit ⟨"lt","s6"⟩ (.case truth 0 .empty))
      · simp [orderOf,analyse,findArm,order,Value.empty,hlt,heq,truth]
      · exact lit_bound

theorem xor_call {B x y:Nat}(hx:x<2)(hy:y<2)(hB:1≤B):
    BCall program 3 [.nat x,.nat y] (.nat ((x+y)%2)) (xorBill B) := by
  have hxB:bits x≤B:=by
    have h:=bits_mono (show x≤1 by omega)
    exact Nat.le_trans h (show bits 1≤B from hB)
  have hyB:bits y≤B:=by
    have h:=bits_mono (show y≤1 by omega)
    exact Nat.le_trans h (show bits 1≤B from hB)
  have a:BArgs program [.nat x,.nat y] [.loc ⟨"xor","s2"⟩ 0,.loc ⟨"xor","s3"⟩ 1]
      [.nat x,.nat y] (unitBill+(unitBill+⟨0,0⟩)) :=
    BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.nil _ _))
  have h:BExpr program [.nat x,.nat y] (.call ⟨"xor","s1"⟩ 0 [.loc ⟨"xor","s2"⟩ 0,.loc ⟨"xor","s3"⟩ 1])
      (.case truth (if x=y then 1 else 0) .empty) ((unitBill+(unitBill+⟨0,0⟩))+unitBill+eqBill B):=
    BExpr.call a (leR _) (eq_call hxB hyB)
  have hm:(x+y)%2=(if x=y then 0 else 1):=by
    have h1:x=0∨x=1:=by omega
    have h2:y=0∨y=1:=by omega
    rcases h1 with rfl|rfl <;> rcases h2 with rfl|rfl <;> decide
  refine ⟨xorDef,xorBody,[.nat x,.nat y],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
  unfold xorBody
  rw [hm]
  by_cases heq:x=y
  · rw [ite_eq_left heq]
    apply BExpr.weaken _ (xor_branch_budget B)
    apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
      (e':=.lit ⟨"xor","s5"⟩ (.nat 0))
    · simp [analyse,findArm,truth,Value.empty,heq]
    · exact lit_bound
  · rw [ite_eq_right heq]
    apply BExpr.weaken _ (xor_branch_budget B)
    apply BExpr.caseOf h (env':=[.tuple [],.nat x,.nat y])
      (e':=.lit ⟨"xor","s4"⟩ (.nat 1))
    · simp [analyse,findArm,truth,Value.empty,heq]
    · exact lit_bound

#print axioms eq_call
#print axioms le_call
#print axioms lt_call
#print axioms xor_call
end LoomE3.Code646
