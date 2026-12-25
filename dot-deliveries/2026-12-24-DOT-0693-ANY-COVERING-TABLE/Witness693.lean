import Loops693
import Complete693
namespace Cover693
open LoomE4 CoverFib690
set_option maxHeartbeats 20000000
set_option maxRecDepth 100000

def altered : List CoverFib690.Row := rows.take 1 ++ [⟨3,0,4⟩] ++ rows.drop 2

theorem altered_false:generalCheck a b M altered=false:=by
 cases h:generalCheck a b M altered with
 | false=>rfl
 | true=>
   have hmem:(⟨3,0,4⟩:CoverFib690.Row)∈altered:=by simp [altered]
   have hr:RowGood a b M ⟨3,0,4⟩:=(generalCheck_sound h).2.1 _ hmem
   have hp:3∣a:=hr.2.2.2.2.2.2.1
   have hn:¬3∣a:=by decide +kernel
   exact (hn hp).elim

theorem concrete_returns:∃ p,Returns program (input a b M rows) yes p:=by
 apply returns_of_value
 change program.value 5 [_]=some _
 rw [main_value,concrete_general]
 rfl

theorem altered_returns:∃ p,Returns program (input a b M altered) no p:=by
 apply returns_of_value
 change program.value 5 [_]=some _
 rw [main_value,altered_false]
 rfl

def toy : List CoverFib690.Row := [⟨2,0,3⟩,⟨2,1,3⟩,⟨2,2,3⟩]
def toyWrong : List CoverFib690.Row := [⟨2,0,3⟩,⟨2,1,3⟩,⟨2,1,3⟩]
theorem toy_check : generalCheck 4 6 3 toy=true:=by decide +kernel
theorem toy_wrong : generalCheck 4 6 3 toyWrong=false:=by decide +kernel
theorem toy_returns:∃ p,Returns program (input 4 6 3 toy) yes p:=by
 apply returns_of_value
 change program.value 5 [_]=some _
 rw [main_value,toy_check]
 rfl
theorem toy_wrong_returns:∃ p,Returns program (input 4 6 3 toyWrong) no p:=by
 apply returns_of_value
 change program.value 5 [_]=some _
 rw [main_value,toy_wrong]
 rfl

#print axioms concrete_returns
#print axioms altered_returns
#print axioms toy_returns
#print axioms toy_wrong_returns
end Cover693
