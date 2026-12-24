import Borrow
import LoomE4.Names.Invariant
import LoomE4.Admission
/-
The definitions of edition 3 beside those of edition 4: programs, prices, runs, the checks before entry, and runs with names. They are
read from the files of `E3` themselves, so nothing is copied. What is left out below is the same in both editions and is taken from here
(`Value`, `Site`, `Pattern`, `Pair`, `Schedule`, …). `reading` changes only which of two equal names is meant. `Real.lean` compares the
result, term by term, with what Lean makes of `E3` by itself.
-/
namespace LoomE4.Edition3
set_option linter.unusedVariables false -- of borrowed text
open LoomE4.Names (NValue Name Key Shape Catalogue nfitHead)

borrow definitions "E3/LoomE3/Program.lean" without Site Pattern
borrow definitions "E3/LoomE3/Price.lean" without pw addLo addHi subLo subHi orderOf
borrow definitions "E3/LoomE3/Run.lean" without Pattern.fit fitHead Pair Axis After Interrupt Schedule Schedule.hits
borrow definitions "E3/LoomE3/Admission.lean" until Value.allOk_iff
  reading "&& p.ok P" as "&& Pattern.ok P p" reading ".lit _ v => v.ok P" as ".lit _ v => Value.ok P v" reading "&& x.ok P &&" as "&& Value.ok P x &&"
  without Pattern.vars distinct
borrow definitions "E3/LoomE3/Names/Run.lean" until NControl.erase
  reading "List LoomE4.Rule" as "List Edition3.Rule" reading "(R : Rule S)" as "(R : LoomE4.Names.Rule S)"
  without fit nfitHead
borrow definitions "E3/LoomE3/Names/Invariant.lean" until litsArms_find

end LoomE4.Edition3
