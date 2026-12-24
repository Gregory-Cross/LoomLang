import Step4
namespace LoomE4.Document648
open LoomE4.Decode
set_option maxHeartbeats 5000000
set_option maxRecDepth 100000
-- Finite source-derived resolution certificates. No premise asserts reader equality at the root.
-- Literal root walk and tag grounds are separate actual functions; only successful
-- state-transition evidence for those functions is needed, not a desired expression.
mutual
inductive Tree (cx:Ctx)(d:DefDoc) : List String → St → J → Expr → St → Prop where
 | loc (site:d.sites.lookup o=some (.arr [.str "local",.str b]))
    (fresh:st.seen.contains o=false)(hi:localIndices scope b=[i]) :
    Tree cx d scope st (.str o) (.loc ⟨d.name,o⟩ i) (seenAt st o)
 | lit (site:d.sites.lookup o=some (.arr [.str "literal",.str r]))
    (fresh:st.seen.contains o=false)(hv:cx.values.lookup r=some v)
    (hg:(rootGrounds cx r).run (seenAt st o)=.ok ((),sf)) :
    Tree cx d scope st (.str o) (.lit ⟨d.name,o⟩ v) sf
 | letIn (site:d.sites.lookup o=some (.arr [.str "let",a,b])) (fresh:st.seen.contains o=false)
    (left:Tree cx d scope (seenAt st o) a ea s1)
    (right:Tree cx d (s!"{d.name}.{o}"::scope) s1 b eb sf) :
    Tree cx d scope st (.str o) (.letIn ⟨d.name,o⟩ ea eb) sf
 | call (site:d.sites.lookup o=some (.arr [.str "call",.str f,.arr es]))
    (fresh:st.seen.contains o=false)(hi:cx.defs.findIdx? (·.name==f)=some i)
    (hne:es≠[])(arity:(cx.defs[i]?.map (·.params.length))=some es.length)
    (children:Forest cx d scope (seenAt st o) es args sf) :
    Tree cx d scope st (.str o) (.call ⟨d.name,o⟩ i args) sf
 | tup (site:d.sites.lookup o=some (.arr [.str "tuple",.arr es]))
    (fresh:st.seen.contains o=false)(children:Forest cx d scope (seenAt st o) es args sf) :
    Tree cx d scope st (.str o) (.tup ⟨d.name,o⟩ args) sf
 | cas (site:d.sites.lookup o=some (.arr [.str "case",.str name,.num j,p]))
    (fresh:st.seen.contains o=false)
    (hc:(tag cx name j "undeclared-choice" "case-number-out-of-range").run (seenAt st o)=.ok (c,s1))
    (child:Tree cx d scope s1 p v sf) :
    Tree cx d scope st (.str o) (.cas ⟨d.name,o⟩ c j v) sf
 | len (site:d.sites.lookup o=some (.arr [.str "length",p]))(fresh:st.seen.contains o=false)
    (child:Tree cx d scope (seenAt st o) p v sf) :
    Tree cx d scope st (.str o) (.len ⟨d.name,o⟩ v) sf
 | get (site:d.sites.lookup o=some (.arr [.str "get",a,b]))(fresh:st.seen.contains o=false)
    (left:Tree cx d scope (seenAt st o) a ea s1)(right:Tree cx d scope s1 b eb sf) :
    Tree cx d scope st (.str o) (.get ⟨d.name,o⟩ ea eb) sf
 | prim (site:d.sites.lookup o=some (.arr [.str "prim",.str name,.arr [a,b]]))
    (fresh:st.seen.contains o=false)
    (hop:(if cx.later then [("add",PrimOp.add),("sub",.sub),("compare",.compare)] ++ [("and",PrimOp.band),("or",.bor),("xor",.bxor),("shl",.shl),("shr",.shr),("mul",.mul),("divmod",.divmod)] else [("add",PrimOp.add),("sub",.sub),("compare",.compare)]).lookup name=some op)
    (different:(a==b)=false)
    (left:Tree cx d scope (seenAt st o) a ea s1)(right:Tree cx d scope s1 b eb sf) :
    Tree cx d scope st (.str o) (.prim ⟨d.name,o⟩ op ea eb) sf
 | primTwice (site:d.sites.lookup o=some (.arr [.str "prim",.str name,.arr [a,b]]))
    (fresh:st.seen.contains o=false)
    (hop:(if cx.later then [("add",PrimOp.add),("sub",.sub),("compare",.compare)] ++ [("and",PrimOp.band),("or",.bor),("xor",.bxor),("shl",.shl),("shr",.shr),("mul",.mul),("divmod",.divmod)] else [("add",PrimOp.add),("sub",.sub),("compare",.compare)]).lookup name=some op)
    (same:(a==b)=true)
    (left:Tree cx d scope (seenAt st o) a ea sf) :
    Tree cx d scope st (.str o) (.prim ⟨d.name,o⟩ op ea ea) sf
