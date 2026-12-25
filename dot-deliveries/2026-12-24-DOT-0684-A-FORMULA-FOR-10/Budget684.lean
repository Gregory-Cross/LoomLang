import PellRoute681
namespace LoomE4.Budget684
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681 LoomE4.PellRoute681

def budget (H:Nat)(K:Pair)(s:Shape):Pair:=⟨bill (cap s) (W H)+(cap s 7)*K.W,bill (cap s) (C H)+(cap s 7)*K.C⟩
theorem pair_add_le {a b c d:Pair}(h:a≤b)(g:c≤d):a+c≤b+d:=⟨Nat.add_le_add h.1 g.1,Nat.add_le_add h.2 g.2⟩
theorem budget_seq (H:Nat)(K:Pair)(s t:Shape):budget H K (.seq s t)=budget H K s+budget H K t:=by
 apply Pair.ext' <;> simp only [budget,cap,bill_add,add,Nat.add_mul,Pair.add_W,Pair.add_C] <;> omega
theorem budget_mono {H K s t}(hle:Le (cap s) (cap t)):budget H K s≤budget H K t:=by
 exact ⟨Nat.add_le_add (bill_mono hle _) (Nat.mul_le_mul_right _ (hle 7)),Nat.add_le_add (bill_mono hle _) (Nat.mul_le_mul_right _ (hle 7))⟩
theorem budget_left (H K s t):budget H K s≤budget H K (.branch s t):=budget_mono (fun i=>Nat.le_max_left _ _)
theorem budget_right (H K s t):budget H K t≤budget H K (.branch s t):=budget_mono (fun i=>Nat.le_max_right _ _)
theorem route_bound {H K s p}(h:Routed H s p):p≤budget H K s:=by
 have hh:=route_price_le h
 exact ⟨Nat.le_trans hh.1 (Nat.le_add_right _ _),Nat.le_trans hh.2 (Nat.le_add_right _ _)⟩
theorem budget_transfer (H:Nat)(K:Pair):budget H K (.event 7)=K:=by
 apply Pair.ext' <;> simp [budget,cap,bill_one,one,W,C]

def Cert (H:Nat)(K:Pair)(calls:Shapes)(o:Oracle)(env:List Value)(n:Nat)(e:Expr)(v:Value)(p:Pair):Prop:=
 eval o env n e=some (v,p) ∧ p≤budget H K (sh calls n e)
def ACert (H:Nat)(K:Pair)(calls:Shapes)(o:Oracle)(env:List Value)(n:Nat)(es:List Expr)(vs:List Value)(p:Pair):Prop:=
 args o env n es=some (vs,p) ∧ p≤budget H K (shList calls n es)
def Good (H:Nat)(K:Pair)(calls:Shapes)(o:Oracle)(env:List Value)(n:Nat)(e:Expr):Prop:=∃ v p,Cert H K calls o env n e v p

theorem from_route {H K calls o env n e v p}(h:Certified H calls o env n e v p):Cert H K calls o env n e v p:=⟨h.1,route_bound h.2⟩
theorem b_loc {H K calls o env n s i v}(h:env[i]?=some v):Cert H K calls o env (n+1) (.loc s i) v localQuote.price:=from_route (cert_loc h)
theorem b_lit {H K calls o env n s v}:Cert H K calls o env (n+1) (.lit s v) v literalQuote.price:=from_route cert_lit

theorem b_prim {H K calls o env n s op a b v w p q}
 (ha:Cert H K calls o env n a v p)(hb:Cert H K calls o env n b w q)
 (hq:Cap H (match op with | .mul=>1 | .add=>2 | .sub=>2 | _=>3) (primEvent op v w).1.price):
 Cert H K calls o env (n+1) (.prim s op a b) (primEvent op v w).2 (p+q+(primEvent op v w).1.price):=by
 refine ⟨by simp [eval,ha.1,hb.1],?_⟩
 change _≤budget H K (.seq (.seq (sh calls n a) (sh calls n b)) (.event _))
 rw [budget_seq,budget_seq]
 exact pair_add_le (pair_add_le ha.2 hb.2) (route_bound (event_route hq))
