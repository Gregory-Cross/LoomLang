# Frozen theorem target
Pure core math separately from Loom: Flow16.Edge four natural fields u,v,cap,flow. List positions identify pipes; sameNetwork es fs := es.map key = fs.map key where key=(u,v,cap). outFlow sums flow for u=i; inFlow for v=i; side cut i := cut.testBit i; cutCap sums capacity when side at u true and v false. Feasible n s t val es := (∀ e∈es, e.u<n∧e.v<n∧e.flow≤e.cap) ∧ ∀ i<n,outFlow es i+(if i=t then val else 0)=inFlow es i+(if i=s then val else 0). Optimal n s t val es := Feasible n s t val es ∧ ∀ altVal fs, sameNetwork es fs→Feasible n s t altVal fs→altVal≤val. Nonnegative natural value explicit; feasible alternative negative signed net is automatically smaller than any natural submitted value. Parallel edges kept separate, loops cancel, incoming source/sink outgoing included.

Target actual exact R1 direct program (not tuple-update alternative):
~~~lean
def input (n s t:Nat)(es:List Edge)(cut v:Nat):Value :=
 .tuple [.nat n,.nat s,.nat t,encEdges es,.nat cut,.nat v]
def CertGood (n s t:Nat)(es:List Edge)(cut v:Nat):Prop :=
 s<n ∧ t<n ∧ s≠t ∧ cut<(1 <<< n) ∧ side cut s=true ∧ side cut t=false ∧
 Feasible n s t v es ∧ cutCap es cut=v
theorem ordinaryYes {x σ k o}(h:Runs program σ x k o)(hr:o.result=.returned (.nat 1)) :
 ∃ n s t c v:Nat,∃ es:List Edge,
 x=input n s t es c v ∧ CertGood n s t es c v ∧ Optimal n s t v es
~~~
Any admitted successful raw logical Run, any schedule/grant, with actual returned literal nat1. The exact submitted input equals canonical encoded certificate; no substitution of a different feasible flow.
No converse, uniqueness, return on all inputs or physical completion promised by this target. A malformed ordinary result may be option.0 as well as nat0; neither certifies. A cut/interrupt/pre-entry/host incomplete case is no successful nat1. Native and installation qualification separate. Numeric allowance is paper bound over typed valid-width shape, not arbitrary malformed inputs or proof of physical minute. Pure optimality theorem and actual source bridge must both be kernel checked before claim of achieved target.

## Achieved final R2 declarations
Final R2 graph exact independent 10688-byte constructor stream, SHA256 019eb0d7e766d6d08ab025ec9c32bc00bc0fbf3b47890dcf9a3c00daa8ff62a0. All source modules built; ordinaryYes and valueYes kernel PASS with only propext, Classical.choice, Quot.sound. Audit 227 new theorem declarations with standard axioms only. Sample and cycle have source-value nat1 and actual logical Returns existence theorems without additional premise, so target is not vacuous. Final proof is for corrected admitted-source graph, not the R1 pre-entry refused graph.
The mathematical cut inequality also bounds a feasible competitor with real-valued edge flows by the same integer cut capacity, by identical finite summation and nonnegativity, but the kernel theorem's competitors are natural-valued (per submitted domain). No machine-checked real-number theorem is claimed. The ordered `sameNetwork` key sequence is positional identity; a reordered representation must align its positions before using this theorem.
