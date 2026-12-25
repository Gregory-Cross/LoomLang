# Small finite calculations checked by Lean's kernel
Use Lean 4.34 core, no compiler-evaluated proof. This is a recipe for small mathematical facts, not a maximum-size claim. Save as Tiny.lean:

```lean
import Lean
def rowOK (r : Nat) (cs : List Nat) (i : Nat) : Bool :=
  (List.range cs.length).all (fun j => !(r.testBit j) || cs[i]! != cs[j]!)
def good (rows cs : List Nat) : Bool :=
  rows.length == cs.length &&
  (List.range rows.length).all (fun i => rowOK rows[i]! cs i)
theorem path4 : good [2,5,10,4] [0,1,0,1] = true := by decide
#print axioms path4
```

The four rows encode the undirected path on vertices 0,1,2,3 with bit j in row i for edge i→j. [0,1,0,1] alternates. Every edge connects unequal colors. The function checks row count and inequality on all encoded edges within the listed vertex domain; graph well-formedness and color range are separate conditions (known by this fixed example). This is a concrete Boolean certificate, not a theorem about arbitrary graph encodings.

Run on an already installed Lean 4.34: `lean --version`, then `lean -j1 Tiny.lean`. Expect theorem elaboration and an axiom list with no new native-computation axiom or sorryAx. Do not use native_decide, decide +native, bv_decide, or #eval as substitutes for a kernel proof. To isolate reliance on indexed defaults, use getD with explicitly stated bounds or validate row/vertex lengths first. For a larger ordinary task, use a compact numeric row, small reusable definitions, and split propositions along independent rows; combine *proofs* of row statements with a short theorem for the whole. Do not assume splitting reduces total cost; measure end-to-end on the same fixed data.

If available use `by decide +kernel` for the alternative reducing in kernel once. Confirm your installed version supports that syntax in the source/docs, rather than silently switching to another Lean version. A complete source run includes proof elaboration and kernel type checking; elapsed process time is not isolated kernel time. A successful `#print axioms` audit helps check the dependency standing but is not a separate independent checker. If unavailable, report NOT RUN. Reader task: make your own tiny non-path graph or arithmetic fact, predict truth by hand, check the theorem using only this recipe, and report exact version, command, outcome and any point you got stuck.
