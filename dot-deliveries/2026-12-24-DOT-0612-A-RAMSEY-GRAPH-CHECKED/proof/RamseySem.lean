import RamseyFrames
import RamseyMath
namespace LoomE4.RamseyGenerated
open _root_.Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def eqV (a b:Value):Value:=match a,b with | .nat a,.nat b=>.nat (if a=b then 1 else 0) | _,_=>.none
def ltV (a b:Value):Value:=match a,b with | .nat a,.nat b=>.nat (if a<b then 1 else 0) | _,_=>.none
theorem eq_sem (a b:Value):program.value 0 [a,b]=some (eqV a b) := by
 rw [sem_eq,frame_eq]
 cases a <;> cases b <;> try rfl
 rename_i m n
 by_cases h:m<n
 · simp [primEvent,orderOf,onOrder,order,eqV,h,Nat.ne_of_lt h]
 · by_cases he:m=n <;> simp [primEvent,orderOf,onOrder,order,eqV,h,he]
theorem lt_sem (a b:Value):program.value 1 [a,b]=some (ltV a b) := by
 rw [sem_lt,frame_lt]
 cases a <;> cases b <;> try rfl
 rename_i m n
 by_cases h:m<n
 · simp [primEvent,orderOf,onOrder,order,ltV,h]
 · by_cases he:m=n <;> simp [primEvent,orderOf,onOrder,order,ltV,h,he]
theorem guard_nat (a:Nat)(yes no:Option Value):
 onOrder 1 (primEvent .compare (.nat a) (.nat 1)).2 (fun _=>yes) no=if a=1 then yes else no := by
 by_cases h:a<1
 · simp [primEvent,orderOf,onOrder,order,h,Nat.ne_of_lt h]
 · by_cases he:a=1 <;> simp [primEvent,orderOf,onOrder,order,h,he]
theorem and_nat (a b:Nat):(primEvent .band (.nat a) (.nat b)).2=.nat (a&&&b):=rfl
theorem or_nat (a b:Nat):(primEvent .bor (.nat a) (.nat b)).2=.nat (a|||b):=rfl
theorem xor_nat (a b:Nat):(primEvent .bxor (.nat a) (.nat b)).2=.nat (a^^^b):=rfl
theorem shr_nat (a b:Nat):(primEvent .shr (.nat a) (.nat b)).2=.nat (a>>>b):=rfl
theorem shl_nat (a b:Nat):(primEvent .shl (.nat a) (.nat b)).2=.nat (a<<<b):=rfl
theorem one_shl (n:Nat):1<<<n=2^n:=by rw [Nat.shiftLeft_eq];simp
def bitNat (b:Bool):Nat:=if b then 1 else 0
theorem bitNat_eq (r i:Nat): bitNat (r.testBit i)=((r>>>i)&&&1) := by
 rw [←Nat.add_zero i,←Nat.testBit_shiftRight]
 generalize r>>>i=z
 by_cases h:z%2=1 <;> simp [bitNat,Nat.testBit_zero,Nat.and_one_is_mod,h] <;> omega
theorem bit_sem (r i:Nat):program.value 2 [.nat r,.nat i]=some (.nat (bitNat (r.testBit i))) := by
 rw [sem_bit,frame_bit]
 simp [shr_nat,and_nat,bitNat_eq]
theorem bitNat_inj (a b:Bool):bitNat a=bitNat b↔a=b := by cases a <;> cases b <;> decide
theorem neighbors_sem (n r mode:Nat):program.value 3 [.nat n,.nat r,.nat mode]=some (.nat (_root_.Ramsey612.neighbors n r mode)) := by
 rw [sem_neighbors,frame_neighbors]
 simp only [Option.bind_some,eq_sem,eqV,guard_nat,shl_nat,one_shl,sub_nat,xor_nat]
 by_cases h:mode=0 <;> simp [_root_.Ramsey612.neighbors,h,Nat.reduceEqDiff,Nat.xor_comm]
def rowsV (rs:List Nat):Value:=.tuple (rs.map .nat)
def input (n s t:Nat)(rs:List Nat):Value:=.tuple [.nat n,.nat s,.nat t,rowsV rs]
theorem get_row (rs:List Nat)(i:Nat)(hi:i<rs.length):
 (getEvent (rowsV rs) (.nat i)).2=.nat (_root_.Ramsey612.read rs i) := by
 apply get_inside
 simp [rowsV,_root_.Ramsey612.read,hi]
macro "frame612" sem:ident fr:ident : tactic => `(tactic|
 (rw [$sem:ident,$fr:ident]; simp only [Option.bind_some,Option.bind_assoc,eq_sem,lt_sem,eqV,ltV,guard_nat,bit_sem,neighbors_sem,and_nat,or_nat,xor_nat,shr_nat,shl_nat,one_shl,add_nat,sub_nat]))
theorem search_sem (rs:List Nat)(n k i C A mode:Nat)(hr:rs.length=n):
 program.value 6 [rowsV rs,.nat n,.nat k,.nat i,.nat C,.nat A,.nat mode]=some (.nat (_root_.Ramsey612.search rs n k i C A mode)) := by
 frame612 sem_search frame_search
 rw [_root_.Ramsey612.search]
 by_cases hk:k=0
 · simp [hk]
 · simp only [hk,ite_false,Nat.reduceEqDiff,Option.bind_some]
   by_cases hn:i<n
   · simp only [hn,ite_true,Option.bind_some,Nat.reduceEqDiff]
     by_cases hp:n-i<k
     · simp [hp]
     · simp only [hp,ite_false,Nat.reduceEqDiff,Option.bind_some]
       by_cases hz:C>>>i=0
       · simp [hz,hp,show ¬n≤i by omega]
       · simp only [hz,ite_false,Nat.reduceEqDiff,Option.bind_some,show ¬n≤i by omega,hp,or_false,false_or]
         have hidx:i<rs.length:=by omega
         by_cases hb:C.testBit i=true
         · simp only [hb,bitNat,ite_true,Option.bind_some,get_row rs i hidx,neighbors_sem,and_nat,or_nat,shl_nat,one_shl,add_nat,sub_nat]
           rw [search_sem rs n (k-1) (i+1) (C&&&_root_.Ramsey612.neighbors n (_root_.Ramsey612.read rs i) mode) (A|||2^i) mode hr]
           simp only [Option.bind_some,eq_sem,eqV,guard_nat]
           split
           · simp only [ite_true,Option.bind_some]
             exact search_sem rs n k (i+1) C A mode hr
           · simp
         · have hbf:C.testBit i=false:=by cases he:C.testBit i <;> simp_all
           simp only [hbf,bitNat,ite_false,Nat.reduceEqDiff,Option.bind_some]
           exact search_sem rs n k (i+1) C A mode hr
   · simp [hn,show n≤i by omega]
termination_by n-i
decreasing_by all_goals omega
#print axioms search_sem
end LoomE4.RamseyGenerated
