import PolyGuards685
namespace LoomE4.Poly682.Main
open LoomE4.Poly682 LoomE4.Poly682.Arithmetic LoomE4.Poly682.Guards LoomE4.Poly682.Subsets
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

section Read
variable {call : Nat→List Value→Option Value} {env:List Value} {s:Site}
theorem rloc {i:Nat}:ev call env (.loc s i)=env[i]? := by rw [ev]
theorem rlit {v:Value}:ev call env (.lit s v)=some v := by rw [ev]
theorem rlet {a b:Expr}:ev call env (.letIn s a b)=(ev call env a).bind fun v=>ev call (v::env) b := by rw [ev]
theorem rcall {f:Nat}{es:List Expr}:ev call env (.call s f es)=(evs call env es).bind (call f) := by rw [ev]
theorem rget {a b:Expr}:ev call env (.get s a b)=(ev call env a).bind fun x=>(ev call env b).bind fun y=>some (getEvent x y).2 := by rw [ev]
theorem rlen {a:Expr}:ev call env (.len s a)=(ev call env a).bind fun x=>some (lengthEvent x).2 := by rw [ev]
theorem rprim {op:PrimOp}{a b:Expr}:ev call env (.prim s op a b)=(ev call env a).bind fun x=>(ev call env b).bind fun y=>some (primEvent op x y).2 := by rw [ev]
end Read

@[simp] theorem if_yes_zero (p:Prop) [Decidable p] (o:Option Value) :
  (if p then o else some (.nat 0))=some (.nat 1) ↔ p ∧ o=some (.nat 1) := by
  by_cases h:p <;> simp [h]
@[simp] theorem if_zero_yes (p:Prop) [Decidable p] (o:Option Value) :
  (if p then some (.nat 0) else o)=some (.nat 1) ↔ ¬p ∧ o=some (.nat 1) := by
  by_cases h:p <;> simp [h]

theorem len_guard (x:Value)(n:Nat)(a:Option Value):
  branch 1 (lengthEvent x).2 (.nat n) a (some (.nat 0))=some (.nat 1) ↔
  ∃ xs, x=.tuple xs ∧ xs.length=n ∧ a=some (.nat 1) := by
  cases x <;> simp [lengthEvent,branch,ord,Value.none,option]

/-- The actual positive source return has the five integer fields naturally typed.
The factor list's tuple shape and all subsequent checks are handled separately. -/
theorem mainShape (x : Value) (h:program.value 17 [x]=some (.nat 1)) :
    ∃ n p a Fp Fm : Nat, ∃ fs:Value,
      x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fs] := by
  rw [value_plain (d:=def_main) rfl rfl,body_main,ev_branch] at h
  simp only [rlen,rloc,rlit,List.getElem?_cons_zero,Option.bind_some] at h
  obtain ⟨xs,hx,hl,hh⟩ := (len_guard _ _ _).mp h
  subst x
  rcases xs with _|⟨x1,xs⟩
  · simp at hl
  rcases xs with _|⟨x2,xs⟩
  · simp at hl
  rcases xs with _|⟨x3,xs⟩
  · simp at hl
  rcases xs with _|⟨x4,xs⟩
  · simp at hl
  rcases xs with _|⟨x5,xs⟩
  · simp at hl
  rcases xs with _|⟨x6,xs⟩
  · simp at hl
  have he : xs=[] := by simpa using hl
  subst xs
  simp only [rlet,rget,rloc,rlit,ev_branch,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,getEvent,
    self_guard] at hh
  obtain ⟨⟨n,rfl⟩,⟨p,rfl⟩,⟨a,rfl⟩,⟨Fp,rfl⟩,⟨Fm,rfl⟩,_⟩:=hh
  exact ⟨n,p,a,Fp,Fm,x6,rfl⟩

def mainFacts (n p a Fp Fm : Nat) (fs : List Value) : Prop :=
  let M:=p^a
  let T:=(n+1)*(M*M)+1
  let A:=maxDigCode Fp Fm T 1 (n+1)
  let H:=(A+2)^(n/2)
  let D:=A*(H+1)^n
  let B:=2*D+2*H+3
  let X:=evaluateCode Fp T B (n+1)
  let Y:=evaluateCode Fm T B (n+1)
  2≤n ∧ 2≤p ∧ 0<a ∧
  program.value 6 [.nat p,.nat 2]=some (.nat 1) ∧
  0<fs.length ∧
  digitsCode Fp T M 1 n=1 ∧ digitsCode Fm T M 0 n=1 ∧
  2*H<M ∧
  program.value 12 [.tuple fs,.nat 0,.nat fs.length,.nat 0,.nat 1,.nat n,.nat p,.nat M,.nat T,
    .nat (subCode Fp Fm T M (n+1))]=some (.nat 1) ∧
  Y<X ∧
  program.value 16 [.tuple fs,.nat 0,.nat fs.length,.nat 0,.nat 1,.nat n,.nat T,.nat M,.nat H,.nat B,.nat (X-Y)]=some (.nat 1)

theorem oneIndex (x:Nat) : (1 = if x=0 then 0 else if x=1 then 1 else 2) ↔ x=1 := by
  by_cases h:x=0 <;> by_cases h1:x=1 <;> simp [h,h1] at *

theorem mainTyped (n p a Fp Fm : Nat) (fs:List Value)
  (h:program.value 17 [.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,.tuple fs]]=some (.nat 1)) :
  mainFacts n p a Fp Fm fs := by
  rw [value_plain (d:=def_main) rfl rfl] at h
  simpa [mainFacts,body_main,ev_branch,rlet,rget,rlen,rloc,rlit,rcall,rprim,evs,branch_nat,ord,
    primEvent,divmodOf,getEvent,lengthEvent,powerValue,digitsValue,maxDigValue,evaluateValue,subModValue,
    guard_value,if_yes_zero,if_zero_yes,az,oneIndex,Nat.pos_iff_ne_zero,List.length_pos_iff] using h

#print axioms mainShape
#print axioms mainTyped
end LoomE4.Poly682.Main
