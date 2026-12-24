# Frozen source-to-price gap inventory — programs 13, 09, 11

SOURCE: hash list INPUTS.sha256, 12 individually verified staged files only. Base prior 0637 output binding hash is 657732ecb8fa406d9f7b3cbaee41e5d03ca200114085b4e693841427d1194714. This is preparatory for the lead; not a claimed proof in card order ahead of 20. The exact headers below are transcribed from bound way-A/joins patches. They report prior source statements, not a fresh kernel run.

## 13 binary code distance

Way A series/02-code-distance.patch, Shelf/Code/Proved.lean, LoomE3.ShelfCode:

    theorem distanceRun (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs program σ v k o) (hy : o.result = .returned yes) :
        ∃ n G d w l, v = question n G d w l ∧ (∀ r ∈ G, Binary n r) ∧ Least n G d :=
    theorem enters_code (x : Value) : program.enters none x = x.ok program := by
    theorem returns3 : Returns program (question 3 [[1, 1, 1]] 3 (rows [[1], [1, 1, 1]]) (rows [[0, 0, 0], [1, 1, 1]])) yes ⟨4115, 256⟩ :=
    theorem refuses4 : Returns program (question 3 [[1, 1, 1]] 4 (rows [[1], [1, 1, 1]]) (rows [[0, 0, 0], [1, 1, 1]])) (.case truth 0 .empty) ⟨2293, 143⟩ :=

Also exact value-only helper statements:

    theorem pow2_value (m : Nat) : program.value 14 [.nat m, .nat 0, .nat 1] = some (.nat (2 ^ m)) := by
    theorem weight_value {n : Nat} {w : List Nat} (hw : w.length = n) :
        program.value 9 [row w, .nat n, .nat 0, .nat 0] = some (.nat (sumTo (at_ w) n)) := by

proofs-joined e4/03-program-13.patch, Shelf4/Code/Prices.lean:

    theorem oldXorBits_compute (a b:Nat) (ha:a<2)(hb:b<2) :
        Computes program [.nat a,.nat b] xorBody (.nat ((a+b)%2)) ⟨31,2⟩ := by
    theorem newXorBits_compute (a b:Nat) (ha:a<2)(hb:b<2) :
        Computes program [.nat a,.nat b] xorBody (.nat ((a+b)%2)) ⟨23,1⟩ :=

Same patch Shelf4/Code/Proved.lean, LoomE4.ShelfCode:

    theorem sample_yes : Returns program (sample13 3) yes ⟨4067,250⟩ :=
    theorem sample_no : Returns program (sample13 4) (.case truth 0 .empty) ⟨2269,140⟩ :=

Same patch Shelf4/Code/Same.lean:

    theorem same_yes (v:V3) :
        (∃ σ k o,LoomE3.Runs LoomE3.ShelfCode.program σ v k o ∧ o.result=.returned A.yes) ↔
        (∃ σ k o,LoomE4.Runs LoomE4.ShelfCode.program σ (lift v) k o ∧ o.result=.returned B.yes) := by

INFERENCE: two concrete exact prices, individual XOR exact prices (E4 reduces that helper), value/yes agreement and conditional run soundness are proved. None establishes uniform price or termination on wrong-but-shaped certificates. E3 proof for exact old graph and E4 graph's optimized helper are distinct; same_yes only existentially matches a yes, not price or total returning. Use exact graph target in theorem; do not borrow price dominance from same_yes. For the old graph as staged 0637 binary-helper/bound.py, plain claim ordinal 0, n,d naturals, G binary m×n, witness has binary length m coefficient and n word, W exactly 2^m n-bit rows. P=2^m−1, B=bits(max(6,n,m,2^m,d)), p=bits(4B+4); six count coefficients are in bound.py/PROOF.md. The proof obligation is an actual source-specific Computes/Returns construction for every such input (including false), with charged-site bounds; a pure quote-vector inequality is insufficient.

## 09 shortest finite walk

