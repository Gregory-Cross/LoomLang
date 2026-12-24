import SchurMath664
namespace Schur664
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000

def pairCountCode (c : Nat) : Nat := if c=2 then 1 else 3

def origCountCode (n c : Nat) : Nat := n + n*pairCountCode c + c*((n*n)/4)

def pos0Code (c i col : Nat) : Nat := 2*(i*c+col)

def pairAtCode (n : Nat) : Nat → Nat → Nat → Nat×Nat
  | _,_,0 => (0,0)
  | a,r,k+1 =>
    let siz := (n+1)-2*a
    if r<siz then (a,a+r) else pairAtCode n (a+1) (r-siz) k

def atLeastCode (c i : Nat) : List Nat :=
  if c=2 then [pos0Code c i 0,pos0Code c i 1]
  else [pos0Code c i 0,pos0Code c i 1,pos0Code c i 2]

def atMostCode (c i r : Nat) : List Nat :=
  if r=0 then [pos0Code c i 0+1,pos0Code c i 1+1]
  else if r=1 then [pos0Code c i 0+1,pos0Code c i 2+1]
  else [pos0Code c i 1+1,pos0Code c i 2+1]

def tripleCode (n c r col : Nat) : List Nat :=
  let p := pairAtCode n 1 r n
  tripleClause c p.1 p.2 col

def origAtCode (n c idx : Nat) : List Nat :=
  if idx<n then atLeastCode c idx
  else
    let j := idx-n
    let p := pairCountCode c
    if j<n*p then atMostCode c (j/p) (j%p)
    else
      let k := j-n*p
      tripleCode n c (k/c) (k%c)

theorem count5 : origCountCode 5 2 = 22 ∧ (originals 5 2).length=22 := by decide
theorem count14 : origCountCode 14 3 = 203 ∧ (originals 14 3).length=203 := by decide

set_option maxRecDepth 100000
set_option maxHeartbeats 15000000

theorem originals5_index : ∀ idx : Fin 22,
    origAtCode 5 2 idx.val = (originals 5 2).getD idx.val [] := by decide

theorem originals14_index : ∀ idx : Fin 203,
    origAtCode 14 3 idx.val = (originals 14 3).getD idx.val [] := by decide

theorem originals5_lookup (i : Nat) (hi : i < origCountCode 5 2) :
    origAtCode 5 2 i = (originals 5 2).getD i [] :=
  originals5_index ⟨i,by simpa only [count5.1] using hi⟩

theorem originals14_lookup (i : Nat) (hi : i < origCountCode 14 3) :
    origAtCode 14 3 i = (originals 14 3).getD i [] :=
  originals14_index ⟨i,by simpa only [count14.1] using hi⟩

#print axioms count5
#print axioms count14
#print axioms originals5_lookup
#print axioms originals14_lookup
end Schur664
