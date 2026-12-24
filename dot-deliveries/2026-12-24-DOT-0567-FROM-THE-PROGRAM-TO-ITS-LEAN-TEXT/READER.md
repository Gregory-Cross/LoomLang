# 0567 page/code-only independent generated-equation reader

SOURCE read ONLY delivery/generate.py SHA b2c63b3271e97677731d17a1dda760b1aecbd3b079f4fb91c40d796c63e7082c and inputs/examples/13-code-distance/program.json SHA239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6. No generator execution, emitted Lean, author proof/result, Printer.inc or Meaning implementation read. Below are three independently hand-derived expansions from exact ordered definitions and sites, not kernel checked. Program has 38 definitions, zero-based eq0, xor3, weight9, entry check37. Program environment indices are zero-based; case arms prepend one payload binder, even if unused.

## 1. eq (index 0, 2 parameters)

Exact written s0 analysis of compare at s1, local operands s2 eq.a index0 and s3 eq.b index1. All order cases covered, 0→false(s4), 1→true(s5), 2→false(s6); pool truth choice count2 false tag0, true tag1, empty tuple payload. Environment in branch is [eq.s0.bj,eq.a,eq.b]; literals unaffected. Generated equation and hand-expanded body:

    def «body_eq» : Expr :=
      (.caseOf ⟨"eq", "s0"⟩
        (.prim ⟨"eq", "s1"⟩ .compare
          (.loc ⟨"eq", "s2"⟩ 0) (.loc ⟨"eq", "s3"⟩ 1))
        ⟨"order", 3⟩
        [(0, (.lit ⟨"eq", "s4"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))),
         (1, (.lit ⟨"eq", "s5"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))),
         (2, (.lit ⟨"eq", "s6"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)
    def «definition_eq» : Def := ⟨"eq", 2, .plain «body_eq»⟩
    theorem «eq_value» (vs : List Value) :
        program.value 0 vs = (ev program.value vs «body_eq») :=
      value_plain (d := «definition_eq») rfl rfl

This is an unfolding equation for exactly the AST body, arbitrary list vs subject to value/ev definitions. For two natural operands mathematical meaning is equality as truth case, with comparator order convention. It doesn't assert a Boolean result for any malformed or wrong-kind argument, nor termination/price/actual run for all arguments. In particular wrong-kind Compare case cannot be assumed order; source analysis has no other branch.

## 2. xor (index 3, 2 parameters)

Root s0 analysis on truth of call eq index0 at s1 with locals s2 index0,s3 index1. Truth0→natural1(s4), truth1→natural0(s5). Again branch payload prepended but not referenced.

    def «body_xor» : Expr :=
      (.caseOf ⟨"xor", "s0"⟩
        (.call ⟨"xor", "s1"⟩ 0 [(.loc ⟨"xor", "s2"⟩ 0), (.loc ⟨"xor", "s3"⟩ 1)])
        ⟨"truth", 2⟩
        [(0, (.lit ⟨"xor", "s4"⟩ (.nat 1))),
         (1, (.lit ⟨"xor", "s5"⟩ (.nat 0)))] none)
    def «definition_xor» : Def := ⟨"xor", 2, .plain «body_xor»⟩
    theorem «xor_value» (vs : List Value) :
        program.value 3 vs = (ev program.value vs «body_xor») :=
      value_plain (d := «definition_xor») rfl rfl

On bit inputs intended xor, but on natural2,3 this body returns1 (inequality flag), whereas unbounded binary xor 2 xor 3 happens also1; separating natural2,4 gives inequality flag1 but binary xor6. Hence generated equation is not a theorem of general bitwise xor, nor proof of binary input invariant; later application must establish operands are bits. It mentions recursive evaluator oracle program.value for the eq call, not a theorem replacing calls by mathematical functions.

## 3. weight (index 9, 4 parameters, recursion and branch shifts)

Parameters [X,n,i,w] indices [0,1,2,3]. Root s0 compares i,n at s1 (s2=2,s3=1). Less-than branch s4 recursively calls weight at index9. Its env is [weight.s0.b0,X,n,i,w], so arguments s5 X index1, s6 n index2, s7 add (s8 i index3,s9 natural1), s10 add (s11 w index4,s12 get(s13 X index1,s14 i index3)). Equal branch s15 local w index4 (payload binder for *that* branch is index0). Greater branch s16 false truth case literal. Preserve complete ordered alternatives and sites.

    def «body_weight» : Expr :=
      (.caseOf ⟨"weight", "s0"⟩
        (.prim ⟨"weight", "s1"⟩ .compare
          (.loc ⟨"weight", "s2"⟩ 2) (.loc ⟨"weight", "s3"⟩ 1))
        ⟨"order", 3⟩
        [(0, (.call ⟨"weight", "s4"⟩ 9
          [(.loc ⟨"weight", "s5"⟩ 1),
           (.loc ⟨"weight", "s6"⟩ 2),
           (.prim ⟨"weight", "s7"⟩ .add
             (.loc ⟨"weight", "s8"⟩ 3) (.lit ⟨"weight", "s9"⟩ (.nat 1))),
           (.prim ⟨"weight", "s10"⟩ .add
             (.loc ⟨"weight", "s11"⟩ 4)
             (.get ⟨"weight", "s12"⟩
               (.loc ⟨"weight", "s13"⟩ 1) (.loc ⟨"weight", "s14"⟩ 3)))])),
         (1, (.loc ⟨"weight", "s15"⟩ 4)),
         (2, (.lit ⟨"weight", "s16"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)
    def «definition_weight» : Def := ⟨"weight", 4, .plain «body_weight»⟩
    theorem «weight_value» (vs : List Value) :
        program.value 9 vs = (ev program.value vs «body_weight») :=
      value_plain (d := «definition_weight») rfl rfl

This is a recursive unfolding equation. For well-formed tuple X of n naturals, natural i≤n and w, intended result w+sum(X[i:n]); if binary entries, this is tail Hamming weight plus accumulator. To establish it, induction on n−i and in-range get proof required; for i=n returns w, i>n returns truth.false, not natural w; wrong-kind operands may yield none. For X values [2,3], i0,n2,w0, sum5 not Hamming weight2; binary invariant essential. For tuple shorter than n, get outside returns none rather than valid natural, so no universal weight claim from syntactic equation. Recursive exact value definition may be partial/option-valued or otherwise constrained by imported Meaning; not read, so no assertion of totality.

## Boundary

Generator reads ordered definitions and emits exact syntactic body & Def, Program, and one value_plain/value_ruled unfolding theorem per source definition with two rfl premises. For these three plain equations, the right side still calls ev with program.value; no substitution by mathematical intended function. A ruled version instead uses firstMatch/body and substituted environment, not present in selected three. Generator checks some shape and unique scopes, preserves written occurrence ids, rewrites branch/let environments and pool values, rejects disconnected/shared except repeated primitive child expression. It is not complete reader/admission proof: e.g. binary natural branch checks length/digits but not canonical highest digit1 or single-zero encoding; permits positive-width multiple zero spelling (int conversion collapses), and supports subset of definition identifier names. This is a transformation-domain observation, not a claim bound input invalid. Neither induction nor resource/observation/certificate soundness follows just from these equations. Independent exact output comparison and actual kernel run remain separate, not done here. No claims from uninspected imports; label these hand expansions INFERENCE.
