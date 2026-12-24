import ActualLeaves
namespace LoomE4.Colour631
open PackedColour
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
def getV (x : Value) (i : Nat) : Value := (getEvent x (.nat i)).2
def ed (G : Value) (I J : Nat) : Value :=
 (primEvent .band (primEvent .shr (getV G I) (.nat J)).2 (.nat 1)).2
def coloursCode (C : Value) (K : Nat) : Nat → Nat
 | 0=>1
 | i+1=>match getV C i with
       | .nat c => if c<K then coloursCode C K i else 4
       | _ => 2
def membersCode (Q : Value) (N : Nat) : Nat → Nat
 | 0=>1
 | i+1=>match getV Q i with
       | .nat c => if c<N then membersCode Q N i else 5
       | _ => 2
def edgesCode (G C : Value) (I : Nat) : Nat → Nat
 | 0=>1
 | j+1=>if eq626 (ed G I j) (.nat 0) || !(eq626 (getV C I) (getV C j)) then edgesCode G C I j else 4
def colourGraphCode (G C : Value) : Nat → Nat
 | 0=>1
 | i+1=>let r:=edgesCode G C i i; if r=1 then colourGraphCode G C i else r
def rawEd (G a b : Value) : Value :=
 (primEvent .band (primEvent .shr (getEvent G a).2 b).2 (.nat 1)).2
def pairsCode (G Q : Value) (I : Nat) : Nat → Nat
 | 0=>1
 | j+1=>if lt626 (getV Q j) (getV Q I) && eq626 (rawEd G (getV Q j) (getV Q I)) (.nat 1)
       then pairsCode G Q I j else 5
def cliqueGraphCode (G Q : Value) : Nat → Nat
 | 0=>1
 | i+1=>let r:=pairsCode G Q i i; if r=1 then cliqueGraphCode G Q i else r
theorem eq_nat (x y:Nat):eq626 (.nat x) (.nat y)=decide (x=y) := by
 by_cases h:x=y <;> simp [eq626,h]
theorem lt_nat (x y:Nat):lt626 (.nat x) (.nat y)=decide (x<y) := rfl
theorem cmp_succ (x:Nat):(primEvent .compare (.nat (x+1)) (.nat 0)).2=.case order 2 .empty := by
 simp [primEvent,orderOf,order,show ¬x+1<0 by omega,show x+1≠0 by omega]
theorem sub_succ (x:Nat):(primEvent .sub (.nat (x+1)) (.nat 1)).2=.nat x := rfl
theorem cmp_flag (b:Bool):(primEvent .compare (flag626 b) (.nat 1)).2=.case order (if b then 1 else 0) .empty := by cases b<;>rfl
theorem raw_edge (G a b:Value):program.value 2 [G,a,b]=some (rawEd G a b) := by
 rw [val_edge,body_edge];rfl
theorem colours_value (C:Value)(K I:Nat) :
 program.value 6 [C,.nat K,.nat I]=some (.nat (coloursCode C K I)) := by
 induction I with
 | zero => rw [val_colours,body_colours];rfl
 | succ i ih =>
   rw [val_colours,body_colours]
   simp only [ev,evs,evArms,evElse,Option.bind_some,Option.bind_assoc,List.getElem?_cons_zero,List.getElem?_cons_succ,packed_eq,packed_lt,cmp_succ,sub_succ,cmp_flag,order,ite_true,Nat.reduceEqDiff]
   change _ = some (Value.nat (coloursCode C K (i+1)))
   simp only [coloursCode]
   cases he:getV C i <;> simp [getV] at he
   all_goals simp [he,eq626,lt626,flag626,primEvent,orderOf,order,ev,evs,evArms,evElse,ih]
   split <;> rfl
theorem members_value (Q:Value)(N I:Nat) :
 program.value 9 [Q,.nat N,.nat I]=some (.nat (membersCode Q N I)) := by
 induction I with
 | zero => rw [val_cliqueMembers,body_cliqueMembers];rfl
 | succ i ih =>
   rw [val_cliqueMembers,body_cliqueMembers]
   simp only [ev,evs,evArms,evElse,Option.bind_some,Option.bind_assoc,List.getElem?_cons_zero,List.getElem?_cons_succ,packed_eq,packed_lt,cmp_succ,sub_succ,cmp_flag,order,ite_true,Nat.reduceEqDiff]
   simp only [membersCode]
   cases he:getV Q i <;> simp [getV] at he
   all_goals simp [he,eq626,lt626,flag626,primEvent,orderOf,order,ev,evs,evArms,evElse,ih]
   split <;> rfl
