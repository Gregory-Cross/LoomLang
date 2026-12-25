import Shelf4.Pell.Cap.LoopHelpers
import Shelf4.Pell.Cap.Widths
import Shelf4.Pell.Input
namespace LoomE4.PellLoop
set_option linter.unusedSimpArgs false
open PellGrant LoomE4.PellBody LoomE4.PellShape LoomE4.PellRoute LoomE4.Budget LoomE4.LoopHelpers LoomE4.PellBound
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000
set_option linter.unusedVariables false

theorem loop_body {H:Size}{d a0 x y mode i mp dp ap p2 p1 q2 q1 odd m z a k:Nat}{rows:List PellBound.Row}{K:Pair}
 (hH:1≤H.wide)(hw:∀ v∈loopTemps d a0 rows.length i mp dp ap p2 p1 q2 q1 odd m z a,bits v≤H)(hs:∀ v∈[ap,m,dp,z],bits v≤H.small)(hi:i<rows.length)
 (hr:rows[i]?=some (m,z,a))
 (hnext:i+1<rows.length→∃v p,close prog 100 (k+2) 4 (LoomE4.ShelfPell.loopArgs d a0 (rowsV rows) (i+1) m z a p1 (ap*p1+p2) q1 (ap*q1+q2) (1-odd) mode x y)=some (v,p)∧p≤K)
 (hfinish:∃v p,close prog 100 (k+2) 3 [.nat x,.nat y,.nat (ap*p1+p2),.nat (ap*q1+q2),.nat (1-odd),.nat mode]=some (v,p)∧p≤K):
 Good H K (calls 4) (close prog 100 (k+2)) (LoomE4.ShelfPell.loopArgs d a0 (rowsV rows) i mp dp ap p2 p1 q2 q1 odd mode x y) 100 PellGenerated.body_loop:=by
  have hrV:(rowsV rows)[i]?=some (.tuple [.nat m,.nat z,.nat a]):=by simp [rowsV,List.getElem?_map,hr,rowV]
  have hlen:(rowsV rows).length=rows.length:=by simp [rowsV]
  unfold PellGenerated.body_loop LoomE4.ShelfPell.loopArgs
  simp only [hlen]
  apply g_let
  · apply b_get
    · apply b_loc; rfl
    · apply b_loc; rfl
    · first | exact hrV | rfl
    · first | exact hH | apply hw; simp [loopTemps]
  · apply g_case3
    · apply b_cmp
      · apply b_eq_call
        · apply b_args_cons
          · apply b_cmp
            · apply b_len (vs := [.nat m,.nat z,.nat a])
              · apply b_loc; rfl
              · first | exact hH | apply hw; simp [loopTemps]
            · exact b_lit
            · first | exact hH | apply hw; simp [loopTemps]
            · first | exact hH | apply hw; simp [loopTemps]
          · exact b_args_nil
      · exact b_lit
      · first | exact hH | apply hw; simp [loopTemps]
      · first | exact hH | apply hw; simp [loopTemps]
    · intro guard_s4_0
      apply g_case
      · exact b_lit
      · exact hH
    · intro guard_s4_1
      apply g_let
      · apply b_get
        · apply b_loc; rfl
        · exact b_lit
        · first | exact hrV | rfl
        · first | exact hH | apply hw; simp [loopTemps]
      · apply g_let
        · apply b_get
          · apply b_loc; rfl
          · exact b_lit
          · first | exact hrV | rfl
          · first | exact hH | apply hw; simp [loopTemps]
        · apply g_let
          · apply b_get
            · apply b_loc; rfl
            · exact b_lit
            · first | exact hrV | rfl
            · first | exact hH | apply hw; simp [loopTemps]
          · apply g_case3
            · apply b_cmp
              · apply b_nat_call
                · apply b_args_cons
                  · apply b_loc; rfl
                  · exact b_args_nil
                · first | exact hH | apply hw; simp [loopTemps]
                · exact hH
              · exact b_lit
              · first | exact hH | apply hw; simp [loopTemps]
              · first | exact hH | apply hw; simp [loopTemps]
            · intro guard_s26_0
              apply g_case
              · exact b_lit
              · exact hH
            · intro guard_s26_1
              apply g_case3
              · apply b_cmp
                · apply b_nat_call
                  · apply b_args_cons
                    · apply b_loc; rfl
                    · exact b_args_nil
                  · first | exact hH | apply hw; simp [loopTemps]
                  · exact hH
                · exact b_lit
                · first | exact hH | apply hw; simp [loopTemps]
                · first | exact hH | apply hw; simp [loopTemps]
              · intro guard_s33_0
                apply g_case
                · exact b_lit
                · exact hH
              · intro guard_s33_1
                apply g_case3
                · apply b_cmp
                  · apply b_nat_call
                    · apply b_args_cons
                      · apply b_loc; rfl
                      · exact b_args_nil
                    · first | exact hH | apply hw; simp [loopTemps]
                    · exact hH
                  · exact b_lit
                  · first | exact hH | apply hw; simp [loopTemps]
                  · first | exact hH | apply hw; simp [loopTemps]
                · intro guard_s40_0
                  apply g_case
                  · exact b_lit
                  · exact hH
                · intro guard_s40_1
                  apply g_case3
                  · apply b_cmp
                    · apply b_loc; rfl
                    · apply b_loc; rfl
                    · first | exact hH | apply hw; simp [loopTemps]
                    · first | exact hH | apply hw; simp [loopTemps]
                  · intro guard_s47_0
                    apply g_case3
                    · apply b_cmp
                      · apply b_loc; rfl
                      · exact b_lit
                      · first | exact hH | apply hw; simp [loopTemps]
                      · first | exact hH | apply hw; simp [loopTemps]
                    · intro guard_s51_0
                      apply g_case
                      · exact b_lit
                      · exact hH
                    · intro guard_s51_1
                      apply g_case
                      · exact b_lit
                      · exact hH
                    · intro guard_s51_2
                      apply g_case3
                      · apply b_cmp
                        · apply b_loc; rfl
                        · exact b_lit
                        · first | exact hH | apply hw; simp [loopTemps]
                        · first | exact hH | apply hw; simp [loopTemps]
                      · intro guard_s59_0
                        apply g_case
                        · exact b_lit
                        · exact hH
                      · intro guard_s59_1
                        apply g_case
                        · exact b_lit
                        · exact hH
                      · intro guard_s59_2
                        apply g_case3
                        · apply b_cmp
                          · apply b_add
                            · apply b_loc; rfl
                            · apply b_loc; rfl
                            · first | exact hH | apply hw; simp [loopTemps]
                            · first | exact hH | apply hw; simp [loopTemps]
                          · apply b_mul_call
                            · apply b_args_cons
                              · apply b_loc; rfl
                              · apply b_args_cons
                                · apply b_loc; rfl
                                · exact b_args_nil
                            · first | exact hH | apply hw; simp [loopTemps]
                            · first | exact hH | apply hw; simp [loopTemps]
                            · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                          · first | exact hH | apply hw; simp [loopTemps]
                          · first | exact hH | apply hw; simp [loopTemps]
                        · intro guard_s67_0
                          apply g_case
                          · exact b_lit
                          · exact hH
                        · intro guard_s67_1
                          apply g_case3
                          · apply b_cmp
                            · apply b_loc; rfl
                            · apply b_add
                              · apply b_mul_call
                                · apply b_args_cons
                                  · apply b_loc; rfl
                                  · apply b_args_cons
                                    · apply b_loc; rfl
                                    · exact b_args_nil
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                              · apply b_mul_call
                                · apply b_args_cons
                                  · apply b_loc; rfl
                                  · apply b_args_cons
                                    · apply b_loc; rfl
                                    · exact b_args_nil
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                              · first | exact hH | apply hw; simp [loopTemps]
                              · first | exact hH | apply hw; simp [loopTemps]
                            · first | exact hH | apply hw; simp [loopTemps]
                            · first | exact hH | apply hw; simp [loopTemps]
                          · intro guard_s77_0
                            apply g_case
                            · exact b_lit
                            · exact hH
                          · intro guard_s77_1
                            apply g_case3
                            · apply b_cmp
                              · apply b_mul_call
                                · apply b_args_cons
                                  · apply b_loc; rfl
                                  · apply b_args_cons
                                    · apply b_loc; rfl
                                    · exact b_args_nil
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                              · apply b_add
                                · apply b_loc; rfl
                                · apply b_loc; rfl
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                              · first | exact hH | apply hw; simp [loopTemps]
                              · first | exact hH | apply hw; simp [loopTemps]
                            · intro guard_s89_0
                              apply g_case3
                              · apply b_cmp
                                · apply b_add
                                  · apply b_loc; rfl
                                  · apply b_loc; rfl
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                · apply b_mul_call
                                  · apply b_args_cons
                                    · apply b_add
                                      · apply b_loc; rfl
                                      · exact b_lit
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · exact b_args_nil
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                              · intro guard_s97_0
                                apply g_let
                                · apply b_add
                                  · apply b_mul_call
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · apply b_args_cons
                                        · apply b_loc; rfl
                                        · exact b_args_nil
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                  · apply b_loc; rfl
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                · apply g_let
                                  · apply b_add
                                    · apply b_mul_call
                                      · apply b_args_cons
                                        · apply b_loc; rfl
                                        · apply b_args_cons
                                          · apply b_loc; rfl
                                          · exact b_args_nil
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                    · apply b_loc; rfl
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | exact hH | apply hw; simp [loopTemps]
                                  · apply g_let
                                    · apply b_sub
                                      · exact b_lit
                                      · apply b_loc; rfl
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                    · apply g_case3
                                      · apply b_cmp
                                        · apply b_add
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · apply b_loc; rfl
                                        · first | exact hH | apply hw; simp [loopTemps]
                                        · first | exact hH | apply hw; simp [loopTemps]
                                      · intro guard_s123_0
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s129_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s129_1
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s129_2
                                          apply g_call
                                          · apply b_args_cons
                                            · apply b_loc; rfl
                                            · apply b_args_cons
                                              · apply b_loc; rfl
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_add
                                                      · apply b_loc; rfl
                                                      · exact b_lit
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · apply b_args_cons
                                                            · apply b_loc; rfl
                                                            · apply b_args_cons
                                                              · apply b_loc; rfl
                                                              · apply b_args_cons
                                                                · apply b_loc; rfl
                                                                · apply b_args_cons
                                                                  · apply b_loc; rfl
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · apply b_args_cons
                                                                          · apply b_loc; rfl
                                                                          · exact b_args_nil
                                          · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                            exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                      · intro guard_s123_1
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · apply b_loc; rfl
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s156_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s156_1
                                          apply g_case3
                                          · apply b_cmp
                                            · apply b_loc; rfl
                                            · exact b_lit
                                            · first | exact hH | apply hw; simp [loopTemps]
                                            · first | exact hH | apply hw; simp [loopTemps]
                                          · intro guard_s162_0
                                            apply g_case
                                            · exact b_lit
                                            · exact hH
                                          · intro guard_s162_1
                                            apply g_case3
                                            · apply b_cmp
                                              · apply b_loc; rfl
                                              · apply b_add
                                                · apply b_loc; rfl
                                                · apply b_loc; rfl
                                                · first | exact hH | apply hw; simp [loopTemps]
                                                · first | exact hH | apply hw; simp [loopTemps]
                                              · first | exact hH | apply hw; simp [loopTemps]
                                              · first | exact hH | apply hw; simp [loopTemps]
                                            · intro guard_s168_0
                                              apply g_case
                                              · exact b_lit
                                              · exact hH
                                            · intro guard_s168_1
                                              apply g_call
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_loc; rfl
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · exact b_args_nil
                                              · obtain ⟨v,q,hq,hb⟩:=hfinish
                                                exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                            · intro guard_s168_2
                                              apply g_case
                                              · exact b_lit
                                              · exact hH
                                          · intro guard_s162_2
                                            apply g_case
                                            · exact b_lit
                                            · exact hH
                                        · intro guard_s156_2
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                      · intro guard_s123_2
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s189_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s189_1
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s189_2
                                          apply g_call
                                          · apply b_args_cons
                                            · apply b_loc; rfl
                                            · apply b_args_cons
                                              · apply b_loc; rfl
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_add
                                                      · apply b_loc; rfl
                                                      · exact b_lit
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · apply b_args_cons
                                                            · apply b_loc; rfl
                                                            · apply b_args_cons
                                                              · apply b_loc; rfl
                                                              · apply b_args_cons
                                                                · apply b_loc; rfl
                                                                · apply b_args_cons
                                                                  · apply b_loc; rfl
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · apply b_args_cons
                                                                          · apply b_loc; rfl
                                                                          · exact b_args_nil
                                          · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                            exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                              · intro guard_s97_1
                                apply g_case
                                · exact b_lit
                                · exact hH
                              · intro guard_s97_2
                                apply g_case
                                · exact b_lit
                                · exact hH
                            · intro guard_s89_1
                              apply g_case3
                              · apply b_cmp
                                · apply b_add
                                  · apply b_loc; rfl
                                  · apply b_loc; rfl
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                · apply b_mul_call
                                  · apply b_args_cons
                                    · apply b_add
                                      · apply b_loc; rfl
                                      · exact b_lit
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · exact b_args_nil
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                              · intro guard_s220_0
                                apply g_let
                                · apply b_add
                                  · apply b_mul_call
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · apply b_args_cons
                                        · apply b_loc; rfl
                                        · exact b_args_nil
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                  · apply b_loc; rfl
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                · apply g_let
                                  · apply b_add
                                    · apply b_mul_call
                                      · apply b_args_cons
                                        · apply b_loc; rfl
                                        · apply b_args_cons
                                          · apply b_loc; rfl
                                          · exact b_args_nil
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                    · apply b_loc; rfl
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | exact hH | apply hw; simp [loopTemps]
                                  · apply g_let
                                    · apply b_sub
                                      · exact b_lit
                                      · apply b_loc; rfl
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                    · apply g_case3
                                      · apply b_cmp
                                        · apply b_add
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · apply b_loc; rfl
                                        · first | exact hH | apply hw; simp [loopTemps]
                                        · first | exact hH | apply hw; simp [loopTemps]
                                      · intro guard_s246_0
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s252_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s252_1
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s252_2
                                          apply g_call
                                          · apply b_args_cons
                                            · apply b_loc; rfl
                                            · apply b_args_cons
                                              · apply b_loc; rfl
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_add
                                                      · apply b_loc; rfl
                                                      · exact b_lit
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · apply b_args_cons
                                                            · apply b_loc; rfl
                                                            · apply b_args_cons
                                                              · apply b_loc; rfl
                                                              · apply b_args_cons
                                                                · apply b_loc; rfl
                                                                · apply b_args_cons
                                                                  · apply b_loc; rfl
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · apply b_args_cons
                                                                          · apply b_loc; rfl
                                                                          · exact b_args_nil
                                          · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                            exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                      · intro guard_s246_1
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · apply b_loc; rfl
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s279_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s279_1
                                          apply g_case3
                                          · apply b_cmp
                                            · apply b_loc; rfl
                                            · exact b_lit
                                            · first | exact hH | apply hw; simp [loopTemps]
                                            · first | exact hH | apply hw; simp [loopTemps]
                                          · intro guard_s285_0
                                            apply g_case
                                            · exact b_lit
                                            · exact hH
                                          · intro guard_s285_1
                                            apply g_case3
                                            · apply b_cmp
                                              · apply b_loc; rfl
                                              · apply b_add
                                                · apply b_loc; rfl
                                                · apply b_loc; rfl
                                                · first | exact hH | apply hw; simp [loopTemps]
                                                · first | exact hH | apply hw; simp [loopTemps]
                                              · first | exact hH | apply hw; simp [loopTemps]
                                              · first | exact hH | apply hw; simp [loopTemps]
                                            · intro guard_s291_0
                                              apply g_case
                                              · exact b_lit
                                              · exact hH
                                            · intro guard_s291_1
                                              apply g_call
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_loc; rfl
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · exact b_args_nil
                                              · obtain ⟨v,q,hq,hb⟩:=hfinish
                                                exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                            · intro guard_s291_2
                                              apply g_case
                                              · exact b_lit
                                              · exact hH
                                          · intro guard_s285_2
                                            apply g_case
                                            · exact b_lit
                                            · exact hH
                                        · intro guard_s279_2
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                      · intro guard_s246_2
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s312_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s312_1
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s312_2
                                          apply g_call
                                          · apply b_args_cons
                                            · apply b_loc; rfl
                                            · apply b_args_cons
                                              · apply b_loc; rfl
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_add
                                                      · apply b_loc; rfl
                                                      · exact b_lit
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · apply b_args_cons
                                                            · apply b_loc; rfl
                                                            · apply b_args_cons
                                                              · apply b_loc; rfl
                                                              · apply b_args_cons
                                                                · apply b_loc; rfl
                                                                · apply b_args_cons
                                                                  · apply b_loc; rfl
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · apply b_args_cons
                                                                          · apply b_loc; rfl
                                                                          · exact b_args_nil
                                          · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                            exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                              · intro guard_s220_1
                                apply g_case
                                · exact b_lit
                                · exact hH
                              · intro guard_s220_2
                                apply g_case
                                · exact b_lit
                                · exact hH
                            · intro guard_s89_2
                              apply g_case
                              · exact b_lit
                              · exact hH
                          · intro guard_s77_2
                            apply g_case
                            · exact b_lit
                            · exact hH
                        · intro guard_s67_2
                          apply g_case
                          · exact b_lit
                          · exact hH
                  · intro guard_s47_1
                    apply g_case3
                    · apply b_cmp
                      · apply b_loc; rfl
                      · exact b_lit
                      · first | exact hH | apply hw; simp [loopTemps]
                      · first | exact hH | apply hw; simp [loopTemps]
                    · intro guard_s349_0
                      apply g_case
                      · exact b_lit
                      · exact hH
                    · intro guard_s349_1
                      apply g_case
                      · exact b_lit
                      · exact hH
                    · intro guard_s349_2
                      apply g_case3
                      · apply b_cmp
                        · apply b_loc; rfl
                        · exact b_lit
                        · first | exact hH | apply hw; simp [loopTemps]
                        · first | exact hH | apply hw; simp [loopTemps]
                      · intro guard_s357_0
                        apply g_case
                        · exact b_lit
                        · exact hH
                      · intro guard_s357_1
                        apply g_case
                        · exact b_lit
                        · exact hH
                      · intro guard_s357_2
                        apply g_case3
                        · apply b_cmp
                          · apply b_add
                            · apply b_loc; rfl
                            · apply b_loc; rfl
                            · first | exact hH | apply hw; simp [loopTemps]
                            · first | exact hH | apply hw; simp [loopTemps]
                          · apply b_mul_call
                            · apply b_args_cons
                              · apply b_loc; rfl
                              · apply b_args_cons
                                · apply b_loc; rfl
                                · exact b_args_nil
                            · first | exact hH | apply hw; simp [loopTemps]
                            · first | exact hH | apply hw; simp [loopTemps]
                            · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                          · first | exact hH | apply hw; simp [loopTemps]
                          · first | exact hH | apply hw; simp [loopTemps]
                        · intro guard_s365_0
                          apply g_case
                          · exact b_lit
                          · exact hH
                        · intro guard_s365_1
                          apply g_case3
                          · apply b_cmp
                            · apply b_loc; rfl
                            · apply b_add
                              · apply b_mul_call
                                · apply b_args_cons
                                  · apply b_loc; rfl
                                  · apply b_args_cons
                                    · apply b_loc; rfl
                                    · exact b_args_nil
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                              · apply b_mul_call
                                · apply b_args_cons
                                  · apply b_loc; rfl
                                  · apply b_args_cons
                                    · apply b_loc; rfl
                                    · exact b_args_nil
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                              · first | exact hH | apply hw; simp [loopTemps]
                              · first | exact hH | apply hw; simp [loopTemps]
                            · first | exact hH | apply hw; simp [loopTemps]
                            · first | exact hH | apply hw; simp [loopTemps]
                          · intro guard_s375_0
                            apply g_case
                            · exact b_lit
                            · exact hH
                          · intro guard_s375_1
                            apply g_case3
                            · apply b_cmp
                              · apply b_mul_call
                                · apply b_args_cons
                                  · apply b_loc; rfl
                                  · apply b_args_cons
                                    · apply b_loc; rfl
                                    · exact b_args_nil
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                              · apply b_add
                                · apply b_loc; rfl
                                · apply b_loc; rfl
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                              · first | exact hH | apply hw; simp [loopTemps]
                              · first | exact hH | apply hw; simp [loopTemps]
                            · intro guard_s387_0
                              apply g_case3
                              · apply b_cmp
                                · apply b_add
                                  · apply b_loc; rfl
                                  · apply b_loc; rfl
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                · apply b_mul_call
                                  · apply b_args_cons
                                    · apply b_add
                                      · apply b_loc; rfl
                                      · exact b_lit
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · exact b_args_nil
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                              · intro guard_s395_0
                                apply g_let
                                · apply b_add
                                  · apply b_mul_call
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · apply b_args_cons
                                        · apply b_loc; rfl
                                        · exact b_args_nil
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                  · apply b_loc; rfl
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                · apply g_let
                                  · apply b_add
                                    · apply b_mul_call
                                      · apply b_args_cons
                                        · apply b_loc; rfl
                                        · apply b_args_cons
                                          · apply b_loc; rfl
                                          · exact b_args_nil
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                    · apply b_loc; rfl
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | exact hH | apply hw; simp [loopTemps]
                                  · apply g_let
                                    · apply b_sub
                                      · exact b_lit
                                      · apply b_loc; rfl
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                    · apply g_case3
                                      · apply b_cmp
                                        · apply b_add
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · apply b_loc; rfl
                                        · first | exact hH | apply hw; simp [loopTemps]
                                        · first | exact hH | apply hw; simp [loopTemps]
                                      · intro guard_s421_0
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s427_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s427_1
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s427_2
                                          apply g_call
                                          · apply b_args_cons
                                            · apply b_loc; rfl
                                            · apply b_args_cons
                                              · apply b_loc; rfl
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_add
                                                      · apply b_loc; rfl
                                                      · exact b_lit
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · apply b_args_cons
                                                            · apply b_loc; rfl
                                                            · apply b_args_cons
                                                              · apply b_loc; rfl
                                                              · apply b_args_cons
                                                                · apply b_loc; rfl
                                                                · apply b_args_cons
                                                                  · apply b_loc; rfl
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · apply b_args_cons
                                                                          · apply b_loc; rfl
                                                                          · exact b_args_nil
                                          · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                            exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                      · intro guard_s421_1
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · apply b_loc; rfl
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s454_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s454_1
                                          apply g_case3
                                          · apply b_cmp
                                            · apply b_loc; rfl
                                            · exact b_lit
                                            · first | exact hH | apply hw; simp [loopTemps]
                                            · first | exact hH | apply hw; simp [loopTemps]
                                          · intro guard_s460_0
                                            apply g_case
                                            · exact b_lit
                                            · exact hH
                                          · intro guard_s460_1
                                            apply g_case3
                                            · apply b_cmp
                                              · apply b_loc; rfl
                                              · apply b_add
                                                · apply b_loc; rfl
                                                · apply b_loc; rfl
                                                · first | exact hH | apply hw; simp [loopTemps]
                                                · first | exact hH | apply hw; simp [loopTemps]
                                              · first | exact hH | apply hw; simp [loopTemps]
                                              · first | exact hH | apply hw; simp [loopTemps]
                                            · intro guard_s466_0
                                              apply g_case
                                              · exact b_lit
                                              · exact hH
                                            · intro guard_s466_1
                                              apply g_call
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_loc; rfl
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · exact b_args_nil
                                              · obtain ⟨v,q,hq,hb⟩:=hfinish
                                                exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                            · intro guard_s466_2
                                              apply g_case
                                              · exact b_lit
                                              · exact hH
                                          · intro guard_s460_2
                                            apply g_case
                                            · exact b_lit
                                            · exact hH
                                        · intro guard_s454_2
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                      · intro guard_s421_2
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s487_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s487_1
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s487_2
                                          apply g_call
                                          · apply b_args_cons
                                            · apply b_loc; rfl
                                            · apply b_args_cons
                                              · apply b_loc; rfl
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_add
                                                      · apply b_loc; rfl
                                                      · exact b_lit
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · apply b_args_cons
                                                            · apply b_loc; rfl
                                                            · apply b_args_cons
                                                              · apply b_loc; rfl
                                                              · apply b_args_cons
                                                                · apply b_loc; rfl
                                                                · apply b_args_cons
                                                                  · apply b_loc; rfl
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · apply b_args_cons
                                                                          · apply b_loc; rfl
                                                                          · exact b_args_nil
                                          · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                            exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                              · intro guard_s395_1
                                apply g_case
                                · exact b_lit
                                · exact hH
                              · intro guard_s395_2
                                apply g_case
                                · exact b_lit
                                · exact hH
                            · intro guard_s387_1
                              apply g_case3
                              · apply b_cmp
                                · apply b_add
                                  · apply b_loc; rfl
                                  · apply b_loc; rfl
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                · apply b_mul_call
                                  · apply b_args_cons
                                    · apply b_add
                                      · apply b_loc; rfl
                                      · exact b_lit
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · exact b_args_nil
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                · first | exact hH | apply hw; simp [loopTemps]
                                · first | exact hH | apply hw; simp [loopTemps]
                              · intro guard_s518_0
                                apply g_let
                                · apply b_add
                                  · apply b_mul_call
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · apply b_args_cons
                                        · apply b_loc; rfl
                                        · exact b_args_nil
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                  · apply b_loc; rfl
                                  · first | exact hH | apply hw; simp [loopTemps]
                                  · first | exact hH | apply hw; simp [loopTemps]
                                · apply g_let
                                  · apply b_add
                                    · apply b_mul_call
                                      · apply b_args_cons
                                        · apply b_loc; rfl
                                        · apply b_args_cons
                                          · apply b_loc; rfl
                                          · exact b_args_nil
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | (apply Nat.le_trans (Nat.min_le_left _ _); apply hs; simp; done) | (apply Nat.le_trans (Nat.min_le_right _ _); apply hs; simp; done)
                                    · apply b_loc; rfl
                                    · first | exact hH | apply hw; simp [loopTemps]
                                    · first | exact hH | apply hw; simp [loopTemps]
                                  · apply g_let
                                    · apply b_sub
                                      · exact b_lit
                                      · apply b_loc; rfl
                                      · first | exact hH | apply hw; simp [loopTemps]
                                      · first | exact hH | apply hw; simp [loopTemps]
                                    · apply g_case3
                                      · apply b_cmp
                                        · apply b_add
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · apply b_loc; rfl
                                        · first | exact hH | apply hw; simp [loopTemps]
                                        · first | exact hH | apply hw; simp [loopTemps]
                                      · intro guard_s544_0
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s550_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s550_1
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s550_2
                                          apply g_call
                                          · apply b_args_cons
                                            · apply b_loc; rfl
                                            · apply b_args_cons
                                              · apply b_loc; rfl
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_add
                                                      · apply b_loc; rfl
                                                      · exact b_lit
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · apply b_args_cons
                                                            · apply b_loc; rfl
                                                            · apply b_args_cons
                                                              · apply b_loc; rfl
                                                              · apply b_args_cons
                                                                · apply b_loc; rfl
                                                                · apply b_args_cons
                                                                  · apply b_loc; rfl
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · apply b_args_cons
                                                                          · apply b_loc; rfl
                                                                          · exact b_args_nil
                                          · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                            exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                      · intro guard_s544_1
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · apply b_loc; rfl
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s577_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s577_1
                                          apply g_case3
                                          · apply b_cmp
                                            · apply b_loc; rfl
                                            · exact b_lit
                                            · first | exact hH | apply hw; simp [loopTemps]
                                            · first | exact hH | apply hw; simp [loopTemps]
                                          · intro guard_s583_0
                                            apply g_case
                                            · exact b_lit
                                            · exact hH
                                          · intro guard_s583_1
                                            apply g_case3
                                            · apply b_cmp
                                              · apply b_loc; rfl
                                              · apply b_add
                                                · apply b_loc; rfl
                                                · apply b_loc; rfl
                                                · first | exact hH | apply hw; simp [loopTemps]
                                                · first | exact hH | apply hw; simp [loopTemps]
                                              · first | exact hH | apply hw; simp [loopTemps]
                                              · first | exact hH | apply hw; simp [loopTemps]
                                            · intro guard_s589_0
                                              apply g_case
                                              · exact b_lit
                                              · exact hH
                                            · intro guard_s589_1
                                              apply g_call
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_loc; rfl
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · exact b_args_nil
                                              · obtain ⟨v,q,hq,hb⟩:=hfinish
                                                exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                            · intro guard_s589_2
                                              apply g_case
                                              · exact b_lit
                                              · exact hH
                                          · intro guard_s583_2
                                            apply g_case
                                            · exact b_lit
                                            · exact hH
                                        · intro guard_s577_2
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                      · intro guard_s544_2
                                        apply g_case3
                                        · apply b_cmp
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [loopTemps]
                                          · first | exact hH | apply hw; simp [loopTemps]
                                        · intro guard_s610_0
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s610_1
                                          apply g_case
                                          · exact b_lit
                                          · exact hH
                                        · intro guard_s610_2
                                          apply g_call
                                          · apply b_args_cons
                                            · apply b_loc; rfl
                                            · apply b_args_cons
                                              · apply b_loc; rfl
                                              · apply b_args_cons
                                                · apply b_loc; rfl
                                                · apply b_args_cons
                                                  · apply b_loc; rfl
                                                  · apply b_args_cons
                                                    · apply b_add
                                                      · apply b_loc; rfl
                                                      · exact b_lit
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                      · first | exact hH | apply hw; simp [loopTemps]
                                                    · apply b_args_cons
                                                      · apply b_loc; rfl
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · apply b_loc; rfl
                                                          · apply b_args_cons
                                                            · apply b_loc; rfl
                                                            · apply b_args_cons
                                                              · apply b_loc; rfl
                                                              · apply b_args_cons
                                                                · apply b_loc; rfl
                                                                · apply b_args_cons
                                                                  · apply b_loc; rfl
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · apply b_args_cons
                                                                          · apply b_loc; rfl
                                                                          · exact b_args_nil
                                          · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                            exact ⟨v,q,by simpa [LoomE4.ShelfPell.loopArgs,hlen] using hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                              · intro guard_s518_1
                                apply g_case
                                · exact b_lit
                                · exact hH
                              · intro guard_s518_2
                                apply g_case
                                · exact b_lit
                                · exact hH
                            · intro guard_s387_2
                              apply g_case
                              · exact b_lit
                              · exact hH
                          · intro guard_s375_2
                            apply g_case
                            · exact b_lit
                            · exact hH
                        · intro guard_s365_2
                          apply g_case
                          · exact b_lit
                          · exact hH
                  · intro guard_s47_2
                    apply g_case
                    · exact b_lit
                    · exact hH
                · intro guard_s40_2
                  apply g_case
                  · exact b_lit
                  · exact hH
              · intro guard_s33_2
                apply g_case
                · exact b_lit
                · exact hH
            · intro guard_s26_2
              apply g_case
              · exact b_lit
              · exact hH
    · intro guard_s4_2
      apply g_case
      · exact b_lit
      · exact hH
end LoomE4.PellLoop
