import LoomE4
open Lean Elab Command
def theirs (n : Name) : Bool := match n with
  | .str p s => (s.startsWith "eq_" && ((s.drop 3).isNat || s == "eq_def" || s == "eq_unfold")) || ["inj", "injEq", "sizeOf_spec", "induct", "induct_unfolding", "fun_cases", "fun_cases_unfolding", "congr_simp"].contains s || theirs p
  | .num .. => true
  | .anonymous => false
run_cmd do
  let env ← getEnv
  let mut a : Nat := 0; let mut b := #[]; let mut c := #[]; let mut priv := #[]; let mut int := #[]
  for (n, i) in env.constants.map₁.toList do
    let .thmInfo _ := i | continue
    if isPrivateName n then
      if (`LoomE4).isPrefixOf (privateToUserName n) then priv := priv.push n
      continue
    unless (`LoomE4).isPrefixOf n do continue
    let r := (← findDeclarationRanges? n).isSome
    let skip := n.isInternalDetail || theirs n
    if r && !skip then a := a + 1
    if r && skip then b := b.push n
    if !r && !skip then c := c.push n
    if n.isInternalDetail && !theirs n then int := int.push n
  logInfo m!"range and kept {a}; range but skipped {b}; no range but kept {c}; private {priv}; internal {int.size}: {int.toList.take 12}"
