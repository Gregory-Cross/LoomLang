# GCD with its reason: PASS as Linux author evidence
 
**Verdict.** The moved-side certificate is sound, complete in the evidence-existence sense, and has explicit negative outcomes. It is the smallest straightforward certificate check of the two tested encodings, not the cheapest way merely to answer a gcd query. Core Lean checked the mathematics and the two-counter allowance lemma. The exact final-E4 Linux reference agreed on every Commit of 25 complete starts and six one-unit-short starts. Not installed or accepted. A signed Loom engine, signed Loom tariff, Windows and compiled Loom: **NOT RUN**.
 
## The theorem, including what “no” means
 
Let `Divides(d,n)` mean `n=d·t` for a natural t. For g>0 test both zero remainders, then test exactly one line:
 
- s=0: a·u = b·v + g.
- s=1: b·v = a·u + g.
 
Other s fails. For g=0, return yes exactly for a=b=0, regardless of evidence. This is an iff for each representable natural input with no external stop and sufficient allowances. Negation gives each admitted semantic no. The displayed tuple contracts are the domain: malformed texts or other shapes are not asserted to yield a Boolean rather than an admission outcome. The concrete program returns natural 1 or 0.
 
**Proof.** With g>0, the remainders show that g divides a and b. Every common divisor d divides both products and hence their difference g whichever way it was written. By mutual divisibility this is gcd. At (0,0), 0 divides both zeros and every natural d divides 0; 0 is greatest in divisibility, not by numerical order. At (0,0) a positive proposal fails either equality, since both products vanish. With only a=0 the answer is b, certified by (s,u,v)=(1,0,1); with only b=0 use (0,1,0). The zero branch avoids entering a zero-divisor division.
 
**Converse.** Euclid now works entirely on natural sides. In the recurrence for (a,b) take r=b mod a, h=b div a if a>0. Induct on a; the witness for (r,a) with magnitudes u,v gives new magnitudes v+h·u,u. For a sign-0 identity r·u=a·v+g, substitute b=r+a·h to get b·u=a·(v+h·u)+g (sign 1). For the other sign, the same substitution gives the opposite orientation. Base a=0 uses sign 1. The true gcd already divides a and b. Thus every true proposal has a successful witness, but a wrong witness may turn a true proposal into a negative *certificate* result. At g>0, taking both coefficients nonnegative is not forbidden in principle; our existence argument ensures an opposite-sign or zero witness in this representation.
 
**Program connection.** In `postimage/gcd-program.json`, `main` reads the six tuple positions once, then calls `gcd`. The order branches express exactly the two clauses above, with `rem` obtained as position 1 of divmod. The two lets bind the products without recomputation. There is no fall-through from an invalid s to success. The program assertion uses the E4 interpretation of the named primitive sites (including frozen E3 compare/get) and their structural left-to-right branching, not a Lean theorem about the entire reader/compiler. A short allowance or a host stop does not change the mathematical certificate to false.
 
**Lowest terms.** For the offered (a,b,s,u,v), check b>0 and use the same predicate with g=1. This certifies exactly a coprime numerator and positive denominator given right evidence. It does not assert equivalence to some unoffered prior fraction. A zero denominator is refused by this wrapper; 0/1 is correctly lowest, with sign 1 and v=1.
 
**Inverse.** For (a,m,x,q), require m>1, x<m, then use (a,m,1,0,x,q). Acceptance says a·x = m·q+1, so x is the unique representative in [0,m) of the inverse residue. Conversely if (a·x) mod m=1 and x<m, q=(a·x) div m is a successful witness. To see uniqueness, for two inverses x,y, m divides a(x−y); multiplying the certificate equation for x by x−y shows m divides x−y, and their range forces equality. This makes no claim for modulus 0 or 1.
 
SOURCE · `Gcd629.lean` proves `exact`, `sound`, `complete`, `returns_no_iff` and the wrapper theorems in core Lean 4.34.0. `LEAN-CORE.log` lists only propext, Classical.choice, Quot.sound where used. The shipped proof contains no admitted result.
 
## Costs
 
SOURCE · Hand forecast: `FREEZE.md`, anchored by `FORECAST.sha256`; final last-lines-four E4 §E4-b and DIVISION-PRICE, plus frozen E3 §E3-b. Exact full-path arithmetic forecast: `EXACT-FORECAST.json` and `EXACT-FREEZE.sha256`, fixed before the 31-run panel. A preliminary wide input with a loose grant checked the resolved format before that panel; no claim of blinded full-program pricing. No forecast adjusted to match panel outputs.
 
| Method, same 64-bit input pair | Hand-counted math W/C | Linux exact W/C | Meaning |
|---|---:|---:|---|
| Moved sides | 11768/519 | **11928/527** | Verify signed-difference witness with naturals |
| Two coordinates per coefficient | 13770/775 | **13913/781** | Four products survive, including two zero-factor products |
| Euclid, no supplied witness | 1296/81 | **1341/81** | Recompute the gcd; two divisions on this pair |
 
