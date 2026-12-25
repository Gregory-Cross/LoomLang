import Shelf.Price.Bounds
/- A loop costs one amount for each round and one for the end. -/
set_option linter.all false
namespace LoomE3.Rounds
open Bounds
def scale (k:Nat)(p:Pair):Pair:=⟨k*p.W,k*p.C⟩
def splitBill (remaining:Nat)(step finish:Pair):Pair:=scale remaining step+finish
theorem split_zero (s f:Pair):splitBill 0 s f=f:=by apply Pair.ext' <;> simp [splitBill,scale]
theorem split_succ (k:Nat)(s f:Pair):splitBill (k+1) s f=s+splitBill k s f:=by
 apply Pair.ext' <;> simp [splitBill,scale,Nat.add_mul] <;> omega
theorem split_mono {k l:Nat}{step finish:Pair}(h:k≤l):splitBill k step finish≤splitBill l step finish:=by
 simp [splitBill,scale,Pair.le_def];exact ⟨Nat.mul_le_mul_right _ h,Nat.mul_le_mul_right _ h⟩
theorem local_early {P env e v b k s f}(h:BExpr P env e v b)(hb:b≤s):
 BExpr P env e v (splitBill (k+1) s f):=by
 apply h.weaken;apply leT hb;rw [split_succ]
 exact ⟨by simp,by simp⟩
theorem local_finish {P env e v f s}(h:BExpr P env e v f):
 BExpr P env e v (splitBill 0 s f):=by simpa [split_zero] using h
theorem local_step {P env e v k s f b}(h:BExpr P env e v b)(hb:b≤s+splitBill k s f):
 BExpr P env e v (splitBill (k+1) s f):=by rw [split_succ];exact h.weaken hb
end LoomE3.Rounds
