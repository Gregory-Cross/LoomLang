import Lookup4
import Init.Control.Lawful.Instances
namespace LoomE4.Document648
open LoomE4.Decode
set_option maxHeartbeats 3000000
def exprStep (go : Ctx → DefDoc → List String → J → M Expr) (cx : Ctx) (d : DefDoc) (scope : List String) (at' : J) : M Expr := do
  let o ← at'.string "child"
  let s : Site := ⟨d.name, o⟩
  let own := s!"{d.name}.{o}"
  let some node := d.sites.lookup o | bad s!"no site {own}"
  if (← MonadState.get).seen.contains o then bad s!"site {own} reached twice"
  modify fun st => { st with seen := o :: st.seen }
  match node with
  | .arr [.str "local", .str b] =>
    match (scope.zipIdx.filter (·.1 == b)).map (·.2) with
    | [i] => return .loc s i
    | [] => bad s!"no binder {b} in scope at {own}"
    | _ => bad s!"two binders {b} in scope at {own}"
  | .arr [.str "literal", .str r] =>
    let some v := cx.values.lookup r | bad s!"no pool entry {r}"
    rootGrounds cx r
    return .lit s v
  | .arr [.str "let", a, b] =>
    let a ← go cx d scope a
    return .letIn s a (← go cx d (own :: scope) b)
  | .arr [.str "call", .str f, .arr es] =>
    let some i := cx.defs.findIdx? (·.name == f) | bad s!"no definition {f}"
    if es.isEmpty ∨ (cx.defs[i]?.map (·.params.length)) ≠ some es.length then bad s!"arity at {own}"
    return .call s i (← es.mapM (go cx d scope))
  | .arr [.str "tuple", .arr es] => return .tup s (← es.mapM (go cx d scope))
  | .arr [.str "case", .str name, .num j, p] =>
    let c ← tag cx name j "undeclared-choice" "case-number-out-of-range"
    return .cas s c j (← go cx d scope p)
  | .arr [.str "case_of", subject, .str name, .arr arms, els] =>
    if !cx.rows then ground "missing-operation-row"
    let numbers ← arms.mapM fun
      | .arr [.num j, _] => pure j
      | _ => bad s!"branch at {own}"
    let mut before := []
    for j in numbers do
      if before.contains j then ground "duplicate-branch-number"
      before := j :: before
    let c ← match cx.resolve name with
      | some (some c) => do
        for j in numbers do if c.count ≤ j then ground "branch-number-out-of-range"
        if els == .null ∧ (numbers.eraseDups.filter (· < c.count)).length < c.count then
          ground "incomplete-case-coverage"
        pure c
      | some none => pure ⟨name, 0⟩
      | none => do ground "undeclared-analysis-choice"; pure ⟨name, 0⟩
    let subject ← go cx d scope subject
    let bodies ← arms.zipIdx.mapM fun
      | (.arr [.num j, b], i) => do return (j, ← go cx d (s!"{own}.b{i}" :: scope) b)
      | _ => bad s!"branch at {own}"
    let els ← if els == .null then pure none else some <$> go cx d scope els
    return .caseOf s subject c bodies els
  | .arr [.str "prim", .str op, .arr [l, r]] =>
    let known := [("add", PrimOp.add), ("sub", .sub), ("compare", .compare)]
    -- SOURCE compiler/m2/editions/E4/EDITION.md: "| E3-a | "["prim",op,[left,right]] for add, sub and compare" | also for the seven. Left is the number to be shifted or the dividend, right is the amount or the divisor |"
    let later := [("and", PrimOp.band), ("or", .bor), ("xor", .bxor), ("shl", .shl), ("shr", .shr), ("mul", .mul), ("divmod", .divmod)]
    let some op := (if cx.later then known ++ later else known).lookup op
      | bad s!"operation {op}"
    let left ← go cx d scope l
    -- only here may two positions name one child
    return .prim s op left (← if l == r then pure left else go cx d scope r)
  | .arr [.str "length", t] => return .len s (← go cx d scope t)
  | .arr [.str "get", t, i] =>
    let t ← go cx d scope t
    return .get s t (← go cx d scope i)
  | _ => bad s!"node at {own}"


-- Named one-step premise, not a new axiom; actual partial function is opaque.
def ExprEquation : Prop := ∀ cx d scope j st, (Decode.expr cx d scope j).run st = (exprStep Decode.expr cx d scope j).run st
@[simp] theorem okBind {α β:Type} (a:α)(f:α→R β) : ((Except.ok a : R α) >>= f)=f a := rfl
@[simp] theorem okMap {α β:Type} (a:α)(f:α→β) : f <$> (Except.ok a : R α) = .ok (f a) := rfl
@[simp] theorem pureOK {α:Type} (a:α) : (pure a : R α) = .ok a := rfl
@[simp] theorem getRun (st:St) : (MonadState.get : M St).run st = .ok (st,st) := rfl
def seenAt (st : St) (o : String) : St := {st with seen := o::st.seen}
theorem local_step (eqn : ExprEquation) (cx:Ctx)(d:DefDoc)(scope:List String)(o b:String)
   (st:St) (hsite:d.sites.lookup o=some (.arr [.str "local",.str b]))
   (fresh:st.seen.contains o=false)(hi:localIndices scope b=[i]) :
   (Decode.expr cx d scope (.str o)).run st = .ok (.loc ⟨d.name,o⟩ i,seenAt st o) := by
  rw [eqn]
  have hn : o ∉ st.seen := by simpa using fresh
  simp [exprStep,J.string,hsite,hn, StateT.run_bind,StateT.run_monadLift,
    StateT.run_modify,StateT.run_get,Except.bind,seenAt] at ⊢
  unfold localIndices at hi
  rw [hi]
  rfl

theorem actual_local (eqn : ExprEquation) (cx:Ctx)(d:DefDoc)(scope:List String)(o b:String)
   (st:St)(hsite:d.sites.lookup o=some (.arr [.str "local",.str b]))
   (fresh:st.seen.contains o=false)(hi:localIndices scope b=[i]) :
   ∃ out, (Decode.expr cx d scope (.str o)).run st = .ok (.loc ⟨d.name,o⟩ i,out) ∧
    scope[i]? = some b ∧ ∀ j, scope[j]? = some b → j=i := by
  exact ⟨_,local_step eqn cx d scope o b st hsite fresh hi,unique_local scope b i hi⟩

theorem let_step (eqn:ExprEquation)(cx:Ctx)(d:DefDoc)(scope:List String)(o:String)
    (a b:J)(st s1 s2:St)(ea eb:Expr)
    (hsite:d.sites.lookup o=some (.arr [.str "let",a,b]))
    (fresh:st.seen.contains o=false)
    (ha:(Decode.expr cx d scope a).run (seenAt st o)=.ok (ea,s1))
    (hb:(Decode.expr cx d (s!"{d.name}.{o}"::scope) b).run s1=.ok (eb,s2)) :
    (Decode.expr cx d scope (.str o)).run st=.ok (.letIn ⟨d.name,o⟩ ea eb,s2) := by
  rw [eqn]
  have hn : o ∉ st.seen := by simpa using fresh
  simp [exprStep,J.string,hsite,hn, StateT.run_bind,StateT.run_monadLift,
    StateT.run_modify,StateT.run_get,Except.bind,seenAt] at ⊢
  simp [seenAt] at ha
  simp [ha,hb]

-- The callback can be the actual recursive reader. Each premise is one child
-- traversal in the indicated scope and StateT state, rather than a desired graph equality.
theorem call_step (eqn:ExprEquation)(cx:Ctx)(d:DefDoc)(scope:List String)(o f:String)
    (es:List J)(args:List Expr)(st sf:St)(i:Nat)
    (hsite:d.sites.lookup o=some (.arr [.str "call",.str f,.arr es]))
    (fresh:st.seen.contains o=false)
    (hfind:cx.defs.findIdx? (·.name==f)=some i)
    (nonempty:es≠[])
    (arity:(cx.defs[i]?.map (·.params.length))=some es.length)
    (hargs:(es.mapM (Decode.expr cx d scope)).run (seenAt st o)=.ok (args,sf)) :
    (Decode.expr cx d scope (.str o)).run st=.ok (.call ⟨d.name,o⟩ i args,sf) := by
  rw [eqn]
  have hn : o ∉ st.seen := by simpa using fresh
  obtain ⟨df,hdf,_,_⟩:=call_index cx.defs f i hfind
  have hlen : df.params.length=es.length := by simpa [hdf] using arity
  simp [seenAt] at hargs
  simp [exprStep,J.string,hsite,hn,hfind,nonempty,hdf,hlen,hargs]
theorem literal_step (eqn:ExprEquation)(cx:Ctx)(d:DefDoc)(scope:List String)(o r:String)
    (v:Value)(st sf:St)(hsite:d.sites.lookup o=some (.arr [.str "literal",.str r]))
    (fresh:st.seen.contains o=false)(hv:cx.values.lookup r=some v)
    (hg:(rootGrounds cx r).run (seenAt st o)=.ok ((),sf)) :
    (Decode.expr cx d scope (.str o)).run st=.ok (.lit ⟨d.name,o⟩ v,sf) := by
  rw [eqn]
  have hn : o ∉ st.seen := by simpa using fresh
  simp [exprStep,J.string,hsite,hn,hv,seenAt] at ⊢
  simp [seenAt] at hg
  simp [hg]
theorem tuple_step (eqn:ExprEquation)(cx:Ctx)(d:DefDoc)(scope:List String)(o:String)
    (es:List J)(args:List Expr)(st sf:St)
    (hsite:d.sites.lookup o=some (.arr [.str "tuple",.arr es]))
    (fresh:st.seen.contains o=false)
    (hargs:(es.mapM (Decode.expr cx d scope)).run (seenAt st o)=.ok (args,sf)) :
    (Decode.expr cx d scope (.str o)).run st=.ok (.tup ⟨d.name,o⟩ args,sf) := by
  rw [eqn]
  have hn : o ∉ st.seen := by simpa using fresh
  simp [exprStep,J.string,hsite,hn,seenAt] at ⊢
  simp [seenAt] at hargs
  simp [hargs]
theorem case_step (eqn:ExprEquation)(cx:Ctx)(d:DefDoc)(scope:List String)(o name:String)
    (j:Nat)(p:J)(v:Expr)(c:Choice)(st s1 sf:St)
    (hsite:d.sites.lookup o=some (.arr [.str "case",.str name,.num j,p]))
    (fresh:st.seen.contains o=false)
    (hc:(tag cx name j "undeclared-choice" "case-number-out-of-range").run (seenAt st o)=.ok (c,s1))
    (hp:(Decode.expr cx d scope p).run s1=.ok (v,sf)) :
    (Decode.expr cx d scope (.str o)).run st=.ok (.cas ⟨d.name,o⟩ c j v,sf) := by
  rw [eqn]
  have hn : o ∉ st.seen := by simpa using fresh
  simp [exprStep,J.string,hsite,hn,seenAt] at ⊢
  simp [seenAt] at hc
  simp [hc,hp]
theorem length_step (eqn:ExprEquation)(cx:Ctx)(d:DefDoc)(scope:List String)(o:String)
    (p:J)(v:Expr)(st sf:St)(hsite:d.sites.lookup o=some (.arr [.str "length",p]))
    (fresh:st.seen.contains o=false)(hp:(Decode.expr cx d scope p).run (seenAt st o)=.ok (v,sf)) :
    (Decode.expr cx d scope (.str o)).run st=.ok (.len ⟨d.name,o⟩ v,sf) := by
  rw [eqn]
  have hn : o ∉ st.seen := by simpa using fresh
  simp [exprStep,J.string,hsite,hn,seenAt] at ⊢
  simp [seenAt] at hp
  simp [hp]
theorem get_step (eqn:ExprEquation)(cx:Ctx)(d:DefDoc)(scope:List String)(o:String)
    (a b:J)(ea eb:Expr)(st s1 sf:St)(hsite:d.sites.lookup o=some (.arr [.str "get",a,b]))
    (fresh:st.seen.contains o=false)
    (ha:(Decode.expr cx d scope a).run (seenAt st o)=.ok (ea,s1))
    (hb:(Decode.expr cx d scope b).run s1=.ok (eb,sf)) :
    (Decode.expr cx d scope (.str o)).run st=.ok (.get ⟨d.name,o⟩ ea eb,sf) := by
  rw [eqn]
  have hn : o ∉ st.seen := by simpa using fresh
  simp [exprStep,J.string,hsite,hn,seenAt] at ⊢
  simp [seenAt] at ha
  simp [ha,hb]
theorem prim_step (eqn:ExprEquation)(cx:Ctx)(d:DefDoc)(scope:List String)(o opname:String)
    (op:PrimOp)(a b:J)(ea eb:Expr)(st s1 sf:St)
    (hsite:d.sites.lookup o=some (.arr [.str "prim",.str opname,.arr [a,b]]))
    (fresh:st.seen.contains o=false)
    (hop:(if cx.later then [("add",PrimOp.add),("sub",.sub),("compare",.compare)] ++ [("and",PrimOp.band),("or",.bor),("xor",.bxor),("shl",.shl),("shr",.shr),("mul",.mul),("divmod",.divmod)] else [("add",PrimOp.add),("sub",.sub),("compare",.compare)]).lookup opname=some op)
    (ha:(Decode.expr cx d scope a).run (seenAt st o)=.ok (ea,s1))
    (hb:((if a==b then pure ea else Decode.expr cx d scope b):M Expr).run s1=.ok (eb,sf)) :
    (Decode.expr cx d scope (.str o)).run st=.ok (.prim ⟨d.name,o⟩ op ea eb,sf) := by
  rw [eqn]
  have hn : o ∉ st.seen := by simpa using fresh
  simp [seenAt] at ha
  by_cases hv:cx.later=true
  · simp [hv] at hop
    simp [exprStep,J.string,hsite,hn,hv,hop,ha]
    by_cases he:(a==b)=true <;> simp [he] at hb ⊢ <;> simp_all
  · have hv' : cx.later=false := by cases h:cx.later <;> simp_all
    simp [hv'] at hop
    simp [exprStep,J.string,hsite,hn,hv',hop,ha]
    by_cases he:(a==b)=true <;> simp [he] at hb ⊢ <;> simp_all
theorem plain_root (cx:Ctx)(d:DefDoc)(root:J)(e:Expr)(st sf:St)
    (hbody:d.body=.inl root)
    (hr:(Decode.expr cx d (d.params.map fun p=>s!"{d.name}.{p}") root).run {st with seen:=[]} = .ok (e,sf))
    (allSeen:sf.seen.length=d.sites.length) :
    (Decode.definition cx d).run st=.ok (⟨d.name,d.params.length,.plain e⟩,sf) := by
  simp [Decode.definition,hbody,hr,allSeen]
theorem rule_scope (cx:Ctx)(d:DefDoc)(i:Nat)(j patData body:J)(l:List (String×J))
   (psJ:List J)(ps:List (Pattern×List String))(xs:List String)(e:Expr)(st s1 s2:St)
   (closed:j.closed "rule" ["patterns","body"]=.ok l)
   (gp:Decode.get "rule" l "patterns"=.ok patData)(pl:patData.list "patterns"=.ok psJ)
   (gb:Decode.get "rule" l "body"=.ok body)
   (hp:(psJ.mapM (Decode.pattern cx)).run st=.ok (ps,s1))
   (arity:ps.length=d.params.length)
   (names:xs=(ps.map (·.2)).flatten)
   (undup:xs.eraseDups=xs)
   (hb:(Decode.expr cx d (xs.map fun x=>s!"{d.name}.r{i}.{x}") body).run s1=.ok (e,s2)) :
   (Decode.rule cx d i j).run st=.ok (⟨ps.map (·.1),e⟩,s2) := by
  subst xs
  simp [Decode.rule,closed,gp,pl,gb,hp,arity,undup]
  simp only [List.map_flatten,List.map_map] at hb
  simp only [Nat.toString_eq_repr] at hb
  rw [hb]; rfl

#print axioms rule_scope

#print axioms call_step
#print axioms literal_step
#print axioms tuple_step
#print axioms case_step
#print axioms length_step
#print axioms get_step
#print axioms prim_step
#print axioms plain_root

#print axioms actual_local
#print axioms let_step
end LoomE4.Document648
