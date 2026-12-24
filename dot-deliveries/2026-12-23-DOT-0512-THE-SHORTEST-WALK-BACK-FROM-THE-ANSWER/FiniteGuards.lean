import ArrayGuards
namespace LoomE3.ShortestShelf
open Edges

def FinEvidence (q : Input) (v : Value) : Prop :=
  ∀ a b, v = finiteResult a b →
    done maskBody [maskVal q.S,.nat q.n] Edges.yes ∧
    done maskBody [maskVal q.T,.nat q.n] Edges.yes ∧
    done potBody [potsVal q.P,.nat q.n] Edges.yes ∧
    q.markS q.s ∧ q.markT q.t ∧
    done edgesFiniteBody q.edgeArgs Edges.yes ∧
    ∃ x y, done boundedWalkBody q.walkArgs (.tuple [.nat q.t,.nat x,.nat y]) ∧
      (↑x : Int)-(↑y : Int) = q.pot q.t - q.pot q.s ∧
      (↑a : Int)-(↑b : Int) = q.pot q.t - q.pot q.s

theorem noEvidence (q : Input) : FinEvidence q Edges.no := by
  intro a b h
  simp [finiteResult,Edges.no,truth] at h

theorem noneEvidence (q : Input) : FinEvidence q Value.none := by
  intro a b h
  simp [finiteResult,Value.none,option] at h

theorem gateExists {R : Value → Prop} {env s test s₀ branch c}
    (h : done test env (Edges.bool c)) (hn : R Edges.no)
    (hb : c = true → ∃ v, done branch (.empty :: env) v ∧ R v) :
    ∃ v, done (.caseOf s test truth [(0,.lit s₀ Edges.no),(1,branch)] none) env v ∧ R v := by
  cases c
  · exact ⟨_,guardNoOnFalse h,hn⟩
  · obtain ⟨v,hv,hr⟩ := hb rfl
    exact ⟨v,guardTrue h hv,hr⟩

theorem letExists {R : Value → Prop} {env s e b v}
    (h : done e env v) (hb : ∃ w, done b (v::env) w ∧ R w) :
    ∃ w, done (.letIn s e b) env w ∧ R w := by
  obtain ⟨w,hw,hr⟩ := hb
  exact ⟨w,doneLet h hw,hr⟩

theorem trueExists {R : Value → Prop} {env s test s₀ branch}
    (h : done test env Edges.yes) (hb : ∃ v, done branch (.empty::env) v ∧ R v) :
    ∃ v, done (.caseOf s test truth [(0,.lit s₀ Edges.no),(1,branch)] none) env v ∧ R v := by
  obtain ⟨v,hv,hr⟩ := hb
  exact ⟨v,guardTrue h hv,hr⟩

