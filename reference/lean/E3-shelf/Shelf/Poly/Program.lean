import Shelf.Poly.ProgramBodies1
import Shelf.Poly.ProgramBodies2
/-
Program 12 of the shelf: the list of its definitions, and the equation that each of them satisfies. Written by a script; `checks/Audit.lean` compares
the program with the shelf's file.
-/
open LoomE3
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
namespace LoomE3.Poly12.Generated

def program : Program := ⟨[⟨"zrow", 2⟩, ⟨"claim", 3⟩, ⟨"answer", 3⟩], [«definition_size», «definition_mixed», «definition_add», «definition_cmp», «definition_ladder», «definition_nmul», «definition_mulmix», «definition_mul», «definition_q_nat_eq», «definition_q_isnat», «definition_q_rem», «definition_main», «definition_f_valid», «definition_f_len», «definition_f_top», «definition_f_monic», «definition_f_cons», «definition_f_add», «definition_f_scale», «definition_f_mul», «definition_f_eq», «definition_f_shift», «definition_f_prime», «definition_f_remint», «definition_f_eisenlower», «definition_f_eisen», «definition_f_res», «definition_f_nlist_eq», «definition_f_resvalid», «definition_f_natpoly», «definition_f_zeros», «definition_f_nz», «definition_f_addmod», «definition_f_submod», «definition_f_mmul», «definition_f_step», «definition_f_fieldrem», «definition_f_enum», «definition_f_digits», «definition_f_irdegrees», «definition_f_irred», «definition_f_factorsok», «definition_f_factorprod», «definition_f_rowok», «definition_f_rowsok», «definition_f_subset», «definition_f_allallow», «definition_f_exclude», «definition_f_mod», «definition_f_claim», «definition_f_bridge», «definition_q_order_eq», «definition_q_isint»], 11⟩

theorem «size_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_size») :=
  value_plain (d := «definition_size») rfl rfl

theorem «mixed_value» (vs : List Value) : program.value 1 vs = (ev program.value vs «body_mixed») :=
  value_plain (d := «definition_mixed») rfl rfl

theorem «add_value» (vs : List Value) : program.value 2 vs = (ev program.value vs «body_add») :=
  value_plain (d := «definition_add») rfl rfl

theorem «cmp_value» (vs : List Value) : program.value 3 vs = (ev program.value vs «body_cmp») :=
  value_plain (d := «definition_cmp») rfl rfl

theorem «ladder_value» (vs : List Value) : program.value 4 vs = (ev program.value vs «body_ladder») :=
  value_plain (d := «definition_ladder») rfl rfl

theorem «nmul_value» (vs : List Value) : program.value 5 vs = (ev program.value vs «body_nmul») :=
  value_plain (d := «definition_nmul») rfl rfl

theorem «mulmix_value» (vs : List Value) : program.value 6 vs = (ev program.value vs «body_mulmix») :=
  value_plain (d := «definition_mulmix») rfl rfl

theorem «mul_value» (vs : List Value) : program.value 7 vs = (ev program.value vs «body_mul») :=
  value_plain (d := «definition_mul») rfl rfl

theorem «q_nat_eq_value» (vs : List Value) : program.value 8 vs = (ev program.value vs «body_q_nat_eq») :=
  value_plain (d := «definition_q_nat_eq») rfl rfl

theorem «q_isnat_value» (vs : List Value) : program.value 9 vs = (ev program.value vs «body_q_isnat») :=
  value_plain (d := «definition_q_isnat») rfl rfl

theorem «q_rem_value» (vs : List Value) : program.value 10 vs = (ev program.value vs «body_q_rem») :=
  value_plain (d := «definition_q_rem») rfl rfl

theorem «main_value» (vs : List Value) : program.value 11 vs = (ev program.value vs «body_main») :=
  value_plain (d := «definition_main») rfl rfl

theorem «f_valid_value» (vs : List Value) : program.value 12 vs = (ev program.value vs «body_f_valid») :=
  value_plain (d := «definition_f_valid») rfl rfl

theorem «f_len_value» (vs : List Value) : program.value 13 vs = (ev program.value vs «body_f_len») :=
  value_plain (d := «definition_f_len») rfl rfl

theorem «f_top_value» (vs : List Value) : program.value 14 vs = (ev program.value vs «body_f_top») :=
  value_plain (d := «definition_f_top») rfl rfl

theorem «f_monic_value» (vs : List Value) : program.value 15 vs = (ev program.value vs «body_f_monic») :=
  value_plain (d := «definition_f_monic») rfl rfl

theorem «f_cons_value» (vs : List Value) : program.value 16 vs = (ev program.value vs «body_f_cons») :=
  value_plain (d := «definition_f_cons») rfl rfl

theorem «f_add_value» (vs : List Value) : program.value 17 vs = (ev program.value vs «body_f_add») :=
  value_plain (d := «definition_f_add») rfl rfl

theorem «f_scale_value» (vs : List Value) : program.value 18 vs = (ev program.value vs «body_f_scale») :=
  value_plain (d := «definition_f_scale») rfl rfl

theorem «f_mul_value» (vs : List Value) : program.value 19 vs = (ev program.value vs «body_f_mul») :=
  value_plain (d := «definition_f_mul») rfl rfl

theorem «f_shift_value» (vs : List Value) : program.value 21 vs = (ev program.value vs «body_f_shift») :=
  value_plain (d := «definition_f_shift») rfl rfl

theorem «f_prime_value» (vs : List Value) : program.value 22 vs = (ev program.value vs «body_f_prime») :=
  value_plain (d := «definition_f_prime») rfl rfl

