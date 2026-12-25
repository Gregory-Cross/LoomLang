import CompleteMath674

namespace LoomE3.ShelfCode
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

theorem vec674_exact {n w} (h : Binary n w) :
    program.value 6 [row w, .nat n] = some (tr 1) := by
  have hh := loop_run (n:=n) (F:=fun i (_:Unit)=>program.value 5 [row w,.nat n,.nat i])
    (st:=fun _=>()) (fun i hi=>by
      open_body vecScanBody
      have hb : at_ w i≤1 := Nat.lt_succ_iff.mp (h.at_lt i)
      by_cases he:at_ w i=0
      · simp [cmp_nat,hi,get_row (h.1 ▸ hi),le_value,ask,tr,onCase,add_nat,he]
      · have ho : at_ w i=1 := by omega
        simp [cmp_nat,hi,get_row (h.1 ▸ hi),le_value,ask,tr,onCase,add_nat,ho])
  have hs : program.value 5 [row w,.nat n,.nat 0]=some (tr 1) := by
    refine hh.trans ?_
    open_body vecScanBody
    simp [cmp_nat,tr]
  open_body vecBody
  simp only [row,tr] at hs
  simp [eq_value,eq_ask,row,lengthEvent,h.1,tr,onCase,hs]

theorem vec674 {n w} (h : Binary n w) : Is Yes (program.value 6 [row w,.nat n]) :=
  ⟨_,vec674_exact h,by simp [Yes,tr]⟩

theorem matrix674_exact {n G} (h : ∀ w∈G, Binary n w) :
    program.value 8 [rows G,.nat G.length,.nat n] = some (tr 1) := by
  have hh := loop_run (n:=G.length) (F:=fun i (_:Unit)=>program.value 7 [rows G,.nat G.length,.nat n,.nat i])
    (st:=fun _=>()) (fun i hi=>by
      open_body matrixScanBody
      have hv:=vec674_exact (h G[i] (List.getElem_mem hi))
      simp [cmp_nat,hi,get_rows hi,hv,tr,onCase,add_nat])
  have hs : program.value 7 [rows G,.nat G.length,.nat n,.nat 0]=some (tr 1) := by
    refine hh.trans ?_
    open_body matrixScanBody
    simp [cmp_nat,tr]
  open_body matrixBody
  simp only [rows,tr] at hs
  simp [eq_value,eq_ask,rows,lengthEvent,tr,onCase,hs]

theorem matrix674 {n G} (h : ∀ w∈G,Binary n w) :
    Is Yes (program.value 8 [rows G,.nat G.length,.nat n]) :=
  ⟨_,matrix674_exact h,by simp [Yes,tr]⟩

theorem wordProof674 {n G c w} (hG : ∀ r∈G,Binary n r)
    (hc : Binary G.length c) (hw : Binary n w)
    (hs : ∀ i,i<n→at_ w i=part G (fun j=>at_ c j=1) i G.length) :
    program.value 13 [rows G,.nat G.length,.nat n,rows [c,w]] =
      some (.nat (sumTo (at_ w) n)) := by
  have hv := loop_run (n:=n)
    (F:=fun i a=>program.value 12 [rows G,row c,row w,.nat G.length,.nat n,.nat i,.nat a])
    (st:=sumTo (at_ w)) (fun i hi=>by
      open_body wordScanBody
      simp [cmp_nat,hi,get_row (hw.1 ▸ hi),colParity_value hG hc.1 hi,
        eq_value,eq_ask,tr,onCase,hs i hi,add_nat,sumTo_succ])
  have hn : program.value 12 [rows G,row c,row w,.nat G.length,.nat n,.nat 0,.nat 0] =
      some (.nat (sumTo (at_ w) n)) := by
    refine hv.trans ?_
    open_body wordScanBody
    simp [cmp_nat]
  have hc0:=vec674_exact hc
  have hw0:=vec674_exact hw
  open_body wordProofBody
  simp only [rows] at hn
  simp [rows,eq_value,eq_ask,lengthEvent,get_first,get_second,tr,onCase,hc0,hw0,hn]

