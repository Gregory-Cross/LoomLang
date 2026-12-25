import Shelf4.Code.Old
import Shelf4.Code.New
import Shelf4.Code.Content
/-
The same inputs get a yes on both editions: `same_yes`. On the way the rows of the list are shown to be bits before an exclusive or meets them.
-/
namespace CodeBoth
open BothEditions (lift lift_inj lift_surj)
set_option maxRecDepth 100000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
set_option maxHeartbeats 20000000
open LoomE3.ShelfCode (Binary binary_of row_binary part)
open LoomE3 (at_ sumTo)
abbrev V3 := LoomE3.Value
abbrev V4 := LoomE4.Value
namespace A
open LoomE3.ShelfCode
abbrev yes := LoomE3.ShelfCode.yes
abbrev row := LoomE3.row
abbrev rows := LoomE3.rows
abbrev accept (f:Nat) (args:List V3) := LoomE3.Is LoomE3.Yes (program.value f args)
abbrev shown (f:Nat) (args:List V3) := LoomE3.Is LoomE3.ShelfCode.Shown (program.value f args)
abbrev get (w:V3) (i:Nat) := (LoomE3.getEvent w (.nat i)).2
abbrev len (w:V3) := (LoomE3.lengthEvent w).2
end A
namespace B
open LoomE4.ShelfCode
abbrev yes := LoomE4.ShelfCode.yes
abbrev row := LoomE4.row
abbrev rows := LoomE4.rows
abbrev accept (f:Nat) (args:List V4) := LoomE4.Is LoomE4.Yes (program.value f args)
abbrev shown (f:Nat) (args:List V4) := LoomE4.Is LoomE4.ShelfCode.Shown (program.value f args)
abbrev get (w:V4) (i:Nat) := (LoomE4.getEvent w (.nat i)).2
abbrev len (w:V4) := (LoomE4.lengthEvent w).2
end B

theorem get_row_same (W:V3) (k:Nat) (x:List Nat) :
    A.get W k=A.row x ↔ B.get (lift W) k=B.row x := by
  constructor
  · intro h
    have h':=congrArg lift h
    rwa [lift_get,lift_row] at h'
  · intro h
    apply lift_inj
    rwa [lift_get,lift_row]
theorem length_same (W:V3) (n:Nat) : A.len W=.nat n ↔ B.len (lift W)=.nat n := by
  constructor
  · intro h
    have h':=congrArg lift h
    rwa [lift_length] at h'
  · intro h
    apply lift_inj
    rwa [lift_length]

def Prefix (n p:Nat) (W:V3) : Prop := ∀ k,k<p→∃ x,A.get W k=A.row x ∧ Binary n x

theorem pair_same {n d p:Nat} {W:V3} {y:List Nat} (hW:Prefix n p W) (hy:Binary n y) :
    A.accept 17 [W,A.row y,.nat p,.nat p,.nat n,.nat d,.nat 0] ↔
    B.accept 17 [lift W,B.row y,.nat p,.nat p,.nat n,.nat d,.nat 0] := by
  constructor
  · intro h
    apply LoomE4.ShelfCode.pairLoop_spec.2
    intro k hk
    have hA:=LoomE3.ShelfCode.pairLoop_spec.1 h k hk
    obtain ⟨x,hx,hbx⟩:=hW k hk
    change A.accept 16 [A.get W k,A.row y,A.get W (p+k),.nat n,.nat d] at hA
    rw [hx] at hA
    obtain ⟨z,hz,hzlen,hze,hzw⟩:=LoomE3.ShelfCode.plainPair_spec hbx hy |>.1 hA
    change B.accept 16 [B.get (lift W) k,B.row y,B.get (lift W) (p+k),.nat n,.nat d]
    rw [(get_row_same W k x).1 hx]
    exact (LoomE4.ShelfCode.plainPair_spec hbx hy).2 ⟨z,(get_row_same W (p+k) z).1 hz,hzlen,hze,hzw⟩
  · intro h
    apply LoomE3.ShelfCode.pairLoop_spec.2
    intro k hk
    have hB:=LoomE4.ShelfCode.pairLoop_spec.1 h k hk
    obtain ⟨x,hx,hbx⟩:=hW k hk
    change B.accept 16 [B.get (lift W) k,B.row y,B.get (lift W) (p+k),.nat n,.nat d] at hB
    rw [(get_row_same W k x).1 hx] at hB
    obtain ⟨z,hz,hzlen,hze,hzw⟩:=LoomE4.ShelfCode.plainPair_spec hbx hy |>.1 hB
    change A.accept 16 [A.get W k,A.row y,A.get W (p+k),.nat n,.nat d]
    rw [hx]
    exact (LoomE3.ShelfCode.plainPair_spec hbx hy).2 ⟨z,(get_row_same W (p+k) z).2 hz,hzlen,hze,hzw⟩

theorem prefix_next {n d p:Nat} {W:V3} {y:List Nat} (hW:Prefix n p W) (hy:Binary n y)
    (h:A.accept 17 [W,A.row y,.nat p,.nat p,.nat n,.nat d,.nat 0]) : Prefix n (p+p) W := by
  intro k hk
  by_cases hkp:k<p
  · exact hW k hkp
  · obtain ⟨x,hx,hbx⟩:=hW (k-p) (by omega)
    have hA:=LoomE3.ShelfCode.pairLoop_spec.1 h (k-p) (by omega)
    change A.accept 16 [A.get W (k-p),A.row y,A.get W (p+(k-p)),.nat n,.nat d] at hA
    rw [hx,show p+(k-p)=k by omega] at hA
    obtain ⟨z,hz,hzlen,hze,hzw⟩:=(LoomE3.ShelfCode.plainPair_spec hbx hy).1 hA
    exact ⟨z,hz,binary_of hzlen fun i hi=>by rw [hze i hi];exact Nat.mod_lt _ (by decide)⟩

