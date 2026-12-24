# Exact final universal theorem and certificate meaning

The program is the new E4 source program15, a single exact 6-field tuple input encoding, no trusted finder. Graph = List Edge, Edge = Nat×Nat, vertex sides distinguished. encEdges maps pairs to two-field tuple [.nat a,.nat b]. encNats maps naturals to Value.nat. Input definition:
~~~lean
def input (l r:Nat)(g m:Graph)(ls rs:List Nat) : Value :=
    .tuple [.nat l,.nat r,.tuple (encEdges g),.tuple (encEdges m),.tuple (encNats ls),.tuple (encNats rs)]
def Matching (es ms : List Edge) : Prop :=
  (∀ e ∈ ms, e ∈ es) ∧ (ms.map Prod.fst).Nodup ∧ (ms.map Prod.snd).Nodup
def Cover (es : Graph) (ls rs : List Nat) : Prop :=
  ∀ e ∈ es, e.1 ∈ ls ∨ e.2 ∈ rs
def Maximum (es ms : Graph) : Prop :=
  Matching es ms ∧ ∀ other, Matching es other → other.length ≤ ms.length
def EdgeRange (l r:Nat)(es:Graph) : Prop := ∀ e∈es,e.1<l ∧ e.2<r
def VertexRange (b:Nat)(vs:List Nat) : Prop := ∀ v∈vs,v<b
def CertGood (l r:Nat)(es ms:Graph)(ls rs:List Nat) : Prop :=
  EdgeRange l r es ∧ EdgeRange l r ms ∧ VertexRange l ls ∧ VertexRange r rs ∧
  Matching es ms ∧ Cover es ls rs ∧ ms.length=ls.length+rs.length
~~~

Exact equality of the submitted x, not some unrelated graph/certificate. No graph duplicates restriction (repeated edges same relation). Cover list may have repeated positions in submitted data; equality and valid cover/matching imply no duplicate padding. Graph range applies to all edges and matching edges, cover range all written positions. Maximum does not mean unique; no claim all raw maximum matchings are submitted with a valid cover.

Pure theorem optimal from Matching and Cover with equal cardinal, matching_le_cover for any matching on that graph. Same mathematical logic for labelled vertices across sides even if numeric labels equal.

Source exact value and entire logical run:
~~~lean
theorem value_yes (x:Value) : program.value 0 [x]=some (.nat 1) ↔
    ∃ l r:Nat,∃ g m:Graph,∃ ls rs:List Nat,x=input l r g m ls rs ∧ CertGood l r g m ls rs

theorem value_total (x:Value) : ∃ b:Bool,program.value 0 [x]=some (flag b)

theorem ordinaryYes {x σ k o} (h:Runs program σ x k o) (hr:o.result=.returned (.nat 1)) :
    ∃ l r:Nat,∃ g m:Graph,∃ ls rs:List Nat,
        x=input l r g m ls rs ∧ CertGood l r g m ls rs ∧ Maximum g m

theorem ordinaryNo {x σ k o} (h:Runs program σ x k o) (hr:o.result=.returned (.nat 0)) :
    ¬ ∃ l r:Nat,∃ g m:Graph,∃ ls rs:List Nat,x=input l r g m ls rs ∧ CertGood l r g m ls rs

theorem yes_iff_price (x:Value) :
    (∃ l r:Nat,∃ g m:Graph,∃ ls rs:List Nat,x=input l r g m ls rs ∧ CertGood l r g m ls rs) ↔
      ∃ p,Returns program x (.nat 1) p ∧ ∀ q,Returns program x (.nat 1) q → q=p
~~~
flag true=nat1, false=nat0. Total logical value relation all raw Value, even shape invalid yields nat0 when run without interruptions and enough allowance. It does not claim all physical starts admit or return. Actual successful Runs arbitrary input/schedule/grant/outcome (no typed or adequate grant premise). An actual no says only that this exact submitted graph/certificate tuple lacks the checked property, not that there is no matching or its submitted matching is not maximum. Even a genuinely maximum matching can be paired with a wrong cover. Cut/pre-entry/interrupt distinct. Unique uncut Returns price is componentwise sufficient under schedule none, both coordinates required; no arbitrary-schedule completion promise. The numeric uniform size/price bound is separate ongoing author work.

Reader page sentence: A returned 1 means that the submitted list is a matching of the submitted bipartite graph and no matching of that graph has more edges.

## Completed author price extension (after reader's statement-only review)

~~~lean
theorem no_iff_price (x:Value) :
    (¬ ∃ l r:Nat,∃ g m:Graph,∃ ls rs:List Nat,x=input l r g m ls rs ∧ CertGood l r g m ls rs) ↔
      ∃ p,Returns program x (.nat 0) p ∧ ∀ q,Returns program x (.nat 0) q → q=p

theorem canonicalReturns (l r:Nat)(g m:Graph)(ls rs:List Nat) :
    Returns program (input l r g m ls rs)
      (flag (validB (.nat l) (.nat r) (encEdges g) (encEdges m) (encNats ls) (encNats rs)))
      (certificatePrice l r g m ls rs)

theorem exactGoodPrice {l r:Nat}{g m:Graph}{ls rs:List Nat}(h:CertGood l r g m ls rs) :
    Returns program (input l r g m ls rs) (.nat 1) (certificatePrice l r g m ls rs)

theorem uniqueGoodPrice {l r:Nat}{g m:Graph}{ls rs:List Nat}(h:CertGood l r g m ls rs) {p:Pair}
    (hr:Returns program (input l r g m ls rs) (.nat 1) p) :
    p=certificatePrice l r g m ls rs
~~~
These extra theorems checked by Lean; no_iff_price applies to all raw Value (logical no branch has a unique uncut exact price). Cost author proved canonicalReturns actual Computes with a data-sensitive exact recursive tariff formula for all typed six fields (even invalid certificate), not only positive cases. Exact cost functions in cost/Cost.lean, explanation and hand size-only bound in cost/PRICE.md. Width/count inequality paper-derived, not kernel theorem; no physical runtime promise. Earlier independent reader explicitly reviewed the original section above, not these post-review additions.
