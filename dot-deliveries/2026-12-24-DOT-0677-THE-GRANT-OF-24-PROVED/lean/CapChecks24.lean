import Tariff24
namespace LoomE4.Inequalities
set_option maxHeartbeats 20000000
example : wholeCap 29 13 6 3 2 = ⟨79255,6835⟩ := by decide
example : wholeCap 6 1 4 7 1 = ⟨14197,1056⟩ := by decide
example : wholeCap 15 6 3 3 0 = ⟨10503,919⟩ := by decide
example : wholeCap 6 2 1 1 0 = ⟨1734,145⟩ := by decide
example : wholeCap 7 2 4 2 0 = ⟨6486,499⟩ := by decide
example : wholeCap 10 3 7 3 0 = ⟨16007,1303⟩ := by decide
example : wholeCap 9 3 3 4 0 = ⟨8089,664⟩ := by decide
example : wholeCap 9 3 6 5 0 = ⟨17290,1405⟩ := by decide
example : wholeCap 6 2 2 1 0 = ⟨2740,220⟩ := by decide
example : wholeCap 7 2 5 2 0 = ⟨7899,604⟩ := by decide
example : wholeCap 7 2 1 3 0 = ⟨2533,207⟩ := by decide
example : wholeCap 9 3 4 4 0 = ⟨10466,853⟩ := by decide
example : wholeCap 10 3 7 5 0 = ⟨21089,1737⟩ := by decide
example : wholeCap 7 2 3 1 0 = ⟨4215,325⟩ := by decide
example : wholeCap 9 3 6 2 0 = ⟨11080,883⟩ := by decide
example : wholeCap 4 1 2 1 1 = ⟨2963,210⟩ := by decide
example : wholeCap 5 1 3 2 1 = ⟨5185,381⟩ := by decide
example : wholeCap 5 1 4 3 1 = ⟨7589,555⟩ := by decide
example : wholeCap 7 2 5 4 1 = ⟨13227,1011⟩ := by decide
example : wholeCap 5 1 2 5 1 = ⟨6877,493⟩ := by decide
example : wholeCap 5 1 3 1 1 = ⟨4044,301⟩ := by decide
example : wholeCap 5 1 4 2 1 = ⟨6214,458⟩ := by decide
example : wholeCap 7 2 5 3 1 = ⟨11190,859⟩ := by decide
example : wholeCap 5 1 2 4 1 = ⟨5970,430⟩ := by decide
example : wholeCap 5 1 3 5 1 = ⟨8608,621⟩ := by decide
example : wholeCap 5 1 4 1 1 = ⟨4839,361⟩ := by decide
example : wholeCap 7 2 5 2 1 = ⟨9153,707⟩ := by decide
example : wholeCap 4 1 1 1 2 = ⟨4081,281⟩ := by decide
example : wholeCap 7 2 3 2 2 = ⟨12153,909⟩ := by decide
example : wholeCap 11 4 5 3 2 = ⟨28837,2375⟩ := by decide
example : wholeCap 9 3 4 4 2 = ⟨25327,1995⟩ := by decide
example : wholeCap 13 5 6 5 2 = ⟨51515,4395⟩ := by decide
example : wholeCap 7 2 3 1 2 = ⟨9475,707⟩ := by decide
example : wholeCap 6 2 2 2 2 = ⟨8589,655⟩ := by decide
example : wholeCap 9 3 4 3 2 = ⟨21399,1683⟩ := by decide
example : wholeCap 13 5 6 4 2 = ⟨44517,3791⟩ := by decide
example : wholeCap 11 4 5 5 2 = ⟨39517,3267⟩ := by decide
example : wholeCap 6 2 2 1 2 = ⟨6711,512⟩ := by decide
example : wholeCap 9 3 4 2 2 = ⟨17471,1371⟩ := by decide
example : wholeCap 7 2 3 3 2 = ⟨14831,1111⟩ := by decide
theorem two_unknowns_check : wholeCap 6 2 1 2 0 = ⟨1990,166⟩ := by decide
#print axioms two_unknowns_check
end LoomE4.Inequalities
