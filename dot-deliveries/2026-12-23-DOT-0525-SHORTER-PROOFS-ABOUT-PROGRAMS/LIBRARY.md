# ProofTools: paid compositional proofs
Imports LoomE3.Programs.Loop and opens namespace LoomE3.ProofTools. Each lemma is about the actual E3 Compute/Passes relation and its exact paired charge; no external interruption claim.

- `field h hv`: `env[j]? = some (.tuple vs)`, `vs[k]? = some v`. It proves `Computes P env (readField s a i j k) v (fieldPrice k)`. `readField` is the actual Get(local, literal) tree. `fieldPrice k` is local + literal + getInside(2+bits k,0).
- `ruled args hd hb hr`: `RuleResult P rs vs v q` is a witness that firstMatch selects the expression and Computes it for exact q. Given Obtains the arguments at p, correct definition lookup and ruled body, this proves exact call price p + callQuote.price + q.
- `compareLT hl hr hy hn` / `compareEQ`: child Computes of natural x,y at p,q; explicit then computation under empty payload :: env assuming x<y (or x=y), else computation under original env assuming not. Result and price select the comparison's same branch, plus p+q+compareQuote. Then branch tag 0 for LT, 1 for EQ. No hidden local read or extra branch charge.
- `helper`: normal body call, alias for computes_call, p + callQuote.price + q.
- `guards`: n Passes transfers with matching frame and expression, followed by one Computes, exact sum upTo cost n + q. Alias for existing loop; not independent termination proof.

Example:
```lean
import LoomE3.Programs.ProofTools
open LoomE3 LoomE3.ProofTools
example (P : Program) :
    Computes P [.tuple [.nat 3]] (readField ⟨"demo","g"⟩ ⟨"demo","x"⟩ ⟨"demo","i"⟩ 0 0)
      (.nat 3) (fieldPrice 0) := field rfl rfl
```
Try a different short program with at least a comparison or a call; count all setup lines and any annotations. This page is not a new syntax or interpreter. It assumes the resolved AST and separate Program admission. Use `program_returns_whole` with exact entry lookup and root body for full no-schedule run result.

Independent reader note: Lean does not infer comparison/case site from child proofs; pass (s := siteOfCase) (c := siteOfCmp) explicitly. When elaboration cannot infer branch environment/charge write show Computes P env expr v p from .... Selected arm prepends empty payload; else does not. The reader obtained a real 5-line comparison term plus 2 setup lines, not a three-line proof.
