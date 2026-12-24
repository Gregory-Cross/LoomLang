import Shelf.Walk.ValueFinite
namespace LoomE3.ShortestShelf
open CertifiedWalk
set_option linter.unusedSimpArgs false
def finiteOK (q:Input) (a b:Nat) : Prop :=
    checkOK q=true ∧ guardsOK q=true ∧ endpointOK q=true ∧ q.G.all (localGoodBool q)=true ∧
    (q.P[q.t-1]?.getD (0,0))=(a,b) ∧
    ∃ x y, walkEnd q=some (q.t,x,y) ∧ x+b=y+a
theorem finiteWholeValue (q:Input) (a b:Nat) :
    program.value program.entry [q.encode] = some (finiteResult a b) ↔ finiteOK q a b := by
  change program.value 2 [encodeCert q q.cert] = _ ↔ _
  rw [check_value]
  change (if checkOK q then program.value 3 q.args else some Edges.no)=_ ↔ _
  rw [dispatch0_value]
  by_cases hc:checkOK q=true
  · rw [if_pos hc]
    by_cases hg:guardsOK q=true
    · rw [finite_guard_true q hc hg]
      by_cases he:endpointOK q=true <;> by_cases hl:q.G.all (localGoodBool q)=true
      all_goals try simp only [Bool.not_eq_true] at he hl
      all_goals simp [he,hl,hc,hg,finiteOK,Edges.no,finiteResult,truth,Value.empty]
      cases hw:walkEnd q with
      | none => simp [tailValue,hw,Value.none,option]
      | some w =>
        rcases w with ⟨v,x,y⟩
        let p:=q.P[q.t-1]?.getD (0,0)
        change tailValue q = .case ⟨"shortest",1⟩ 0 (.tuple [.nat a,.nat b]) ↔ p=(a,b) ∧ _
        have htail:tailValue q = if v=q.t ∧ x+p.2=y+p.1 then finiteResult p.1 p.2 else Edges.no := by simp [tailValue,hw,p]
        rw [htail]
        by_cases hv:v=q.t <;> by_cases ht:x+p.2=y+p.1 <;>
          simp [hw,hv,ht,finiteResult,Edges.no,truth,Value.empty]
        all_goals rcases p with ⟨c,d⟩
        all_goals simp_all
        all_goals intro hca hdb; subst a; subst b; first | exact ⟨x,y,⟨rfl,rfl⟩,ht⟩ | assumption
    · have hf:guardsOK q=false:=Bool.eq_false_iff.mpr hg
      rw [finite_guard_false q hf]; simp [finiteOK,hg,Edges.no,finiteResult,truth,Value.empty]
  · simp [hc,finiteOK,Edges.no,finiteResult,truth,Value.empty]
theorem getD_mark (A:List Nat) (u:Nat) (h:A[u-1]?.getD 0=1) : A[u-1]?=some 1 := by
  cases he:A[u-1]? <;> simp_all
theorem pot_signed (q:Input) (u:Nat) : q.pot u = (↑(q.P[u-1]?.getD (0,0)).1:Int)-↑(q.P[u-1]?.getD (0,0)).2 := by
  unfold Input.pot
  cases he:q.P[u-1]? <;> rfl
theorem finiteMath (q:Input) (a b:Nat) (h:finiteOK q a b) :
    Walk q.edges q.s q.t q.path ∧ cost q.path=(↑a:Int)-↑b ∧
      ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := by
  obtain ⟨hc,hg,he,hl,hpt,x,y,hw,htight⟩:=h
  have ⟨hs,ht,hp⟩ : maskOK q q.S=true ∧ maskOK q q.T=true ∧ potOK q=true := by simpa [guardsOK] using hg
  have hS:q.S.length=q.n := by have := hs; simp [maskOK] at this; exact this.1
  have hT:q.T.length=q.n := by have := ht; simp [maskOK] at this; exact this.1
  have hP:q.P.length=q.n := by have := hp; simp [potOK] at this; exact this.1
  have ⟨_,_,_,hG⟩ : 1≤q.n ∧ Edges.isVertex q.n q.s=true ∧ Edges.isVertex q.n q.t=true ∧ q.G.all (Edges.Edge.good q.n)=true := by simpa [checkOK] using hc
  have HF:HasFields q:=fieldsOfGoodLengths q hG hS hT hP
  have LG:=localGoods q HF hl
  have cl : ∀ e∈q.edges, q.markS e.u → q.markS e.v := by
    intro e he; obtain ⟨g,hm,rfl⟩:=List.mem_map.mp he; exact (LG g hm).1
  have bl : ∀ e∈q.edges, q.markT e.v → q.markT e.u := by
    intro e he; obtain ⟨g,hm,rfl⟩:=List.mem_map.mp he; exact (LG g hm).2.1
  have ineq : ∀ e∈q.edges, q.markS e.u → q.markT e.u → q.markS e.v → q.markT e.v → q.pot e.v-q.pot e.u≤e.w := by
    intro e he; obtain ⟨g,hm,rfl⟩:=List.mem_map.mp he; exact (LG g hm).2.2
  simp only [endpointOK,Bool.and_eq_true,beq_iff_eq] at he
  obtain ⟨⟨⟨⟨⟨hss,hst⟩,hts⟩,htt⟩,hps1⟩,hps2⟩:=he
  have sm:q.markS q.s:=getD_mark _ _ hss
  have tm:q.markT q.t:=getD_mark _ _ htt
  have ps0:q.pot q.s=0:=by rw [pot_signed,hps1,hps2]; rfl
  have pt:q.pot q.t=(↑a:Int)-↑b:=by rw [pot_signed,hpt]
  have hb:=boundedFollow_value q q.ids (q.n-1) q.s
  change program.value 1 q.walkArgs = some (followValue (walkEnd q)) at hb
  rw [hw] at hb
  have ⟨walk,hcost⟩:=boundedSound q x y hb
  have hcst:cost q.path=(↑a:Int)-↑b:=by rw [hcost]; omega
  have hfinal:cost q.path=q.pot q.t-q.pot q.s:=by rw [hcst,pt,ps0]; omega
  exact ⟨walk,hcst,shortest cl bl ineq walk sm tm hfinal⟩
theorem shelfShortestRun (q : Input) (a b : Nat) {σ:Schedule} {k:Pair} {o:Outcome}
    (hr:Runs program σ q.encode k o) (hy:o.result=.returned (finiteResult a b)) :
    Walk q.edges q.s q.t q.path ∧ cost q.path=(↑a:Int)-↑b ∧
       ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other :=
  finiteMath q a b ((finiteWholeValue q a b).1 (value_of_run hr hy))
theorem finiteReturns (q:Input) (a b:Nat) (h:finiteOK q a b) :
    ∃ p, Returns program q.encode (finiteResult a b) p :=
  returns_of_value ((finiteWholeValue q a b).2 h)
#print axioms shelfShortestRun
#print axioms finiteReturns
end LoomE3.ShortestShelf