theorem blocks_same {n d:Nat} {G:List (List Nat)} {W:V3} (hG:∀ y∈G,Binary n y) (j p:Nat) (hW:Prefix n p W) :
    A.accept 18 [W,A.rows G,.nat n,.nat G.length,.nat d,.nat j,.nat p] ↔
    B.accept 18 [lift W,B.rows G,.nat n,.nat G.length,.nat d,.nat j,.nat p] := by
  unfold A.accept A.rows B.accept B.rows
  rw [LoomE3.ShelfCode.blocks_step,LoomE4.ShelfCode.blocks_step]
  by_cases hj:j<G.length
  · have hy:Binary n (G[j]?.getD []):=row_binary hG hj
    have hp:=pair_same hW hy (d:=d)
    simp only [hj,Nat.ne_of_lt hj,true_and,false_and,or_false]
    constructor
    · rintro ⟨hpair,hnext⟩
      have hn:=prefix_next hW hy hpair
      exact ⟨hp.1 hpair,(blocks_same hG (j+1) (p+p) hn).1 hnext⟩
    · rintro ⟨hpair,hnext⟩
      have hpair3:=hp.2 hpair
      have hn:=prefix_next hW hy hpair3
      exact ⟨hpair3,(blocks_same hG (j+1) (p+p) hn).2 hnext⟩
  · simp only [hj,false_and,false_or]
    exact and_congr_right fun _=>length_same W p
termination_by G.length-j

theorem plain_same {n d:Nat} {G:List (List Nat)} {W:V3} (hG:∀ y∈G,Binary n y) :
    A.shown 19 [A.rows G,.nat n,.nat G.length,.nat d,W] ↔
    B.shown 19 [B.rows G,.nat n,.nat G.length,.nat d,lift W] := by
  unfold A.shown A.rows B.shown B.rows
  rw [LoomE3.ShelfCode.plain_spec,LoomE4.ShelfCode.plain_spec]
  constructor
  · rintro ⟨hlen,⟨z,hz,hbz,hzero⟩,hblock⟩
    have hp:Prefix n 1 W:=by
      intro k hk
      have he:k=0:=by omega
      subst k
      exact ⟨z,hz,hbz⟩
    exact ⟨(length_same W _).1 hlen,⟨z,(get_row_same W 0 z).1 hz,hbz,hzero⟩,(blocks_same hG 0 1 hp).1 hblock⟩
  · rintro ⟨hlen,⟨z,hz,hbz,hzero⟩,hblock⟩
    have hz3:=(get_row_same W 0 z).2 hz
    have hp:Prefix n 1 W:=by
      intro k hk
      have he:k=0:=by omega
      subst k
      exact ⟨z,hz3,hbz⟩
    exact ⟨(length_same W _).2 hlen,⟨z,hz3,hbz,hzero⟩,(blocks_same hG 0 1 hp).2 hblock⟩

theorem word_same {n d:Nat} {G:List (List Nat)} {W:V3} (hG:∀ y∈G,Binary n y) :
    LoomE3.ShelfCode.program.value 13 [A.rows G,.nat G.length,.nat n,W]=some (.nat d) ↔
    LoomE4.ShelfCode.program.value 13 [B.rows G,.nat G.length,.nat n,lift W]=some (.nat d) := by
  rw [LoomE3.ShelfCode.wordProof_spec hG,LoomE4.ShelfCode.wordProof_spec hG]
  constructor
  · rintro ⟨c,x,rfl,hc,hx,ht,he⟩
    exact ⟨c,x,lift_rows _,hc,hx,ht,he⟩
  · rintro ⟨c,x,h,hc,hx,ht,he⟩
    have hh:W=A.rows [c,x]:=by apply lift_inj; rwa [lift_rows]
    exact ⟨c,x,hh,hc,hx,ht,he⟩

theorem same_yes_value (v:V3) :
    LoomE3.ShelfCode.program.value 37 [v]=some A.yes ↔
    LoomE4.ShelfCode.program.value 37 [lift v]=some B.yes := by
  constructor
  · intro h
    obtain ⟨n,G,d,w,l,rfl,hn,hd,hG,hw,hl⟩:=LoomE3.ShelfCode.check_extract h
    rw [lift_question]
    exact LoomE4.ShelfCode.check_accept hn hd hG ((word_same hG).1 hw) ((plain_same hG).1 hl)
  · intro h
    obtain ⟨n,G,d,w,l,he,hn,hd,hG,hw,hl⟩:=LoomE4.ShelfCode.check_extract h
    obtain ⟨w3,rfl⟩:=lift_surj w
    obtain ⟨l3,rfl⟩:=lift_surj l
    have hv:v=LoomE3.ShelfCode.question n G d w3 l3:=by
      apply lift_inj
      rwa [lift_question]
    subst v
    exact LoomE3.ShelfCode.check_accept hn hd hG ((word_same hG).2 hw) ((plain_same hG).2 hl)

theorem same_yes (v:V3) :
    (∃ σ k o,LoomE3.Runs LoomE3.ShelfCode.program σ v k o ∧ o.result=.returned A.yes) ↔
    (∃ σ k o,LoomE4.Runs LoomE4.ShelfCode.program σ (lift v) k o ∧ o.result=.returned B.yes) := by
  rw [← LoomE3.value_iff_run,←LoomE4.value_iff_run]
  exact same_yes_value v

end CodeBoth
