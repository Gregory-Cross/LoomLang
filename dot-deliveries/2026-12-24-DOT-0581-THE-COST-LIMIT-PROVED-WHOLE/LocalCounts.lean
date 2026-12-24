import StaticCounts
import Shelf4.Prime.Program
namespace LoomE4.Cost581
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
def quoteCategory (s:Site) : Nat :=
  let key := (s.definition,s.occurrence)
  
  if ([("mmul", "n0"), ("rows", "s5"), ("rows", "s19"), ("rows", "s23"), ("rows", "s27"), ("rows", "s31"), ("prime", "s57"), ("prime", "s61"), ("check", "s11"), ("check", "s15"), ("check", "s55"), ("check", "s59"), ("power_demo", "s1"), ("power_demo", "s5"), ("power_demo", "s9")]:List (String×String)).contains key then 1 else
  if ([("rows", "s11"), ("prime", "s31"), ("prime", "s49"), ("prime", "s92"), ("check", "s3"), ("check", "s47"), ("check", "s131")]:List (String×String)).contains key then 2 else
  if ([("prod", "s2"), ("rows", "s1"), ("rows", "s10"), ("rows", "s36"), ("rows", "s45"), ("rows", "s54"), ("rows", "s63"), ("rows", "s72"), ("rows", "s81"), ("rows", "s90"), ("rows", "s99"), ("rows", "s108"), ("rows", "s133"), ("rows", "s151"), ("rows", "s170"), ("prime", "s2"), ("prime", "s11"), ("prime", "s22"), ("prime", "s30"), ("prime", "s39"), ("prime", "s48"), ("prime", "s66"), ("prime", "s75"), ("prime", "s84"), ("prime", "s96"), ("prime", "s105"), ("prime", "s128"), ("check", "s2"), ("check", "s20"), ("check", "s37"), ("check", "s46"), ("check", "s64"), ("check", "s73"), ("check", "s82"), ("check", "s91"), ("check", "s100"), ("check", "s109"), ("check", "s130"), ("powbin", "n1"), ("powbin", "n7"), ("powbin", "n15"), ("powbin", "n56")]:List (String×String)).contains key then 3 else
  if ([("prod", "s14"), ("rows", "s117"), ("check", "s118")]:List (String×String)).contains key then 4 else
  if ([("prod", "s24"), ("prime", "s113")]:List (String×String)).contains key then 5 else
  if ([("rows", "s163")]:List (String×String)).contains key then 6 else
  if ([("mul", "n0"), ("mmul", "n2")]:List (String×String)).contains key then 7 else
  if ([("mmul", "n1")]:List (String×String)).contains key then 8 else
  if ([("powbin", "n11"), ("powbin", "n52")]:List (String×String)).contains key then 9 else
  if ([("powbin", "n16"), ("powbin", "n57")]:List (String×String)).contains key then 10 else
  0
def maskAt (target:Site) (j:Nat) (s:Site) (k:Nat) : Bool := if s=target then decide (k=j) else true
def allMask (_:Site) (_:Nat) : Bool := true
def count_check0 : List Nat := [15, 2, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0]
theorem counts_check0 : (List.range 20).map (countV quoteCategory (maskAt ⟨"check","s27"⟩ 0) Generated.body_check) = count_check0 := by decide
#print axioms counts_check0
def count_check1 : List Nat := [45, 4, 2, 10, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0]
theorem counts_check1 : (List.range 20).map (countV quoteCategory (maskAt ⟨"check","s27"⟩ 1) Generated.body_check) = count_check1 := by decide
#print axioms counts_check1
def count_check2 : List Nat := [15, 2, 2, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
theorem counts_check2 : (List.range 20).map (countV quoteCategory (maskAt ⟨"check","s27"⟩ 2) Generated.body_check) = count_check2 := by decide
#print axioms counts_check2
def count_prime0 : List Nat := [13, 0, 1, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
theorem counts_prime0 : (List.range 20).map (countV quoteCategory (maskAt ⟨"prime","s18"⟩ 0) Generated.body_prime) = count_prime0 := by decide
#print axioms counts_prime0
def count_prime1 : List Nat := [50, 2, 2, 10, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0]
theorem counts_prime1 : (List.range 20).map (countV quoteCategory (maskAt ⟨"prime","s18"⟩ 1) Generated.body_prime) = count_prime1 := by decide
#print axioms counts_prime1
def count_rowsBody : List Nat := [74, 5, 1, 13, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 0, 0, 0]
theorem counts_rowsBody : (List.range 20).map (countV quoteCategory (maskAt ⟨"rows","s0"⟩ 0) Generated.body_rows) = count_rowsBody := by decide
#print axioms counts_rowsBody
def count_rowsEnd : List Nat := [5, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
theorem counts_rowsEnd : (List.range 20).map (countV quoteCategory (maskAt ⟨"rows","s0"⟩ 1) Generated.body_rows) = count_rowsEnd := by decide
#print axioms counts_rowsEnd
end LoomE4.Cost581
