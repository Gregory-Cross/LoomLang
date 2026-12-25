import Shelf4.Network.Columns
import Shelf4.Network.Zeros
import Shelf4.Network.Search
/-
Circuits, without Loom. A line of a circuit is one number, whose digit j is what the line carries in input j. Two circuits agree on every
input exactly if these numbers are the same (`equal_iff`).
-/
namespace LoomE4.Circuits
set_option linter.unusedSimpArgs false
structure Gate where
 op : Nat
 a : Nat
 b : Nat
 deriving Repr, DecidableEq
def legal (k:Nat)(g:Gate):Prop := g.op<4 ∧ g.a<k ∧ g.b<k ∧ (g.op=3→g.a=g.b)
def validAt : Nat→List Gate→Prop
 | _,[]=>True
 | k,g::gs=>legal k g ∧ validAt (k+1) gs
def allMask (n:Nat):Nat := 2^(2^n)-1
def maskOp (all:Nat)(op a b:Nat):Nat :=
 if op=0 then a&&&b else if op=1 then a|||b else if op=2 then a^^^b else a^^^all
def boolOp (op:Nat)(a b:Bool):Bool :=
 if op=0 then a&&b else if op=1 then a||b else if op=2 then xor a b else !a
def readLine {α:Type} (fallback:α)(cols:List α)(i:Nat):α := cols.getD (cols.length-1-i) fallback
def maskStep (all:Nat)(g:Gate)(cols:List Nat):List Nat :=
 maskOp all g.op (readLine 0 cols g.a) (readLine 0 cols g.b)::cols
def boolStep (g:Gate)(cols:List Bool):List Bool :=
 boolOp g.op (readLine false cols g.a) (readLine false cols g.b)::cols
def maskRun (all:Nat)(cols:List Nat):List Gate→List Nat
 | []=>cols
 | g::gs=>maskRun all (maskStep all g cols) gs
def boolRun (cols:List Bool):List Gate→List Bool
 | []=>cols
 | g::gs=>boolRun (boolStep g cols) gs
def initMasks (n:Nat):List Nat := ((List.range n).map (Network.makeColumn n)).reverse
def initBits (n j:Nat):List Bool := ((List.range n).map (fun i=>j.testBit i)).reverse
def packedOut (n:Nat)(gs:List Gate):Nat := (maskRun (allMask n) (initMasks n) gs).headD 0
def bitOut (n j:Nat)(gs:List Gate):Bool := (boolRun (initBits n j) gs).headD false
def bitMap (j:Nat)(xs:List Nat):List Bool := xs.map (fun x=>x.testBit j)
theorem read_bit (j:Nat)(cols:List Nat)(i:Nat):
 (readLine 0 cols i).testBit j=readLine false (bitMap j cols) i := by
 simp only [readLine,bitMap,List.length_map,List.getD_eq_getElem?_getD,List.getElem?_map]
 cases cols[cols.length-1-i]? <;> simp
theorem init_bit (n j:Nat)(hj:j<2^n):bitMap j (initMasks n)=initBits n j := by
 simp only [bitMap,initMasks,initBits,List.map_reverse,List.map_map]
 apply congrArg List.reverse
 apply List.map_congr_left
 intro i hi
 have hin:i<n:=by simpa using hi
 simp [Function.comp_apply,Network.makeColumn_correct n i hin j,hj]
theorem gate_bit (n j op a b:Nat)(hj:j<2^n):
 (maskOp (allMask n) op a b).testBit j=boolOp op (a.testBit j) (b.testBit j) := by
 unfold maskOp boolOp allMask
 have ha:(2^(2^n)-1).testBit j=true:=by simp [Nat.testBit_two_pow_sub_one,hj]
 by_cases h0:op=0
 · simp [h0,Nat.testBit_and]
 · by_cases h1:op=1
   · simp [h0,h1,Nat.testBit_or]
   · by_cases h2:op=2
     · simp [h0,h1,h2,Nat.testBit_xor]
     · simp [h0,h1,h2,Nat.testBit_xor,ha]
theorem run_bit (n j:Nat)(hj:j<2^n)(gs:List Gate)(cols:List Nat):
 bitMap j (maskRun (allMask n) cols gs)=boolRun (bitMap j cols) gs := by
 induction gs generalizing cols with
 | nil=>rfl
 | cons g gs ih=>
   rw [maskRun,boolRun,ih]
   simp only [maskStep,boolStep,bitMap,List.map_cons]
   rw [gate_bit n j _ _ _ hj,read_bit j cols g.a,read_bit j cols g.b]
   rfl
theorem out_bit (n j:Nat)(hj:j<2^n)(gs:List Gate):
 (packedOut n gs).testBit j=bitOut n j gs := by
 have h:=run_bit n j hj gs (initMasks n)
 rw [init_bit n j hj] at h
 unfold packedOut bitOut
 rw [←h]
 cases maskRun (allMask n) (initMasks n) gs <;> simp [bitMap]
