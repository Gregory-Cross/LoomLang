import Neighbors20
import Tree20
namespace LoomE4.Ramsey668
open ExactBody668 Tariff668 Tree667
set_option maxRecDepth 40000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def rowsV (rs:List Nat):Value:=.tuple (rs.map Value.nat)
def argv (rs:List Nat)(n k i mask w mode:Nat):List Value:=[rowsV rs,.nat n,.nat k,.nat i,.nat mask,.nat w,.nat mode]
def rowAt (rs:List Nat)(i:Nat):Nat:=rs[i]?.getD 0
def takeArgs (rs:List Nat)(n k i mask w mode:Nat):List Value:=
 argv rs n (k-1) (i+1) (mask&&&neighborValue n (rowAt rs i) mode) (w||| (1<<<i)) mode
def skipArgs (rs:List Nat)(n k i mask w mode:Nat):List Value:=argv rs n k (i+1) mask w mode

noncomputable def withSearch (a b:List Value)(x y:Option (Value×Pair)):Oracle:=fun f vs=>
 if f=6 then if vs=a then x else if vs=b then y else none
 else match f,vs with
 | 3,[.nat n,.nat r,.nat mode]=>some (.nat (neighborValue n r mode),neighborPrice n r mode)
 | _,_=>baseOracle f vs

theorem withSearch_ok {a b x y}
 (hx:∀ v p,x=some (v,p)→Call program 6 a v p)
 (hy:∀ v p,y=some (v,p)→Call program 6 b v p):OracleOK program (withSearch a b x y):=by
 intro f vs v p h
 unfold withSearch at h
 split at h
 · rename_i h6;subst f
   split at h
   · rename_i ha;subst vs;exact hx v p h
   · split at h
     · rename_i hb;subst vs;exact hy v p h
     · cases h
 · split at h
   · cases h;exact neighbor_exact _ _ _
   · exact base_ok _ _ _ _ h

theorem none_search (a:List Value):∀ v p,(none:Option (Value×Pair))=some (v,p)→Call program 6 a v p:=by intros;contradiction

theorem some_search {a v p}(h:Call program 6 a v p):
 ∀ w q,some (v,p)=some (w,q)→Call program 6 a w q:=by intro w q he;cases he;exact h

def smul (k:Nat)(p:Pair):Pair:=⟨k*p.W,k*p.C⟩
def searchUnit (B n:Nat):Pair:=⟨86,0⟩+smul 5 (qAB B)+smul 14 (qCmp B)+smul 4 (qBit B)+smul 2 (qShl n)+smul 2 (qShr B n)+qGet B

theorem row_get (rs:List Nat)(i:Nat)(hi:i<rs.length):
 getEvent (rowsV rs) (.nat i)=(.known .getInside (2+bits i) 0,.nat (rowAt rs i)):=by
 simp [rowsV,rowAt,getEvent,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem (show i<(rs.map Value.nat).length by simpa using hi)]

theorem widthSmall {x n B:Nat}(hx:x<2^n)(hn:n+1≤B):bits x≤B:=by
 apply (lt_two_pow_iff_bits_le (by omega : 1≤B)).1
 exact Nat.lt_of_lt_of_le hx (Nat.pow_le_pow_right (by decide) (by omega))

theorem numberWidth {n B x:Nat}(hn:bits (n+1)≤B)(hx:x≤n+1):bits x≤B:=
 Nat.le_trans (bits_mono hx) hn

#print axioms withSearch_ok
#print axioms row_get
#print axioms widthSmall
#print axioms numberWidth
end LoomE4.Ramsey668
