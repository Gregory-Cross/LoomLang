import Kit608
namespace LoomE4.Gcd608
open Kit608
def s (x: String):Site := ⟨"g",x⟩
-- g(a,b) compares a with 0, returns b when equal, otherwise g(b mod a,a).
def recur : Expr :=
 .call (s "recursive") 1
   [.get (s "rem") (.prim (s "divide") .divmod (.loc (s "b") 2) (.loc (s "a") 1)) (.lit (s "one") (.nat 1)),
    .loc (s "a-again") 1]
def body : Expr :=
 .caseOf (s "case") (.prim (s "compare") .compare (.loc (s "a-test") 0) (.lit (s "zero") (.nat 0))) order
   [(0,.lit (s "impossible") (.nat 0)),(1,.loc (s "answer") 2),(2,recur)] none
def entry : Expr :=
 .call ⟨"main","call"⟩ 1
   [.get ⟨"main","first"⟩ (.loc ⟨"main","pair-left"⟩ 0) (.lit ⟨"main","zero"⟩ (.nat 0)),
    .get ⟨"main","second"⟩ (.loc ⟨"main","pair-right"⟩ 0) (.lit ⟨"main","one"⟩ (.nat 1))]
def program:Program := ⟨[],[⟨"main",1,.plain entry⟩,⟨"g",2,.plain body⟩],0⟩
theorem body_eq (a b:Value):program.value 1 [a,b]=ev program.value [a,b] body :=
 value_plain (d:=⟨"g",2,.plain body⟩) rfl rfl
theorem entry_eq (v:Value):program.value 0 [v]=ev program.value [v] entry :=
 value_plain (d:=⟨"main",1,.plain entry⟩) rfl rfl
theorem loop_value (a b:Nat):program.value 1 [.nat a,.nat b]=some (.nat (Nat.gcd a b)) := by
 rw [body_eq,body]; unfold order
 try reads
 rw [cmp_nat]
 simp only [Nat.not_lt_zero,if_false]
 by_cases h:a=0
 · simp [h]
 · simp only [h,if_false,recur]
   reads
   rw [divmod_nat,rem_get]
   try simp only [Option.bind_some]
   rw [Nat.gcd_rec a b]
   exact loop_value (b%a) a
termination_by a
decreasing_by exact Nat.mod_lt _ (Nat.pos_of_ne_zero h)

theorem pair_value (a b:Nat):program.value program.entry [.tuple [.nat a,.nat b]]=some (.nat (Nat.gcd a b)) := by
 change program.value 0 [.tuple [.nat a,.nat b]]=_
 rw [entry_eq,entry]
 try reads
 change program.value 1 [.nat a,.nat b]=_
 exact loop_value a b
theorem gcd_run (a b:Nat) {σ k o v} (h:Runs program σ (.tuple [.nat a,.nat b]) k o)
    (hr:o.result=.returned v):v=.nat (Nat.gcd a b) := by
 have hv:=Kit608.with_result h hr
 rw [pair_value] at hv
 exact Option.some.inj hv |>.symm
theorem gcd_returns (a b:Nat):∃ p,Returns program (.tuple [.nat a,.nat b]) (.nat (Nat.gcd a b)) p :=
 returns_of_value (pair_value a b)
theorem admitted:program.admitted=true:=by decide +kernel
theorem screened:program.screened=true:=by decide +kernel
#print axioms loop_value
#print axioms gcd_run
#print axioms gcd_returns
#print axioms admitted
#print axioms screened
end LoomE4.Gcd608
