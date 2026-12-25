import PellRoute681
namespace LoomE4.PellHelpers681
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681 LoomE4.PellRoute681 LoomE4.PellQuote676
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

def mp (x y:Nat):Pair:=localQuote.price+localQuote.price+(mulQuote x y).price
theorem mul_exact (k x y:Nat):close prog 100 (k+1) 1 [.nat x,.nat y]=some (.nat (x*y),mp x y):=rfl
theorem mul_route {H x y:Nat}(hx:LoomE4.bits x≤H)(hy:LoomE4.bits y≤H)(k:Nat):Routed H (bodyShape (calls k) 100 1) (mp x y):=by
  change Routed H (.seq (.seq (.event 0) (.event 0)) (.event 1)) _
  exact seq_route (seq_route (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩) (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩)) (event_route (mul_cap hx hy))

def ord (j:Nat):Value:=.case order j .empty
def flag (j:Nat):Nat:=if j=1 ∨ j=2 then 1 else 0
def eqflag (j:Nat):Nat:=if j=1 then 1 else 0
theorem order_exact (k j:Nat)(hj:j<3):close prog 100 (k+1) 6 [ord j]=some (.nat (flag j),literalQuote.price):=by
  have h:j=0∨j=1∨j=2:=by omega
  rcases h with rfl|rfl|rfl <;> rfl
theorem order_none_exact (k:Nat):close prog 100 (k+1) 6 [Value.none]=some (.nat 0,literalQuote.price):=rfl
theorem eqtag_exact (k j:Nat)(hj:j<3):close prog 100 (k+1) 7 [ord j]=some (.nat (eqflag j),literalQuote.price):=by
  have h:j=0∨j=1∨j=2:=by omega
  rcases h with rfl|rfl|rfl <;> rfl
theorem eqtag_none_exact (k:Nat):close prog 100 (k+1) 7 [Value.none]=some (.nat 0,literalQuote.price):=rfl
theorem order_route (H k:Nat):Routed H (bodyShape (calls k) 100 6) literalQuote.price:=by
  change Routed H (.branch (.event 0) (.branch (.event 0) (.branch (.event 0) .empty))) _
  exact left_route (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩)
theorem eqtag_route (H k:Nat):Routed H (bodyShape (calls k) 100 7) literalQuote.price:=by
  change Routed H (.branch (.event 0) (.branch (.event 0) .empty)) _
  exact left_route (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩)

def isp (v:Value):Pair:=localQuote.price+literalQuote.price+(primEvent .compare v (.nat 0)).1.price+callQuote.price+literalQuote.price
theorem isnat_exact_nat (k a:Nat):close prog 100 (k+2) 0 [.nat a]=some (.nat 1,isp (.nat a)):=by
  change (do
    let (v,p)← some ((primEvent .compare (.nat a) (.nat 0)).2,localQuote.price+literalQuote.price+(primEvent .compare (.nat a) (.nat 0)).1.price)
    let (w,q)←close prog 100 (k+1) 6 [v]
    pure (w,p+⟨0,0⟩+callQuote.price+q))=some (.nat 1,isp (.nat a))
  by_cases h:a=0
  · subst a; rfl
  · have he:(primEvent .compare (.nat a) (.nat 0)).2=ord 2:=by simp [primEvent,orderOf,ord,h,Nat.not_lt_zero]
    simp [he,order_exact k 2 (by decide),flag,isp,Pair.add_assoc',callQuote,literalQuote,Quote.price,Quote.known]
    rfl
theorem isnat_exact_tuple (k:Nat)(vs:List Value):close prog 100 (k+2) 0 [.tuple vs]=some (.nat 0,isp (.tuple vs)):=rfl
theorem isnat_route (H k:Nat)(v:Value)(hq:Cap H 3 (primEvent .compare v (.nat 0)).1.price):Routed H (bodyShape (calls (k+1)) 100 0) (isp v):=by
  change Routed H (.seq (.seq (.seq (.seq (.seq (.event 0) (.event 0)) (.event 3)) .empty) (.event 0)) (.branch (.event 0) (.branch (.event 0) (.branch (.event 0) .empty)))) _
  have h1:Routed H (.event 0) localQuote.price:=event_route ⟨Nat.le_refl _,Nat.le_refl _⟩
  have h2:Routed H (.event 0) literalQuote.price:=event_route ⟨Nat.le_refl _,Nat.le_refl _⟩
  have h3:Routed H (.event 0) callQuote.price:=event_route ⟨Nat.le_refl _,Nat.le_refl _⟩
  have h4:=seq_route (seq_route h1 h2) (event_route hq)
  have he:=seq_route h4 (empty_route H)
  have h5:=seq_route (seq_route he h3) (order_route H k)
  exact h5
#print axioms mul_exact
#print axioms mul_route
#print axioms order_exact
#print axioms eqtag_exact
#print axioms isnat_exact_nat
#print axioms isnat_exact_tuple
#print axioms isnat_route
end LoomE4.PellHelpers681
