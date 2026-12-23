import Std
namespace Card465

structure Row where
  n : Nat
  k : Nat
  a : Nat
  deriving Repr, DecidableEq

-- Exact arithmetic value of 0435 Program('a4-pair').primes.powmod.
-- E=0 deliberately returns 1, even for modulus=1.
def powmod (a e n : Nat) : Nat :=
  if h : e = 0 then 1 else
    let z := powmod a (e >>> 1) n
    let r := (z*z)%n
    if (e &&& 1) = 0 then r else (r*a)%n
termination_by e
decreasing_by rw [Nat.shiftRight_eq_div_pow]; simp; omega

-- Euclid, original y-first condition and remainder.
def gcdLoop (x y : Nat) : Nat :=
  if h : y = 0 then x else gcdLoop y (x % y)
termination_by y
decreasing_by exact Nat.mod_lt _ (Nat.pos_of_ne_zero h)

def primeStep (q : Nat) (r : Row) : Bool :=
  if 1 < q then
    if 0 < r.k then
      if r.n = r.k*q+1 then
        if r.n < q*q then
          if 1 < r.a then
            if r.a < r.n then
              if powmod r.a (r.n-1) r.n = 1 then
                gcdLoop (powmod r.a r.k r.n-1) r.n == 1
              else false
            else false
          else false
        else false
      else false
    else false
  else false

-- The source's (rows,i) cursor is represented by its unconsumed suffix.
-- The empty suffix is exactly i=length(rows); cons is get(rows,i), then i+1.
def primeLoop : List Row → Nat → Nat → Bool
  | [], q, target => q == target
  | r::tail, q, target => if primeStep q r then primeLoop tail r.n target else false

def checkPrime (rows : List Row) (target : Nat) : Bool :=
  primeLoop rows 2 target

-- Entry tuple positions are (target, p, q, pRows, qRows).
def checkFactor (target p q : Nat) (pRows qRows : List Row) : Bool :=
  if p*q = target then
    if checkPrime pRows p then checkPrime qRows q else false
  else false

-- Plant: exactly one predicate changed, original '<' becomes '>'.
def weakStep (q : Nat) (r : Row) : Bool :=
  if 1 < q then
    if 0 < r.k then
      if r.n = r.k*q+1 then
        if r.n > q*q then
          if 1 < r.a then
            if r.a < r.n then
              if powmod r.a (r.n-1) r.n = 1 then
                gcdLoop (powmod r.a r.k r.n-1) r.n == 1
              else false
            else false
          else false
        else false
      else false
    else false
  else false

def weakLoop : List Row → Nat → Nat → Bool
  | [], q, target => q == target
  | r::tail, q, target => if weakStep q r then weakLoop tail r.n target else false

end Card465
