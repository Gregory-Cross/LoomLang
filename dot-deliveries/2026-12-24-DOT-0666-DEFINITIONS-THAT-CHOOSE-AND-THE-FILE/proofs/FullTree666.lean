import Analysis666
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 10000000
set_option maxRecDepth 100000

theorem analysis_none_step666 (go:Ctx→DefDoc→List String→J→M Expr)(cx:Ctx)(d:DefDoc)(scope:List String)
    (o:String)(subject:J)(name:String)(arms:List J)(els:J)(st s1 s2 sf:St)(c:Choice)(e:Expr)(bodies:List (Nat×Expr))
    (hs:d.sites.lookup o=some (.arr [.str "case_of",subject,.str name,.arr arms,els]))
    (fresh:st.seen.contains o=false)
    (hp:(analysisPrefix666 cx s!"{d.name}.{o}" name arms els).run (seenAt st o)=.ok (c,s1))
    (he:(go cx d scope subject).run s1=.ok (e,s2))
    (hb:(arms.zipIdx.mapM (armStep666 go cx d scope s!"{d.name}.{o}")).run s2=.ok (bodies,sf))
    (hn:(els==.null)=true):
    (exprStep go cx d scope (.str o)).run st=.ok (.caseOf ⟨d.name,o⟩ e c bodies none,sf):=by
  rw [analysis_step_eq666 go cx d scope o subject name arms els st hs fresh]
  simp [analysisRun666,hp,he,hb,elseStep666,hn]

theorem analysis_some_step666 (go:Ctx→DefDoc→List String→J→M Expr)(cx:Ctx)(d:DefDoc)(scope:List String)
    (o:String)(subject:J)(name:String)(arms:List J)(els:J)(st s1 s2 s3 sf:St)(c:Choice)(e v:Expr)(bodies:List (Nat×Expr))
    (hs:d.sites.lookup o=some (.arr [.str "case_of",subject,.str name,.arr arms,els]))
    (fresh:st.seen.contains o=false)
    (hp:(analysisPrefix666 cx s!"{d.name}.{o}" name arms els).run (seenAt st o)=.ok (c,s1))
    (he:(go cx d scope subject).run s1=.ok (e,s2))
    (hb:(arms.zipIdx.mapM (armStep666 go cx d scope s!"{d.name}.{o}")).run s2=.ok (bodies,s3))
    (hn:(els==.null)=false)(hv:(go cx d scope els).run s3=.ok (v,sf)):
    (exprStep go cx d scope (.str o)).run st=.ok (.caseOf ⟨d.name,o⟩ e c bodies (some v),sf):=by
  rw [analysis_step_eq666 go cx d scope o subject name arms els st hs fresh]
  simp [analysisRun666,hp,he,hb,elseStep666,hn,hv]