theorem eq_flag_zero (b:Bool):eq626 (flag626 b) (.nat 0)= !b := by cases b<;>rfl
theorem edges_value (G C:Value)(I J:Nat) :
 program.value 7 [G,C,.nat I,.nat J]=some (.nat (edgesCode G C I J)) := by
 induction J with
 | zero => rw [val_edges,body_edges];rfl
 | succ j ih =>
   rw [val_edges,body_edges]
   simp only [ev,evs,evArms,evElse,Option.bind_some,Option.bind_assoc,List.getElem?_cons_zero,List.getElem?_cons_succ,packed_edge,packed_eq,cmp_succ,sub_succ,cmp_flag,order,ite_true,Nat.reduceEqDiff]
   simp only [edgesCode,getV,ed] at *
   by_cases ha:eq626 (ed G I j) (.nat 0)=true <;> by_cases hb:eq626 (getV C I) (getV C j)=true <;>
     simp [ed,getV] at ha hb <;> simp [eq_flag_zero,ha,hb,ih]
theorem colourGraph_value (G C:Value)(I:Nat) :
 program.value 8 [G,C,.nat I]=some (.nat (colourGraphCode G C I)) := by
 induction I with
 | zero => rw [val_colourGraph,body_colourGraph];rfl
 | succ i ih =>
   rw [val_colourGraph,body_colourGraph]
   simp only [ev,evs,evArms,evElse,Option.bind_some,Option.bind_assoc,List.getElem?_cons_zero,List.getElem?_cons_succ,edges_value,packed_eq,cmp_succ,sub_succ,cmp_flag,order,ite_true,Nat.reduceEqDiff]
   simp [colourGraphCode,eq626,flag626,primEvent,orderOf,order,ev,evs,evArms,evElse,ih]
   split <;> rfl
theorem pairs_value (G Q:Value)(I J:Nat) :
 program.value 10 [G,Q,.nat I,.nat J]=some (.nat (pairsCode G Q I J)) := by
 induction J with
 | zero => rw [val_cliquePairs,body_cliquePairs];rfl
 | succ j ih =>
   rw [val_cliquePairs,body_cliquePairs]
   simp only [ev,evs,evArms,evElse,Option.bind_some,Option.bind_assoc,List.getElem?_cons_zero,List.getElem?_cons_succ,raw_edge,packed_eq,packed_lt,cmp_succ,sub_succ,cmp_flag,order,ite_true,Nat.reduceEqDiff]
   simp only [pairsCode,getV]
   by_cases ha:lt626 (getV Q j) (getV Q I)=true <;> by_cases hb:eq626 (rawEd G (getV Q j) (getV Q I)) (.nat 1)=true <;>
     simp [getV] at ha hb <;> simp [ha,hb,ih]
theorem cliqueGraph_value (G Q:Value)(I:Nat) :
 program.value 11 [G,Q,.nat I]=some (.nat (cliqueGraphCode G Q I)) := by
 induction I with
 | zero => rw [val_cliqueGraph,body_cliqueGraph];rfl
 | succ i ih =>
   rw [val_cliqueGraph,body_cliqueGraph]
   simp only [ev,evs,evArms,evElse,Option.bind_some,Option.bind_assoc,List.getElem?_cons_zero,List.getElem?_cons_succ,pairs_value,packed_eq,cmp_succ,sub_succ,cmp_flag,order,ite_true,Nat.reduceEqDiff]
   simp [cliqueGraphCode,eq626,flag626,primEvent,orderOf,order,ev,evs,evArms,evElse,ih]
   split <;> rfl
#print axioms colours_value
#print axioms members_value
#print axioms edges_value
#print axioms colourGraph_value
#print axioms pairs_value
#print axioms cliqueGraph_value
end LoomE4.Colour631
