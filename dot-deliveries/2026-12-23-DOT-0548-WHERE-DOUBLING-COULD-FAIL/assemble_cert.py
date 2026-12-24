"""Assemble externally generated witness data and generic Lean proof skeleton."""
from pathlib import Path
import sys
s=Path(sys.argv[2]).read_text();i=s.index('theorem finite_doubling')
mid='''theorem optimal_table (n : Nat) (hN : n≤MaxTarget) : Optimal n (Ctab n) := by
  refine ⟨witness_upper n hN, ?_⟩
  intro d hd
  rcases hd with ⟨s,hs,hr⟩
  by_cases hK : d≤Budget
  · exact lower_sound cert_lower (reach_cert cert_closed cert_seed hr hK) hs hN
  · have hbound := claim_upper_bound n hN
    omega

'''
out=Path(sys.argv[1]).read_text()+s[:i]+mid+s[i:]+'''
#print axioms finite_doubling
#print axioms optimal_table
end WeightedFinite
'''
Path(sys.argv[3]).write_text(out)
