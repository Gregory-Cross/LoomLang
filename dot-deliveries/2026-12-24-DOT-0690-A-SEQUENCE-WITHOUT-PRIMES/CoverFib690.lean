import Init
namespace CoverFib690
set_option maxHeartbeats 10000000
set_option maxRecDepth 100000

def advance (x y:Nat) : Nat→Nat×Nat
 | 0 => (x,y)
 | n+1 => let z:=advance x y n; (z.2,z.1+z.2)

def term (a b n:Nat):Nat := (advance a b n).1

theorem adv_add (a b r s:Nat) :
    advance a b (r+s)=advance (advance a b r).1 (advance a b r).2 s:=by
  induction s with
  | zero=>rfl
  | succ s ih=>simp [Nat.add_succ,advance,ih]

theorem adv_linear (a b n:Nat) :
    (advance a b n).1 = a*(advance 1 0 n).1+b*(advance 0 1 n).1 ∧
    (advance a b n).2 = a*(advance 1 0 n).2+b*(advance 0 1 n).2:=by
  induction n with
  | zero=>simp [advance]
  | succ n ih=>
    simp only [advance,ih.1,ih.2,Nat.mul_add]
    constructor
    · trivial
    · omega

theorem step_dvd {p x y s:Nat}(hx:p∣x)(hs:p∣(advance 0 1 s).1):
    p∣(advance x y s).1:=by
  rw [(adv_linear x y s).1]
  exact Nat.dvd_add (Nat.dvd_mul_right_of_dvd hx _) (Nat.dvd_mul_left_of_dvd hs _)

theorem row_dvd {a b p r s:Nat}(hr:p∣term a b r)(hs:p∣(advance 0 1 s).1)(k:Nat):
    p∣term a b (r+k*s):=by
  induction k with
  | zero=>simpa using hr
  | succ k ih=>
    rw [Nat.succ_mul,←Nat.add_assoc]
    unfold term at ih ⊢
    rw [adv_add]
    exact step_dvd ih hs

theorem pair_above {a b d:Nat}(ha:d<a)(hb:d<b)(n:Nat):
    d<(advance a b n).1 ∧ d<(advance a b n).2:=by
  induction n with
  | zero=>exact ⟨ha,hb⟩
  | succ n ih=>
    simp only [advance]
    omega

def PrimeNat (n:Nat):Prop:=2≤n ∧ ∀ d:Nat,d∣n→d=1∨d=n
structure Row where
  p : Nat
  r : Nat
  s : Nat
deriving Repr

def RowGood (a b M:Nat)(r:Row):Prop:=
  1<r.p ∧ r.p<a ∧ r.p<b ∧ 0<r.s ∧ r.r<r.s ∧ r.s∣M ∧
  r.p∣term a b r.r ∧ r.p∣(advance 0 1 r.s).1

def Accepted (a b M:Nat)(rs:List Row):Prop:=
  0<M ∧ (∀ r∈rs,RowGood a b M r) ∧
  ∀ i, i<M → ∃ r∈rs,i%r.s=r.r

theorem mod_of_mod {n M s:Nat}(h:s∣M):n%M%s=n%s:=by
  exact Nat.mod_mod_of_dvd n h

theorem accepted_no_prime {a b M:Nat}{rs:List Row}(h:Accepted a b M rs)(n:Nat):
    ¬PrimeNat (term a b n):=by
  obtain ⟨hM,hrows,hcov⟩:=h
  obtain ⟨r,hr,hmod⟩:=hcov (n%M) (Nat.mod_lt n hM)
  obtain ⟨hp,ha,hb,hs,hrlt,hsM,hd,hm⟩:=hrows r hr
  have he:n%r.s=r.r:=by rw [←mod_of_mod hsM];exact hmod
  have hn:n=r.r+(n/r.s)*r.s:=by
    have hdiv:=Nat.mod_add_div n r.s
    rw [he,Nat.mul_comm] at hdiv
    omega
  have hterm:r.p∣term a b n:=by rw [hn];exact row_dvd hd hm _
  have hlt:r.p<term a b n:=(pair_above ha hb n).1
  intro hprime
  rcases hprime.2 _ hterm with h1|heq <;> omega

#print axioms accepted_no_prime
end CoverFib690
