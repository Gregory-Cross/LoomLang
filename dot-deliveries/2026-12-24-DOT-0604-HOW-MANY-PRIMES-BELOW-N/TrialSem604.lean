import TrialProgram604
import Sieve604
namespace LoomE4.Trial604
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

def ebit (a b:Value):Nat := match a,b with | .nat a,.nat b=>if a=b then 1 else 0 | _,_=>0
def lbit (a b:Value):Nat := match a,b with | .nat a,.nat b=>if a<b then 1 else 0 | _,_=>0
theorem eq_sem (x y:Value):program.value 2 [x,y]=some (.nat (ebit x y)) := by
  rw [sem_eq,frame_eq]
  simp only [Option.bind_some,val_eqResult,rules_eqResult,firstMatch,fitHead]
  cases x <;> cases y <;> try rfl
  rename_i a b
  by_cases h:a<b
  · simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,ebit,h,Nat.ne_of_lt h]
  · by_cases he:a=b <;> simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,ebit,h,he]
theorem lt_sem (x y:Value):program.value 3 [x,y]=some (.nat (lbit x y)) := by
  rw [sem_lt,frame_lt]
  simp only [Option.bind_some,val_ltResult,rules_ltResult,firstMatch,fitHead]
  cases x <;> cases y <;> try rfl
  rename_i a b
  by_cases h:a<b
  · simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,lbit,h]
  · by_cases he:a=b <;> simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,lbit,h,he]
theorem guard_nat (a:Nat) (yes no:Option Value):
  onOrder (primEvent .compare (.nat a) (.nat 1)).2 (fun _=>yes) no = if a=1 then yes else no := by
  by_cases h:a<1
  · simp [primEvent,orderOf,order,onOrder,h,Nat.ne_of_lt h]
  · by_cases he:a=1 <;> simp [primEvent,orderOf,order,onOrder,h,he]

