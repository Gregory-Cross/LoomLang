# Blind independent reader: replacing the Pell multiplication body

Standing: independent internal Dot reader, not the 0373 author's rewrite, no external review. Bound original 0353 PROGRAM.json and checker.py, E4 draft EDITION/CHANGES, patch 2 and review correction 2a were verified against the 0373 public-input manifest; see INPUT-CHECK.log. No author's 0373 findings, rewritten graph or run consulted. Original helper code and old successful tariff formulas came from checker.py; new mul tariff independently calculated from E4-b and patch's Product.quote. The derived price model is not a native run.

## One independent graph edit, no caller edit

Keep every original definition and every original caller untouched, including unused ladder. Replace just definitions.mul (old root s0, 103 written sites) with this three-site definition:

    {"parameters":["a","b"],"root":"s0","sites":{
      "s0":["prim","mul",["s1","s2"]],
      "s1":["local","mul.a"],
      "s2":["local","mul.b"]
    }}

The guarded descending ladder no longer reached from mul; retaining its definition deliberately tests a localized graph replacement and avoids attributing further savings to unused-code deletion. Other definition objects byte-equivalent upon reserialization, and same pool and declarations. New starts select a4-pair, not an E3 descriptor. This is a different programme and purchase; no promise of old trace or same-name identity preserved.

Natural-domain proof: a,b∈N. Old mul returns zero if either factor zero, otherwise calls ladder(min(a,b),1,max(a,b)), selecting field zero. The ladder with invariant (w floor(n/s), n mod s), s>0, follows recursion doubled step and weight until s>n; base (0,n). On return residual r<2s. If r<s unchanged; otherwise add w to quotient and subtract s from remainder, which is valid in naturals as r≥s. Thus the selected product is ab. New direct product returns ab by E4-b including zero. In the accepted positive d=13 path all product arguments are natural, and their complete ordered vectors and returned values were checked by the paired independent walk. General semantic equivalence is claimed only for sufficiently funded natural helper calls; not malformed/wrong-kind inputs (e.g. old a=0 guard may return zero without testing b's kind whereas primitive wrong-kind returns none), cuts, observations, ownership or actual physical cost. Old guard necessity for malformed inputs cannot be inferred away. New primitive retains two separately paid operand reads and original outer call, and argument evaluation remains ordered.

## Exact predicted price: full d=13 positive claim

Input uses (d,x,y,mode,a0)=(13,649,180,0,3), five complete-quotient rows [(3,4,1),(1,3,1),(2,3,1),(1,4,1),(3,1,6)]. Independent norm check 649²−13×180²=1; odd period fundamental negative (18,5), square gives (649,180). Expected successful pell.0(empty) both before/after.

E4-b natural mul: A=bits(a), B=bits(b), both at least one; R=A+B, p=bits(2(A+B+2)), T=8p, γ=2(AB+R). Work is A+B+R+T+γ = 4(A+B)+2AB+8p, construction bits(ab). Add two work for the helper's two local reads; one extra event/work for original outer call, and original argument expression prices are outside this body. Product.quote computes the same formula explicitly. The draft text says all earlier 25 rows keep prices. The walker interprets only successful natural path and directly sums those old event formulas plus the new mul event, instead of using the original author's meter. Executed under 1 GiB limit, not native.

| Scope | Original E/W/C | Replacement E/W/C |
|---|---:|---:|
| All 41 mul bodies, including zero guard before | 2417 / 17717 / 1564 | 123 / 2524 / 135 |
| Rest of successful execution, including each caller and its evaluated argument expressions | 802 / 5520 / 404 | 802 / 5520 / 404 |
| Whole run | 3219 / 23237 / 1968 | 925 / 8044 / 539 |
| New minus old | — | −2294 / −15193 / −1429 |

The complete ordered product args/results and individual body prices are in model.log. This proves neither a universally lower price nor that every allowance sufficient for one representation suffices for the other.

## Zero-price controls and one hand price

For a=b=0, A=B=1, R=2, p=4, T=32, γ=6, direct mul work42, construction1. Body adds two reads, so 3 events / 44 work / 1 construction; original first zero guard compares 0 to 0 (24 work,2 construction), reads both and returns literal zero (three work combined), hence 4/27/2. Direct mul costs 17 extra work in this case; cannot generally replace and claim low allowance compatibility. For a=0,b=3 the direct body is 3/50/1 against same old 4/27/2, larger work. For a=3,b=0 old must check two guards, 7/52/4; direct 3/50/1. For a=3,b=4, A=2,B=3,R=5,p=4, gamma=22, direct w=64 plus two reads=66, c=4: 3/66/4, versus old 73/549/49. Original helper has 41 body invocations in d13 including one (3,0); original outside-body event counts and cost exactly coincide across both graphs. All controls are model-body computations without outer caller and original positional prices, which must be added for a complete start.

## Exact native test boundary

Frozen OLD-START.json and NEW-START.json use independent generated concrete starts, full W,C each 1,000,000 and ordinary observer for planned native test. Hashes of script, graph, both starts, model and input checks frozen in FROZEN.sha256 before attempting a patched evaluator. Worker build identity pending; **new native evaluation NOT RUN at this stage**. Do not claim acceptance of the E4 draft or old record equivalence. E4-c changes formation names/records; draft patch's documented stand-in names retain older identities rather than fully realizing that provision. Review correction 2a imposes 8,000,000-digit physical output bound after hold before Stage; this is a build fault, not an allowance cut. Our small d13 case is within that width, but native agreement must be checked separately.

## Actual native comparison, added after model freeze

The coordinator supplied the patched draft evaluator local draft evaluator, SHA-256 8c273672173e14c2f5b393a74d2acec6d8576d7261010aee520a9848a8b201a7, and authorized its run. Both independent frozen starts ran sequentially on Linux by Dot with native_read.py, shared workshop build.lock exclusively held while each subprocess ran, 1 GiB virtual memory cap, 4.8-second child timeout and 128 MiB output file cap. Executable SHA verified before each run. No prior “NOT RUN” statement above was silently overwritten; it records the state at the time of model freeze.

| Profile | Exit/stderr | Terminal result | Paid events | Summed event debit W,C | stdout bytes |
|---|---|---|---:|---|---:|
| a3b-pair old | 0 / 0 bytes | pell.0(empty) | 3219 | 23237,1968 | 11569521 |
| a4-pair replacement | 0 / 0 bytes | pell.0(empty) | 925 | 8044,539 | 2955590 |

Both **MATCH** the frozen model predictions. Every private event was paid; one terminal public projection, no incomplete prefix. The sums were derived from the actual event debit pair fields, not row names or reported result alone. Captured original SHA-256 0d7b1f55a7d8124c7db6ce77874c8eae82e03e2f4c02f0c5bbc40b07e2c84bd8; replacement 470640e6a9a8e7c20cd6f4ffa9228cb6d8b4c796ee2f3bee5e8433fb149bdd19. The both empty stderr captures hash e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855. The independent file-based hash/price checks and all six original frozen-file hash checks succeeded. Source and run files remain unchanged. This is a particular completed comparison of paid totals and result on the experimental, patched Linux build, not installed/accepted evaluator evidence, full trace equivalence or confirmation of the draft's changed identity semantics. Zero helper controls remain model-only, except the single (3,0) invocation reached in this whole program; no native standalone helper run claimed.
