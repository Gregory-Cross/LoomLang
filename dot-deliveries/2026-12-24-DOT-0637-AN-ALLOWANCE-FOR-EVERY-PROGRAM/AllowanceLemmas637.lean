import LoomE4.Width
import LoomE4.Allowance
namespace LoomE4.Allow637
def cmpBound (l:Nat):Nat:=4*l+4+4*bits (4*l+4)
def addBound (l:Nat):Nat:=5*l+3+4*bits (4*l+4)
def subBound (l:Nat):Nat:=5*l+2+4*bits (4*l+4)
theorem cmp_bound {x y l : Nat} (hx : bits x ≤ l) (hy : bits y ≤ l) :
    (compareQuote x y).work ≤ cmpBound l ∧ (compareQuote x y).cons ≤ 2 := by
  have hp : pw (bits x) (bits y) ≤ bits (4*l+4) := bits_mono (by omega)
  have hm : max (bits x) (bits y) ≤ l := by omega
  unfold compareQuote cmpBound
  dsimp only
  split <;> simp only [Quote.known] <;> omega
theorem add_bound {x y l : Nat} (hx : bits x ≤ l) (hy : bits y ≤ l) (hr:bits (x+y)≤l):
    (addQuote x y).work ≤ addBound l ∧ (addQuote x y).cons ≤ l := by
  have hp : pw (bits x) (bits y) ≤ bits (4*l+4) := bits_mono (by omega)
  have hm : max (bits x) (bits y) ≤ l := by omega
  unfold addQuote addBound
  dsimp only
  omega
theorem sub_bound {x y l : Nat} (hx : bits x ≤ l) (hy : bits y ≤ l) :
    (subQuote x y).work ≤ subBound l ∧ (subQuote x y).cons ≤ l := by
  have hp : pw (bits x) (bits y) ≤ bits (4*l+4) := bits_mono (by omega)
  have hm : max (bits x) (bits y) ≤ l := by omega
  have hc := bits_mono (Nat.sub_le x y)
  unfold subQuote subBound
  dsimp only
  omega
-- Reusable monotone result bound for right-shaped source inputs with nonnegative accumulators.
theorem add_accumulator {A M i x:Nat}(ha:A≤i*M)(hx:x≤M): A+x≤(i+1)*M := by
 rw [Nat.add_mul];omega
theorem three_sum {a b c M:Nat}(ha:a≤M)(hb:b≤M)(hc:c≤M):a+b+c≤3*M := by omega
theorem get_inside_bound {xs : List Value} {i l : Nat} (hi : bits i ≤ l) (h : i<xs.length) :
    (getEvent (.tuple xs) (.nat i)).1.work ≤ 2*l+2 ∧ (getEvent (.tuple xs) (.nat i)).1.cons = 0 := by
  simp [getEvent, List.getElem?_eq_getElem h, Quote.known]
  omega
theorem tuple_len_bound {xs : List Value} {l : Nat} (h : bits xs.length ≤ l) :
    (lengthEvent (.tuple xs)).1.work ≤ 1+l ∧ (lengthEvent (.tuple xs)).1.cons ≤ l := by
  simp [lengthEvent, Quote.known,h]
theorem case_bound {v:Value}{D:Nat}(h:v.h≤D):
 (caseQuote v).work≤D+2 ∧ (caseQuote v).cons=2 := by simp [caseQuote,Quote.known,h]
theorem tuple3_bound {a b c:Value}{D:Nat}(ha:a.h≤D)(hb:b.h≤D)(hc:c.h≤D):
 (tupleQuote [a,b,c]).work≤3*D+4 ∧ (tupleQuote [a,b,c]).cons=4 := by
 simp [tupleQuote,Quote.known];omega
theorem get_any_bound {x y:Value}{D:Nat}(hx:x.h≤D)(hy:y.h≤D):
 (getEvent x y).1.work≤2*D+2 ∧ (getEvent x y).1.cons=0 := by
 cases x <;> cases y <;> simp [getEvent,Quote.known,Value.h] at hx hy ⊢ <;> try omega
 split <;> simp [Quote.known,Value.h] <;> omega
