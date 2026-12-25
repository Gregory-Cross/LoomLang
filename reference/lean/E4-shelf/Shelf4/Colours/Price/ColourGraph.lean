import Shelf4.Colours.Price.ActualLeaves
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.Colour631Graph
open PackedColour
set_option maxHeartbeats 30000000
set_option maxRecDepth 100000
set_option linter.unusedSimpArgs false
def edgeVal (G:Value)(i j:Nat):Value :=
 (primEvent .band (primEvent .shr (getEvent G (.nat i)).2 (.nat j)).2 (.nat 1)).2
def rowVal (G:Value)(i:Nat):Value := (getEvent G (.nat i)).2
def rowCode (G:Value)(N i:Nat):Nat :=
 if eq626 (rowVal G i) (rowVal G i) then
  if eq626 (primEvent .shr (rowVal G i) (.nat N)).2 (.nat 0) then 1 else 3
 else 2
def rowsCode (G:Value)(N:Nat):Nat→Nat
 | 0=>1
 | i+1=>if rowCode G N i=1 then rowsCode G N i else rowCode G N i
def symCode (G:Value)(I:Nat):Nat→Nat
 | 0=>1
 | j+1=>if eq626 (edgeVal G I j) (edgeVal G j I) then symCode G I j else 3
def graphCode (G:Value):Nat→Nat
 |0=>1
 |i+1=>if eq626 (edgeVal G i i) (.nat 0) then
          if symCode G i i=1 then graphCode G i else symCode G i i
        else 3
theorem eq626_nat (a b:Nat):eq626 (.nat a) (.nat b)=(a==b):=rfl
theorem flag_nat (q:Bool):flag626 q=.nat (if q then 1 else 0):=rfl
theorem test_flag (q:Bool)(a b:Option Value):
 test 0 1 0 (flag626 q) (.nat 1) a b=(if q then b else a) := by cases q <;> rfl
def guard631 (x y:Value)(a b:Option Value):Option Value :=
 if eq626 x y then a else b
def onOrder631 (v:Value)(f:Value→Option Value)(other:Option Value):Option Value :=
 match v with
 | .case c j p=>if c=⟨"order",3⟩ then if 1=j then f p else other else some .none
 | _=>some .none
theorem ev_order631 {call env s e a b}:
 ev call env (.caseOf s e ⟨"order",3⟩ [(1,a)] (some b))=
 (ev call env e).bind (fun v=>onOrder631 v (fun p=>ev call (p::env) a) (ev call env b)) := by
 rw [ev]
 rfl
theorem guard_order631 (x y:Value)(f:Value→Option Value)(other:Option Value):
 onOrder631 (primEvent .compare x y).2 f other =
 if eq626 x y then f (.tuple []) else if (match x,y with | .nat _,.nat _=>true | _,_=>false) then other else some .none := by
 cases x <;> cases y <;> simp [onOrder631,eq626,primEvent,Value.none,option,orderOf,order]
 rename_i a b
 by_cases h:a=b
 · subst b;simp [Value.empty]
 · by_cases hl:a<b <;> simp [h,hl]
macro "read631 " value:ident text:ident : tactic => `(tactic|
 (rw [$value:ident,$text:ident]
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_prim,ev_len,ev_get,ev_order631,evs,
    List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Option.bind_assoc,
    packed_eq,packed_lt,packed_edge,sub_nat]))
theorem flag_equal (q:Bool):eq626 (flag626 q) (.nat 1)=q := by cases q <;> rfl
theorem flag_kind (q:Bool):(match flag626 q,Value.nat 1 with | Value.nat _,Value.nat _=>true | _,_=>false)=true := by cases q <;> rfl
theorem rows_value (G:Value)(N i:Nat):program.value 3 [G,.nat N,.nat i]=some (.nat (rowsCode G N i)) := by
 induction i with
 | zero=>read631 val_rows body_rows;rfl
 | succ i ih=>
   read631 val_rows body_rows
   simp only [guard_order631,eq626_nat,Nat.succ_ne_zero,beq_iff_eq,ite_false,ite_true,Nat.succ_sub_one]
   simp only [rowsCode,rowCode,rowVal]
   by_cases hq:eq626 (getEvent G (.nat i)).2 (getEvent G (.nat i)).2=true
   all_goals by_cases hr:eq626 (primEvent .shr (getEvent G (.nat i)).2 (.nat N)).2 (.nat 0)=true
   all_goals simp [flag_equal,flag_kind,hq,hr,ih,eq626_nat]
theorem sym_value (G:Value)(I J:Nat):program.value 4 [G,.nat I,.nat J]=some (.nat (symCode G I J)) := by
 induction J with
 | zero=>read631 val_sym body_sym;rfl
 | succ j ih=>
   read631 val_sym body_sym
   simp only [guard_order631,eq626_nat,Nat.succ_ne_zero,beq_iff_eq,ite_false,ite_true,Nat.succ_sub_one,symCode,edgeVal]
   by_cases hq:eq626 (primEvent .band (primEvent .shr (getEvent G (.nat I)).2 (.nat j)).2 (.nat 1)).2
     (primEvent .band (primEvent .shr (getEvent G (.nat j)).2 (.nat I)).2 (.nat 1)).2=true
   all_goals simp [flag_equal,flag_kind,hq,ih,eq626_nat]
theorem graph_value (G:Value)(I:Nat):program.value 5 [G,.nat I]=some (.nat (graphCode G I)) := by
 induction I with
 | zero=>read631 val_graph body_graph;rfl
 | succ i ih=>
   read631 val_graph body_graph
   simp only [guard_order631,eq626_nat,Nat.succ_ne_zero,beq_iff_eq,ite_false,ite_true,Nat.succ_sub_one,graphCode,edgeVal]
   rw [sym_value]
   by_cases hq:eq626 (primEvent .band (primEvent .shr (getEvent G (.nat i)).2 (.nat i)).2 (.nat 1)).2 (.nat 0)=true
   all_goals simp [flag_equal,flag_kind,hq,ih,eq626_nat]
   split <;> rfl
end LoomE4.Colour631Graph