theorem «f_remint_value» (vs : List Value) : program.value 23 vs = (ev program.value vs «body_f_remint») :=
  value_plain (d := «definition_f_remint») rfl rfl

theorem «f_eisenlower_value» (vs : List Value) : program.value 24 vs = (ev program.value vs «body_f_eisenlower») :=
  value_plain (d := «definition_f_eisenlower») rfl rfl

theorem «f_eisen_value» (vs : List Value) : program.value 25 vs = (ev program.value vs «body_f_eisen») :=
  value_plain (d := «definition_f_eisen») rfl rfl

theorem «f_res_value» (vs : List Value) : program.value 26 vs = (ev program.value vs «body_f_res») :=
  value_plain (d := «definition_f_res») rfl rfl

theorem «f_nlist_eq_value» (vs : List Value) : program.value 27 vs = (ev program.value vs «body_f_nlist_eq») :=
  value_plain (d := «definition_f_nlist_eq») rfl rfl

theorem «f_resvalid_value» (vs : List Value) : program.value 28 vs = (ev program.value vs «body_f_resvalid») :=
  value_plain (d := «definition_f_resvalid») rfl rfl

theorem «f_natpoly_value» (vs : List Value) : program.value 29 vs = (ev program.value vs «body_f_natpoly») :=
  value_plain (d := «definition_f_natpoly») rfl rfl

theorem «f_zeros_value» (vs : List Value) : program.value 30 vs = (ev program.value vs «body_f_zeros») :=
  value_plain (d := «definition_f_zeros») rfl rfl

theorem «f_nz_value» (vs : List Value) : program.value 31 vs = (ev program.value vs «body_f_nz») :=
  value_plain (d := «definition_f_nz») rfl rfl

theorem «f_addmod_value» (vs : List Value) : program.value 32 vs = (ev program.value vs «body_f_addmod») :=
  value_plain (d := «definition_f_addmod») rfl rfl

theorem «f_submod_value» (vs : List Value) : program.value 33 vs = (ev program.value vs «body_f_submod») :=
  value_plain (d := «definition_f_submod») rfl rfl

theorem «f_mmul_value» (vs : List Value) : program.value 34 vs = (ev program.value vs «body_f_mmul») :=
  value_plain (d := «definition_f_mmul») rfl rfl

theorem «f_step_value» (vs : List Value) : program.value 35 vs = (ev program.value vs «body_f_step») :=
  value_plain (d := «definition_f_step») rfl rfl

theorem «f_fieldrem_value» (vs : List Value) : program.value 36 vs = (ev program.value vs «body_f_fieldrem») :=
  value_plain (d := «definition_f_fieldrem») rfl rfl

theorem «f_enum_value» (vs : List Value) : program.value 37 vs = (ev program.value vs «body_f_enum») :=
  value_plain (d := «definition_f_enum») rfl rfl

theorem «f_digits_value» (vs : List Value) : program.value 38 vs = (ev program.value vs «body_f_digits») :=
  value_plain (d := «definition_f_digits») rfl rfl

theorem «f_irdegrees_value» (vs : List Value) : program.value 39 vs = (ev program.value vs «body_f_irdegrees») :=
  value_plain (d := «definition_f_irdegrees») rfl rfl

theorem «f_irred_value» (vs : List Value) : program.value 40 vs = (ev program.value vs «body_f_irred») :=
  value_plain (d := «definition_f_irred») rfl rfl

theorem «f_factorsok_value» (vs : List Value) : program.value 41 vs = (ev program.value vs «body_f_factorsok») :=
  value_plain (d := «definition_f_factorsok») rfl rfl

theorem «f_factorprod_value» (vs : List Value) : program.value 42 vs = (ev program.value vs «body_f_factorprod») :=
  value_plain (d := «definition_f_factorprod») rfl rfl

theorem «f_rowok_value» (vs : List Value) : program.value 43 vs = (ev program.value vs «body_f_rowok») :=
  value_plain (d := «definition_f_rowok») rfl rfl

theorem «f_rowsok_value» (vs : List Value) : program.value 44 vs = (ev program.value vs «body_f_rowsok») :=
  value_plain (d := «definition_f_rowsok») rfl rfl

theorem «f_subset_value» (vs : List Value) : program.value 45 vs = (ev program.value vs «body_f_subset») :=
  value_plain (d := «definition_f_subset») rfl rfl

theorem «f_allallow_value» (vs : List Value) : program.value 46 vs = (ev program.value vs «body_f_allallow») :=
  value_plain (d := «definition_f_allallow») rfl rfl

theorem «f_exclude_value» (vs : List Value) : program.value 47 vs = (ev program.value vs «body_f_exclude») :=
  value_plain (d := «definition_f_exclude») rfl rfl

theorem «f_mod_value» (vs : List Value) : program.value 48 vs = (ev program.value vs «body_f_mod») :=
  value_plain (d := «definition_f_mod») rfl rfl

theorem «f_claim_value» (vs : List Value) : program.value 49 vs = (ev program.value vs «body_f_claim») :=
  value_plain (d := «definition_f_claim») rfl rfl

theorem «f_bridge_value» (vs : List Value) : program.value 50 vs = (ev program.value vs «body_f_bridge») :=
  value_plain (d := «definition_f_bridge») rfl rfl

theorem «q_order_eq_value» (vs : List Value) : program.value 51 vs = ((firstMatch «body_q_order_eq» vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := «definition_q_order_eq») rfl rfl

theorem «q_isint_value» (vs : List Value) : program.value 52 vs = ((firstMatch «body_q_isint» vs).bind fun r => ev program.value r.1 r.2) :=
  value_ruled (d := «definition_q_isint») rfl rfl

end LoomE3.Poly12.Generated