inductive Forest (cx:Ctx)(d:DefDoc) : List String → St → List J → List Expr → St → Prop where
 | nil : Forest cx d scope st [] [] st
 | cons (head:Tree cx d scope st j e s1)(tail:Forest cx d scope s1 js es sf) :
    Forest cx d scope st (j::js) (e::es) sf
end
theorem Tree.sound {cx d scope st j e sf} (eqn:ExprEquation)(h:Tree cx d scope st j e sf) : (Decode.expr cx d scope j).run st=.ok (e,sf) := by
  refine Tree.rec (motive_1:=fun scope st j e sf _ => (Decode.expr cx d scope j).run st=.ok (e,sf))
    (motive_2:=fun scope st js es sf _ => (js.mapM (Decode.expr cx d scope)).run st=.ok (es,sf))
    ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ h
  · intros; apply local_step eqn <;> assumption
  · intros; apply literal_step eqn <;> assumption
  · intros; apply let_step eqn <;> assumption
  · intros; apply call_step eqn <;> assumption
  · intros; apply tuple_step eqn <;> assumption
  · intros; apply case_step eqn <;> assumption
  · intros; apply length_step eqn <;> assumption
  · intros; apply get_step eqn <;> assumption
  · intros; apply prim_step eqn <;> try assumption
    simp_all
  · intros; apply prim_step eqn <;> try assumption
    simp_all
  · intros; rfl
  · intros; simp_all [List.mapM_cons]
theorem Forest.sound {cx d scope st js es sf} (eqn:ExprEquation)(h:Forest cx d scope st js es sf) : (js.mapM (Decode.expr cx d scope)).run st=.ok (es,sf) := by
  refine Forest.rec (motive_1:=fun scope st j e sf _ => (Decode.expr cx d scope j).run st=.ok (e,sf))
    (motive_2:=fun scope st js es sf _ => (js.mapM (Decode.expr cx d scope)).run st=.ok (es,sf))
    ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ h
  · intros; apply local_step eqn <;> assumption
  · intros; apply literal_step eqn <;> assumption
  · intros; apply let_step eqn <;> assumption
  · intros; apply call_step eqn <;> assumption
  · intros; apply tuple_step eqn <;> assumption
  · intros; apply case_step eqn <;> assumption
  · intros; apply length_step eqn <;> assumption
  · intros; apply get_step eqn <;> assumption
  · intros; apply prim_step eqn <;> try assumption
    simp_all
  · intros; apply prim_step eqn <;> try assumption
    simp_all
  · intros; rfl
  · intros; simp_all [List.mapM_cons]
theorem plain_document_tree (cx:Ctx)(d:DefDoc)(r:J)(e:Expr)(st sf:St)
    (eqn:ExprEquation)(hr:d.body=.inl r)
    (cert:Tree cx d (d.params.map fun p=>s!"{d.name}.{p}") {st with seen:=[]} r e sf)
    (allSeen:sf.seen.length=d.sites.length):
    (Decode.definition cx d).run st=.ok (⟨d.name,d.params.length,.plain e⟩,sf) :=
  plain_root cx d r e st sf hr (cert.sound eqn) allSeen
#print axioms Tree.sound
#print axioms Forest.sound
#print axioms plain_document_tree
end LoomE4.Document648