def finiteTail : Expr :=
  (.caseOf ⟨"finite", "s033"⟩ (.call ⟨"finite", "s034"⟩ 8 [(.get ⟨"finite", "s035"⟩ (.loc ⟨"finite", "s036"⟩ 5) (.prim ⟨"finite", "s037"⟩ .sub (.loc ⟨"finite", "s038"⟩ 10) (.lit ⟨"finite", "s039"⟩ (.nat 1)))), (.lit ⟨"finite", "s040"⟩ (.nat 1))]) truth [(0, (.lit ⟨"finite", "s041"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s042"⟩ (.call ⟨"finite", "s043"⟩ 8 [(.get ⟨"finite", "s044"⟩ (.loc ⟨"finite", "s045"⟩ 6) (.prim ⟨"finite", "s046"⟩ .sub (.loc ⟨"finite", "s047"⟩ 12) (.lit ⟨"finite", "s048"⟩ (.nat 1)))), (.lit ⟨"finite", "s049"⟩ (.nat 1))]) truth [(0, (.lit ⟨"finite", "s050"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s051"⟩ (.call ⟨"finite", "s052"⟩ 8 [(.get ⟨"finite", "s053"⟩ (.loc ⟨"finite", "s054"⟩ 6) (.prim ⟨"finite", "s055"⟩ .sub (.loc ⟨"finite", "s056"⟩ 12) (.lit ⟨"finite", "s057"⟩ (.nat 1)))), (.lit ⟨"finite", "s058"⟩ (.nat 1))]) truth [(0, (.lit ⟨"finite", "s059"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s060"⟩ (.call ⟨"finite", "s061"⟩ 8 [(.get ⟨"finite", "s062"⟩ (.loc ⟨"finite", "s063"⟩ 7) (.prim ⟨"finite", "s064"⟩ .sub (.loc ⟨"finite", "s065"⟩ 14) (.lit ⟨"finite", "s066"⟩ (.nat 1)))), (.lit ⟨"finite", "s067"⟩ (.nat 1))]) truth [(0, (.lit ⟨"finite", "s068"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s069"⟩ (.call ⟨"finite", "s070"⟩ 8 [(.get ⟨"finite", "s071"⟩ (.get ⟨"finite", "s072"⟩ (.loc ⟨"finite", "s073"⟩ 7) (.prim ⟨"finite", "s074"⟩ .sub (.loc ⟨"finite", "s075"⟩ 14) (.lit ⟨"finite", "s076"⟩ (.nat 1)))) (.lit ⟨"finite", "s077"⟩ (.nat 0))), (.lit ⟨"finite", "s078"⟩ (.nat 0))]) truth [(0, (.lit ⟨"finite", "s079"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s080"⟩ (.call ⟨"finite", "s081"⟩ 8 [(.get ⟨"finite", "s082"⟩ (.get ⟨"finite", "s083"⟩ (.loc ⟨"finite", "s084"⟩ 8) (.prim ⟨"finite", "s085"⟩ .sub (.loc ⟨"finite", "s086"⟩ 15) (.lit ⟨"finite", "s087"⟩ (.nat 1)))) (.lit ⟨"finite", "s088"⟩ (.nat 1))), (.lit ⟨"finite", "s089"⟩ (.nat 0))]) truth [(0, (.lit ⟨"finite", "s090"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s091"⟩ (.call ⟨"finite", "s092"⟩ 5 [(.loc ⟨"finite", "s093"⟩ 13), (.loc ⟨"finite", "s094"⟩ 15), (.lit ⟨"finite", "s095"⟩ (.nat 0)), (.loc ⟨"finite", "s096"⟩ 11), (.loc ⟨"finite", "s097"⟩ 10), (.loc ⟨"finite", "s098"⟩ 9)]) truth [(0, (.lit ⟨"finite", "s099"⟩ (.case truth 0 (.tuple [])))), (1, (.letIn ⟨"finite", "s100"⟩ (.get ⟨"finite", "s101"⟩ (.loc ⟨"finite", "s102"⟩ 10) (.prim ⟨"finite", "s103"⟩ .sub (.loc ⟨"finite", "s104"⟩ 18) (.lit ⟨"finite", "s105"⟩ (.nat 1)))) (.letIn ⟨"finite", "s106"⟩ (.call ⟨"finite", "s107"⟩ 1 [(.loc ⟨"finite", "s108"⟩ 15), (.loc ⟨"finite", "s109"⟩ 17), (.get ⟨"finite", "s110"⟩ (.loc ⟨"finite", "s111"⟩ 20) (.lit ⟨"finite", "s112"⟩ (.nat 4))), (.prim ⟨"finite", "s113"⟩ .sub (.loc ⟨"finite", "s114"⟩ 16) (.lit ⟨"finite", "s115"⟩ (.nat 1))), (.loc ⟨"finite", "s116"⟩ 18)]) (.caseOf ⟨"finite", "s117"⟩ (.caseOf ⟨"finite", "s118"⟩ (.call ⟨"finite", "s119"⟩ 8 [(.len ⟨"finite", "s120"⟩ (.loc ⟨"finite", "s121"⟩ 0)), (.lit ⟨"finite", "s122"⟩ (.nat 3))]) truth [(0, (.lit ⟨"finite", "s123"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s124"⟩ (.call ⟨"finite", "s125"⟩ 8 [(.get ⟨"finite", "s126"⟩ (.loc ⟨"finite", "s127"⟩ 1) (.lit ⟨"finite", "s128"⟩ (.nat 0))), (.loc ⟨"finite", "s129"⟩ 21)]) truth [(0, (.lit ⟨"finite", "s130"⟩ (.case truth 0 (.tuple [])))), (1, (.lit ⟨"finite", "s131"⟩ (.case truth 1 (.tuple []))))] none))] none) truth [(0, (.lit ⟨"finite", "s132"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite", "s133"⟩ (.call ⟨"finite", "s134"⟩ 8 [(.prim ⟨"finite", "s135"⟩ .add (.get ⟨"finite", "s136"⟩ (.loc ⟨"finite", "s137"⟩ 1) (.lit ⟨"finite", "s138"⟩ (.nat 1))) (.get ⟨"finite", "s139"⟩ (.loc ⟨"finite", "s140"⟩ 2) (.lit ⟨"finite", "s141"⟩ (.nat 1)))), (.prim ⟨"finite", "s142"⟩ .add (.get ⟨"finite", "s143"⟩ (.loc ⟨"finite", "s144"⟩ 1) (.lit ⟨"finite", "s145"⟩ (.nat 2))) (.get ⟨"finite", "s146"⟩ (.loc ⟨"finite", "s147"⟩ 2) (.lit ⟨"finite", "s148"⟩ (.nat 0))))]) truth [(0, (.lit ⟨"finite", "s149"⟩ (.case truth 0 (.tuple [])))), (1, (.cas ⟨"finite", "s150"⟩ ⟨"shortest", 1⟩ 0 (.loc ⟨"finite", "s151"⟩ 3)))] none))] none))))] none))] none))] none))] none))] none))] none))] none)