theorem length_any_bound {x:Value}{D:Nat}(hx:x.h≤D)
 (ht:∀ xs,x=.tuple xs→bits xs.length≤D):
 (lengthEvent x).1.work≤1+D ∧ (lengthEvent x).1.cons≤D := by
 cases x <;> simp [lengthEvent,Quote.known,Value.h] at hx ⊢ <;> try omega
 rename_i xs
 exact ht xs rfl
-- Generic composition of proved per-tag counts/maximum tariffs.
inductive Tag where | unit | get | len | cmp | add | sub | cas | tup
deriving DecidableEq
def count (t:Tag):List (Tag×Pair)→Nat
 | []=>0
 | a::xs=>(if a.1=t then 1 else 0)+count t xs
def sum : List (Tag×Pair)→Pair
 | []=>⟨0,0⟩
 | a::xs=>a.2+sum xs
def scale (n:Nat)(q:Pair):Pair:=⟨n*q.W,n*q.C⟩
def dot (c:Tag→Nat)(q:Tag→Pair):Pair :=
 scale (c .unit) (q .unit) + scale (c .get) (q .get) + scale (c .len) (q .len) +
 scale (c .cmp) (q .cmp) + scale (c .add) (q .add) + scale (c .sub) (q .sub) +
 scale (c .cas) (q .cas) + scale (c .tup) (q .tup)
theorem dot_cons (q:Tag→Pair)(a:Tag×Pair)(xs:List (Tag×Pair)):
 dot (fun t=>count t (a::xs)) q=q a.1 + dot (fun t=>count t xs) q := by
 rcases a with ⟨t,v⟩
 apply Pair.ext'
 all_goals cases t <;> simp [dot,count,scale,Nat.add_mul] <;> omega
theorem row_sum (q:Tag→Pair)(xs:List (Tag×Pair))(h:∀ a∈xs,a.2≤q a.1):
 sum xs≤dot (fun t=>count t xs) q := by
 induction xs with
 | nil=>simp [sum,dot,count,scale,Pair.le_def]
 | cons a xs ih=>
   rw [dot_cons]
   have ha:=h a (by simp)
   have hs:=ih (fun b hb=>h b (List.mem_cons_of_mem _ hb))
   rcases ha with ⟨haW,haC⟩
   rcases hs with ⟨hsW,hsC⟩
   simp [sum,Pair.le_def];omega
theorem count_mono (c d:Tag→Nat)(q:Tag→Pair)(h:∀t,c t≤d t):
 dot c q≤dot d q := by
 have hw (i:Tag):=Nat.mul_le_mul_right (q i).W (h i)
 have hc (i:Tag):=Nat.mul_le_mul_right (q i).C (h i)
 have w0:=hw .unit;have c0:=hc .unit
 have w1:=hw .get;have c1:=hc .get
 have w2:=hw .len;have c2:=hc .len
 have w3:=hw .cmp;have c3:=hc .cmp
 have w4:=hw .add;have c4:=hc .add
 have w5:=hw .sub;have c5:=hc .sub
 have w6:=hw .cas;have c6:=hc .cas
 have w7:=hw .tup;have c7:=hc .tup
 simp [dot,scale,Pair.le_def];omega
theorem count_sum (q:Tag→Pair)(xs:List (Tag×Pair))(c:Tag→Nat)
 (h:∀ a∈xs,a.2≤q a.1)(hc:∀ i,count i xs≤c i):sum xs≤dot c q := by
 have s:=row_sum q xs h
 have t:=count_mono _ c q hc
 exact ⟨Nat.le_trans s.1 t.1,Nat.le_trans s.2 t.2⟩
#print axioms get_any_bound
#print axioms length_any_bound
#print axioms count_sum
#print axioms cmp_bound
#print axioms add_bound
#print axioms sub_bound
#print axioms add_accumulator
#print axioms row_sum
end LoomE4.Allow637
