import Known
import Flags
namespace LoomE3.Invert
theorem truthTrueNotFalse (p:Value) : Value.case truth 1 p≠tv false := by simp [tv]
theorem truthTrueNotNone (p:Value) : Value.case truth 1 p≠Value.none := by simp [Value.none,truth,option]

theorem primKnown {P : Program} {env : List Value} {s : Site} {op : PrimOp} {l r : Expr} {a b : Value}
    (hl:Eval P env l a) (hr:Eval P env r b) : Eval P env (.prim s op l r) (primEvent op a b).2 :=
  .prim (.obtainCons hl (.obtainCons hr (.obtainNil rfl .ret)))

theorem branchKnown {P : Program} {env : List Value} {s : Site} {e : Expr}
    {c : Choice} {arms : List (Nat×Expr)} {els : Option Expr} {v w : Value} {next : Control}
    (h:Eval P env (.caseOf s e c arms els) v) (hw:Eval P env e w) (ha:analyse env c arms els w=some next) :
    Val P next v := by
  obtain ⟨w',next',hw',ha',hv'⟩ := branchInv h
  have he := valUnique hw' hw
  subst w'
  rw [ha] at ha'
  cases ha'
  exact hv'

theorem orderKnown {P : Program} {env : List Value} {s sc : Site} {l r : Expr}
    {arms : List (Nat×Expr)} {els : Option Expr} {v : Value} {a b : Nat} {body:Expr}
    (h:Eval P env (.caseOf s (.prim sc .compare l r) order arms els) v)
    (hl:Eval P env l (.nat a)) (hr:Eval P env r (.nat b))
    (he:findArm (kOrder a b) arms=some body) : Eval P (.empty::env) body v := by
  apply branchKnown h (primKnown hl hr)
  simp only [primEvent,orderOf,analyse,ite_true]
  change (match findArm (kOrder a b) arms, els with | some e, _ => some (Control.eval (.empty::env) e) | none,some e => some (Control.eval env e) | none,none => none)=_
  rw [he]

theorem callEval {P : Program} {env : List Value} {s : Site} {f : Nat} {es : List Expr} {ws : List Value}
    {d : Def} {e : Expr} {v : Value}
    (ha : Args P env es ws) (hd : P.defs[f]?=some d) (hb : d.body=.plain e)
    (hc : Eval P ws e v) : Eval P env (.call s f es) v :=
  .call (obtainVal ha (by rfl) (.plain hd hb hc))

theorem guardCall2 {P : Program} {env : List Value} {s sf sc : Site} {f:Nat} {a b body : Expr} {v : Value}
    {d : Def} {e : Expr}
    (h : Eval P env (.caseOf s (.call sc f [a,b]) truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none) (hd : P.defs[f]?=some d) (hb:d.body=.plain e) :
    ∃ x y p, Eval P env a x ∧ Eval P env b y ∧ Eval P [x,y] e (.case truth 1 p) ∧ Eval P (p::env) body v := by
  obtain ⟨p,hc,hbody⟩ := guardInv h hf hn
  obtain ⟨ws,ha,ht⟩ := callInv hc
  obtain ⟨x,y,rfl,hx,hy⟩ := argsTwo ha
  exact ⟨x,y,p,hx,hy,plainInv hd hb ht,hbody⟩

theorem letKnownVal {P : Program} {env : List Value} {s : Site} {a b : Expr} {v w : Value}
    (h : Eval P env (.letIn s a b) v) (ha : Eval P env a w) :
    Eval P (w::env) b v := letKnown ha h

theorem getLocNatVal {P : Program} {env : List Value} {s st si : Site} {j ji i : Nat}
    {xs : List Value} {w : Value}
    (hj : env[j]?=some (.tuple xs)) (hji : env[ji]?=some (.nat i)) (hi:xs[i]?=some w) :
    Eval P env (.get s (.loc st j) (.loc si ji)) w := by
  have h : (getEvent (.tuple xs) (.nat i)).2=w := by simp [getEvent,hi]
  have h' : Val P (.obtain env s .get [] [.loc st j,.loc si ji]) (getEvent (.tuple xs) (.nat i)).2 :=
    .obtainCons (.loc hj) (.obtainCons (.loc hji) (.obtainNil rfl .ret))
  exact h ▸ Val.get h'
#print axioms orderKnown
#print axioms callEval
#print axioms guardCall2
end LoomE3.Invert
