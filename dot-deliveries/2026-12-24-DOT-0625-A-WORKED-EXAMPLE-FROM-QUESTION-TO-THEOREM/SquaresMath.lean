import Init
namespace SquaresMath625
theorem square_mod_four (n : Nat) : (n*n)%4 = 0 ∨ (n*n)%4 = 1 := by
 rw [Nat.mul_mod]
 have h : n%4 < 4 := Nat.mod_lt _ (by decide)
 have hu : n%4=0 ∨ n%4=1 ∨ n%4=2 ∨ n%4=3 := by omega
 rcases hu with h | h | h | h <;> simp [h]

theorem obstruction {n a b : Nat} (h : a*a=n+b*b) : n%4 ≠ 2 := by
 intro he
 have e := congrArg (fun x : Nat => x%4) h
 rw [Nat.add_mod] at e
 rcases square_mod_four a with ha|ha <;> rcases square_mod_four b with hb|hb <;>
   simp [ha,hb,he] at e

theorem odd_witness (k : Nat) : (k+1)*(k+1) = (2*k+1)+k*k := by
 rw [Nat.add_mul,Nat.mul_add,Nat.mul_add]
 simp
 omega

theorem four_witness (k : Nat) : (k+2)*(k+2) = 4*(k+1)+k*k := by
 rw [Nat.add_mul,Nat.mul_add,Nat.mul_add,Nat.mul_add]
 omega

theorem existence (n : Nat) : (∃ a b, a*a=n+b*b) ↔ n%4 ≠ 2 := by
 constructor
 · rintro ⟨a,b,h⟩
   exact obstruction h
 · intro h
   have he := Nat.mod_add_div n 4
   have hb := Nat.mod_lt n (by decide : 0<4)
   have hr : n%4=0 ∨ n%4=1 ∨ n%4=3 := by omega
   rcases hr with hr|hr|hr
   · cases e : n/4 with
     | zero => exact ⟨0,0,by omega⟩
     | succ k => exact ⟨k+2,k,by have hx := four_witness k; omega⟩
   · exact ⟨2*(n/4)+1,2*(n/4),by have hx:=odd_witness (2*(n/4)); omega⟩
   · let k := 2*(n/4)+1
     have hn : n=2*k+1 := by dsimp [k]; omega
     exact ⟨k+1,k,by rw [odd_witness, ← hn]⟩

#print axioms existence
end SquaresMath625
