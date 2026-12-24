import FractionOps647
namespace LoomE4.Fraction647
open FractionGraph647 FractionSigned647
open Signed641 (S)
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000

theorem make_body (n d:S)(hd:Signed641.Good d):
 Computes program [enc n,enc d] body_fromTwo (opV (_root_.Fraction647.ofTwo n d)) (makeCost n d) := by
 cases d with
 | pos a=>
   by_cases h:a=0
   · subst a
     simp only [body_fromTwo,_root_.Fraction647.ofTwo,Signed641.abs,ite_true,opV]
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl (computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl computes_lit)) ?_
     simp only [makeCost,ite_true];ops_price
   · simp only [body_fromTwo,_root_.Fraction647.ofTwo,Signed641.abs,h,ite_false,_root_.Fraction647.signFor,opV]
     change Computes program [enc n,enc (.pos a)] _ (.case ⟨"option",2⟩ 1 (normV n a)) _
     refine Computes.cast (computes_caseOf (computes_loc rfl) rfl
       (computes_caseOf (env':=[.nat a,enc n,enc (.pos a)])
        (e':=.cas ⟨"fromTwo","s7"⟩ ⟨"option",2⟩ 1 (.call ⟨"fromTwo","s8"⟩ 11 [.loc ⟨"fromTwo","s9"⟩ 1,.loc ⟨"fromTwo","s10"⟩ 0]))
        (computes_compare (computes_loc rfl) computes_lit) ?_
        (computes_cas (computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (norm_body n a))))) ?_
     · simp [analyse,orderOf,order,Value.empty,h,findArm,xf]
     · simp only [makeCost,h,ite_false];ops_price
 | neg a=>
   have h:a≠0:=by simpa [Signed641.Good] using Nat.ne_of_gt hd
   simp only [body_fromTwo,_root_.Fraction647.ofTwo,Signed641.abs,h,ite_false,_root_.Fraction647.signFor,opV]
   change Computes program [enc n,enc (.neg a)] _ (.case ⟨"option",2⟩ 1 (normV (Signed641.negate n) a)) _
   refine Computes.cast (computes_caseOf (computes_loc rfl) rfl
      (computes_cas (computes_call (obtains_two (computes_call (obtains_one (computes_loc rfl)) rfl rfl (negate_body n)) (computes_loc rfl))
          rfl rfl (norm_body (Signed641.negate n) a)))) ?_
   ops_price

theorem frac_div_body (x y:F)(hy:Signed641.Good y.1):
 Computes program [fv x,fv y] body_fracDiv (opV (_root_.Fraction647.over x y)) (divFracCost x y) := by
 rcases x with ⟨sx,dx⟩;rcases y with ⟨sy,dy⟩
 cases sy with
 | pos a=>
   by_cases h:a=0
   · subst a
     simp only [body_fracDiv,_root_.Fraction647.over,Signed641.abs,ite_true,opV]
     refine Computes.cast (computes_let product_get
       (computes_caseOf getfield rfl (computes_caseOf (computes_compare (computes_loc rfl) computes_lit) rfl computes_lit))) ?_
     simp only [divFracCost,ite_true];ops_price
   · simp only [body_fracDiv,_root_.Fraction647.over,Signed641.abs,h,ite_false,_root_.Fraction647.signFor,opV]
     change Computes program [fv (sx,dx),fv (.pos a,dy)] _ (.case ⟨"option",2⟩ 1 (normV (xf sx dy) (dx*a))) _
     refine Computes.cast (computes_let product_get
       (computes_caseOf getfield rfl
        (computes_caseOf (env':=[.nat a,enc (xf sx dy),fv (sx,dx),fv (.pos a,dy)])
         (e':=.cas ⟨"fracDiv","s18"⟩ ⟨"option",2⟩ 1 (.call ⟨"fracDiv","s19"⟩ 11 [.loc ⟨"fracDiv","s20"⟩ 1,.prim ⟨"fracDiv","s21"⟩ .mul (.get ⟨"fracDiv","s22"⟩ (.loc ⟨"fracDiv","s23"⟩ 2) (.lit ⟨"fracDiv","s24"⟩ (.nat 1))) (.loc ⟨"fracDiv","s25"⟩ 0)]))
         (computes_compare (computes_loc rfl) computes_lit) ?_
         (computes_cas (computes_call (obtains_two (computes_loc rfl) (computes_mul getfield (computes_loc rfl))) rfl rfl (norm_body (xf sx dy) (dx*a))))))) ?_
     · simp [analyse,orderOf,order,Value.empty,h,findArm,xf]
     · simp only [divFracCost,h,ite_false];ops_price
 | neg a=>
   have h:a≠0:=Nat.ne_of_gt hy
   simp only [body_fracDiv,_root_.Fraction647.over,Signed641.abs,h,ite_false,_root_.Fraction647.signFor,opV]
   change Computes program [fv (sx,dx),fv (.neg a,dy)] _ (.case ⟨"option",2⟩ 1 (normV (Signed641.negate (xf sx dy)) (dx*a))) _
   refine Computes.cast (computes_let product_get
     (computes_caseOf getfield rfl
       (computes_cas (computes_call (obtains_two (computes_call (obtains_one (computes_loc rfl)) rfl rfl (negate_body (xf sx dy))) (computes_mul getfield (computes_loc rfl)))
          rfl rfl (norm_body (Signed641.negate (xf sx dy)) (dx*a)))))) ?_
   ops_price
#print axioms make_body
#print axioms frac_div_body
end LoomE4.Fraction647
