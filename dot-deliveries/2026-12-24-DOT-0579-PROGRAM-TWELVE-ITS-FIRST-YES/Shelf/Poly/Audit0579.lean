import Shelf.Poly.FaultsMath
import Shelf.Poly.EisenLower
import Shelf.Poly.EisenValue
import Shelf.Poly.EisenClaim
import Shelf.Poly.EisenDiv
import Shelf.Poly.ShiftShape
import Shelf.Poly.EisenRun
import Shelf.Poly.RawEisen
import Shelf.Poly.MathGauss
import Shelf.Poly.Shift
import Shelf.Poly.EisenTheorem

#print axioms LoomE3.Poly12.IntList.lowerVal
#print axioms LoomE3.Poly12.IntList.eisenVal
#print axioms LoomE3.Poly12.IntList.primeWrong
#print axioms LoomE3.Poly12.IntList.eisenArgs
#print axioms LoomE3.Poly12.IntList.cmpNotAns
#print axioms LoomE3.Poly12.IntList.bindNotAns
#print axioms LoomE3.Poly12.IntList.claimExtract
#print axioms LoomE3.Poly12.IntList.residueZero
#print axioms LoomE3.Poly12.IntList.lowerOK_iff
#print axioms LoomE3.Poly12.IntList.headCoeff
#print axioms LoomE3.Poly12.IntList.eisOK_iff
#print axioms LoomE3.Poly12.IntList.scaleOne
#print axioms LoomE3.Poly12.IntList.consP_zero_nil
#print axioms LoomE3.Poly12.IntList.addLonger
#print axioms LoomE3.Poly12.IntList.mulOne
#print axioms LoomE3.Poly12.IntList.mulXOne
#print axioms LoomE3.Poly12.IntList.shiftShape
#print axioms LoomE3.Poly12.IntList.shiftedShape
#print axioms LoomE3.Poly12.IntList.mainEisenExtract
#print axioms LoomE3.Poly12.IntList.claimEisenGood
#print axioms LoomE3.Poly12.IntList.mainEisenGood
#print axioms LoomE3.Poly12.IntList.entryEisenIff
#print axioms LoomE3.Poly12.IntList.runEisenExtract
#print axioms LoomE3.Poly12.IntList.exactEisenPrice
#print axioms LoomE3.Poly12.IntList.lowerRaw
#print axioms LoomE3.Poly12.IntList.lowerRawYes
#print axioms LoomE3.Poly12.IntList.eisenRawYes
#print axioms LoomE3.Poly12.IntList.eisenRawAny
#print axioms LoomE3.Poly12.IntList.claimRawIff
#print axioms LoomE3.Poly12.MathGauss.prime_dvd_mul
#print axioms LoomE3.Poly12.MathGauss.prime_factor
#print axioms LoomE3.Poly12.MathGauss.dvd_conv_low
#print axioms LoomE3.Poly12.MathGauss.no_zero_mod
#print axioms LoomE3.Poly12.MathGauss.coeff_map
#print axioms LoomE3.Poly12.MathGauss.dvd_all_divide
#print axioms LoomE3.Poly12.MathGauss.conv_scale_left
#print axioms LoomE3.Poly12.MathGauss.conv_scale_right
#print axioms LoomE3.Poly12.MathGauss.degree_div
#print axioms LoomE3.Poly12.MathGauss.degree_coeff_ge
#print axioms LoomE3.Poly12.MathGauss.least_nondiv
#print axioms LoomE3.Poly12.MathGauss.first_conv
#print axioms LoomE3.Poly12.MathGauss.degree_unique
#print axioms LoomE3.Poly12.MathGauss.divide_cancel
#print axioms LoomE3.Poly12.MathGauss.descent
#print axioms LoomE3.Poly12.MathGauss.gauss
#print axioms LoomE3.Poly12.MathGauss.prime_not_dvd_one
#print axioms LoomE3.Poly12.MathGauss.integral_eisen
#print axioms LoomE3.Poly12.MathGauss.eisen
#print axioms LoomE3.Poly12.MathGauss.EqP.refl
#print axioms LoomE3.Poly12.MathGauss.EqP.symm
#print axioms LoomE3.Poly12.MathGauss.EqP.trans
#print axioms LoomE3.Poly12.MathGauss.ca
#print axioms LoomE3.Poly12.MathGauss.cs
#print axioms LoomE3.Poly12.MathGauss.cm
#print axioms LoomE3.Poly12.MathGauss.addCong
#print axioms LoomE3.Poly12.MathGauss.mulCong
#print axioms LoomE3.Poly12.MathGauss.scaleCong
#print axioms LoomE3.Poly12.MathGauss.conv_nil_right
#print axioms LoomE3.Poly12.MathGauss.conv_cons_right
#print axioms LoomE3.Poly12.MathGauss.conv_comm
#print axioms LoomE3.Poly12.MathGauss.mulComm
#print axioms LoomE3.Poly12.MathGauss.conv_add_right
#print axioms LoomE3.Poly12.MathGauss.conv_add_left
#print axioms LoomE3.Poly12.MathGauss.mulAddL
#print axioms LoomE3.Poly12.MathGauss.mulAddR
#print axioms LoomE3.Poly12.MathGauss.mulScaleL
#print axioms LoomE3.Poly12.MathGauss.mulScaleR
#print axioms LoomE3.Poly12.MathGauss.mulAssoc
#print axioms LoomE3.Poly12.MathGauss.single_zero
#print axioms LoomE3.Poly12.MathGauss.zeroConsCong
#print axioms LoomE3.Poly12.MathGauss.trCons
#print axioms LoomE3.Poly12.MathGauss.mulNil
#print axioms LoomE3.Poly12.MathGauss.translate_single
#print axioms LoomE3.Poly12.MathGauss.translate_cong
#print axioms LoomE3.Poly12.MathGauss.translate_add
#print axioms LoomE3.Poly12.MathGauss.translate_scale
#print axioms LoomE3.Poly12.MathGauss.translate_zero_cons
#print axioms LoomE3.Poly12.MathGauss.conv_single
#print axioms LoomE3.Poly12.MathGauss.translate_mul
#print axioms LoomE3.Poly12.MathGauss.translate_linear
#print axioms LoomE3.Poly12.MathGauss.translate_zero
#print axioms LoomE3.Poly12.MathGauss.translate_comp
#print axioms LoomE3.Poly12.MathGauss.translate_inverse
#print axioms LoomE3.Poly12.MathGauss.tr_degree
#print axioms LoomE3.Poly12.MathGauss.translate_scale_factor
#print axioms LoomE3.Poly12.MathGauss.rational_translate
#print axioms LoomE3.Poly12.MathGauss.rational_congr
#print axioms LoomE3.Poly12.MathGauss.rational_translate_iff
#print axioms LoomE3.Poly12.MathGauss.coeffZ_eq
#print axioms LoomE3.Poly12.MathGauss.convZ_eq
#print axioms LoomE3.Poly12.MathGauss.addP_eq
#print axioms LoomE3.Poly12.MathGauss.mulP_eq
#print axioms LoomE3.Poly12.MathGauss.consP_eq
#print axioms LoomE3.Poly12.MathGauss.shiftP_eq
#print axioms LoomE3.Poly12.MathGauss.coeff_length_zero
#print axioms LoomE3.Poly12.MathGauss.coeff_last
#print axioms LoomE3.Poly12.MathGauss.monic_degree
#print axioms LoomE3.Poly12.MathGauss.allowed_prime
#print axioms LoomE3.Poly12.MathGauss.eisen_shift_irreducible
#print axioms LoomE3.Poly12.IntList.certIrreducible
#print axioms LoomE3.Poly12.IntList.ordinaryEisenYes
#print axioms LoomE3.Poly12.IntList.ordinaryEisenPrice

#print axioms LoomE3.Poly12.MathGauss.repeated_factor
#print axioms LoomE3.Poly12.MathGauss.composite_modulus_control
#print axioms LoomE3.Poly12.MathGauss.missing_lower_control
#print axioms LoomE3.Poly12.MathGauss.missing_monic_control
#print axioms LoomE3.Poly12.MathGauss.signed_denominator_control
#print axioms LoomE3.Poly12.MathGauss.shifted_nonvacuity
#print axioms LoomE3.Poly12.MathGauss.point_control