theorem b_add {H K calls o env n s a b x y p q}
 (ha:Cert H K calls o env n a (.nat x) p)(hb:Cert H K calls o env n b (.nat y) q)(hx:bits x≤H)(hy:bits y≤H):
 Cert H K calls o env (n+1) (.prim s .add a b) (.nat (x+y)) (p+q+(addQuote x y).price):=b_prim ha hb (PellQuote676.add_cap hx hy)
theorem b_sub {H K calls o env n s a b x y p q}
 (ha:Cert H K calls o env n a (.nat x) p)(hb:Cert H K calls o env n b (.nat y) q)(hx:bits x≤H)(hy:bits y≤H):
 Cert H K calls o env (n+1) (.prim s .sub a b) (.nat (x-y)) (p+q+(subQuote x y).price):=b_prim ha hb (PellQuote676.sub_cap hx hy)
theorem b_cmp {H K calls o env n s a b x y p q}
 (ha:Cert H K calls o env n a (.nat x) p)(hb:Cert H K calls o env n b (.nat y) q)(hx:bits x≤H)(hy:bits y≤H):
 Cert H K calls o env (n+1) (.prim s .compare a b) (orderOf x y) (p+q+(compareQuote x y).price):=b_prim ha hb (PellQuote676.cmp_cap hx hy)
theorem b_get {H K calls o env n s a b vs j v p q}
 (ha:Cert H K calls o env n a (.tuple vs) p)(hb:Cert H K calls o env n b (.nat j) q)
 (hh:vs[j]?=some v)(hj:bits j≤H):Cert H K calls o env (n+1) (.get s a b) v (p+q+(getEvent (.tuple vs) (.nat j)).1.price):=by
 have hm: (getEvent (.tuple vs) (.nat j)).2=v:=by simp [getEvent,hh]
 have hp:=PellQuote676.get_cap (List.getElem?_eq_some_iff.mp hh).1 hj
 refine ⟨by simp [eval,ha.1,hb.1,hm],?_⟩
 change _≤budget H K (.seq (.seq (sh calls n a) (sh calls n b)) (.event 4))
 rw [budget_seq,budget_seq]
 exact pair_add_le (pair_add_le ha.2 hb.2) (route_bound (event_route hp))
theorem b_len {H K calls o env n s a vs p}
 (ha:Cert H K calls o env n a (.tuple vs) p)(hh:bits vs.length≤H):Cert H K calls o env (n+1) (.len s a) (.nat vs.length) (p+(lengthEvent (.tuple vs)).1.price):=by
 refine ⟨by simp [eval,ha.1,lengthEvent],?_⟩
 change _≤budget H K (.seq (sh calls n a) (.event 5))
 rw [budget_seq];exact pair_add_le ha.2 (route_bound (event_route (PellQuote676.len_cap hh)))
theorem b_args_nil {H K calls o env n}:ACert H K calls o env (n+1) [] [] ⟨0,0⟩:=⟨rfl,route_bound (empty_route H)⟩
theorem b_args_cons {H K calls o env n a es v vs p q}
 (ha:Cert H K calls o env n a v p)(hs:ACert H K calls o env n es vs q):
 ACert H K calls o env (n+1) (a::es) (v::vs) (p+q):=by
 refine ⟨by simp [args,ha.1,hs.1],?_⟩
 change _≤budget H K (.seq (sh calls n a) (shList calls n es))
 rw [budget_seq];exact pair_add_le ha.2 hs.2
theorem b_call {H K calls o env n s f es vs v p q}
 (ha:ACert H K calls o env n es vs p)(hc:o f vs=some (v,q))(hr:q≤budget H K (calls f)):
 Cert H K calls o env (n+1) (.call s f es) v (p+callQuote.price+q):=by
 refine ⟨by simp [eval,ha.1,hc],?_⟩
 change _≤budget H K (.seq (.seq (shList calls n es) (.event 0)) (calls f))
 rw [budget_seq,budget_seq]
 exact pair_add_le (pair_add_le ha.2 (route_bound (event_route ⟨Nat.le_refl _,Nat.le_refl _⟩))) hr