Euclid’s hand line includes the four comparison operations named in the freeze. The certificate hand rows omit control compares and all other control rows; measured control residuals are 160/8 and 143/6, respectively. Euclid’s measured residual is 45/0. The two certificates differ by 1985 work and 254 construction on this panel. No inference that the ordering against Euclid is the same over every 64-bit pair. A zero-factor fast path could change the coordinate comparison, but this is the unmodified same-input test.
 
The signed branch uses two signed products and one signed addition. The separate surrogate in the freeze counts only natural-magnitude work after normalization, 11369/393 if the magnitude order is supplied, 11921/395 if it is obtained by a separate full compare. Neither includes sign reads/writes or tag construction. `docs/design/DESIGN.md` §16.6 fixes two signed rows and nonnegative remainders; actual signed arithmetic quotation, and even the signed zero-divisor edge, cannot be assumed. `REPRESENTATIONS.md` gives a shared notation and counted identical-scope bodies; `COUNTS.log` counts program/proof lines and resolved written sites separately. No assertion that future signed Loom costs exactly the surrogate.
 
Three desired signed lemmas, mechanically checked in the sidecar: `x−y=g ↔ x=y+g`; `−x+y=g ↔ y=x+g`; and the Euclidean coefficient transport `(b−a·q)·u+a·v=b·u+a·(v−q·u)`. The first two justify compiling one signed equality into two moved-side branches; the third makes Euclid's witness transport a single signed equation. `signed_sound` is a Lean counterfactual predicate theorem, not signed Loom execution.
 
## Exact prices and proved allowances
 
INFERENCE · For a completed path, read each exact quote pair from the E3/E4 row rules on its obtained operands and sum componentwise. A grant funds that path if and only if both totals fit. The induction `allowance_exact` in Lean states exactly that for a finite path: first prove the current quote fits, subtract it, and reduce to the suffix. This means exact total minus one on either axis must stop (possibly earlier on a different priced site); it does not assert equality between two physical machine schedules. The Python model derives path, arithmetic values, exact quote and both debits from the immutable generated graph and adopted rule formulas. The Linux log verifies the prefix and differences.
 
PROPOSED · Sufficient static grant without knowing which branch: for admitted input naturals of width at most D≥1, put t=2D+2. Use N·(10(t+8)², 2t+4); N is 55 for gcd, 58 for pairs, 62 each for fraction/inverse, by the written graph path max. Count each child of a let in sequence, one arm of a choice, and each consumed arg plus transfer and callee for a call. Each reached read/get/primitive/entry/transfer is one priced event. These graphs have no cycles except the separate Euclid benchmark, for which this specific static bound is not asserted.
 
Why the bound holds: original arguments are at most D bits; remainders are smaller than their positive divisor; products are at most 2D bits; summing at most four products plus g fits 2D+2 bits. In the written trees the worst pair path has only two products per side plus g. Constants and tuple field positions are below this bound. With a,b≤t, the E4 rows have R≤2t+4, p≤4t+4 since bits(x)≤x for positive x, T≤R+8p≤34t+36, and γ≤t²+6t+8: for full division use B≤t+1, K≤t; for mul use ab≤t²; for add/compare use the inherited E3 degree-one formula with factor 4p, or count its two sweeps within γ. Thus W≤t²+44t+48≤10(t+8)². Get's largest tuple index is 6; entry, local, literal and call are smaller. Construction never exceeds 2t+4. The bound is intentionally loose compared with exact measured allowances; no bound on host resource use follows. Adapter size constraints remain.
 
## Evidence lanes
 
- SOURCE · `RUNS.jsonl`: exact full/short forecasts, returned value or stop, per-record digest, program input digest, interpreter digest and elapsed nanoseconds. Actual site names/debits are compared to the independent arithmetic model in memory; no raw record is shipped. The public summary omits operation counts per run and stops’ site/request/deficit detail, retaining only the generic insufficient-allowance classification. The original internal aggregate before redaction was 15964 bytes, SHA-256 `76009242915f65d1fd586a31b48e94afc8b551696b95f2007a2ff665187747a6`, retained off the public branch. The initial failed Lean transcript’s internal scratch-path prefix is also removed (original 1290 bytes, SHA-256 `141bd6bd4b8392b4fbbd36367cad4a3d6586bcb9e23adbc030c11ccdce2bde30`). Wrong claim, bad evidence, invalid sign, nondivisor on either input, both zero/each zero, both denominator/modulus boundaries and out-of-range inverse all appear separately.
- SOURCE · `INDEPENDENT-READER.md`: page-only review independently checked 8/13 as lowest terms and 7 modulo 10 with candidate 3. It passed the natural-vs-signed explanation, not the tariff. Its wording suggestions are applied to this report; the frozen page itself remains byte-identical.
- SOURCE · `STAGE.log`, `BUILD.log`, `TOOLS.log`, `LEAN-CORE.log` and `COMMANDS.md`: all 697 staged public files rechecked. Applied the exact ordered Way A files and exact final E4 patch slices that affect reference source, in scratch; core proof does not depend on the shelf. No executable copy from prior Dot runs and no requested owner-side replay.