def bounded (n:Nat)(xs:List Nat):Prop := ∀ x∈xs,x<2^(2^n)
theorem boundOp (n op a b:Nat)(ha:a<2^(2^n))(hb:b<2^(2^n)):
 maskOp (allMask n) op a b<2^(2^n) := by
 apply Nat.lt_pow_two_of_testBit
 intro j hj
 have ha' := Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le ha (Nat.pow_le_pow_right (by decide) hj))
 have hb' := Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le hb (Nat.pow_le_pow_right (by decide) hj))
 have hall:(allMask n).testBit j=false:=by simp [allMask,Nat.testBit_two_pow_sub_one,show ¬j<2^n by omega]
 unfold maskOp
 by_cases h0:op=0
 · simp [h0,Nat.testBit_and,ha',hb']
 · by_cases h1:op=1
   · simp [h0,h1,Nat.testBit_or,ha',hb']
   · by_cases h2:op=2 <;> simp [h0,h1,h2,Nat.testBit_xor,ha',hb',hall]
theorem read_bound (n:Nat)(cols:List Nat)(h:bounded n cols)(i:Nat):readLine 0 cols i<2^(2^n) := by
 unfold readLine
 rw [List.getD_eq_getElem?_getD]
 cases he:cols[cols.length-1-i]? with
 | none=>exact Nat.two_pow_pos _
 | some a=>exact h a (List.mem_of_getElem? he)
theorem run_bound (n:Nat)(gs:List Gate)(cols:List Nat)(h:bounded n cols):bounded n (maskRun (allMask n) cols gs) := by
 induction gs generalizing cols with
 | nil=>exact h
 | cons g gs ih=>
   apply ih
   intro x hx
   rcases List.mem_cons.mp hx with rfl|hm
   · exact boundOp n g.op _ _ (read_bound n cols h g.a) (read_bound n cols h g.b)
   · exact h x hm
theorem starts_bound (n:Nat):bounded n (initMasks n) := by
 intro x hx
 unfold initMasks at hx
 rw [List.mem_reverse,List.mem_map] at hx
 obtain ⟨i,hi,rfl⟩:=hx
 exact Network.column_bounded (Network.makeColumn_correct n i (by simpa using hi))
theorem packed_bound (n:Nat)(gs:List Gate):packedOut n gs<2^(2^n) := by
 have h:=run_bound n gs (initMasks n) (starts_bound n)
 unfold packedOut
 cases he:maskRun (allMask n) (initMasks n) gs with
 | nil=>exact Nat.two_pow_pos _
 | cons a as=>exact h a (by simp [he])
theorem equal_iff (n:Nat)(a b:List Gate):
 packedOut n a=packedOut n b ↔ ∀ j<2^n,bitOut n j a=bitOut n j b := by
 constructor
 · intro h j hj
   rw [←out_bit n j hj a,←out_bit n j hj b,h]
 · intro h
   apply Nat.eq_of_testBit_eq
   intro j
   by_cases hj:j<2^n
   · rw [out_bit n j hj a,out_bit n j hj b];exact h j hj
   · have h1:=Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le (packed_bound n a) (Nat.pow_le_pow_right (by decide) (by omega : 2^n≤j)))
     have h2:=Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le (packed_bound n b) (Nat.pow_le_pow_right (by decide) (by omega : 2^n≤j)))
     rw [h1,h2]
theorem mismatch (n:Nat)(a b:List Gate)(h:packedOut n a≠packedOut n b):
 ∃ j,j<2^n ∧ Network.findMask n (packedOut n a ^^^ packedOut n b) 0=j ∧ bitOut n j a≠bitOut n j b := by
 let m:=packedOut n a ^^^ packedOut n b
 have hm:0<m:=by
   by_cases hz:m=0
   · exfalso;apply h
     have hEq:=congrArg (fun x=>x ^^^ packedOut n b) hz
     simpa [m,Nat.xor_assoc] using hEq
   · omega
 have hb:m<2^(2^n):=by
   apply Nat.lt_pow_two_of_testBit
   intro j hj
   simp [m,Nat.testBit_xor,Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le (packed_bound n a) (Nat.pow_le_pow_right (by decide) hj)),Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le (packed_bound n b) (Nat.pow_le_pow_right (by decide) hj))]
 obtain ⟨j,hj,he,hbit⟩:=Network.findMask_correct n m 0 hm hb
 refine ⟨j,hj,by simpa using he,?_⟩
 intro heq
 simp [m,Nat.testBit_xor,out_bit n j hj a,out_bit n j hj b,heq] at hbit
end LoomE4.Circuits