/-- The actual finite selector and array check prefix, before endpoint-mask and potential tests.
The remaining continuation is explicitly a premise; failed arrays give no without evaluating it. -/
theorem finiteArrayPrefix (q : Input) (R : Value → Prop)
    (hn : R Edges.no)
    (tail : ∀ (hs : done maskBody [maskVal q.S,.nat q.n] Edges.yes)
      (ht : done maskBody [maskVal q.T,.nat q.n] Edges.yes)
      (hp : done potBody [potsVal q.P,.nat q.n] Edges.yes),
      ∃ v, done finiteTail
        [.empty,.empty,.empty,potsVal q.P,maskVal q.T,maskVal q.S,.empty,
         q.graph,.nat q.n,.nat q.G.length,.nat q.s,.nat q.t,q.cert] v ∧ R v) :
    ∃ v, done finiteBody q.args v ∧ R v := by
  unfold finiteBody
  apply trueExists
  · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 5 5)⟩
  apply letExists (v := maskVal q.S)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply letExists (v := maskVal q.T)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply letExists (v := potsVal q.P)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply gateExists (c := (q.S.length == q.n) && q.S.all maskGood) (hn := hn)
  · obtain ⟨_,h⟩ := maskComputes q.S q.n
    exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl h⟩
  intro hs
  apply gateExists (c := (q.T.length == q.n) && q.T.all maskGood) (hn := hn)
  · obtain ⟨_,h⟩ := maskComputes q.T q.n
    exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl h⟩
  intro ht
  apply gateExists (c := (q.P.length == q.n) && q.P.all potGood) (hn := hn)
  · obtain ⟨_,h⟩ := potComputes q.P q.n
    exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl h⟩
  intro hp
  have hS := maskComputes q.S q.n
  have hT := maskComputes q.T q.n
  have hP := potComputes q.P q.n
  rw [hs] at hS
  rw [ht] at hT
  rw [hp] at hP
  exact tail hS hT hP

#print axioms finiteArrayPrefix
end LoomE3.ShortestShelf

namespace LoomE3.ShortestShelf
open Edges
theorem boundedTypedCases (q : Input) :
    done boundedWalkBody q.walkArgs Edges.no ∨
    ∃ t x y, done boundedWalkBody q.walkArgs (.tuple [.nat t,.nat x,.nat y]) := by
  by_cases h : q.ids.length ≤ q.n-1
  · rcases walkSuffix q q.ids.length 0 q.s 0 0 (by simp) with hn | ⟨t,x,y,hr,_,_⟩
    · exact .inl (boundedComputes q Edges.no h hn)
    · exact .inr ⟨t,x,y,boundedComputes q _ h hr⟩
  · exact .inl (boundedTooLong q (by omega))

