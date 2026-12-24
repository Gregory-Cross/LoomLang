import CodeFaultFacts
import CodeFault0
import CodeFault1
import CodeFault2
import CodeFault3
import CodeFault4
namespace LoomE3.ShelfCode
open Invert CodeMath

theorem fault0Bad : ¬OrdinaryMeaning Fault0.x := by
  rintro ⟨n,G,d,w,l,h,_,_,_,_⟩
  simp [Fault0.x,Value.empty] at h

theorem fault1Bad : ¬OrdinaryMeaning Fault1.x := by
  apply NoMeaningTuple
  rintro ⟨_,hG,_,_⟩
  have h := (hG [2] (by simp)).2 2 (by simp)
  simp [Bit] at h

theorem fault2Bad : ¬OrdinaryMeaning Fault2.x := by
  apply NoMeaningTuple
  simp

theorem weightLength {n:Nat} {w:List Nat} (hw:Good n w) : weight w≤n := by
  have h := hw.1
  subst n
  induction w with
  | nil => decide
  | cons a w ih =>
    have ha := hw.2 a (by simp)
    have ht := ih ⟨rfl,fun x hx=>hw.2 x (by simp [hx])⟩
    unfold Bit at ha
    simp [weight] at ht ⊢
    omega

theorem fault3Bad : ¬OrdinaryMeaning Fault3.x := by
  apply NoMeaningTuple
  rintro ⟨_,hG,⟨w,hw,hweight⟩,_⟩
  have hb := weightLength (spanGood hG hw)
  omega

theorem fault4Bad : ¬OrdinaryMeaning Fault4.x := by
  apply NoMeaningTuple
  rintro ⟨_,_,_,hl⟩
  have hs : rowSpan 3 [[1,1,1],[1,0,0]] [1,0,0] := by
    unfold rowSpan
    exact Span.add (rfl : ([[1,1,1],[1,0,0]] : List (List Nat))[1]?=some [1,0,0]) (Span.skip Span.zero)
  have hh := hl [1,0,0] hs (by decide)
  exact (by decide : ¬3≤weight [1,0,0]) hh

theorem fault0Counter : ¬(∀ v σ grant out,Runs Fault0.mutant σ v grant out→out.result=.returned yes→OrdinaryMeaning v) := counterFrom fault0Bad Fault0.mutatedFalseYes
theorem fault1Counter : ¬(∀ v σ grant out,Runs Fault1.mutant σ v grant out→out.result=.returned yes→OrdinaryMeaning v) := counterFrom fault1Bad Fault1.mutatedFalseYes
theorem fault2Counter : ¬(∀ v σ grant out,Runs Fault2.mutant σ v grant out→out.result=.returned yes→OrdinaryMeaning v) := counterFrom fault2Bad Fault2.mutatedFalseYes
theorem fault3Counter : ¬(∀ v σ grant out,Runs Fault3.mutant σ v grant out→out.result=.returned yes→OrdinaryMeaning v) := counterFrom fault3Bad Fault3.mutatedFalseYes
theorem fault4Counter : ¬(∀ v σ grant out,Runs Fault4.mutant σ v grant out→out.result=.returned yes→OrdinaryMeaning v) := counterFrom fault4Bad Fault4.mutatedFalseYes
#print axioms fault0Counter
#print axioms fault1Counter
#print axioms fault2Counter
#print axioms fault3Counter
#print axioms fault4Counter
end LoomE3.ShelfCode