theorem plainPair674 {n d x y z} (hx:Binary n x)(hy:Binary n y)(hz:Binary n z)
    (hs:∀ i,i<n→at_ z i=(at_ x i+at_ y i)%2)
    (hd:sumTo (at_ z) n=0 ∨ d≤sumTo (at_ z) n) :
    Is Yes (program.value 16 [row x,row y,row z,.nat n,.nat d]) := by
  have hv := loop_run (n:=n)
    (F:=fun i a=>program.value 15 [row x,row y,row z,.nat n,.nat i,.nat a])
    (st:=sumTo (at_ z)) (fun i hi=>by
      open_body plainWordBody
      simp [cmp_nat,hi,get_row (hx.1 ▸ hi),get_row (hy.1 ▸ hi),get_row (hz.1 ▸ hi),
        xor_value (hx.at_lt i) (hy.at_lt i),eq_value,eq_ask,tr,onCase,hs i hi,add_nat,sumTo_succ])
  have hn : program.value 15 [row x,row y,row z,.nat n,.nat 0,.nat 0] =
      some (.nat (sumTo (at_ z) n)) := by
    refine hv.trans ?_
    open_body plainWordBody
    simp [cmp_nat]
  open_body plainPairBody
  have hlen : (lengthEvent (row z)).2 = .nat n := by simp [row,lengthEvent,hz.1]
  rw [hlen]
  rcases hd with hd | hd
  · simp [eq_value,le_value,eq_ask,ask,cmp_nat,tr,onCase,hn,hd,Is,Yes]
  · by_cases he:sumTo (at_ z) n=0
    · simp [eq_value,le_value,eq_ask,ask,cmp_nat,tr,onCase,hn,he,Is,Yes]
    · have hp : 0<sumTo (at_ z) n := by omega
      by_cases hlt:d<sumTo (at_ z) n
      · simp [eq_value,le_value,eq_ask,ask,cmp_nat,tr,onCase,hn,he,hlt,hp,Is,Yes]
      · have heq:d=sumTo (at_ z) n := by omega
        simp [eq_value,le_value,eq_ask,ask,cmp_nat,tr,onCase,hn,he,heq,hp,Is,Yes]

theorem pairLoop674 {n d p : Nat} {W Y : Value}
    (h : ∀ k,k<p→Is Yes (program.value 16 [W⟦k⟧,Y,W⟦p+k⟧,.nat n,.nat d])) :
    Is Yes (program.value 17 [W,Y,.nat p,.nat p,.nat n,.nat d,.nat 0]) :=
  (loop_all (n:=p) (F:=fun k=>Is Yes (program.value 17 [W,Y,.nat p,.nat p,.nat n,.nat d,.nat k])) fun k=>by
    open_body pairLoopBody; judge).mpr h

theorem lowerPair674 {n G d} (hG:∀ w∈G,Binary n w) (h:Least n G d)
    (j : Nat) (hj:j<G.length) :
    let W := lower674 n G G.length
    Is Yes (program.value 17 [rows W,row (G[j]?.getD []),.nat (2^j),.nat (2^j),.nat n,.nat d,.nat 0]) := by
  dsimp only
  let W := lower674 n G G.length
  apply pairLoop674
  intro k hk
  have hlen : W.length=2^G.length := lower674_length _ _ _
  have hp : 2^j≤2^G.length := Nat.pow_le_pow_right (by decide) (by omega)
  have hki:k<W.length:=by omega
  let x := (W[k]?).getD []
  let y := (G[j]?).getD []
  let z := plus674 n x y
  have hget : W[k]? = some x := by simp [x,List.getElem?_eq_getElem hki]
  have hzget : W[2^j+k]?=some z := by rw [lower674_pair n G j G.length k hj hk,hget]; rfl
  have hzi : 2^j+k<W.length := (List.getElem?_eq_some_iff.mp hzget).1
  have hx : x∈W := List.mem_of_getElem? hget
  have hz : z∈W := List.mem_of_getElem? hzget
  have h1 : (rows W)⟦k⟧=row x := by rw [get_rows hki,hget]; rfl
  have h2 : (rows W)⟦2^j+k⟧=row z := by rw [get_rows hzi,hzget]; rfl
  rw [h1,h2]
  exact plainPair674 (lower674_binary _ _ _ _ hx) (row_binary hG hj)
    (lower674_binary _ _ _ _ hz) (fun i hi=>by simp [z,y,plus674,at_,hi])
    (lower674_weights h _ hz)

