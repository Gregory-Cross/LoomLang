import Shelf4.Pell.Cap.LoopHelpers
import Shelf4.Pell.Input
namespace LoomE4.MainRoute
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
open PellGrant LoomE4.PellBody LoomE4.PellShape LoomE4.PellRoute LoomE4.PellHelpers LoomE4.Budget LoomE4.LoopHelpers
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000

theorem b_eq6_call {H K k env n s es p}
 (ha:ACert H K (calls 4) (close prog 100 (k+2)) env n es [orderOf 6 6] p):
 Cert H K (calls 4) (close prog 100 (k+2)) env (n+1) (.call s 7 es) (.nat 1) (p+callQuote.price+literalQuote.price):=by
 exact b_call ha (eqtag_exact (k+1) 1 (by decide)) (route_bound (eqtag_route H 3))
def mainTemps (d x y mode a0 L:Nat):List Nat:=[0,1,2,3,4,5,6,d,x,y,mode,a0,L,a0*a0,a0+1,(a0+1)*(a0+1)]
theorem main_body {H:Size}{d x y mode a0 k:Nat}{per:List Value}{K:Pair}
 (hH:1≤H.wide)(hs:bits (a0+1)≤H.small)(hw:∀ v∈mainTemps d x y mode a0 per.length,bits v≤H)
 (hnext:0<per.length→∃v p,close prog 100 (k+2) 4 (LoomE4.ShelfPell.loopArgs d a0 per 0 0 1 a0 0 1 1 0 0 mode x y)=some (v,p)∧p≤K):
 Good H K (calls 4) (close prog 100 (k+2)) [.tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per]] 100 PellGenerated.body_main:=by
  unfold PellGenerated.body_main
  apply g_case3
  · apply b_cmp
    · apply b_eq6_call
      · apply b_args_cons
        · apply b_cmp
          · apply b_len (vs := [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per])
            · apply b_loc; rfl
            · first | exact hH | apply hw; simp [mainTemps]
          · exact b_lit
          · first | exact hH | apply hw; simp [mainTemps]
          · first | exact hH | apply hw; simp [mainTemps]
        · exact b_args_nil
    · exact b_lit
    · first | exact hH | apply hw; simp [mainTemps]
    · first | exact hH | apply hw; simp [mainTemps]
  · intro guard_s0_0
    apply g_case
    · exact b_lit
    · exact hH
  · intro guard_s0_1
    apply g_let
    · apply b_get
      · apply b_loc; rfl
      · exact b_lit
      · rfl
      · first | exact hH | apply hw; simp [mainTemps]
    · apply g_let
      · apply b_get
        · apply b_loc; rfl
        · exact b_lit
        · rfl
        · first | exact hH | apply hw; simp [mainTemps]
      · apply g_let
        · apply b_get
          · apply b_loc; rfl
          · exact b_lit
          · rfl
          · first | exact hH | apply hw; simp [mainTemps]
        · apply g_let
          · apply b_get
            · apply b_loc; rfl
            · exact b_lit
            · rfl
            · first | exact hH | apply hw; simp [mainTemps]
          · apply g_let
            · apply b_get
              · apply b_loc; rfl
              · exact b_lit
              · rfl
              · first | exact hH | apply hw; simp [mainTemps]
            · apply g_let
              · apply b_get
                · apply b_loc; rfl
                · exact b_lit
                · rfl
                · first | exact hH | apply hw; simp [mainTemps]
              · apply g_case3
                · apply b_cmp
                  · apply b_nat_call
                    · apply b_args_cons
                      · apply b_loc; rfl
                      · exact b_args_nil
                    · first | exact hH | apply hw; simp [mainTemps]
                    · exact hH
                  · exact b_lit
                  · first | exact hH | apply hw; simp [mainTemps]
                  · first | exact hH | apply hw; simp [mainTemps]
                · intro guard_s34_0
                  apply g_case
                  · exact b_lit
                  · exact hH
                · intro guard_s34_1
                  apply g_case3
                  · apply b_cmp
                    · apply b_nat_call
                      · apply b_args_cons
                        · apply b_loc; rfl
                        · exact b_args_nil
                      · first | exact hH | apply hw; simp [mainTemps]
                      · exact hH
                    · exact b_lit
                    · first | exact hH | apply hw; simp [mainTemps]
                    · first | exact hH | apply hw; simp [mainTemps]
                  · intro guard_s41_0
                    apply g_case
                    · exact b_lit
                    · exact hH
                  · intro guard_s41_1
                    apply g_case3
                    · apply b_cmp
                      · apply b_nat_call
                        · apply b_args_cons
                          · apply b_loc; rfl
                          · exact b_args_nil
                        · first | exact hH | apply hw; simp [mainTemps]
                        · exact hH
                      · exact b_lit
                      · first | exact hH | apply hw; simp [mainTemps]
                      · first | exact hH | apply hw; simp [mainTemps]
                    · intro guard_s48_0
                      apply g_case
                      · exact b_lit
                      · exact hH
                    · intro guard_s48_1
                      apply g_case3
                      · apply b_cmp
                        · apply b_nat_call
                          · apply b_args_cons
                            · apply b_loc; rfl
                            · exact b_args_nil
                          · first | exact hH | apply hw; simp [mainTemps]
                          · exact hH
                        · exact b_lit
                        · first | exact hH | apply hw; simp [mainTemps]
                        · first | exact hH | apply hw; simp [mainTemps]
                      · intro guard_s55_0
                        apply g_case
                        · exact b_lit
                        · exact hH
                      · intro guard_s55_1
                        apply g_case3
                        · apply b_cmp
                          · apply b_nat_call
                            · apply b_args_cons
                              · apply b_loc; rfl
                              · exact b_args_nil
                            · first | exact hH | apply hw; simp [mainTemps]
                            · exact hH
                          · exact b_lit
                          · first | exact hH | apply hw; simp [mainTemps]
                          · first | exact hH | apply hw; simp [mainTemps]
                        · intro guard_s62_0
                          apply g_case
                          · exact b_lit
                          · exact hH
                        · intro guard_s62_1
                          apply g_case3
                          · apply b_cmp
                            · apply b_loc; rfl
                            · exact b_lit
                            · first | exact hH | apply hw; simp [mainTemps]
                            · first | exact hH | apply hw; simp [mainTemps]
                          · intro guard_s69_0
                            apply g_case3
                            · apply b_cmp
                              · apply b_loc; rfl
                              · exact b_lit
                              · first | exact hH | apply hw; simp [mainTemps]
                              · first | exact hH | apply hw; simp [mainTemps]
                            · intro guard_s73_0
                              apply g_case
                              · exact b_lit
                              · exact hH
                            · intro guard_s73_1
                              apply g_case
                              · exact b_lit
                              · exact hH
                            · intro guard_s73_2
                              apply g_case3
                              · apply b_cmp
                                · apply b_mul_call
                                  · apply b_args_cons
                                    · apply b_loc; rfl
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · exact b_args_nil
                                  · first | exact hH | apply hw; simp [mainTemps]
                                  · first | exact hH | apply hw; simp [mainTemps]
                                  · exact Nat.le_trans (Nat.min_le_left _ _) (by first | exact hs | exact Nat.le_trans (bits_mono (Nat.le_succ _)) hs)
                                · apply b_loc; rfl
                                · first | exact hH | apply hw; simp [mainTemps]
                                · first | exact hH | apply hw; simp [mainTemps]
                              · intro guard_s81_0
                                apply g_case3
                                · apply b_cmp
                                  · apply b_loc; rfl
                                  · apply b_mul_call
                                    · apply b_args_cons
                                      · apply b_add
                                        · apply b_loc; rfl
                                        · exact b_lit
                                        · first | exact hH | apply hw; simp [mainTemps]
                                        · first | exact hH | apply hw; simp [mainTemps]
                                      · apply b_args_cons
                                        · apply b_add
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [mainTemps]
                                          · first | exact hH | apply hw; simp [mainTemps]
                                        · exact b_args_nil
                                    · first | exact hH | apply hw; simp [mainTemps]
                                    · first | exact hH | apply hw; simp [mainTemps]
                                    · exact Nat.le_trans (Nat.min_le_left _ _) (by first | exact hs | exact Nat.le_trans (bits_mono (Nat.le_succ _)) hs)
                                  · first | exact hH | apply hw; simp [mainTemps]
                                  · first | exact hH | apply hw; simp [mainTemps]
                                · intro guard_s87_0
                                  apply g_let
                                  · apply b_len
                                    · apply b_loc; rfl
                                    · first | exact hH | apply hw; simp [mainTemps]
                                  · apply g_case3
                                    · apply b_cmp
                                      · apply b_nat_call
                                        · apply b_args_cons
                                          · apply b_loc; rfl
                                          · exact b_args_nil
                                        · first | exact hH | apply hw; simp [mainTemps]
                                        · exact hH
                                      · exact b_lit
                                      · first | exact hH | apply hw; simp [mainTemps]
                                      · first | exact hH | apply hw; simp [mainTemps]
                                    · intro guard_s100_0
                                      apply g_case
                                      · exact b_lit
                                      · exact hH
                                    · intro guard_s100_1
                                      apply g_case3
                                      · apply b_cmp
                                        · apply b_loc; rfl
                                        · exact b_lit
                                        · first | exact hH | apply hw; simp [mainTemps]
                                        · first | exact hH | apply hw; simp [mainTemps]
                                      · intro guard_s107_0
                                        apply g_case
                                        · exact b_lit
                                        · exact hH
                                      · intro guard_s107_1
                                        apply g_case
                                        · exact b_lit
                                        · exact hH
                                      · intro guard_s107_2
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
                                                  · exact b_lit
                                                  · apply b_args_cons
                                                    · exact b_lit
                                                    · apply b_args_cons
                                                      · exact b_lit
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · exact b_lit
                                                          · apply b_args_cons
                                                            · exact b_lit
                                                            · apply b_args_cons
                                                              · exact b_lit
                                                              · apply b_args_cons
                                                                · exact b_lit
                                                                · apply b_args_cons
                                                                  · exact b_lit
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · exact b_args_nil
                                        · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                          exact ⟨v,q,hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                    · intro guard_s100_2
                                      apply g_case
                                      · exact b_lit
                                      · exact hH
                                · intro guard_s87_1
                                  apply g_case
                                  · exact b_lit
                                  · exact hH
                                · intro guard_s87_2
                                  apply g_case
                                  · exact b_lit
                                  · exact hH
                              · intro guard_s81_1
                                apply g_case
                                · exact b_lit
                                · exact hH
                              · intro guard_s81_2
                                apply g_case
                                · exact b_lit
                                · exact hH
                          · intro guard_s69_1
                            apply g_case3
                            · apply b_cmp
                              · apply b_loc; rfl
                              · exact b_lit
                              · first | exact hH | apply hw; simp [mainTemps]
                              · first | exact hH | apply hw; simp [mainTemps]
                            · intro guard_s142_0
                              apply g_case
                              · exact b_lit
                              · exact hH
                            · intro guard_s142_1
                              apply g_case
                              · exact b_lit
                              · exact hH
                            · intro guard_s142_2
                              apply g_case3
                              · apply b_cmp
                                · apply b_mul_call
                                  · apply b_args_cons
                                    · apply b_loc; rfl
                                    · apply b_args_cons
                                      · apply b_loc; rfl
                                      · exact b_args_nil
                                  · first | exact hH | apply hw; simp [mainTemps]
                                  · first | exact hH | apply hw; simp [mainTemps]
                                  · exact Nat.le_trans (Nat.min_le_left _ _) (by first | exact hs | exact Nat.le_trans (bits_mono (Nat.le_succ _)) hs)
                                · apply b_loc; rfl
                                · first | exact hH | apply hw; simp [mainTemps]
                                · first | exact hH | apply hw; simp [mainTemps]
                              · intro guard_s150_0
                                apply g_case3
                                · apply b_cmp
                                  · apply b_loc; rfl
                                  · apply b_mul_call
                                    · apply b_args_cons
                                      · apply b_add
                                        · apply b_loc; rfl
                                        · exact b_lit
                                        · first | exact hH | apply hw; simp [mainTemps]
                                        · first | exact hH | apply hw; simp [mainTemps]
                                      · apply b_args_cons
                                        · apply b_add
                                          · apply b_loc; rfl
                                          · exact b_lit
                                          · first | exact hH | apply hw; simp [mainTemps]
                                          · first | exact hH | apply hw; simp [mainTemps]
                                        · exact b_args_nil
                                    · first | exact hH | apply hw; simp [mainTemps]
                                    · first | exact hH | apply hw; simp [mainTemps]
                                    · exact Nat.le_trans (Nat.min_le_left _ _) (by first | exact hs | exact Nat.le_trans (bits_mono (Nat.le_succ _)) hs)
                                  · first | exact hH | apply hw; simp [mainTemps]
                                  · first | exact hH | apply hw; simp [mainTemps]
                                · intro guard_s156_0
                                  apply g_let
                                  · apply b_len
                                    · apply b_loc; rfl
                                    · first | exact hH | apply hw; simp [mainTemps]
                                  · apply g_case3
                                    · apply b_cmp
                                      · apply b_nat_call
                                        · apply b_args_cons
                                          · apply b_loc; rfl
                                          · exact b_args_nil
                                        · first | exact hH | apply hw; simp [mainTemps]
                                        · exact hH
                                      · exact b_lit
                                      · first | exact hH | apply hw; simp [mainTemps]
                                      · first | exact hH | apply hw; simp [mainTemps]
                                    · intro guard_s169_0
                                      apply g_case
                                      · exact b_lit
                                      · exact hH
                                    · intro guard_s169_1
                                      apply g_case3
                                      · apply b_cmp
                                        · apply b_loc; rfl
                                        · exact b_lit
                                        · first | exact hH | apply hw; simp [mainTemps]
                                        · first | exact hH | apply hw; simp [mainTemps]
                                      · intro guard_s176_0
                                        apply g_case
                                        · exact b_lit
                                        · exact hH
                                      · intro guard_s176_1
                                        apply g_case
                                        · exact b_lit
                                        · exact hH
                                      · intro guard_s176_2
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
                                                  · exact b_lit
                                                  · apply b_args_cons
                                                    · exact b_lit
                                                    · apply b_args_cons
                                                      · exact b_lit
                                                      · apply b_args_cons
                                                        · apply b_loc; rfl
                                                        · apply b_args_cons
                                                          · exact b_lit
                                                          · apply b_args_cons
                                                            · exact b_lit
                                                            · apply b_args_cons
                                                              · exact b_lit
                                                              · apply b_args_cons
                                                                · exact b_lit
                                                                · apply b_args_cons
                                                                  · exact b_lit
                                                                  · apply b_args_cons
                                                                    · apply b_loc; rfl
                                                                    · apply b_args_cons
                                                                      · apply b_loc; rfl
                                                                      · apply b_args_cons
                                                                        · apply b_loc; rfl
                                                                        · exact b_args_nil
                                        · obtain ⟨v,q,hq,hb⟩:=hnext (by omega)
                                          exact ⟨v,q,hq,by change q≤budget H K (.event 7);rw [budget_transfer];exact hb⟩
                                    · intro guard_s169_2
                                      apply g_case
                                      · exact b_lit
                                      · exact hH
                                · intro guard_s156_1
                                  apply g_case
                                  · exact b_lit
                                  · exact hH
                                · intro guard_s156_2
                                  apply g_case
                                  · exact b_lit
                                  · exact hH
                              · intro guard_s150_1
                                apply g_case
                                · exact b_lit
                                · exact hH
                              · intro guard_s150_2
                                apply g_case
                                · exact b_lit
                                · exact hH
                          · intro guard_s69_2
                            apply g_case
                            · exact b_lit
                            · exact hH
                        · intro guard_s62_2
                          apply g_case
                          · exact b_lit
                          · exact hH
                      · intro guard_s55_2
                        apply g_case
                        · exact b_lit
                        · exact hH
                    · intro guard_s48_2
                      apply g_case
                      · exact b_lit
                      · exact hH
                  · intro guard_s41_2
                    apply g_case
                    · exact b_lit
                    · exact hH
                · intro guard_s34_2
                  apply g_case
                  · exact b_lit
                  · exact hH
  · intro guard_s0_2
    apply g_case
    · exact b_lit
    · exact hH
end LoomE4.MainRoute
