import Shelf.Poly.ActualFactor
import Shelf.Poly.Degrees
import Shelf.Poly.Enum
import Shelf.Poly.Exclude
import Shelf.Poly.FactorIff
import Shelf.Poly.FactorProd
import Shelf.Poly.IntList
import Shelf.Poly.IntListDischarge
import Shelf.Poly.IntListMath
import Shelf.Poly.IrDegrees
import Shelf.Poly.Ladder
import Shelf.Poly.ListChecks
import Shelf.Poly.MainExtract
import Shelf.Poly.ModList
import Shelf.Poly.ModNat
import Shelf.Poly.ModRaw
import Shelf.Poly.Monic
import Shelf.Poly.NatRemainder
import Shelf.Poly.OrderEq
import Shelf.Poly.PolyConverse
import Shelf.Poly.PolyMath
import Shelf.Poly.Program
import Shelf.Poly.RemInt
import Shelf.Poly.Residue
import Shelf.Poly.ResidueDischarge
import Shelf.Poly.Shape
import Shelf.Poly.ShapeExtract
import Shelf.Poly.Signed
import Shelf.Poly.SignedMore
#print axioms LoomE3.Poly12.sameStep
#print axioms LoomE3.Poly12.sameRem
#print axioms LoomE3.Poly12.actualRem
#print axioms LoomE3.Poly12.nl_inj
#print axioms LoomE3.Poly12.actualZeroFactor
#print axioms LoomE3.Poly12.actualZeroTestFactor
#print axioms LoomE3.Poly12.nl_vl
#print axioms LoomE3.Poly12.nl_len
#print axioms LoomE3.Poly12.subsetVal
#print axioms LoomE3.Poly12.allVal
#print axioms LoomE3.Poly12.subsum_zero
#print axioms LoomE3.Poly12.allow_iff
#print axioms LoomE3.Poly12.digitsEnd
#print axioms LoomE3.Poly12.digitsStep
#print axioms LoomE3.Poly12.digitsZero
#print axioms LoomE3.Poly12.enumVal
#print axioms LoomE3.Poly12.digitsVal
#print axioms LoomE3.Poly12.enum_iff
#print axioms LoomE3.Poly12.completion_reverse
#print axioms LoomE3.Poly12.completion_append
#print axioms LoomE3.Poly12.excludeVal
#print axioms LoomE3.Poly12.exclude_iff
#print axioms LoomE3.Poly12.actualZeroIff
#print axioms LoomE3.Poly12.IntList.liftValue
#print axioms LoomE3.Poly12.IntList.actualFactorProd
#print axioms LoomE3.Poly12.IntList.pl_cons
#print axioms LoomE3.Poly12.IntList.consVal
#print axioms LoomE3.Poly12.IntList.addVal
#print axioms LoomE3.Poly12.IntList.scaleVal
#print axioms LoomE3.Poly12.IntList.mulVal
#print axioms LoomE3.Poly12.IntList.shiftVal
#print axioms LoomE3.Poly12.IntList.topVal
#print axioms LoomE3.Poly12.IntList.lenP
#print axioms LoomE3.Poly12.IntList.zEq
#print axioms LoomE3.Poly12.IntList.eqVal
#print axioms LoomE3.Poly12.IntList.sameZ
#print axioms LoomE3.Poly12.IntList.sizeLaw
#print axioms LoomE3.Poly12.IntList.addLaw
#print axioms LoomE3.Poly12.IntList.mulLaw
#print axioms LoomE3.Poly12.IntList.cmpLaw
#print axioms LoomE3.Poly12.IntList.actualCons
#print axioms LoomE3.Poly12.IntList.actualAdd
#print axioms LoomE3.Poly12.IntList.actualScale
#print axioms LoomE3.Poly12.IntList.actualMul
#print axioms LoomE3.Poly12.IntList.actualShift
#print axioms LoomE3.Poly12.IntList.actualEq
#print axioms LoomE3.Poly12.IntList.coeff_consP
#print axioms LoomE3.Poly12.IntList.coeff_addP
#print axioms LoomE3.Poly12.IntList.coeff_scaleP
#print axioms LoomE3.Poly12.IntList.convZ_nil
#print axioms LoomE3.Poly12.IntList.coeff_mulP
#print axioms LoomE3.Poly12.IntList.eval_consP
#print axioms LoomE3.Poly12.IntList.eval_addP
#print axioms LoomE3.Poly12.IntList.eval_scaleP
#print axioms LoomE3.Poly12.IntList.eval_mulP
#print axioms LoomE3.Poly12.IntList.eval_shiftP
#print axioms LoomE3.Poly12.degreesVal
#print axioms LoomE3.Poly12.degrees_iff
#print axioms LoomE3.Poly12.noSmallMonicDivisor
#print axioms LoomE3.Poly12.ladder_invariant
#print axioms LoomE3.Poly12.ladder_remainder
#print axioms LoomE3.Poly12.ladder_product
#print axioms LoomE3.Poly12.ladderVal
#print axioms LoomE3.Poly12.nmulVal
#print axioms LoomE3.Poly12.bridge
#print axioms LoomE3.Poly12.qNatEq_all
#print axioms LoomE3.Poly12.isNatVal
#print axioms LoomE3.Poly12.primeVal
#print axioms LoomE3.Poly12.nlistEq
#print axioms LoomE3.Poly12.resValid
#print axioms LoomE3.Poly12.lenVal
#print axioms LoomE3.Poly12.ev_cas
#print axioms LoomE3.Poly12.natpoly
#print axioms LoomE3.Poly12.IntList.main_pair
#print axioms LoomE3.Poly12.IntList.main_monic
#print axioms LoomE3.Poly12.IntList.run_monic
#print axioms LoomE3.Poly12.qNatEq
#print axioms LoomE3.Poly12.qNE00
#print axioms LoomE3.Poly12.qNE20
#print axioms LoomE3.Poly12.zeros
#print axioms LoomE3.Poly12.lastNat
#print axioms LoomE3.Poly12.nzNat
#print axioms LoomE3.Poly12.stepN_len
#print axioms LoomE3.Poly12.stepN_res
#print axioms LoomE3.Poly12.stepVal
#print axioms LoomE3.Poly12.remN_len
#print axioms LoomE3.Poly12.remN_res
#print axioms LoomE3.Poly12.lastMem
#print axioms LoomE3.Poly12.remVal
#print axioms LoomE3.Poly12.modAdd
#print axioms LoomE3.Poly12.modSub
#print axioms LoomE3.Poly12.modMul
#print axioms LoomE3.Poly12.modAdd_wrong
#print axioms LoomE3.Poly12.modSub_wrong
#print axioms LoomE3.Poly12.rawModAdd
#print axioms LoomE3.Poly12.rawModSub
#print axioms LoomE3.Poly12.rawModMul
#print axioms LoomE3.Poly12.rawZeros
#print axioms LoomE3.Poly12.zeroMulAny
#print axioms LoomE3.Poly12.malformedMulAny
#print axioms LoomE3.Poly12.IntList.monic_valid
#print axioms LoomE3.Poly12.IntList.monicTyped
#print axioms LoomE3.Poly12.IntList.monic_extract
#print axioms LoomE3.Poly12.qRemLadder
#print axioms LoomE3.Poly12.qRemVal
#print axioms LoomE3.Poly12.qOrderEq
#print axioms PolyMath.congruent_mul
#print axioms PolyMath.mod_cancel_left
#print axioms PolyMath.high_zero
#print axioms PolyMath.high_injective
#print axioms PolyMath.coeff_mem
#print axioms PolyMath.horner_factor_converse
#print axioms PolyMath.coeff_add
#print axioms PolyMath.coeff_scale
#print axioms PolyMath.coeff_ge_length
#print axioms PolyMath.congruent_refl
#print axioms PolyMath.congruent_trans
#print axioms PolyMath.congruent_symm
#print axioms PolyMath.congruent_add
#print axioms PolyMath.congruent_cons
#print axioms PolyMath.step_length
#print axioms PolyMath.step_reduced
#print axioms PolyMath.rem_length
#print axioms PolyMath.rem_reduced
#print axioms PolyMath.submod_add_back
#print axioms PolyMath.step_relation
#print axioms PolyMath.coeff_zero_replicate
#print axioms PolyMath.coeff_all_zero
#print axioms PolyMath.coeff_mul_cons
#print axioms PolyMath.mod_add_congr
#print axioms PolyMath.last_default_nonempty
#print axioms PolyMath.horner_decomp
#print axioms PolyMath.horner_factor
#print axioms PolyMath.coeff_append_one
#print axioms PolyMath.degree_monic
#print axioms Generated.«size_value»
#print axioms Generated.«mixed_value»
#print axioms Generated.«add_value»
#print axioms Generated.«cmp_value»
#print axioms Generated.«ladder_value»
#print axioms Generated.«nmul_value»
#print axioms Generated.«mulmix_value»
#print axioms Generated.«mul_value»
#print axioms Generated.«q_nat_eq_value»
#print axioms Generated.«q_isnat_value»
#print axioms Generated.«q_rem_value»
#print axioms Generated.«main_value»
#print axioms Generated.«f_valid_value»
#print axioms Generated.«f_len_value»
#print axioms Generated.«f_top_value»
#print axioms Generated.«f_monic_value»
#print axioms Generated.«f_cons_value»
#print axioms Generated.«f_add_value»
#print axioms Generated.«f_scale_value»
#print axioms Generated.«f_mul_value»
#print axioms Generated.«f_eq_value»
#print axioms Generated.«f_shift_value»
#print axioms Generated.«f_prime_value»
#print axioms Generated.«f_remint_value»
#print axioms Generated.«f_eisenlower_value»
#print axioms Generated.«f_eisen_value»
#print axioms Generated.«f_res_value»
#print axioms Generated.«f_nlist_eq_value»
#print axioms Generated.«f_resvalid_value»
#print axioms Generated.«f_natpoly_value»
#print axioms Generated.«f_zeros_value»
#print axioms Generated.«f_nz_value»
#print axioms Generated.«f_addmod_value»
#print axioms Generated.«f_submod_value»
#print axioms Generated.«f_mmul_value»
#print axioms Generated.«f_step_value»
#print axioms Generated.«f_fieldrem_value»
#print axioms Generated.«f_enum_value»
#print axioms Generated.«f_digits_value»
#print axioms Generated.«f_irdegrees_value»
#print axioms Generated.«f_irred_value»
#print axioms Generated.«f_factorsok_value»
#print axioms Generated.«f_factorprod_value»
#print axioms Generated.«f_rowok_value»
#print axioms Generated.«f_rowsok_value»
#print axioms Generated.«f_subset_value»
#print axioms Generated.«f_allallow_value»
#print axioms Generated.«f_exclude_value»
#print axioms Generated.«f_mod_value»
#print axioms Generated.«f_claim_value»
#print axioms Generated.«f_bridge_value»
#print axioms Generated.«q_order_eq_value»
#print axioms Generated.«q_isint_value»
#print axioms LoomE3.Poly12.remZVal
#print axioms LoomE3.Poly12.remZ_math
#print axioms LoomE3.Poly12.remIntVal
#print axioms LoomE3.Poly12.IntList.resVal
#print axioms LoomE3.Poly12.IntList.remLaw
#print axioms LoomE3.Poly12.IntList.actualRes
#print axioms LoomE3.Poly12.IntList.decZ_exact
#print axioms LoomE3.Poly12.IntList.isIntVal
#print axioms LoomE3.Poly12.IntList.zIsInt
#print axioms LoomE3.Poly12.IntList.canon_cons_nonempty
#print axioms LoomE3.Poly12.IntList.validTyped
#print axioms LoomE3.Poly12.IntList.valid_pair
#print axioms LoomE3.Poly12.IntList.valid_other
#print axioms LoomE3.Poly12.IntList.pair_tail_yes
#print axioms LoomE3.Poly12.IntList.valid_extract
#print axioms LoomE3.Poly12.zsize_math
#print axioms LoomE3.Poly12.zmixed_math
#print axioms LoomE3.Poly12.zadd_math
#print axioms LoomE3.Poly12.sizeVal
#print axioms LoomE3.Poly12.mixedVal
#print axioms LoomE3.Poly12.addVal
#print axioms LoomE3.Poly12.zint_ofInt
#print axioms LoomE3.Poly12.ofInt_zint
#print axioms LoomE3.Poly12.addIntVal
#print axioms LoomE3.Poly12.sizeIntVal
#print axioms LoomE3.Poly12.cmpVal
#print axioms LoomE3.Poly12.cmpIntVal
#print axioms LoomE3.Poly12.zmulmix_math
#print axioms LoomE3.Poly12.zmul_math
#print axioms LoomE3.Poly12.mulmixVal
#print axioms LoomE3.Poly12.mulVal
#print axioms LoomE3.Poly12.mulIntVal