mutual
inductive FullTree666 (cx:Ctx)(d:DefDoc) : Nat → List String → St → J → Expr → St → Prop where
 | loc (site:d.sites.lookup o=some (.arr [.str "local",.str b]))
    (fresh:st.seen.contains o=false)(hi:localIndices scope b=[i]) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.loc ⟨d.name,o⟩ i) (seenAt st o)
 | lit (site:d.sites.lookup o=some (.arr [.str "literal",.str r]))
    (fresh:st.seen.contains o=false)(hv:cx.values.lookup r=some v)
    (hg:(rootGrounds cx r).run (seenAt st o)=.ok ((),sf)) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.lit ⟨d.name,o⟩ v) sf
 | letIn (site:d.sites.lookup o=some (.arr [.str "let",a,b])) (fresh:st.seen.contains o=false)
    (left:FullTree666 cx d fuel scope (seenAt st o) a ea s1)
    (right:FullTree666 cx d fuel (s!"{d.name}.{o}"::scope) s1 b eb sf) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.letIn ⟨d.name,o⟩ ea eb) sf
 | call (site:d.sites.lookup o=some (.arr [.str "call",.str f,.arr es]))
    (fresh:st.seen.contains o=false)(hi:cx.defs.findIdx? (·.name==f)=some i)
    (hne:es≠[])(arity:(cx.defs[i]?.map (·.params.length))=some es.length)
    (children:FullForest666 cx d fuel scope (seenAt st o) es args sf) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.call ⟨d.name,o⟩ i args) sf
 | tup (site:d.sites.lookup o=some (.arr [.str "tuple",.arr es]))
    (fresh:st.seen.contains o=false)(children:FullForest666 cx d fuel scope (seenAt st o) es args sf) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.tup ⟨d.name,o⟩ args) sf
 | cas (site:d.sites.lookup o=some (.arr [.str "case",.str name,.num j,p]))
    (fresh:st.seen.contains o=false)
    (hc:(tag cx name j "undeclared-choice" "case-number-out-of-range").run (seenAt st o)=.ok (c,s1))
    (child:FullTree666 cx d fuel scope s1 p v sf) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.cas ⟨d.name,o⟩ c j v) sf
 | len (site:d.sites.lookup o=some (.arr [.str "length",p]))(fresh:st.seen.contains o=false)
    (child:FullTree666 cx d fuel scope (seenAt st o) p v sf) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.len ⟨d.name,o⟩ v) sf
 | get (site:d.sites.lookup o=some (.arr [.str "get",a,b]))(fresh:st.seen.contains o=false)
    (left:FullTree666 cx d fuel scope (seenAt st o) a ea s1)(right:FullTree666 cx d fuel scope s1 b eb sf) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.get ⟨d.name,o⟩ ea eb) sf
 | prim (site:d.sites.lookup o=some (.arr [.str "prim",.str name,.arr [a,b]]))
    (fresh:st.seen.contains o=false)
    (hop:(if cx.later then [("add",PrimOp.add),("sub",.sub),("compare",.compare)] ++ [("and",PrimOp.band),("or",.bor),("xor",.bxor),("shl",.shl),("shr",.shr),("mul",.mul),("divmod",.divmod)] else [("add",PrimOp.add),("sub",.sub),("compare",.compare)]).lookup name=some op)
    (different:(a==b)=false)
    (left:FullTree666 cx d fuel scope (seenAt st o) a ea s1)(right:FullTree666 cx d fuel scope s1 b eb sf) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.prim ⟨d.name,o⟩ op ea eb) sf
 | primTwice (site:d.sites.lookup o=some (.arr [.str "prim",.str name,.arr [a,b]]))
    (fresh:st.seen.contains o=false)
    (hop:(if cx.later then [("add",PrimOp.add),("sub",.sub),("compare",.compare)] ++ [("and",PrimOp.band),("or",.bor),("xor",.bxor),("shl",.shl),("shr",.shr),("mul",.mul),("divmod",.divmod)] else [("add",PrimOp.add),("sub",.sub),("compare",.compare)]).lookup name=some op)
    (same:(a==b)=true)
    (left:FullTree666 cx d fuel scope (seenAt st o) a ea sf) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.prim ⟨d.name,o⟩ op ea ea) sf
 | analysisNone (site:d.sites.lookup o=some (.arr [.str "case_of",subject,.str name,.arr arms,els]))
    (fresh:st.seen.contains o=false)
    (prep:(analysisPrefix666 cx s!"{d.name}.{o}" name arms els).run (seenAt st o)=.ok (c,s1))
    (subj:FullTree666 cx d fuel scope s1 subject e s2)
    (branches:FullArms666 cx d fuel scope s!"{d.name}.{o}" s2 arms.zipIdx bodies sf)
    (noelse:(els==.null)=true) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.caseOf ⟨d.name,o⟩ e c bodies none) sf
 | analysisSome (site:d.sites.lookup o=some (.arr [.str "case_of",subject,.str name,.arr arms,els]))
    (fresh:st.seen.contains o=false)
    (prep:(analysisPrefix666 cx s!"{d.name}.{o}" name arms els).run (seenAt st o)=.ok (c,s1))
    (subj:FullTree666 cx d fuel scope s1 subject e s2)
    (branches:FullArms666 cx d fuel scope s!"{d.name}.{o}" s2 arms.zipIdx bodies s3)
    (haselse:(els==.null)=false)
    (el:FullTree666 cx d fuel scope s3 els v sf) :
    FullTree666 cx d (fuel+1) scope st (.str o) (.caseOf ⟨d.name,o⟩ e c bodies (some v)) sf
inductive FullForest666 (cx:Ctx)(d:DefDoc) : Nat → List String → St → List J → List Expr → St → Prop where
 | nil : FullForest666 cx d fuel scope st [] [] st
 | cons (head:FullTree666 cx d fuel scope st j e s1)(tail:FullForest666 cx d fuel scope s1 js es sf) :
    FullForest666 cx d fuel scope st (j::js) (e::es) sf
inductive FullArms666 (cx:Ctx)(d:DefDoc):Nat→List String→String→St→List (J×Nat)→List (Nat×Expr)→St→Prop where
 | nil:FullArms666 cx d fuel scope own st [] [] st
 | cons (head:FullTree666 cx d fuel (s!"{own}.b{i}"::scope) st b e s1)
    (tail:FullArms666 cx d fuel scope own s1 js es sf):
    FullArms666 cx d fuel scope own st ((.arr [.num j,b],i)::js) ((j,e)::es) sf
