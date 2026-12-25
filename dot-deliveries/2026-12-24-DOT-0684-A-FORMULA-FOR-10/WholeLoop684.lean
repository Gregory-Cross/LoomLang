import PellLoop684
import FinishBound684
namespace LoomE4.WholeLoop684
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681 LoomE4.Budget684 LoomE4.PellBound681 LoomE4.PellLoop684 LoomE4.PellFinish681 LoomE4.FinishBound684
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

def loopBill (H:Nat):Pair:=⟨bill loopCap (W H),bill loopCap (C H)⟩
def finishBill (H:Nat):Pair:=⟨bill finishCap (W H),bill finishCap (C H)⟩
def times (n:Nat)(p:Pair):Pair:=⟨n*p.W,n*p.C⟩
def restBill (H n:Nat):Pair:=times n (loopBill H)+finishBill H

theorem loop_shape_budget (H:Nat)(K:Pair):budget H K actualLoop=loopBill H+K:=by
 unfold budget;rw [actual_loop_cap];have h:loopCap 7=1:=rfl
 rw [h];apply Pair.ext' <;> simp [loopBill,Pair.add_W,Pair.add_C]
theorem rest_step (H n:Nat):loopBill H+restBill H n=restBill H (n+1):=by
 apply Pair.ext' <;> simp only [restBill,times,Pair.add_W,Pair.add_C,Nat.add_mul,Nat.one_mul] <;> omega
theorem finish_le_rest (H n:Nat):finishBill H≤restBill H n:=⟨Nat.le_add_left _ _,Nat.le_add_left _ _⟩

theorem loop_funded {B d a0 x y mode i mp dp ap p2 p1 q2 q1 odd:Nat}{rows:List PellBound681.Row}
 (h:BoundLoop B d a0 x y mode rows i mp dp ap p2 p1 q2 q1 odd)(hi:i<rows.length):
 ∃v p,close prog 100 (rows.length-i+3) 4 (LoomE4.ShelfPell.loopArgs d a0 (rowsV rows) i mp dp ap p2 p1 q2 q1 odd mode x y)=some (v,p) ∧ p≤restBill (wideH B rows.length) (rows.length-i):=by
 obtain ⟨r,hr,hmem⟩:=row_from_index681 hi
 obtain ⟨m,z,a⟩:=r
 have hn:=h.next hi hmem
 have htemps:=h.temps hi hmem
 let H:=wideH B rows.length
 let n:=rows.length-i
 let K:=restBill H (n-1)
 have h3:3≤H:=by have := wideH_raw B rows.length; have hh:=h.hB; dsimp [H]; omega
 have hf : ∃v p,close prog 100 (n+2) 3 [.nat x,.nat y,.nat (ap*p1+p2),.nat (ap*q1+q2),.nat (1-odd),.nat mode]=some (v,p) ∧ p≤K:=by
  let P:=ap*p1+p2;let Q:=ap*q1+q2
  have hx:bits x≤H:=htemps x (by simp [loopTemps])
  have hy:bits y≤H:=htemps y (by simp [loopTemps])
  have hm:bits mode≤H:=htemps mode (by simp [loopTemps])
  have ho:bits (1-odd)≤H:=htemps _ (by simp [loopTemps])
  have hp:bits P≤H:=htemps _ (by simp [loopTemps,P])
  have hq:bits Q≤H:=htemps _ (by simp [loopTemps,Q])
  obtain ⟨hp2,hpq,hpp,hqq,hpx,hsx,hsy⟩:=finish_width681 h.hB hn.hi hn.hp1 hn.hq1
  have hs:bits (P*P+P*P)≤H:=by
    have hh:=bits_mono (show P*P+P*P≤P*P+P*P+1 by omega)
    exact Nat.le_trans hh hsx
  have hb:=finish_bound h3 hx hy hp hq ho hm hp2 hpq hs hsx hsy
  rw [full_bill] at hb
  have hb':(finishModel x y P Q (1-odd) mode).2≤K:=⟨Nat.le_trans hb.1 (finish_le_rest H (n-1)).1,Nat.le_trans hb.2 (finish_le_rest H (n-1)).2⟩
  refine ⟨(finishModel x y P Q (1-odd) mode).1,(finishModel x y P Q (1-odd) mode).2,?_,hb'⟩
  rw [finish_exact]
 have hnext : i+1<rows.length → ∃v p,close prog 100 (n+2) 4 (LoomE4.ShelfPell.loopArgs d a0 (rowsV rows) (i+1) m z a p1 (ap*p1+p2) q1 (ap*q1+q2) (1-odd) mode x y)=some (v,p) ∧ p≤K:=by
  intro hi'
  obtain ⟨v,p,he,hp⟩:=loop_funded hn hi'
  refine ⟨v,p,?_,?_⟩
  · have hE:rows.length-(i+1)+3=n+2:=by dsimp [n];omega
    rwa [hE] at he
  · have hE:rows.length-(i+1)=n-1:=by dsimp [n];omega
    rwa [hE] at hp
 obtain ⟨v,p,he,hp⟩:=loop_body (K:=K) (k:=n) h hi hr hnext hf
 refine ⟨v,p,?_,?_⟩
 · exact he
 · change p≤budget H K actualLoop at hp
   have hE:rows.length-i=(n-1)+1:=by dsimp [n];omega
   rw [loop_shape_budget] at hp
   rw [hE,←rest_step];exact hp
termination_by rows.length-i
decreasing_by omega
#print axioms loop_funded
end LoomE4.WholeLoop684
