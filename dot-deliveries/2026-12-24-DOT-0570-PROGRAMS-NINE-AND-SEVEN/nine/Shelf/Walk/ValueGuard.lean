import Shelf.Walk.ValueOuter
namespace LoomE3.ShortestShelf
set_option maxRecDepth 30000
set_option linter.unusedSimpArgs false
theorem guard_value {call:Nat→List Value→Option Value} {env:List Value} {s:Site} {e e0 e1:Expr} :
    ev call env (.caseOf s e truth [(0,e0),(1,e1)] none) =
    (ev call env e).bind (fun w => onCase truth w (fun v j => if j=0 then ev call (v::env) e0 else if j=1 then ev call (v::env) e1 else none)) := by
  rw [ev_on]
  congr 1
  funext w
  cases w <;> simp [onCase,evArms,eq_comm]
theorem guard_bool {call:Nat→List Value→Option Value} {env:List Value} {e0 e1:Expr} (b:Bool) :
    (onCase truth (Edges.bool b) (fun v j => if j=0 then ev call (v::env) e0 else if j=1 then ev call (v::env) e1 else none)) =
    if b then ev call (.empty::env) e1 else ev call (.empty::env) e0 := by cases b <;> rfl
theorem guard_if {call:Nat→List Value→Option Value} {env:List Value} {s:Site} {e e0 e1:Expr} {b:Bool}
    (h:ev call env e=some (Edges.bool b)) :
    ev call env (.caseOf s e truth [(0,e0),(1,e1)] none) =
      if b then ev call (.empty::env) e1 else ev call (.empty::env) e0 := by
  rw [guard_value,h,Option.bind_some,guard_bool]
theorem let_value {call:Nat→List Value→Option Value} {env:List Value} {s:Site} {e f:Expr} {v:Value}
    (h:ev call env e=some v) :
    ev call env (.letIn s e f) = ev call (v::env) f := by rw [ev_let,h,Option.bind_some]
theorem guard_none {call:Nat→List Value→Option Value} {env:List Value} {e0 e1:Expr} :
    (onCase truth .none (fun v j => if j=0 then ev call (v::env) e0 else if j=1 then ev call (v::env) e1 else none)) = some .none := rfl
theorem ev_caseForm {call:Nat→List Value→Option Value} {env:List Value} {s:Site} {c:Choice} {j:Nat} {e:Expr} :
    ev call env (.cas s c j e) = (ev call env e).bind (fun v=>some (.case c j v)) := by rw [ev]
end LoomE3.ShortestShelf
