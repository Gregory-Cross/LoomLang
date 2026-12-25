import Shelf4.Colours.Price.ColourPrefix
import Shelf4.Colours.Price.ColourGraph
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.Colour631
open PackedColour Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 45000000
set_option linter.unusedSimpArgs false
def lenV (v:Value):Value := (lengthEvent v).2
def tailCode (n k : Nat) (G C Q:Value):Nat :=
 let a:=rowsCode G n n
 if a≠1 then a else
 let b:=graphCode G n
 if b≠1 then b else
 let c:=coloursCode C k n
 if c≠1 then c else
 let d:=colourGraphCode G C n
 if d≠1 then d else
 let e:=membersCode Q n k
 if e≠1 then e else
 cliqueGraphCode G Q k
def mainCode (x:Value):Nat :=
 if eq626 (lenV x) (.nat 5) then
  match getV x 0,getV x 1 with
  | .nat n,.nat k =>
    let G:=getV x 2; let C:=getV x 3; let Q:=getV x 4
    if eq626 (lenV G) (.nat n) && eq626 (lenV C) (.nat n) && eq626 (lenV Q) (.nat k) && !(decide (n<k))
    then tailCode n k G C Q else 2
  | _,_=>2
 else 2
theorem main_value (x:Value):program.value 12 [x]=some (.nat (mainCode x)) := by
 read631 val_main body_main
 simp only [guard_order631,flag_equal,flag_kind,ite_true]
 unfold mainCode
 simp only [lenV,getV]
 by_cases hlen:eq626 (lengthEvent x).2 (.nat 5)=true
 · simp only [hlen,ite_true]
   cases hn:(getEvent x (.nat 0)).2 <;> cases hk:(getEvent x (.nat 1)).2 <;>
     simp [eq626,lt626,flag626,hn,hk,eq626_nat,beq_iff_eq,guard_order631,flag_equal,flag_kind]
   rename_i n k
   by_cases hG:eq626 (lengthEvent (getEvent x (.nat 2)).2).2 (.nat n)=true <;>
    by_cases hC:eq626 (lengthEvent (getEvent x (.nat 3)).2).2 (.nat n)=true <;>
    by_cases hQ:eq626 (lengthEvent (getEvent x (.nat 4)).2).2 (.nat k)=true <;>
    by_cases hNK:n<k <;>
    simp [eq626] at hG hC hQ <;>
    simp [hG,hC,hQ,hNK,Nat.not_lt,tailCode,rows_value,graph_value,colours_value,colourGraph_value,members_value,cliqueGraph_value,eq626,lt626,flag626,guard_order631,flag_equal,flag_kind]
   all_goals first | rfl | (split <;> try simp_all)
   all_goals first | rfl | (split <;> try simp_all)
   all_goals first | rfl | (split <;> try simp_all)
   all_goals first | rfl | (split <;> try simp_all)
   all_goals first | rfl | (split <;> try simp_all)
   all_goals first | omega | rfl | (split <;> try simp_all)
 · simp [hlen]
end LoomE4.Colour631
