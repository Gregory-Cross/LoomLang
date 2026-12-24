import LayoutAbstract
namespace LayoutAbstract
def a : Written := ⟨10,3,2,1⟩
def b : Written := ⟨11,8,4,1⟩
def nm (i:Nat) := i-10
def o := project nm a
def p := project nm b
example : bill (observe nm [a,b])=bill (observe nm [b,a]) := by decide
example : observe nm [a,b]≠observe nm [b,a] := by decide
example : observe nm [a,a]≠observe nm [a] := by decide
example : choose [(true,[o]),(true,[p])]=some [o] := rfl
example : choose [(true,[o]),(true,[p])]≠some [p] := by decide
example : observe (fun i=>i-110) ([a,b].map (renamed (fun i=>i+100)))=observe nm [a,b] := by decide
example : observe nm [a,b]≠observe nm [a,{b with value:=9}] := by decide
-- These valid weaker statements remain buildable, not equivalent to arbitrary sequence identity.
theorem weak_bill {name xs ys} (h : Related name xs ys) :
    (bill (observe name xs)).1=(bill ys).1 := congrArg Prod.fst (same_bill h)
theorem weak_name {xs ys} (h : Related nm xs ys) : observe nm xs=ys :=
    same_observations h
theorem weak_one {name a b} (h : Related name [a] [b]) :
    observe name [a]=[b] := same_observations h
theorem weak_first (body : List Obs) :
    choose [(true,body)]=some body := first_true body []
#print axioms weak_bill
#print axioms weak_name
#print axioms weak_one
#print axioms weak_first
end LayoutAbstract
