import WholeLoop684
import MainRoute684
namespace LoomE4.PellWhole684
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681 LoomE4.Budget684 LoomE4.PellBound681 LoomE4.WholeLoop684 LoomE4.MainRoute684
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000

def mainBill (H:Nat):Pair:=⟨bill mainCap (W H),bill mainCap (C H)⟩
def uniformGrant (B L:Nat):Pair:=⟨workBudget (wideH B L) L,consBudget (wideH B L) L⟩
def typedInput (d x y mode a0:Nat)(rows:List PellBound681.Row):Value:=.tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple (rowsV rows)]
theorem main_shape_budget (H:Nat)(K:Pair):budget H K actualMain=mainBill H+K:=by
 unfold budget;rw [actual_main_cap];have h:mainCap 7=1:=rfl
 rw [h];apply Pair.ext' <;> simp [mainBill,Pair.add_W,Pair.add_C]
theorem whole_bill (B L:Nat):entryQuote.price+(mainBill (wideH B L)+restBill (wideH B L) L)=uniformGrant B L:=by
 apply Pair.ext'
 · simp only [mainBill,restBill,times,loopBill,finishBill,uniformGrant,workBudget,Pair.add_W,Quote.price,entryQuote,Quote.known];omega
 · simp only [mainBill,restBill,times,loopBill,finishBill,uniformGrant,consBudget,Pair.add_C,Quote.price,entryQuote,Quote.known];omega

theorem typed_funded (B d x y mode a0:Nat)(rows:List PellBound681.Row)
 (hB:3≤B)(hd:bits d≤B)(hx:bits x≤B)(hy:bits y≤B)(hm:bits mode≤B)(ha:bits a0≤B)
 (hL:bits rows.length≤B)(hrs:∀ r∈rows,RowFits B r):
 ∃ v p,Finishes prog none (typedInput d x y mode a0 rows) (uniformGrant B rows.length) ∧
 (∀ o,Runs prog none (typedInput d x y mode a0 rows) (uniformGrant B rows.length) o→o.result=.returned v∧total o.trace=p) ∧ p≤uniformGrant B rows.length:=by
 let L:=rows.length
 let H:=wideH B L
 let K:=restBill H L
 have hH:1≤H:=by have:=wideH_raw B L;omega
 have hHB:=wideH_raw B L
 obtain ⟨hs1,hs2,hs3,_,_⟩:=raw_main_widths hB ha hd hx hy
 have hw:∀ v∈mainTemps d x y mode a0 (rowsV rows).length,bits v≤H:=by
   intro v hv
   simp only [mainTemps,rowsV,List.length_map,List.mem_cons,List.not_mem_nil,or_false] at hv
   rcases hv with e|e|e|e|e|e|e|e|e|e|e|e|e|e|e|e
   all_goals subst v
   all_goals first
    | exact Nat.le_trans hd (by omega)
    | exact Nat.le_trans hx (by omega)
    | exact Nat.le_trans hy (by omega)
    | exact Nat.le_trans hm (by omega)
    | exact Nat.le_trans ha (by omega)
    | exact Nat.le_trans hL (by omega)
    | exact Nat.le_trans hs1 hHB
    | exact Nat.le_trans hs2 hHB
    | exact Nat.le_trans hs3 hHB
    | (change 1≤H;exact hH)
    | (change 2≤H;omega)
    | (change 3≤H;omega)
 have hseed:=BoundLoop.seed hB hd ha hx hy hm hL hrs
 have hnext:0<(rowsV rows).length→∃v p,close prog 100 ((L+1)+2) 4 (LoomE4.ShelfPell.loopArgs d a0 (rowsV rows) 0 0 1 a0 0 1 1 0 0 mode x y)=some (v,p)∧p≤K:=by
  intro hl
  have hi:0<rows.length:=by simpa [rowsV] using hl
  obtain ⟨v,p,he,hp⟩:=loop_funded hseed hi
  exact ⟨v,p,by simpa [L,Nat.add_assoc] using he,hp⟩
 obtain ⟨v,p,he,hp⟩:=main_body (k:=L+1) hH hw hnext
 have hclose:close prog 100 (L+4) prog.entry [typedInput d x y mode a0 rows]=some (v,p):=he
 change p≤budget H K actualMain at hp
 rw [main_shape_budget] at hp
 have hk:entryQuote.price+p≤uniformGrant B L:=by
  rw [←whole_bill];exact pair_add_le ⟨Nat.le_refl _,Nat.le_refl _⟩ hp
 obtain ⟨hf,hr⟩:=entry_covered hclose ⟨_,_,rfl,rfl⟩ hk
 exact ⟨v,entryQuote.price+p,hf,hr,hk⟩
#print axioms typed_funded
end LoomE4.PellWhole684