theorem g_let {H K calls o env n s a b v p}
 (ha:Cert H K calls o env n a v p)(hb:Good H K calls o (v::env) n b):Good H K calls o env (n+1) (.letIn s a b):=by
 obtain ⟨w,q,hq⟩:=hb
 refine ⟨w,p+q,by simp [eval,ha.1,hq.1],?_⟩
 change _≤budget H K (.seq (sh calls n a) (sh calls n b))
 rw [budget_seq];exact pair_add_le ha.2 hq.2
theorem g_case {H K calls o env n s c j a v p}
 (ha:Cert H K calls o env n a v p)(hq:v.h≤H):Good H K calls o env (n+1) (.cas s c j a):=by
 refine ⟨.case c j v,p+(caseQuote v).price,by simp [eval,ha.1],?_⟩
 change _≤budget H K (.seq (sh calls n a) (.event 6))
 rw [budget_seq];exact pair_add_le ha.2 (route_bound (event_route (PellQuote676.case_cap hq)))
theorem g_call {H K calls o env n s f es vs p}
 (ha:ACert H K calls o env n es vs p)(hb:∃ v q,o f vs=some (v,q)∧q≤budget H K (calls f)):
 Good H K calls o env (n+1) (.call s f es):=by obtain ⟨v,q,hc,hr⟩:=hb;exact ⟨v,p+callQuote.price+q,b_call ha hc hr⟩

theorem arms_budget {H K calls n arms j e}(hh:findArm j arms=some e):budget H K (sh calls n e)≤budget H K (shArms calls n arms):=by
 induction arms with
 | nil=>simp [findArm] at hh
 | cons a as ih=>
   rcases a with ⟨i,b⟩
   by_cases he:i=j
   · have eq:b=e:=by simpa [findArm,he] using hh
     subst e;exact budget_left ..
   · have hfind:findArm j as=some e:=by simpa [findArm,he] using hh
     exact ⟨Nat.le_trans (ih hfind).1 (budget_right H K (sh calls n b) (shArms calls n as)).1,Nat.le_trans (ih hfind).2 (budget_right H K (sh calls n b) (shArms calls n as)).2⟩
theorem g_selected {H K calls o env n s sub c arms els v p j payload e}
 (ha:Cert H K calls o env n sub v p)(hv:v=.case c j payload)(hf:findArm j arms=some e)(hc:Good H K calls o (payload::env) n e):
 Good H K calls o env (n+1) (.caseOf s sub c arms els):=by
 subst v;obtain ⟨w,q,hq⟩:=hc
 refine ⟨w,p+q,by simp [eval,ha.1,analyse,hf,hq.1],?_⟩
 change _≤budget H K (.seq (sh calls n sub) (.branch (shArms calls n arms) (match els with | none=>.empty | some e=>sh calls n e)))
 rw [budget_seq]
 have hh:=arms_budget (H:=H) (K:=K) (calls:=calls) (n:=n) hf
 have h3:=budget_left H K (shArms calls n arms) (match els with | none=>.empty | some e=>sh calls n e)
 exact pair_add_le ha.2 ⟨Nat.le_trans hq.2.1 (Nat.le_trans hh.1 h3.1),Nat.le_trans hq.2.2 (Nat.le_trans hh.2 h3.2)⟩
theorem g_case3 {H K calls o env n s sub c1 c2 c3 x y p}
 (ha:Cert H K calls o env n sub (orderOf x y) p)
 (hl:x<y→Good H K calls o (.empty::env) n c1)
 (he:x=y→Good H K calls o (.empty::env) n c2)
 (hg:y<x→Good H K calls o (.empty::env) n c3):
 Good H K calls o env (n+1) (.caseOf s sub ⟨"order",3⟩ [(0,c1),(1,c2),(2,c3)] none):=by
 by_cases h:x<y
 · exact g_selected (j:=0) (payload:=.empty) (e:=c1) ha (by simp [orderOf,order,h]) (by rfl) (hl h)
 · by_cases e:x=y
   · exact g_selected (j:=1) (payload:=.empty) (e:=c2) ha (by simp [orderOf,order,h,e]) (by rfl) (he e)
   · exact g_selected (j:=2) (payload:=.empty) (e:=c3) ha (by simp [orderOf,order,h,e]) (by rfl) (hg (by omega))
#print axioms budget_seq
#print axioms g_case3
#print axioms b_call
end LoomE4.Budget684
