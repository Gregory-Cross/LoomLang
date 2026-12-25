import PellShape681
import PellBody676
import PellQuote676
namespace LoomE4.PellRoute681
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681
abbrev Cap (H:Nat)(k:Fin 8)(p:Pair):Prop:=p≤⟨W H k,C H k⟩
def Routed (H:Nat)(s:Shape)(p:Pair):Prop:=∃ a,Route H s a p.W p.C
theorem empty_route (H:Nat):Routed H .empty ⟨0,0⟩:=⟨zero,Route.empty⟩
theorem event_route {H k p}(h:Cap H k p):Routed H (.event k) p:=⟨one k,Route.event k p.W p.C h.1 h.2⟩
theorem seq_route {H s t p q}(hs:Routed H s p)(ht:Routed H t q):Routed H (.seq s t) (p+q):=by
  obtain ⟨a,ha⟩:=hs;obtain ⟨b,hb⟩:=ht
  exact ⟨add a b,Route.seq ha hb⟩
theorem left_route {H s t p}(h:Routed H s p):Routed H (.branch s t) p:=by obtain ⟨a,ha⟩:=h;exact ⟨a,Route.left ha⟩
theorem right_route {H s t p}(h:Routed H t p):Routed H (.branch s t) p:=by obtain ⟨a,ha⟩:=h;exact ⟨a,Route.right ha⟩
theorem route_price_le {H s p}(h:Routed H s p):p≤⟨bill (cap s) (W H),bill (cap s) (C H)⟩:=by obtain ⟨a,ha⟩:=h;exact route_bill ha

def Certified (H:Nat)(calls:Shapes)(o:Oracle)(env:List Value)(n:Nat)(e:Expr)(v:Value)(p:Pair):Prop:=
 eval o env n e=some (v,p) ∧ Routed H (sh calls n e) p
def CertArgs (H:Nat)(calls:Shapes)(o:Oracle)(env:List Value)(n:Nat)(es:List Expr)(vs:List Value)(p:Pair):Prop:=
 args o env n es=some (vs,p) ∧ Routed H (shList calls n es) p

theorem cert_loc {H calls o env n s i v}(h:env[i]?=some v): Certified H calls o env (n+1) (.loc s i) v localQuote.price:=by
  exact ⟨by simp [eval,h],event_route (by exact ⟨Nat.le_refl _,Nat.le_refl _⟩)⟩
theorem cert_lit {H calls o env n s v}: Certified H calls o env (n+1) (.lit s v) v literalQuote.price:=by
  exact ⟨rfl,event_route (by exact ⟨Nat.le_refl _,Nat.le_refl _⟩)⟩
theorem cert_let {H calls o env n s a b v w p q}
 (ha:Certified H calls o env n a v p)(hb:Certified H calls o (v::env) n b w q):
 Certified H calls o env (n+1) (.letIn s a b) w (p+q):=by
  exact ⟨by simp [eval,ha.1,hb.1],seq_route ha.2 hb.2⟩
theorem cert_prim {H calls o env n s op a b v w p q}
 (ha:Certified H calls o env n a v p)(hb:Certified H calls o env n b w q)
 (hq:Cap H (match op with | .mul=>1 | .add=>2 | .sub=>2 | _=>3) (primEvent op v w).1.price):
 Certified H calls o env (n+1) (.prim s op a b) (primEvent op v w).2 (p+q+(primEvent op v w).1.price):=by
  exact ⟨by simp [eval,ha.1,hb.1],seq_route (seq_route ha.2 hb.2) (event_route hq)⟩
theorem cert_get {H calls o env n s a b v w p q}
 (ha:Certified H calls o env n a v p)(hb:Certified H calls o env n b w q)(hq:Cap H 4 (getEvent v w).1.price):
 Certified H calls o env (n+1) (.get s a b) (getEvent v w).2 (p+q+(getEvent v w).1.price):=by
  exact ⟨by simp [eval,ha.1,hb.1],seq_route (seq_route ha.2 hb.2) (event_route hq)⟩
theorem cert_len {H calls o env n s a v p}
 (ha:Certified H calls o env n a v p)(hq:Cap H 5 (lengthEvent v).1.price):
 Certified H calls o env (n+1) (.len s a) (lengthEvent v).2 (p+(lengthEvent v).1.price):=by
  exact ⟨by simp [eval,ha.1],seq_route ha.2 (event_route hq)⟩
theorem cert_cas {H calls o env n s c j a v p}
 (ha:Certified H calls o env n a v p)(hq:Cap H 6 (caseQuote v).price):
 Certified H calls o env (n+1) (.cas s c j a) (.case c j v) (p+(caseQuote v).price):=by
  exact ⟨by simp [eval,ha.1],seq_route ha.2 (event_route hq)⟩
theorem cert_args_nil {H calls o env n}: CertArgs H calls o env (n+1) [] [] ⟨0,0⟩:=⟨rfl,empty_route H⟩
theorem cert_args_cons {H calls o env n a es v vs p q}
 (ha:Certified H calls o env n a v p)(hs:CertArgs H calls o env n es vs q):
 CertArgs H calls o env (n+1) (a::es) (v::vs) (p+q):=by
  exact ⟨by simp [args,ha.1,hs.1],seq_route ha.2 hs.2⟩
theorem cert_call {H calls o env n s f es vs v p q}
 (ha:CertArgs H calls o env n es vs p)(hc:o f vs=some (v,q))(hr:Routed H (calls f) q):
 Certified H calls o env (n+1) (.call s f es) v (p+callQuote.price+q):=by
  exact ⟨by simp [eval,ha.1,hc],seq_route (seq_route ha.2 (event_route (by exact ⟨Nat.le_refl _,Nat.le_refl _⟩))) hr⟩
theorem arms_route {H calls p n arms j e}
 (hh:findArm j arms=some e)(hr:Routed H (sh calls n e) p):
 Routed H (shArms calls n arms) p:=by
 induction arms with
 | nil=>simp [findArm] at hh
 | cons a as ih=>
   rcases a with ⟨i,b⟩
   by_cases he:i=j
   · have eq:b=e:=by simpa [findArm,he] using hh
     subst e
     exact left_route hr
   · have hfind:findArm j as=some e:=by simpa [findArm,he] using hh
     exact right_route (ih hfind)
theorem cert_case_selected {H calls o env n s sub c arms els v w p q j payload e}
 (ha:Certified H calls o env n sub v p)(hv:v=.case c j payload)
 (hf:findArm j arms=some e)(hc:Certified H calls o (payload::env) n e w q):
 Certified H calls o env (n+1) (.caseOf s sub c arms els) w (p+q):=by
  subst v
  exact ⟨by simp [eval,ha.1,analyse,hf,hc.1],seq_route ha.2 (left_route (arms_route hf hc.2))⟩
theorem cert_case_else {H calls o env n s sub c arms v w p q j payload e}
 (ha:Certified H calls o env n sub v p)(hv:v=.case c j payload)(hf:findArm j arms=none)
 (hc:Certified H calls o env n e w q):
 Certified H calls o env (n+1) (.caseOf s sub c arms (some e)) w (p+q):=by
  subst v
  exact ⟨by simp [eval,ha.1,analyse,hf,hc.1],seq_route ha.2 (right_route hc.2)⟩
#print axioms route_price_le
#print axioms cert_loc
#print axioms cert_prim
#print axioms cert_call
#print axioms cert_case_selected
#print axioms cert_case_else
end LoomE4.PellRoute681