theorem blocks674 {n G d} (hG:∀ w∈G,Binary n w) (h:Least n G d)
    (j : Nat) (hj:j≤G.length) :
    Is Yes (program.value 18 [rows (lower674 n G G.length),rows G,.nat n,.nat G.length,.nat d,.nat j,.nat (2^j)]) := by
  open_body blocksBody; judge
  by_cases ht:j<G.length
  · left
    rw [get_rows ht]
    refine ⟨ht,lowerPair674 hG h j ht,?_⟩
    rw [← Nat.mul_two,← Nat.pow_succ]
    exact blocks674 hG h (j+1) (by omega)
  · have he:j=G.length:=by omega
    subst j
    simp [rows,lower674_length]
termination_by G.length-j

theorem plain674 {n G d} (hG:∀ w∈G,Binary n w) (h:Least n G d) :
    program.value 19 [rows G,.nat n,.nat G.length,.nat d,rows (lower674 n G G.length)] = some yes := by
  let W := lower674 n G G.length
  have h0:0<W.length:=by rw [lower674_length]; exact Nat.two_pow_pos _
  have hget : (rows W)⟦0⟧=row ((List.range n).map fun _=>0) := by
    rw [get_rows h0,lower674_zero]; rfl
  have hb : Binary n ((List.range n).map fun _=>0) := by
    apply binary_of (by simp); intro i hi; simp [at_,hi]
  have hv := vec674 hb
  have hw : sumTo (at_ ((List.range n).map fun _=>0)) n=0 := by
    apply sumTo_eq_zero.mpr
    intro i hi
    simp [at_,hi]
  obtain ⟨v,hblocks,p,hvp⟩:=blocks674 hG h 0 (by omega)
  subst v
  simp only [Nat.pow_zero] at hblocks
  have hs : Is Shown (program.value 19 [rows G,.nat n,.nat G.length,.nat d,rows W]) := by
    open_body plainBody
    have hl : (lengthEvent (rows W)).2 = .nat (2^G.length) := by simp [rows,lengthEvent,W,lower674_length]
    simp only [W] at hget hv hl
    simp [pow2_value,hl,eq_value,eq_ask,tr,onCase,hget,vec674_exact hb,weight_value hb.1,hw,
      is_if not_shown_none,not_shown_no,shown,is_some,hblocks,W]
  obtain ⟨_,he,hr⟩:=hs
  exact he.trans (congrArg some hr)

theorem check_complete674 {n G d} (hG:∀ w∈G,Binary n w) (h:Least n G d) :
    ∃ c w, Binary G.length c ∧ Binary n w ∧
    program.value 37 [question n G d (rows [c,w]) (rows (lower674 n G G.length))] = some yes := by
  obtain ⟨c,w,hc,hw,hs,hd⟩:=witness674 h
  refine ⟨c,w,hc,hw,?_⟩
  have hv:=wordProof674 hG hc hw hs
  rw [hd] at hv
  have hm:=matrix674_exact hG
  have hp:=plain674 hG h
  have hpos:=least_pos h
  have hs' : Is Shown (program.value 37 [question n G d (rows [c,w]) (rows (lower674 n G G.length))]) := by
    open_body checkBody
    have hGl : 0<G.length := List.length_pos_iff.mpr hpos.2.2
    simp only [rows,List.map_cons,List.map_nil,tr] at hv hm hp
    simp [question,rows,lengthEvent,getEvent,eq_value,lt_value,le_value,eq_ask,ask,cmp_nat,tr,onCase,
      is_if not_shown_none,not_shown_no,shown,is_some,hv,hm,hp,hpos,hGl,Shown,yes]
  obtain ⟨_,he,hr⟩:=hs'
  exact he.trans (congrArg some hr)

#print axioms check_complete674
end LoomE3.ShelfCode
