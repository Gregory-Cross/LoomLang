import AnchorEnum
namespace Ramsey628
open Ramsey612
set_option maxRecDepth 1000000
set_option maxHeartbeats 1000000000
def rows5 : List Nat := [18, 5, 10, 20, 9]
theorem rows5_length : rows5.length = 5 := by decide +kernel
theorem anchor5_red : anchored rows5 5 3 0 = [] := by decide +kernel
theorem anchor5_blue : anchored rows5 5 3 1 = [] := by decide +kernel
def shift5 (t x : Fin 5) : Fin 5 := ⟨(x.val+t.val)%5,Nat.mod_lt _ (by decide)⟩
theorem rows5_valid : ∀ i j : Fin 5, read rows5 i.val < 2^5 ∧ adj rows5 i.val i.val=false ∧ adj rows5 i.val j.val=adj rows5 j.val i.val := by decide +kernel
theorem diff5 : ∀ i j : Fin 5, adj rows5 i.val j.val = adj rows5 0 ((j.val+5-i.val)%5) := by decide +kernel
theorem modshift5 (i j t:Fin 5) : (((shift5 t j).val+5-(shift5 t i).val)%5)=((j.val+5-i.val)%5) := by
  have hi:=i.isLt;have hj:=j.isLt;have ht:=t.isLt;simp [shift5];omega
theorem inv5 (i j t:Fin 5) : adj rows5 i.val j.val=adj rows5 (shift5 t i).val (shift5 t j).val := by
  rw [diff5 i j, diff5 (shift5 t i) (shift5 t j),modshift5 i j t]
def rows17 : List Nat := [107286, 83501, 35931, 71862, 12653, 25306, 50612, 101224, 71377, 11683, 23366, 46732, 93464, 55857, 111714, 92357, 53643]
theorem rows17_length : rows17.length = 17 := by decide +kernel
theorem anchor17_red : anchored rows17 17 4 0 = [] := by decide +kernel
theorem anchor17_blue : anchored rows17 17 4 1 = [] := by decide +kernel
def shift17 (t x : Fin 17) : Fin 17 := ⟨(x.val+t.val)%17,Nat.mod_lt _ (by decide)⟩
theorem rows17_valid : ∀ i j : Fin 17, read rows17 i.val < 2^17 ∧ adj rows17 i.val i.val=false ∧ adj rows17 i.val j.val=adj rows17 j.val i.val := by decide +kernel
theorem diff17 : ∀ i j : Fin 17, adj rows17 i.val j.val = adj rows17 0 ((j.val+17-i.val)%17) := by decide +kernel
theorem modshift17 (i j t:Fin 17) : (((shift17 t j).val+17-(shift17 t i).val)%17)=((j.val+17-i.val)%17) := by
  have hi:=i.isLt;have hj:=j.isLt;have ht:=t.isLt;simp [shift17];omega
theorem inv17 (i j t:Fin 17) : adj rows17 i.val j.val=adj rows17 (shift17 t i).val (shift17 t j).val := by
  rw [diff17 i j, diff17 (shift17 t i) (shift17 t j),modshift17 i j t]
def rows43 : List Nat := [6678321132678, 4560549243149, 325005464091, 650010928182, 1300021856364, 2600043712728, 5200087425456, 1604081828705, 3208163657410, 6416327314820, 4036561607433, 8073123214866, 7350153407525, 5904213792843, 3012334563479, 6024669126958, 3253245231709, 6506490463418, 4216887904629, 8433775809258, 8071458596309, 7346824170411, 5897555318615, 2999017615023, 5998035230046, 3199977437885, 6399954875770, 4003816729333, 8007633458666, 7219173895125, 5642254768043, 2488416513879, 4976833027758, 1157573033309, 2315146066618, 4630292133236, 464491244265, 928982488530, 1857964977060, 3715929954120, 7431859908240, 6067626794273, 3339160566339]
theorem rows43_length : rows43.length = 43 := by decide +kernel
theorem anchor43_red : anchored rows43 43 5 0 = [[0, 1, 2, 22, 23], [0, 1, 21, 22, 23], [0, 1, 21, 22, 42], [0, 20, 21, 22, 42], [0, 20, 21, 41, 42]] := by decide +kernel
theorem anchor43_blue : anchored rows43 43 5 1 = [] := by decide +kernel
def shift43 (t x : Fin 43) : Fin 43 := ⟨(x.val+t.val)%43,Nat.mod_lt _ (by decide)⟩
theorem rows43_valid : ∀ i j : Fin 43, read rows43 i.val < 2^43 ∧ adj rows43 i.val i.val=false ∧ adj rows43 i.val j.val=adj rows43 j.val i.val := by decide +kernel
theorem diff43 : ∀ i j : Fin 43, adj rows43 i.val j.val = adj rows43 0 ((j.val+43-i.val)%43) := by decide +kernel
theorem modshift43 (i j t:Fin 43) : (((shift43 t j).val+43-(shift43 t i).val)%43)=((j.val+43-i.val)%43) := by
  have hi:=i.isLt;have hj:=j.isLt;have ht:=t.isLt;simp [shift43];omega
theorem inv43 (i j t:Fin 43) : adj rows43 i.val j.val=adj rows43 (shift43 t i).val (shift43 t j).val := by
  rw [diff43 i j, diff43 (shift43 t i) (shift43 t j),modshift43 i j t]
def rotateMask (p t A:Nat) := ((A<<<t)|||(A>>>(p-t)))&&&(2^p-1)
def rep43 : Nat := 12582919
def neg43 : Nat := 6597072912385
theorem rep43_exact : rep43 = maskOf [0,1,2,22,23] := by decide +kernel
theorem neg43_exact : neg43 = maskOf [0,42,41,21,20] := by decide +kernel
theorem anchor43_masks : (anchored rows43 43 5 0).map maskOf = [rotateMask 43 0 rep43, rotateMask 43 21 rep43, rotateMask 43 42 rep43, rotateMask 43 20 rep43, rotateMask 43 41 rep43] := by decide +kernel
def indexTable : List Nat := [0, 0, 1, 17, 2, 47, 18, 14, 3, 34, 48, 6, 19, 24, 15, 12, 4, 10, 35, 37, 49, 31, 7, 39, 20, 42, 25, 51, 16, 46, 13, 33, 5, 23, 11, 9, 36, 30, 38, 41, 50, 45, 32, 22, 8, 29, 40, 44, 21, 28, 43, 27, 26]
theorem index_exact : ∀ i:Fin 52, read indexTable (2^i.val%53)=i.val := by decide +kernel
#print axioms anchor5_red
#print axioms anchor5_blue
#print axioms anchor17_red
#print axioms anchor17_blue
#print axioms anchor43_red
#print axioms anchor43_blue
#print axioms inv5
#print axioms diff5
#print axioms inv17
#print axioms diff17
#print axioms inv43
#print axioms diff43
#print axioms rows5_valid
#print axioms rows17_valid
#print axioms rows43_valid
#print axioms rep43_exact
#print axioms neg43_exact
#print axioms anchor43_masks
#print axioms index_exact
end Ramsey628