Way A clean/05-walk.patch, Shelf/Walk/FiniteSound.lean, LoomE3.ShortestShelf:

    theorem finiteWholeValue (q:Input) (a b:Nat) :
        program.value program.entry [q.encode] = some (finiteResult a b) ↔ finiteOK q a b := by
    theorem shelfShortestRun (q : Input) (a b : Nat) {σ:Schedule} {k:Pair} {o:Outcome}
        (hr:Runs program σ q.encode k o) (hy:o.result=.returned (finiteResult a b)) :
        Walk q.edges q.s q.t q.path ∧ cost q.path=(↑a:Int)-↑b ∧
           ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other :=
    theorem finiteReturns (q:Input) (a b:Nat) (h:finiteOK q a b) :
        ∃ p, Returns program q.encode (finiteResult a b) p :=

Adjacent NegativeSound/NoPathSound prove successful returns on negOK/noPathOK respectively, but these modes are outside frozen 0637 formula:

    theorem negativeReturns (q:Input) (v:Nat) (pre cyc post:List Nat) (hc:checkOK q=true) (h:negOK q v pre cyc post) :
        ∃ p, Returns program (encodeCert q (negativeCert v pre cyc post)) unboundedResult p :=
    theorem noPathReturns (q:Input) (hc:checkOK q=true) (h:noPathOK q=true) :
        ∃ p, Returns program (encodeCert q (noPathCert q)) noPathResult p :=

INFERENCE: finiteReturns gives some exact p only when finiteOK; no stated bound on p, no guarantee that wrong finite evidence returns. Right kind from 0637 PROOFS.md is finite mode, n≥1, endpoints 1..n, m directed edges with signed costs and endpoints in range, S/T/P length n, signed P, S/T natural, supplied path p indices natural. False evidence allowed; no no-path/unbounded mode. M includes all numeric input fields, D=bits(max(6,n+1,m+1,p+1,(p+3)*max(1,M))). Event vector is NINE['finite'] scaled by (1,n,m,p) in formulas.py. Need total Returns with price≤bill on full right-kind domain, operational price bridge, loop bounds/malformed-result propagation, and width invariants for signed components/accumulators. Existing finiteOK proof is the right mathematical result, not a metered sufficiency proof.

## 11 planar rotation certificate

Way A series/03-rotation.patch, Shelf/Planar/Proved.lean, LoomE3.ShelfPlanar:

    theorem rotationRun (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs program σ v k o) (hy : o.result = .returned yes) :
        ∃ n E R D F A, v = question n E R D F A ∧ (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧ EulerTwo n E R :=
    theorem enters_planar (x : Value) : program.enters none x = x.ok program := by
    theorem returnsTriangle : Returns program (triangle [[0, 2, 4], [1, 5, 3]]) yes ⟨11210, 694⟩ :=
    theorem refusesTriangle : Returns program (triangle [[0, 2], [1, 5, 3]]) (.case truth 0 .empty) ⟨4815, 322⟩ :=

INFERENCE: two concrete exact prices and the success soundness; no uniform price/termination. 0637 right kind: plan claim, n natural, m edge pairs endpoints<n, rotations n rows of natural indices (total R), 2m darts each 5 naturals, h face rows natural indices (total F), n forest rows of 3 naturals, root-self count z, M absolute max all numeric fields. False certificate of same shape allowed, plan obstruction/nonplan excluded. D=bits(8*max(5,n,m,h,R,F,M)+8). ELEVEN vector scaled by (1,n,m,h,R,F,z,zn,zm,zh). Need actual ordered loop/guard induction incl nested rotation/face sum and euler count, not merely a dot product on an assumed bounded trace.

## Common exact-price bridge

SOURCE 0637 AllowanceLemmas637.lean already proved local E4 cmp_bound/add_bound/sub_bound, get_any_bound, length_any_bound, case_bound, tuple3_bound, count_sum (provided count and per-row premises). Do not restate these as source closure. E3 Rules.lean defines Computes as: for any continuation, surplus balance b and prefix t, the expression reaches its return value leaving b after paying p. Thus source-specific inductive Computes proofs (or an equivalent proven tagged derivation) establish both termination and exact price. To derive a sufficient grant, use Returns at k with p≤k; entry/admission/schedule must match exact graph and none schedule. The specific prior Price631 tagged-to-Returns mechanism is the natural reusable junction. Missing for 13,09,11 is the induction actually building this source-specific derivation on their domains with row count and width evidence. These are not yet theorems of this card.