end
theorem FullTree666.sound {cx d fuel scope st j e sf}(h:FullTree666 cx d fuel scope st j e sf):
    (exprFuel fuel cx d scope j).run st=.ok (e,sf):=by
  refine FullTree666.rec
    (motive_1:=fun fuel scope st j e sf _=>(exprFuel fuel cx d scope j).run st=.ok (e,sf))
    (motive_2:=fun fuel scope st js es sf _=>(js.mapM (exprFuel fuel cx d scope)).run st=.ok (es,sf))
    (motive_3:=fun fuel scope own st js es sf _=>(js.mapM (armStep666 (exprFuel fuel) cx d scope own)).run st=.ok (es,sf))
    ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ h
  · intros; apply local_step <;> assumption
  · intros; apply literal_step <;> assumption
  · intros; apply let_step <;> assumption
  · intros; apply call_step <;> assumption
  · intros; apply tuple_step <;> assumption
  · intros; apply case_step <;> assumption
  · intros; apply length_step <;> assumption
  · intros; apply get_step <;> assumption
  · intros; apply prim_step <;> try assumption
    simp_all
  · intros; apply prim_step <;> try assumption
    simp_all
  · intros; apply analysis_none_step666 <;> assumption
  · intros; apply analysis_some_step666 <;> assumption
  · intros; rfl
  · intros; simp_all [List.mapM_cons]
  · intros; rfl
  · intros; simp_all [List.mapM_cons,armStep666]

theorem FullForest666.sound {cx d fuel scope st js es sf}(h:FullForest666 cx d fuel scope st js es sf):
   (js.mapM (exprFuel fuel cx d scope)).run st=.ok (es,sf):=by
  refine FullForest666.rec
    (motive_1:=fun fuel scope st j e sf _=>(exprFuel fuel cx d scope j).run st=.ok (e,sf))
    (motive_2:=fun fuel scope st js es sf _=>(js.mapM (exprFuel fuel cx d scope)).run st=.ok (es,sf))
    (motive_3:=fun fuel scope own st js es sf _=>(js.mapM (armStep666 (exprFuel fuel) cx d scope own)).run st=.ok (es,sf))
    ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ h
  · intros; apply local_step <;> assumption
  · intros; apply literal_step <;> assumption
  · intros; apply let_step <;> assumption
  · intros; apply call_step <;> assumption
  · intros; apply tuple_step <;> assumption
  · intros; apply case_step <;> assumption
  · intros; apply length_step <;> assumption
  · intros; apply get_step <;> assumption
  · intros; apply prim_step <;> try assumption
    simp_all
  · intros; apply prim_step <;> try assumption
    simp_all
  · intros; apply analysis_none_step666 <;> assumption
  · intros; apply analysis_some_step666 <;> assumption
  · intros; rfl
  · intros; simp_all [List.mapM_cons]
  · intros; rfl
  · intros; simp_all [List.mapM_cons,armStep666]

theorem FullArms666.sound {cx d fuel scope own st js es sf}(h:FullArms666 cx d fuel scope own st js es sf):
   (js.mapM (armStep666 (exprFuel fuel) cx d scope own)).run st=.ok (es,sf):=by
  refine FullArms666.rec
    (motive_1:=fun fuel scope st j e sf _=>(exprFuel fuel cx d scope j).run st=.ok (e,sf))
    (motive_2:=fun fuel scope st js es sf _=>(js.mapM (exprFuel fuel cx d scope)).run st=.ok (es,sf))
    (motive_3:=fun fuel scope own st js es sf _=>(js.mapM (armStep666 (exprFuel fuel) cx d scope own)).run st=.ok (es,sf))
    ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ h
  · intros; apply local_step <;> assumption
  · intros; apply literal_step <;> assumption
  · intros; apply let_step <;> assumption
  · intros; apply call_step <;> assumption
  · intros; apply tuple_step <;> assumption
  · intros; apply case_step <;> assumption
  · intros; apply length_step <;> assumption
  · intros; apply get_step <;> assumption
  · intros; apply prim_step <;> try assumption
    simp_all
  · intros; apply prim_step <;> try assumption
    simp_all
  · intros; apply analysis_none_step666 <;> assumption
  · intros; apply analysis_some_step666 <;> assumption
  · intros; rfl
  · intros; simp_all [List.mapM_cons]
  · intros; rfl
  · intros; simp_all [List.mapM_cons,armStep666]
#print axioms FullTree666.sound
#print axioms FullForest666.sound
#print axioms FullArms666.sound
end LoomE4.Document652
