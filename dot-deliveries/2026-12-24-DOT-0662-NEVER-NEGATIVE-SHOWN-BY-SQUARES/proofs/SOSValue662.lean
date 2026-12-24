import SOSProgram662
import Meaning662
import CoeffModel662
namespace LoomE4.SOS662
open _root_.SOS662
set_option maxRecDepth 80000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def tv (b:Bool):Value:=.case truth (if b then 1 else 0) .empty
def yes:Value:=tv true
def no:Value:=tv false
def xv (xs:Exp):Value:=.tuple (xs.map Value.nat)
def pv (p:NP):Value:=.tuple [.nat p.1,.nat p.2]
def termV (t:Term):Value:=.tuple [xv t.1,pv t.2]
def polyV (p:Poly):Value:=.tuple (p.map termV)
def rowV (r:Nat×Poly):Value:=.tuple [.nat r.1,polyV r.2]
def weightsV (w:Squares):Value:=.tuple (w.map rowV)
def keysV (k:List Exp):Value:=.tuple (k.map xv)
def atN (xs:List Nat)(i:Nat):Nat:=xs[i]?.getD 0
def atT (p:Poly)(i:Nat):Term:=p[i]?.getD ([],zeroP)
def atW (w:Squares)(i:Nat):Nat×Poly:=w[i]?.getD (0,[])
def atK (k:List Exp)(i:Nat):Exp:=k[i]?.getD []
theorem f_nat (vs:List Value):program.value 0 vs=ev program.value vs natBody:=value_plain (d:=natDef) rfl rfl
theorem f_vecOK (vs:List Value):program.value 1 vs=ev program.value vs vecOKBody:=value_plain (d:=vecOKDef) rfl rfl
theorem f_vecEQ (vs:List Value):program.value 2 vs=ev program.value vs vecEQBody:=value_plain (d:=vecEQDef) rfl rfl
theorem f_lex (vs:List Value):program.value 3 vs=ev program.value vs lexBody:=value_plain (d:=lexDef) rfl rfl
theorem f_pairOK (vs:List Value):program.value 4 vs=ev program.value vs pairOKBody:=value_plain (d:=pairOKDef) rfl rfl
theorem f_termOK (vs:List Value):program.value 5 vs=ev program.value vs termOKBody:=value_plain (d:=termOKDef) rfl rfl
theorem f_canonPoly (vs:List Value):program.value 6 vs=ev program.value vs canonPolyBody:=value_plain (d:=canonPolyDef) rfl rfl
theorem f_weightsOK (vs:List Value):program.value 7 vs=ev program.value vs weightsOKBody:=value_plain (d:=weightsOKDef) rfl rfl
theorem f_keysOK (vs:List Value):program.value 8 vs=ev program.value vs keysOKBody:=value_plain (d:=keysOKDef) rfl rfl
theorem f_hasKey (vs:List Value):program.value 9 vs=ev program.value vs hasKeyBody:=value_plain (d:=hasKeyDef) rfl rfl
theorem f_coversP (vs:List Value):program.value 10 vs=ev program.value vs coversPBody:=value_plain (d:=coversPDef) rfl rfl
theorem f_sumEQ (vs:List Value):program.value 11 vs=ev program.value vs sumEQBody:=value_plain (d:=sumEQDef) rfl rfl
theorem f_hasSum (vs:List Value):program.value 12 vs=ev program.value vs hasSumBody:=value_plain (d:=hasSumDef) rfl rfl
theorem f_coversPairs (vs:List Value):program.value 13 vs=ev program.value vs coversPairsBody:=value_plain (d:=coversPairsDef) rfl rfl
theorem f_coversW (vs:List Value):program.value 14 vs=ev program.value vs coversWBody:=value_plain (d:=coversWDef) rfl rfl
theorem f_addPair (vs:List Value):program.value 15 vs=ev program.value vs addPairBody:=value_plain (d:=addPairDef) rfl rfl
theorem f_mulPair (vs:List Value):program.value 16 vs=ev program.value vs mulPairBody:=value_plain (d:=mulPairDef) rfl rfl
theorem f_scalePair (vs:List Value):program.value 17 vs=ev program.value vs scalePairBody:=value_plain (d:=scalePairDef) rfl rfl
theorem f_coeffP (vs:List Value):program.value 18 vs=ev program.value vs coeffPBody:=value_plain (d:=coeffPDef) rfl rfl
theorem f_coeffQ (vs:List Value):program.value 19 vs=ev program.value vs coeffQBody:=value_plain (d:=coeffQDef) rfl rfl
theorem f_coeffW (vs:List Value):program.value 20 vs=ev program.value vs coeffWBody:=value_plain (d:=coeffWDef) rfl rfl
theorem f_samePair (vs:List Value):program.value 21 vs=ev program.value vs samePairBody:=value_plain (d:=samePairDef) rfl rfl
theorem f_allEqual (vs:List Value):program.value 22 vs=ev program.value vs allEqualBody:=value_plain (d:=allEqualDef) rfl rfl
theorem f_main (vs:List Value):program.value 23 vs=ev program.value vs mainBody:=value_plain (d:=mainDef) rfl rfl
end LoomE4.SOS662
