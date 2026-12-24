import Shape
namespace LoomE3.Invert

theorem obtainVal {P : Program} {env : List Value} {s : Site} {op : Op} {done ws : List Value}
    {es : List Expr} {q : Quote} {c : Control} {v : Value}
    (ha : Args P env es ws) (he : op.event (done++ws)=some (q,c)) (h : Val P c v) :
    Val P (.obtain env s op done es) v := by
  induction ha generalizing done with
  | nil => exact .obtainNil (by simpa using he) h
  | cons he1 ht ih =>
    exact .obtainCons he1 (ih (by simpa [List.append_assoc] using he))

theorem callKnown {P : Program} {env : List Value} {s : Site} {f : Nat} {es : List Expr} {ws : List Value}
    {d : Def} {e : Expr} {v : Value} {cost : Pair}
    (ha : Args P env es ws) (hd : P.defs[f]?=some d) (hb : d.body=.plain e)
    (hc : Computes P ws e v cost) : Eval P env (.call s f es) v :=
  .call (obtainVal ha (by rfl) (.plain hd hb (computesVal hc)))

theorem callBodyInv {P : Program} {env : List Value} {s : Site} {f : Nat} {es : List Expr} {ws : List Value}
    {d : Def} {e : Expr} {v : Value}
    (ha : Args P env es ws) (hd : P.defs[f]?=some d) (hb : d.body=.plain e)
    (h : Eval P env (.call s f es) v) : Eval P ws e v := by
  obtain ⟨ws',ha',ht⟩ := callInv h
  have he := argsValues ha' ha
  subst ws'
  exact plainInv hd hb ht

theorem cmpGuardKnown {P : Program} {env : List Value} {s sf sc sp a b c : Site} {l r body : Expr}
    {b0 b1 b2 : Bool} {v : Value} {x y : Nat}
    (h : Eval P env (.caseOf s (.caseOf sc (.prim sp .compare l r) order
      [(0,.lit a (tv b0)),(1,.lit b (tv b1)),(2,.lit c (tv b2))] none)
      truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none)
    (hl:Eval P env l (.nat x)) (hr:Eval P env r (.nat y)) :
    (if x<y then b0 else if x=y then b1 else b2)=true ∧ Eval P (.empty::env) body v := by
  obtain ⟨x',y',hl',hr',hflag,hb⟩ := cmpGuardInv h hf hn
  have hx := Value.nat.inj (valUnique hl' hl)
  have hy := Value.nat.inj (valUnique hr' hr)
  subst x'; subst y'
  exact ⟨hflag,hb⟩

theorem letKnown {P : Program} {env : List Value} {s : Site} {a b : Expr} {v w : Value}
    (ha : Eval P env a w) (h : Eval P env (.letIn s a b) v) :
    Eval P (w::env) b v := by
  obtain ⟨w',ha',hb⟩ := letInv h
  have he := valUnique ha' ha
  subst w'
  exact hb

theorem getVal {P : Program} {env : List Value} {s st si : Site} {i j : Nat} {xs : List Value} {w : Value}
    (hj : env[j]?=some (.tuple xs)) (hi:xs[i]?=some w) :
    Eval P env (.get s (.loc st j) (.lit si (.nat i))) w := by
  have h : (getEvent (.tuple xs) (.nat i)).2=w := by simp [getEvent,hi]
  have h' : Val P (.obtain env s .get [] [.loc st j,.lit si (.nat i)]) (getEvent (.tuple xs) (.nat i)).2 :=
    .obtainCons (.loc hj) (.obtainCons .lit (.obtainNil rfl .ret))
  exact h ▸ Val.get h'

theorem lengthVal {P : Program} {env : List Value} {s st : Site} {j : Nat} {xs : List Value}
    (hj : env[j]?=some (.tuple xs)) :
    Eval P env (.len s (.loc st j)) (.nat xs.length) :=
  .len (.obtainCons (.loc hj) (.obtainNil rfl .ret))

theorem subVal {P : Program} {env : List Value} {s sl sr : Site} {j : Nat} {x y : Nat}
    (hj : env[j]?=some (.nat x)) :
    Eval P env (.prim s .sub (.loc sl j) (.lit sr (.nat y))) (.nat (x-y)) :=
  .prim (.obtainCons (.loc hj) (.obtainCons .lit (.obtainNil rfl .ret)))

theorem plusVal {P : Program} {env : List Value} {s sl sr : Site} {j : Nat} {x y : Nat}
    (hj : env[j]?=some (.nat x)) :
    Eval P env (.prim s .add (.loc sl j) (.lit sr (.nat y))) (.nat (x+y)) :=
  .prim (.obtainCons (.loc hj) (.obtainCons .lit (.obtainNil rfl .ret)))

#print axioms callKnown
#print axioms callBodyInv
#print axioms cmpGuardKnown
#print axioms letKnown
end LoomE3.Invert
