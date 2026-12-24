import Tree652
import PatternComplete652
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 10000000
set_option maxRecDepth 100000
def NoAnalysis (d:DefDoc):Prop :=
 ∀ (o name:String)(subject els:J)(arms:List J),
  d.sites.lookup o≠some (.arr [.str "case_of",subject,.str name,.arr arms,els])

theorem forest_complete661 (cx:Ctx)(d:DefDoc)(f:Nat)
  (g:List String→J→M Expr)
  (hg:∀ scope st j e sf,(g scope j).run st=.ok (e,sf)→Tree cx d f scope st j e sf)
  (scope:List String)(js:List J)(st sf:St)(es:List Expr)
  (h:(js.mapM (g scope)).run st=.ok (es,sf)) :
  Forest cx d f scope st js es sf := by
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

theorem Tree.complete661 (cx:Ctx)(d:DefDoc)(f:Nat)(scope:List String)(st sf:St)
 (j:J)(e:Expr)(hna:NoAnalysis d)(h:(exprFuel f cx d scope j).run st=.ok (e,sf)) :
 Tree cx d f scope st j e sf := by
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
                     exact .call hs hf hi hne (by simp [hd,hlen]) (forest_complete661 cx d n (exprFuel n cx d) (fun scope st j e sf h=>ih scope st sf j e h) scope es _ _ _ hargs)
                 · simp [hi,hd,hne,hlen,bad] at h
         · rename_i es
           cases hargs:(es.mapM (exprFuel n cx d scope)).run (seenAt st o) with
           | error msg=>simp [hargs] at h
           | ok pair=>
             rcases pair with ⟨args,s1⟩
             simp [hargs] at h
             rcases h with ⟨rfl,rfl⟩
             exact .tup hs hf (forest_complete661 cx d n (exprFuel n cx d) (fun scope st j e sf h=>ih scope st sf j e h) scope es _ _ _ hargs)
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
           exact False.elim (hna o name subject els arms hs)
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
#print axioms forest_complete661
#print axioms Tree.complete661
end LoomE4.Document652
