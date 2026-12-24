import Shelf4.Flow.Program
namespace LoomE4.FlowShelf
open FlowGenerated
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def flag (b:Bool) : Value := .nat (if b then 1 else 0)
def eqV : Value→Value→Value
 | .nat a,.nat b=>flag (a==b)
 | _,_=>.none
def ltV : Value→Value→Value
 | .nat a,.nat b=>flag (decide (a<b))
 | _,_=>.none
def leV : Value→Value→Value
 | .nat a,.nat b=>flag (decide (a≤b))
 | _,_=>.none
def pick (x : Value) (y z : Option Value) : Option Value :=
 match x with
 | .nat n=>if n=1 then y else z
 | _=>some .none
def get (x:Value)(i:Nat):Value := (getEvent x (.nat i)).2
def size (x:Value):Value := (lengthEvent x).2
def plus (x y:Value):Value := (primEvent .add x y).2
def shift (x y:Value):Value := (primEvent .shl x y).2
def digit (c i:Value):Value := (primEvent .band (primEvent .shr c i).2 (.nat 1)).2
def edgeV (e n:Value):Option Value :=
 pick (eqV (size e) (.nat 4))
  (pick (ltV (get e 0) n) (pick (ltV (get e 1) n) (pick (leV (get e 3) (get e 2)) (some (.nat 1)) (some (.nat 0))) (some (.nat 0))) (some (.nat 0)))
  (some (.nat 0))
theorem ev_if {call : Nat→List Value→Option Value}{env:List Value}{s a b:Site}{l y z:Expr} :
 ev call env (.caseOf s (.prim a .compare l (.lit b (.nat 1))) order [(1,y)] (some z)) =
 (ev call env l).bind (fun x=>pick x (ev call (.empty::env) y) (ev call env z)) := by
 cases h:ev call env l with
 | none=>simp [ev,h]
 | some x=>
   cases x <;> simp [ev,h,primEvent,orderOf,order,evArms,evElse,pick,Value.none,option,Value.empty]
   rename_i n
   by_cases h1:n=1
   · subst n; simp [ev,h,primEvent,orderOf,order,evArms,evElse,pick,Value.none,option,Value.empty]
   · by_cases hz:n=0 <;> simp [h1,hz]
theorem eq_mean (a b:Value) : program.value 0 [a,b]=some (eqV a b) := by
 rw [eq_value,body_eq]
 cases a <;> cases b <;> simp [ev,evArms,evElse,primEvent,orderOf,order,eqV,flag,Value.none,option,Value.empty]
 rename_i a b
 by_cases h:a=b
 · subst b; simp [flag]
 · by_cases hl:a<b <;> simp [h,hl,flag,show (a==b)=false by simpa using h]
theorem lt_mean (a b:Value) : program.value 1 [a,b]=some (ltV a b) := by
 rw [lt_value,body_lt]
 cases a <;> cases b <;> simp [ev,evArms,evElse,primEvent,orderOf,order,ltV,flag,Value.none,option,Value.empty]
 rename_i a b
 by_cases h:a<b <;> by_cases he:a=b <;> simp [h,he]
theorem le_mean (a b:Value) : program.value 2 [a,b]=some (leV a b) := by
 rw [le_value,body_le]
 cases a <;> cases b <;> simp [ev,evArms,evElse,primEvent,orderOf,order,leV,flag,Value.none,option,Value.empty]
 rename_i a b
 by_cases h:a<b
 · simp [h,show a≤b by omega,show ¬b≤a by omega]
 · by_cases he:a=b <;> simp [h,he,show (a≤b)↔a=b by omega]
theorem bit_mean (c i:Value) : program.value 3 [c,i]=some (digit c i) := by
 rw [bit_value,body_bit];rfl
theorem edge_mean (e n:Value):program.value 4 [e,n]=edgeV e n := by
 rw [edgeOK_value,body_edgeOK]
 simp only [ev_if,ev_call,evs,ev_loc,ev_lit,ev_len,ev_get,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,eq_mean,lt_mean,le_mean,edgeV,get,size]

end LoomE4.FlowShelf