theorem finiteTailComputes (q : Input) (ho : checkOK q = true)
    (hS : done maskBody [maskVal q.S,.nat q.n] Edges.yes)
    (hT : done maskBody [maskVal q.T,.nat q.n] Edges.yes)
    (hP : done potBody [potsVal q.P,.nat q.n] Edges.yes) :
    ∃ v, done finiteTail [.empty,.empty,.empty,potsVal q.P,maskVal q.T,maskVal q.S,.empty,
        q.graph,.nat q.n,.nat q.G.length,.nat q.s,.nat q.t,q.cert] v ∧ FinEvidence q v := by
  have hsl := maskYesLength _ _ hS
  have htl := maskYesLength _ _ hT
  have hpl := potYesLength _ _ hP
  have hs : 1 ≤ q.s ∧ q.s ≤ q.n := by simp [checkOK,isVertex] at ho; exact ho.2.1
  have ht : 1 ≤ q.t ∧ q.t ≤ q.n := by simp [checkOK,isVertex] at ho; exact ho.2.2.1
  have hg : q.G.all (Edge.good q.n) = true := by simp [checkOK] at ho; exact List.all_eq_true.2 ho.2.2.2
  have hss : q.s-1 < q.S.length := by omega
  have hst : q.t-1 < q.S.length := by omega
  have hts : q.s-1 < q.T.length := by omega
  have htt : q.t-1 < q.T.length := by omega
  have hps : q.s-1 < q.P.length := by omega
  have hpt : q.t-1 < q.P.length := by omega
  let ss := q.S[q.s-1]
  let st := q.S[q.t-1]
  let ts := q.T[q.s-1]
  let tt := q.T[q.t-1]
  let ps := q.P[q.s-1]
  let pt := q.P[q.t-1]
  have hss' : (q.S.map Value.nat)[q.s-1]? = some (.nat ss) := by simp [ss,List.getElem?_eq_getElem hss]
  have hst' : (q.S.map Value.nat)[q.t-1]? = some (.nat st) := by simp [st,List.getElem?_eq_getElem hst]
  have hts' : (q.T.map Value.nat)[q.s-1]? = some (.nat ts) := by simp [ts,List.getElem?_eq_getElem hts]
  have htt' : (q.T.map Value.nat)[q.t-1]? = some (.nat tt) := by simp [tt,List.getElem?_eq_getElem htt]
  have hps' : (q.P.map pairVal)[q.s-1]? = some (pairVal ps) := by simp [ps,List.getElem?_eq_getElem hps]
  have hpt' : (q.P.map pairVal)[q.t-1]? = some (pairVal pt) := by simp [pt,List.getElem?_eq_getElem hpt]
  obtain ⟨g,pc,hcomp,hgood⟩ := localFiniteEdge_fromFields q (fieldsOfGoodLengths q hg hsl htl hpl)
  have hloop := finiteLoopComputes q g pc hcomp
  unfold finiteTail
  apply gateExists (c := ss == 1) (hn := noEvidence q)
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hss') computes_lit) rfl rfl (eq_computes ss 1)⟩
  intro hSS
  apply gateExists (c := st == 1) (hn := noEvidence q)
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hst') computes_lit) rfl rfl (eq_computes st 1)⟩
  intro hST
  apply gateExists (c := ts == 1) (hn := noEvidence q)
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hts') computes_lit) rfl rfl (eq_computes ts 1)⟩
  intro hTS
  apply gateExists (c := tt == 1) (hn := noEvidence q)
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) htt') computes_lit) rfl rfl (eq_computes tt 1)⟩
  intro hTT
  apply gateExists (c := ps.1 == 0) (hn := noEvidence q)
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hps') computes_lit rfl) computes_lit) rfl rfl (eq_computes ps.1 0)⟩
  intro hP1
  apply gateExists (c := ps.2 == 0) (hn := noEvidence q)
  · exact ⟨_,computes_call (obtains_two (computes_get_inside (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hps') computes_lit rfl) computes_lit) rfl rfl (eq_computes ps.2 0)⟩
  intro hP2
  apply gateExists (c := q.G.all g) (hn := noEvidence q)
  · exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) (obtains_cons computes_lit (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_loc rfl)))))) rfl rfl hloop⟩
  intro hG
  have hloopY : done edgesFiniteBody q.edgeArgs Edges.yes := by rw [hG] at hloop; exact ⟨_,hloop⟩
  apply letExists (v := pairVal pt)
  · exact ⟨_,computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hpt'⟩
  rcases boundedTypedCases q with hn | ⟨t,x,y,hw⟩
  · apply letExists (v := Edges.no)
    · obtain ⟨_,hn⟩ := hn
      exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
        (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
        (obtains_two (computes_sub (computes_loc rfl) computes_lit) (computes_loc rfl))))) rfl rfl hn⟩
    -- boundedWalk false is a case, not a tuple; length returns none.
    have hwrong := eq_wrong_returns_none Value.none (.nat 3) rfl
    obtain ⟨_,hwrong⟩ := hwrong
    refine ⟨Value.none,⟨_,computes_caseOf_outside (computes_caseOf_outside (computes_call
      (obtains_two (computes_len (computes_loc rfl)) computes_lit) rfl rfl hwrong) rfl) rfl⟩,noneEvidence q⟩
  · apply letExists (v := .tuple [.nat t,.nat x,.nat y])
    · obtain ⟨_,hw⟩ := hw
      exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
        (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
        (obtains_two (computes_sub (computes_loc rfl) computes_lit) (computes_loc rfl))))) rfl rfl hw⟩
    apply gateExists (c := t == q.t) (hn := noEvidence q)
    · apply guardTrue
      · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit) rfl rfl (eq_computes 3 3)⟩
      exact ⟨_,computes_last (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl)) rfl rfl (eq_computes t q.t))⟩
    intro hEq
    apply gateExists (c := (x + pt.2 == y + pt.1)) (hn := noEvidence q)
    · exact ⟨_,computes_call (obtains_two
        (computes_add (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl))
        (computes_add (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl))) rfl rfl (eq_computes _ _)⟩
    intro hsum
    refine ⟨finiteResult pt.1 pt.2,⟨_,computes_cas (computes_loc rfl)⟩,?_⟩
    intro a b hv
    have ht' : t = q.t := by simpa using hEq
    have hx : x + pt.2 = y + pt.1 := by simpa using hsum
    have ha : pt.1 = a ∧ pt.2 = b := by simpa [finiteResult] using hv
    have hps1 : ps.1 = 0 := by simpa using hP1
    have hps2 : ps.2 = 0 := by simpa using hP2
    have hSmark : q.markS q.s := by simp [Input.markS,ss,List.getElem?_eq_getElem hss]; simpa using hSS
    have hTmark : q.markT q.t := by simp [Input.markT,tt,List.getElem?_eq_getElem htt]; simpa using hTT
    have hpotS : q.pot q.s = 0 := by
      unfold Input.pot
      rw [List.getElem?_eq_getElem hps]
      change (↑ps.1 : Int) - (↑ps.2 : Int) = 0
      simp [hps1,hps2]
    have hpotT : q.pot q.t = (↑pt.1 : Int)-(↑pt.2 : Int) := by simp [Input.pot,pt,List.getElem?_eq_getElem hpt]
    refine ⟨hS,hT,hP,hSmark,hTmark,hloopY,x,y,by simpa [ht'] using hw,?_,?_⟩
    · rw [hpotS,hpotT]
      omega
    · rw [hpotS,hpotT]
      omega

-- The original finite body, all typed well-formed check returns, with evidence for every finite result.
theorem finiteTotalEvidence (q : Input) (ho : checkOK q = true) :
    ∃ v, done finiteBody q.args v ∧ FinEvidence q v :=
  finiteArrayPrefix q (FinEvidence q) (noEvidence q) (fun hs ht hp => finiteTailComputes q ho hs ht hp)
#print axioms finiteTotalEvidence
end LoomE3.ShortestShelf