theorem shl_nat (a b:Nat):(primEvent .shl (.nat a) (.nat b)).2=.nat (a<<<b):=rfl
theorem shr_nat (a b:Nat):(primEvent .shr (.nat a) (.nat b)).2=.nat (a>>>b):=rfl
theorem bor_nat (a b:Nat):(primEvent .bor (.nat a) (.nat b)).2=.nat (a|||b):=rfl
theorem band_nat (a b:Nat):(primEvent .band (.nat a) (.nat b)).2=.nat (a&&&b):=rfl
theorem bxor_nat (a b:Nat):(primEvent .bxor (.nat a) (.nat b)).2=.nat (a^^^b):=rfl
theorem mul_nat (a b:Nat):(primEvent .mul (.nat a) (.nat b)).2=.nat (a*b):=rfl
theorem one_shl (n:Nat):1<<<n=2^n:=by rw [Nat.shiftLeft_eq];simp
macro "body604" sem:ident fr:ident : tactic => `(tactic|
 (rw [$sem:ident,$fr:ident]; simp only [Option.bind_some,Option.bind_assoc,eq_sem,lt_sem,guard_nat,ebit,lbit,add_nat,sub_nat,shl_nat,shr_nat,bor_nat,band_nat,bxor_nat,mul_nat,one_shl]))

theorem divmod_nat (k p:Nat):(primEvent .divmod (.nat k) (.nat p)).2=.tuple [.nat (k/p),.nat (k%p)]:=rfl
theorem rem_get (k p:Nat):(getEvent (.tuple [.nat (k/p),.nat (k%p)]) (.nat 1)).2=.nat (k%p):=rfl

theorem prime_sem (k p:Nat) (hp:2≤p) (hAlive:Sieve604.Alive (k+1) p k):
    program.value 4 [.nat k,.nat p]=some (.nat (@ite Nat (Sieve604.PrimeNat k) (Classical.propDecidable _) 1 0)) := by
  classical
  body604 sem_prime frame_prime
  by_cases hlt:k<p*p
  · have hprime: Sieve604.PrimeNat k:=(Sieve604.stop_correct (show k+1≤p*p by omega)).1 hAlive |>.2
    simp [hlt,hprime]
  · have hsmall:p<k:=by
      have hmul:=Nat.mul_le_mul_left p (show 2≤p by exact hp)
      rw [Nat.mul_two] at hmul
      omega
    simp only [hlt,if_false,Nat.reduceEqDiff,Option.bind_some,divmod_nat,rem_get]
    by_cases hrem:k%p=0
    · have hnp:¬Sieve604.PrimeNat k:=fun h => Sieve604.prime_no_proper h p hp hsmall (Nat.dvd_iff_mod_eq_zero.mpr hrem)
      simp [ebit,hrem,hnp]
    · have hnext:Sieve604.Alive (k+1) (p+1) k:=(Sieve604.advance hp).2 ⟨hAlive,fun h=>hrem (Nat.dvd_iff_mod_eq_zero.mp h.2)⟩
      simp only [ebit,hrem,if_false,Nat.reduceEqDiff,Option.bind_some,add_nat]
      exact prime_sem k (p+1) (by omega) hnext
termination_by k-p
decreasing_by omega

theorem prime_value (k:Nat) (hk:2≤k):
    program.value 4 [.nat k,.nat 2]=some (.nat (@ite Nat (Sieve604.PrimeNat k) (Classical.propDecidable _) 1 0)) :=
  prime_sem k 2 (by decide) ⟨by omega,hk,fun d hd hlt _=>False.elim (by omega)⟩

theorem count_succ (k:Nat) : Sieve604.primeCount (k+1)=Sieve604.primeCount k+@ite Nat (Sieve604.PrimeNat k) (Classical.propDecidable _) 1 0 := rfl
theorem count_mono {a b:Nat} (h:a≤b):Sieve604.primeCount a≤Sieve604.primeCount b:=by
  induction b with
  | zero=>
    have he:a=0:=by omega
    subst a
    exact Nat.le_refl _
  | succ b ih=>
    by_cases he:a=b+1
    · subst a; exact Nat.le_refl _
    · have hb:a≤b:=by omega
      have hh:=ih hb
      rw [count_succ]
      omega

theorem count_sem (N k c:Nat) (hk:2≤k) (hkn:k≤N):
    program.value 5 [.nat N,.nat k,.nat c]=some (.nat (c+(Sieve604.primeCount N-Sieve604.primeCount k))) := by
  classical
  body604 sem_count frame_count
  by_cases h:k<N
  · simp only [h,if_true,Nat.reduceEqDiff,Option.bind_some]
    rw [prime_value k hk]
    simp only [Option.bind_some,add_nat]
    rw [count_sem N (k+1) _ (by omega) (by omega)]
    have hm:=count_mono (show k+1≤N by omega)
    rw [count_succ] at hm
    rw [count_succ]
    congr 2
    omega
  · have he:k=N:=by omega
    subst k
    simp [Nat.lt_irrefl]
termination_by N-k
decreasing_by omega

theorem count_zero:N=0→Sieve604.primeCount N=0:=by intro h;subst N;rfl
theorem count_two:Sieve604.primeCount 2=0 := by
  classical
  have h0:¬Sieve604.PrimeNat 0:=by simp [Sieve604.PrimeNat]
  have h1:¬Sieve604.PrimeNat 1:=by simp [Sieve604.PrimeNat]
  rw [show (2:Nat)=1+1 by decide,count_succ,show (1:Nat)=0+1 by decide,count_succ]
  simp [h0,h1,Sieve604.primeCount,Sieve604.countWhere]

theorem trial_value (N:Nat):program.value program.entry [.nat N]=some (.nat (Sieve604.primeCount N)) := by
  change program.value 6 [.nat N]=_
  body604 sem_check frame_check
  simp only [if_true,Nat.reduceEqDiff]
  by_cases h:2≤N
  · rw [count_sem N 2 0 (by decide) h,count_two]
    simp
  · have hle:N<2:=by omega
    body604 sem_count frame_count
    simp only [show ¬2<N by omega,if_false,Nat.reduceEqDiff,Option.bind_some]
    have hm:=count_mono (show N≤2 by omega)
    rw [count_two] at hm
    have hz:Sieve604.primeCount N=0:=by omega
    rw [hz]

theorem trial_run_sound (N:Nat) (σ:Schedule) (k:Pair) (o:Outcome)
    (hr:Runs program σ (.nat N) k o) (v:Value) (hv:o.result=.returned v):
    v=.nat (Sieve604.primeCount N) := by
  have hh:=value_of_run hr hv
  rw [trial_value N] at hh
  exact (Option.some.inj hh).symm

theorem trial_returns (N:Nat):∃ p,Returns program (.nat N) (.nat (Sieve604.primeCount N)) p :=
  returns_of_value (trial_value N)
theorem admitted604:program.admitted=true:=by decide +kernel
theorem screened604:program.screened=true:=by decide +kernel
#print axioms trial_value
#print axioms trial_run_sound
#print axioms trial_returns
#print axioms admitted604
#print axioms screened604
end LoomE4.Trial604
