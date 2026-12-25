import ReachBudget700
import Tariff700
namespace LoomE4.PolyCap700
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def U:Pair:=⟨1,0⟩
abbrev EB(P:Program)(env:List Value)(e:Expr)(v:Value)(b:Pair):Prop:=Budget P (.eval env e) v b
abbrev CB(P:Program)(f:Nat)(vs:List Value)(v:Value)(b:Pair):Prop:=Budget P (.transfer f vs) v b

theorem loc_budget {P env s i v}(h:env[i]?=some v):EB P env (.loc s i) v U:=by
 have hh:=paid_budget (P:=P) (q:=localQuote) (s:=s) (c:=.eval env (.loc s i)) (c':=.ret v)
   (fun _=>by simp [plan,h]) (ret_budget P v)
 have he:localQuote.price+⟨0,0⟩=U:=by apply Pair.ext' <;> rfl
 rw [he] at hh
 exact hh

theorem lit_budget {P env s v}:EB P env (.lit s v) v U:=by
 have h:=paid_budget (P:=P) (q:=literalQuote) (s:=s) (c:=.eval env (.lit s v)) (c':=.ret v)
   (fun _=>rfl) (ret_budget P v)
 have he:literalQuote.price+⟨0,0⟩=U:=by apply Pair.ext' <;> rfl
 rw [he] at h
 exact h

theorem plain_budget {P f vs d e v B}(hd:P.defs[f]?=some d)(he:d.body=.plain e)(h:EB P vs e v B):CB P f vs v B:=
 moved_budget (fun _=>by simp [plan,hd,he]) h

theorem case_budget {P env s e c arms els w env' e' v A B}
    (h:EB P env e w A)(ha:analyse env c arms els w=some (.eval env' e'))(h':EB P env' e' v B):
    EB P env (.caseOf s e c arms els) v (A+B):=
 two_budget (fun _=>rfl) (fun _=>by simp [plan,ha]) h h'

inductive ArgsBudget (P:Program)(env:List Value):List Expr→List Value→Pair→Prop
 | nil:ArgsBudget P env [] [] ⟨0,0⟩
 | cons {e es v vs p q}:EB P env e v p→ArgsBudget P env es vs q→ArgsBudget P env (e::es) (v::vs) (p+q)

theorem obtain_budget {P env s op done es vs v A B}(h:ArgsBudget P env es vs A)
    (h':Budget P (.obtain env s op (done++vs) []) v B):
    Budget P (.obtain env s op done es) v (A+B):=by
 induction h generalizing done with
 | nil =>
   have he:⟨0,0⟩+B=B:=by apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C]
   rw [he];simpa using h'
 | @cons e es w ws p q hw ht ih=>
   have hx:Budget P (.obtain env s op (done++[w]) es) v (q+B):=
     ih (done:=done++[w]) (by simpa [List.append_assoc] using h')
   have hy:=two_budget (P:=P) (c:=.obtain env s op done (e::es))
      (c₁:=.eval env e) (c₂:=.obtain env s op (done++[w]) es)
      (f:=.child env s op done es)
      (fun _=>rfl) (fun _=>rfl) hw hx
   have he:p+(q+B)=(p+q)+B:=by apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
   rw [he] at hy
   exact hy

theorem prim_budget {P env s op e f x y p q B}
    (he:EB P env e x p)(hf:EB P env f y q)(hb:(primEvent op x y).1.price≤B):
    EB P env (.prim s op e f) (primEvent op x y).2 (p+q+B):=by
 let v:=(primEvent op x y).2
 let q0:={(primEvent op x y).1 with operands:=[x,y]}
 have hv:Budget P (.obtain env s (.prim op) [x,y] []) v B:=by
   have hh:=paid_budget (P:=P) (s:=s) (q:=q0) (c:=.obtain env s (.prim op) [x,y] []) (c':=.ret v)
      (fun _=>by simp [plan,Op.event,Op.priced,q0,v]) (ret_budget P v)
   apply weaken hh
   change q0.price+⟨0,0⟩≤B
   have he:q0.price+⟨0,0⟩=(primEvent op x y).1.price:=by apply Pair.ext' <;> simp [q0,Quote.price,Pair.add_W,Pair.add_C]
   rw [he];exact hb
 have ha:=ArgsBudget.cons he (ArgsBudget.cons hf (ArgsBudget.nil (P:=P) (env:=env)))
 have hh:=obtain_budget (done:=[]) ha (by simpa using hv)
 have hz:=moved_budget (P:=P) (c:=.eval env (.prim s op e f)) (fun _=>rfl) hh
 have he:(p+(q+⟨0,0⟩))+B=p+q+B:=by apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
 rw [he] at hz
 exact hz

theorem call_budget {P env s f es vs v A B}
    (h:ArgsBudget P env es vs A)(h':CB P f vs v B):
    EB P env (.call s f es) v (A+U+B):=by
 let q0:={callQuote with operands:=vs}
 have hpaid:=paid_budget (P:=P) (s:=s) (q:=q0) (c:=.obtain env s (.call f) vs []) (c':=.transfer f vs)
   (fun _=>by simp [plan,Op.event,Op.priced,q0]) h'
 have hh:=obtain_budget (done:=[]) h (by simpa using hpaid)
 have hz:=moved_budget (P:=P) (c:=.eval env (.call s f es)) (fun _=>rfl) hh
 have he:A+(q0.price+B)=A+U+B:=by apply Pair.ext' <;> simp [q0,U,Quote.price,callQuote,Quote.known,Pair.add_W,Pair.add_C] <;> omega
 rw [he] at hz
 exact hz

#print axioms loc_budget
#print axioms case_budget
#print axioms obtain_budget
#print axioms prim_budget
#print axioms call_budget
end LoomE4.PolyCap700
