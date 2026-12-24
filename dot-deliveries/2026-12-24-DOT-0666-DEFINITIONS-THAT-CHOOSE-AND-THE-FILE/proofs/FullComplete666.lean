import FullTree666
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 10000000
set_option maxRecDepth 100000
theorem forest_complete666 (cx:Ctx)(d:DefDoc)(f:Nat)
  (g:List String→J→M Expr)
  (hg:∀ scope st j e sf,(g scope j).run st=.ok (e,sf)→FullTree666 cx d f scope st j e sf)
  (scope:List String)(js:List J)(st sf:St)(es:List Expr)
  (h:(js.mapM (g scope)).run st=.ok (es,sf)) :
  FullForest666 cx d f scope st js es sf := by
  induction js generalizing st sf es with
  | nil=>
    have he : ([],st)=(es,sf):=Except.ok.inj h
    cases he;exact .nil
  | cons j js ih=>
    simp only [List.mapM_cons,StateT.run_bind] at h
    cases hh:(g scope j).run st with
    | error e=>simp [hh] at h
    | ok pair=>
      rcases pair with ⟨e,s1⟩
      simp [hh] at h
      cases ht:(js.mapM (g scope)).run s1 with
      | error msg=>simp [ht] at h
      | ok pair=>
        rcases pair with ⟨es',s2⟩
        simp [ht] at h
        rcases h with ⟨rfl,rfl⟩
        exact .cons (hg scope st j e s1 hh) (ih s1 s2 es' ht)

theorem arm_success666 (go:Ctx→DefDoc→List String→J→M Expr)(cx:Ctx)(d:DefDoc)
    (scope:List String)(own:String)(p:J×Nat)(st sf:St)(r:Nat×Expr)
    (h:(armStep666 go cx d scope own p).run st=.ok (r,sf)):
    ∃ j b i e, p=(.arr [.num j,b],i) ∧ r=(j,e) ∧ (go cx d (s!"{own}.b{i}"::scope) b).run st=.ok (e,sf) := by
  simp only [armStep666] at h
  split at h
  · rename_i j b i
    cases he:(go cx d (s!"{own}.b{i}"::scope) b).run st with
    | error msg=>
      simp only [Nat.toString_eq_repr] at he
      simp [he] at h
    | ok pair=>
      rcases pair with ⟨e,s1⟩
      simp only [Nat.toString_eq_repr] at he
      simp [he] at h
      rcases h with ⟨⟨rfl,rfl⟩,rfl⟩
      exact ⟨j,b,i,e,rfl,rfl,by simpa only [Nat.toString_eq_repr] using he⟩
  · simp [bad] at h

theorem arms_complete666 (cx:Ctx)(d:DefDoc)(f:Nat)
  (g:Ctx→DefDoc→List String→J→M Expr)
  (hg:∀ scope st j e sf,(g cx d scope j).run st=.ok (e,sf)→FullTree666 cx d f scope st j e sf)
  (scope:List String)(own:String)(js:List (J×Nat))(st sf:St)(es:List (Nat×Expr))
  (h:(js.mapM (armStep666 g cx d scope own)).run st=.ok (es,sf)):
  FullArms666 cx d f scope own st js es sf:=by
  induction js generalizing st sf es with
  | nil=>have he:([],st)=(es,sf):=Except.ok.inj h;cases he;exact .nil
  | cons p js ih=>
    cases hp:(armStep666 g cx d scope own p).run st with
    | error msg=>simp [List.mapM_cons,hp] at h
    | ok pair=>
      rcases pair with ⟨r,s1⟩
      cases ht:(js.mapM (armStep666 g cx d scope own)).run s1 with
      | error msg=>simp [List.mapM_cons,hp,ht] at h
      | ok pair=>
        rcases pair with ⟨rs,s2⟩
        simp [List.mapM_cons,hp,ht] at h
        rcases h with ⟨rfl,rfl⟩
        obtain ⟨j,b,i,e,rfl,rfl,he⟩:=arm_success666 g cx d scope own p st s1 r hp
        exact .cons (hg _ _ _ _ _ he) (ih _ _ _ ht)

theorem FullTree666.complete666 (cx:Ctx)(d:DefDoc)(f:Nat)(scope:List String)(st sf:St)
 (j:J)(e:Expr)(h:(exprFuel f cx d scope j).run st=.ok (e,sf)) :
 FullTree666 cx d f scope st j e sf := by
 induction f generalizing scope st sf j e with
 | zero=>simp [exprFuel,bad] at h
 | succ n ih=>
   cases j with
   | str o=>
     cases hs:d.sites.lookup o with
     | none=>simp [exprFuel,exprStep,J.string,hs,bad] at h
     | some node=>
       by_cases fresh:o∈st.seen
       · simp [exprFuel,exprStep,J.string,hs,fresh,bad] at h
       · have hf:st.seen.contains o=false:=by simpa using fresh
         have hactual:=h
         simp [exprFuel,exprStep,J.string,hs,fresh,seenAt] at h
         split at h
         all_goals change StateT.run (_ : M Expr) (seenAt st o) = Except.ok (e,sf) at h
         · rename_i b
           split at h
           · rename_i i hi
             simp at h
             rcases h with ⟨rfl,rfl⟩
             exact .loc hs hf (by simpa [localIndices] using hi)
           · simp [bad] at h
           · simp [bad] at h
         · rename_i r
           cases hv:cx.values.lookup r with
           | none=>simp [hv,bad] at h
           | some v=>
             cases hg:(rootGrounds cx r).run (seenAt st o) with
             | error msg=>simp [hv,hg] at h
             | ok pair=>
               rcases pair with ⟨u,s1⟩
               cases u
               simp [hv,hg] at h
               rcases h with ⟨rfl,rfl⟩
               exact .lit hs hf hv hg
         · rename_i a b
           cases ha:(exprFuel n cx d scope a).run (seenAt st o) with
           | error msg=>simp [ha] at h
           | ok pair=>
             rcases pair with ⟨ea,s1⟩
             cases hb:(exprFuel n cx d (s!"{d.name}.{o}"::scope) b).run s1 with
             | error msg=>simp [ha,hb] at h
             | ok pair=>
               rcases pair with ⟨eb,s2⟩
               simp [ha,hb] at h
               rcases h with ⟨rfl,rfl⟩
               exact .letIn hs hf (ih _ _ _ _ _ ha) (ih _ _ _ _ _ hb)
         · rename_i f es
           cases hi:cx.defs.findIdx? (·.name==f) with
           | none=>simp [hi,bad] at h
           | some i=>
             cases hd:cx.defs[i]? with
             | none=>simp [hi,hd,bad] at h
             | some df=>
               by_cases hne:es=[]
               · simp [hi,hd,hne,bad] at h
               · by_cases hlen:df.params.length=es.length
                 · cases hargs:(es.mapM (exprFuel n cx d scope)).run (seenAt st o) with
                   | error msg=>simp [hi,hd,hne,hlen,hargs] at h
                   | ok pair=>
                     rcases pair with ⟨args,s1⟩
                     simp [hi,hd,hne,hlen,hargs] at h
                     rcases h with ⟨rfl,rfl⟩
                     exact .call hs hf hi hne (by simp [hd,hlen]) (forest_complete666 cx d n (exprFuel n cx d) (fun scope st j e sf h=>ih scope st sf j e h) scope es _ _ _ hargs)
                 · simp [hi,hd,hne,hlen,bad] at h
         · rename_i es
           cases hargs:(es.mapM (exprFuel n cx d scope)).run (seenAt st o) with
           | error msg=>simp [hargs] at h
           | ok pair=>
             rcases pair with ⟨args,s1⟩
             simp [hargs] at h
             rcases h with ⟨rfl,rfl⟩
             exact .tup hs hf (forest_complete666 cx d n (exprFuel n cx d) (fun scope st j e sf h=>ih scope st sf j e h) scope es _ _ _ hargs)
         · rename_i name j p
           cases hc:(tag cx name j "undeclared-choice" "case-number-out-of-range").run (seenAt st o) with
           | error msg=>simp [hc] at h
           | ok pair=>
             rcases pair with ⟨c,s1⟩
             cases hp:(exprFuel n cx d scope p).run s1 with
             | error msg=>simp [hc,hp] at h
             | ok pair=>
               rcases pair with ⟨v,s2⟩
               simp [hc,hp] at h
               rcases h with ⟨rfl,rfl⟩
               exact .cas hs hf hc (ih _ _ _ _ _ hp)
         · rename_i subject name arms els
           rw [exprFuel,analysis_step_eq666 (exprFuel n) cx d scope o subject name arms els st hs hf] at hactual
           cases hp:(analysisPrefix666 cx s!"{d.name}.{o}" name arms els).run (seenAt st o) with
           | error msg=>simp [analysisRun666,hp] at hactual
           | ok pair=>
             rcases pair with ⟨c,s1⟩
             cases he:(exprFuel n cx d scope subject).run s1 with
             | error msg=>simp [analysisRun666,hp,he] at hactual
             | ok pair=>
               rcases pair with ⟨sub,s2⟩
               cases hb:(arms.zipIdx.mapM (armStep666 (exprFuel n) cx d scope s!"{d.name}.{o}")).run s2 with
               | error msg=>simp [analysisRun666,hp,he,hb] at hactual
               | ok pair=>
                 rcases pair with ⟨bodies,s3⟩
                 have hsub:=ih scope s1 s2 subject sub he
                 have harm:=arms_complete666 cx d n (exprFuel n) (fun scope st j e sf h=>ih scope st sf j e h) scope s!"{d.name}.{o}" arms.zipIdx s2 s3 bodies hb
                 by_cases hn:(els==.null)=true
                 · simp [analysisRun666,hp,he,hb,elseStep666,hn] at hactual
                   rcases hactual with ⟨rfl,rfl⟩
                   exact .analysisNone hs hf hp hsub harm hn
                 · have hf':(els==.null)=false:=by cases hh:els==.null <;> simp_all
                   cases hv:(exprFuel n cx d scope els).run s3 with
                   | error msg=>simp [analysisRun666,hp,he,hb,elseStep666,hf',hv] at hactual
                   | ok pair=>
                     rcases pair with ⟨v,s4⟩
                     simp [analysisRun666,hp,he,hb,elseStep666,hf',hv] at hactual
                     rcases hactual with ⟨rfl,rfl⟩
                     exact .analysisSome hs hf hp hsub harm hf' (ih _ _ _ _ _ hv)
         · rename_i name a b
           let ops := if cx.later then [("add",PrimOp.add),("sub",.sub),("compare",.compare)] ++ [("and",PrimOp.band),("or",.bor),("xor",.bxor),("shl",.shl),("shr",.shr),("mul",.mul),("divmod",.divmod)] else [("add",PrimOp.add),("sub",.sub),("compare",.compare)]
           cases hop:ops.lookup name with
           | none=>
             have hn : (if cx.later then [("add",PrimOp.add),("sub",.sub),("compare",.compare),("and",PrimOp.band),("or",.bor),("xor",.bxor),("shl",.shl),("shr",.shr),("mul",.mul),("divmod",.divmod)] else [("add",PrimOp.add),("sub",.sub),("compare",.compare)]).lookup name=none := hop
             rw [hn] at h
             simp [bad] at h
           | some op=>
             have hop':=(hop)
             simp [ops] at hop'
             cases ha:(exprFuel n cx d scope a).run (seenAt st o) with
             | error msg=>simp [hop',ha] at h
             | ok pair=>
               rcases pair with ⟨ea,s1⟩
               by_cases he:(a==b)=true
               · simp [hop',ha,he] at h
                 rcases h with ⟨rfl,rfl⟩
                 exact .primTwice hs hf hop he (ih _ _ _ _ _ ha)
               · have hd:(a==b)=false:=by cases hh:a==b <;> simp_all
                 cases hb:(exprFuel n cx d scope b).run s1 with
                 | error msg=>simp [hop',ha,hd,hb] at h
                 | ok pair=>
                   rcases pair with ⟨eb,s2⟩
                   simp [hop',ha,hd,hb] at h
                   rcases h with ⟨rfl,rfl⟩
                   exact .prim hs hf hop hd (ih _ _ _ _ _ ha) (ih _ _ _ _ _ hb)
         · rename_i p
           cases hp:(exprFuel n cx d scope p).run (seenAt st o) with
           | error msg=>simp [hp] at h
           | ok pair=>
             rcases pair with ⟨v,s1⟩
             simp [hp] at h
             rcases h with ⟨rfl,rfl⟩
             exact .len hs hf (ih _ _ _ _ _ hp)
         · rename_i a b
           cases ha:(exprFuel n cx d scope a).run (seenAt st o) with
           | error msg=>simp [ha] at h
           | ok pair=>
             rcases pair with ⟨ea,s1⟩
             cases hb:(exprFuel n cx d scope b).run s1 with
             | error msg=>simp [ha,hb] at h
             | ok pair=>
               rcases pair with ⟨eb,s2⟩
               simp [ha,hb] at h
               rcases h with ⟨rfl,rfl⟩
               exact .get hs hf (ih _ _ _ _ _ ha) (ih _ _ _ _ _ hb)
         · simp [bad] at h
   | null=>simp [exprFuel,exprStep,J.string,bad] at h
   | num _=>simp [exprFuel,exprStep,J.string,bad] at h
   | arr _=>simp [exprFuel,exprStep,J.string,bad] at h
   | obj _=>simp [exprFuel,exprStep,J.string,bad] at h
theorem full_tree_iff666 {cx d f scope st j e sf}:
    (exprFuel f cx d scope j).run st=.ok (e,sf) ↔ FullTree666 cx d f scope st j e sf :=
  ⟨FullTree666.complete666 cx d f scope st sf j e,FullTree666.sound⟩
#print axioms forest_complete666
#print axioms arm_success666
#print axioms arms_complete666
#print axioms FullTree666.complete666
#print axioms full_tree_iff666
end LoomE4.Document652
