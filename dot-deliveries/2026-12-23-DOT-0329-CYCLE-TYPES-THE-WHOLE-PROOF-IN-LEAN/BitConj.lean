import BitConjMin
import BitConjMax
namespace Construct

theorem bit_conjugate (bs:List Bool) : BitConjugate (intervalWord bs) (bitPeak bs) := by
  induction bs with
  | nil => intro i hi; contradiction
  | cons b bs ih => cases b with
    | false => exact bit_conjugate_max bs ih
    | true => exact bit_conjugate_min bs ih
#print axioms bit_conjugate
end Construct
