import Budget684
import PellHelpers681
namespace LoomE4.LoopHelpers684
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681 LoomE4.PellRoute681 LoomE4.PellHelpers681 LoomE4.Budget684
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem b_mul_call {H K k env n s es x y p}
 (ha:ACert H K (calls 4) (close prog 100 (k+2)) env n es [.nat x,.nat y] p)
 (hx:bits x≤H)(hy:bits y≤H):
 Cert H K (calls 4) (close prog 100 (k+2)) env (n+1) (.call s 1 es) (.nat (x*y)) (p+callQuote.price+mp x y):=by
 exact b_call ha (mul_exact (k+1) x y) (route_bound (mul_route hx hy 3))
theorem b_nat_call {H K k env n s es x p}
 (ha:ACert H K (calls 4) (close prog 100 (k+2)) env n es [.nat x] p)
 (hx:bits x≤H)(hH:1≤H):
 Cert H K (calls 4) (close prog 100 (k+2)) env (n+1) (.call s 0 es) (.nat 1) (p+callQuote.price+isp (.nat x)):=by
 exact b_call ha (isnat_exact_nat k x) (route_bound (isnat_route H 2 (.nat x) (PellQuote676.cmp_cap hx hH)))
theorem b_eq_call {H K k env n s es p}
 (ha:ACert H K (calls 4) (close prog 100 (k+2)) env n es [orderOf 3 3] p):
 Cert H K (calls 4) (close prog 100 (k+2)) env (n+1) (.call s 7 es) (.nat 1) (p+callQuote.price+literalQuote.price):=by
 exact b_call ha (eqtag_exact (k+1) 1 (by decide)) (route_bound (eqtag_route H 3))
#print axioms b_mul_call
#print axioms b_nat_call
#print axioms b_eq_call
end LoomE4.LoopHelpers684
