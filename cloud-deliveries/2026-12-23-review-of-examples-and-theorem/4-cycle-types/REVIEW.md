# Review of results 0318 and 0324: every cycle type has a permutation with inv = maj

Reader 4, finished Wed Dec 23 07:15:11 UTC 2026. Files here: EXPECTED.md, THIBON.md, thibon.py, shortproof.py, cert.py, leandefs.py and their logs, lean.log.

## Verdicts

| Subject | Verdict |
|---|---|
| The theorem | TRUE, proved here without citation or table (THIBON.md, section 3) |
| 0318, finite certificate | PASS WITH NITS: the proof is right and complete; its statements about the literature are out of date |
| 0324, original certificate | PASS |
| 0324, derivation from Thibon | PASS for the reasoning; the citation itself is unverified here (paper not opened) |
| 0324, Lean files | PASS WITH NITS for what the report claims. The theorem is NOT proved in Lean, and the report says so |
| ../short-proof/SHORT-PROOF.md | PASS, one small wording point |

**Can we use it?** Yes.
- As mathematics: state the theorem, give the short proof, say "known as a consequence of the literature", never "new".
- As a Loom example: better the short construction than the table. Input a partition; output w; the checks are that each prefix is an interval, that w is a permutation, and that its cycle type is the partition. No search. PROPOSED; cost NOT RUN.
- The 0318 certificate remains a good example of a finite certificate for a statement about all n: 37 rows, 197 edges, 636 small witnesses. It is no longer the way to prove this theorem.
- The Lean files: use only `Target` and the definitions of CycleType.lean. For a Lean proof, formalize the short proof; the finite files would not be needed.

## To correct first (append an erratum; the delivered folders stay as they are)

1. 0318/REPORT.md:41, LITERATURE.md:1 and :31, HANDOFF.md:1 ("statement NOT FOUND"). Proposed erratum: "Superseded by 0324: the theorem is a consequence of the count of unimodal permutations by cycle type (Thibon 2001). There is also an elementary proof without a table, see short-proof/SHORT-PROOF.md."
2. 0318/REPORT.md:3 ("the original review's specific finite certificate still unverified") and REFEREE.md:19 ("An entirely computer-free proof was not obtained"). Proposed: "The original certificate was verified in 0324 and again in this review. A computer-free proof exists: short-proof/SHORT-PROOF.md."
3. 0324/REPORT.md:37 ("use compact certificate for an elementary self-contained proof") and LEAN-PLAN.md:14 ("would have to formalize Thibon's generating-function argument or replace it with a direct elementary cycle construction"). Proposed: "Use the direct construction of short-proof/SHORT-PROOF.md. Items 1 (the cycle facts) and the partition bookkeeping of the plan remain; items 2, 3 and 4 fall away."
4. 0324/REPORT.md:3 ("complete compact finite graph ... successful kernel checks"). True statement by statement. Proposed addition: "No Lean theorem refers to the graph as one object: a row number in `row_i` and the state lists in `edge_i_op` agree only by name. That agreement was checked outside Lean."
None of these touches the truth of a result.

## A. The derivation (details in THIBON.md)

- Thibon's paper: NOT OPENED (network refusal, quoted there). Formula taken from 0324/LITERATURE.md. My count: 507 partitions, n = 1..14, 0 mismatches; three planted faults seen.
- Every step after the formula is proved in THIBON.md and was run on 4,095 words. The reversal cannot be left out: 24 of 32 words fail for n = 6.
- Literature, from search summaries only (secondary): a later paper restates a theorem of Gannon that gives 2^(l-1) unimodal permutations with prescribed numbers of cycles of prescribed shapes. It would give existence at once. The sentence "every cycle type occurs" was NOT FOUND.

**SHORT-PROOF.md, line by line (INFERENCE, plus shortproof.py).** I found the same idea independently, with the tent map in place of its mirror image; both programs give the identical valley for all 4,507 partitions of n <= 22.
- Images of 1 - 2^i/N and 1/N: right. 1 - 2^i/N > 1/2 needs 2^(i+1) < 2^k - 1, true for i <= k-2. 
- Distinct: needs 2^(k-1) - 1 > 1, true for k >= 3. Orbits k <= 64 checked exactly: distinct, disjoint, never 1/2, exactly two left points.
- Valley across blocks: right, because g is strictly monotone on each half and all left blocks come first.
- k = 2: 2m_2 places, reversal without fixed place, m_2 cycles. Right. The point 1/3 with m_2 places fails, as it must.
- One side empty: left side empty only for (1,...,1) (22 cases met), right side empty only for the types (2,...,2) (11 cases met). {v <= j} is then a first or a last piece of 1..n; the claim holds.
- Example (3,2,1): right.
- Wording: "for some c" should read "for some c with 0 <= c <= n", since both extremes occur.
- Plants, 138 partitions of n <= 10: no reversal, 79 fail; m_2 places, 67 fail.

## B. The finite certificates (cert.py, cert.log)

My derivation. Outer word w on 0..L-1, cut a, inner word t on 0..N-1 put in with values shifted by a; outer values >= a are shifted by N.
- Places and values are relabelled in the same way, so the cycle type is the union.
- Inversions: let c outer values >= a stand before the cut. Of the a small values, a-c stand before it, so c after it. Each of these 2c letters crosses all N inner letters: inv = inv(w) + inv(t) + 2cN.
- Descents: a descent of w at the cut disappears (d = 1 or 0); the joints give l (last outer letter before the cut >= a) at place a, r (first one after it < a) at place a+N; the j descents after the cut move by N, the inner ones by a. So maj = maj(w) + maj(t) - ad + al + (a+N)r + jN + a des(t).
- With D = inv - maj: D' = D(t) + (2c-j-r)N - a des(t) + D(w) + a(d-l-r), des' = des(t) + des(w) - d + l + r. This is PROOF.md section 1.
- With x = N - 2des, 2D = hN+z, put des(t) = (N-x)/2 and N = (N+L) - L: h' = h+2A-a, x' = x+L-2delta, z' = z+ax+2C-h'L. This is section 2.
- Growth: values a-1 and a (or a+N-1 and a+N) lie in two different cycles if the inner cycle holds both extremes; exchanging them joins exactly these two. If the outer letter's place is not next to the inner block, the two places are never neighbours; neighbouring values compare alike with any third value. So no descent changes, and inv changes by +1 or -1 by order. The joined cycle holds 0 and the new greatest label, because the cut is internal and the outer word is one cycle.
- Grammar: twos, then threes, then each m >= 4 as 4 + (m mod 4) and growths by 4, ones last. It gives every partition; the phases allow exactly these steps.

Checks:
- 5,361 outer words with cut and side, 1,196 distinct maps, the same counts as 0318 and 0324. 16,162 comparisons on real words, 0 wrong. Plants: A+1, all 410 wrong; growth sign left out, 166 wrong.
- 0318: all roots, 197 edges, goals and phases, 0 faults. The table printed in PROOF.md equals TRIMMED.json. All 1,196 constants in MAPS.json and all 636 edge witnesses are right.
- 512 words built through the graph (all partitions of n <= 14 and 5 larger, one with n = 66), all with the right type and inv = maj.
- 0324: cores 19 and 32, all 14 core inclusions, 30 rows (5 of them core), 140 written edges and 26 that follow from the cores: 0 faults, no edge without support. 138 words built (n <= 10).
- Plants on 0318: one state removed, 134 of 144 caught; the other 10 leave a true certificate (the table is not minimal, and the author doesn't claim it is). One edge changed, 189 of 197 caught; in the other 8 the new target is truly contained. An edge left out is caught. One used map constant +1: 146 of 146 caught. On 0324: a core state removed, and one added, both caught.
- A weak point the author also reports, and I agree: with the growth sign omitted the graph still closes. So the graph check alone is not enough; the constants must be checked on words.

## C. Lean (leandefs.py, lean.log)

Compiled with the public 4.19.0 release (its SHA-256 equals the author's): the five general files and all 72 finite files exit 0, no `sorry`, no declared axiom, no `native_decide`. 368 theorem texts, all "does not depend on any axioms". The author's 12 failures come from their 1 GiB and 5 s limits; with 4 GB and 120 s all pass. Plants: 4 altered copies of `edge_0_3` are refused.

What the theorems say:
| File | Statement in words |
|---|---|
| CycleType.lean | Definitions, the proposition `Target`, 5 examples. No theorem |
| StateAlgebra.lean | Two identities on integers: IF 2D = hN+z and x = N-2d, THEN the new x and z are as in B. Nothing about words |
| Reflection.lean, coverSound | If `cover src dst ps` is true, each listed target is `move s k` for some s in src and some five integers k. That k comes from a real word is not in the conclusion |
| Reflection.lean, goalSound | 2D = hN+z, h = z = 0 gives D = 0 |
| CertificateCore.lean, liftSupports | A property passes from sources to targets if the relation respects it. Pure logic |
| TrimEdge*, ChunkTrim* (197) | Each edge of the 0318 table: listed witnesses, words and constants pass the boolean test |
| TrimRoot* (8) | The root words have the type and satisfy the state equation |
| OriginalCore*, ChunkCore*, LastCore* (14 inclusions, four of them in pieces) | The same test for the two cores of 0324 |
| Structure* | 37 rows, each with a goal; each row number leads to an allowed phase |

Missing before `Target`: all of section B about words of any size (layer, growth, cycles), that `cycleType` gives the cycle type, a graph as one object, the grammar for partitions, the induction. REPORT.md:35 and LEAN-PLAN.md:7-12 say this. The report is honest: "PARTIAL", "NOT proved in Lean" in its first lines.
I compared every finite theorem's text with the table: 197 edges, 8 roots, 37 rows, 14 inclusions agree. The boolean test for a word uses the right formula: 971 words with constants inside the Lean texts, 9,710 comparisons, 0 wrong; it rejects all 103 growths if the sign is dropped.

`Target` says the theorem: for n > 0 and each list of positive integers with sum n there is a list of n different numbers in 1..n whose list of cycle lengths is a rearrangement of the given one, with inv = maj.
- Indices: words are 1-based, places in the list 0-based; `value p i` is p[i-1]. The default 0 is never reached for i in 1..n. For i = 0, natural subtraction gives p[0], and `majorIndex` excludes i = 0.
- Major index: i runs over 1..n-1, so the last place is never compared. Places count from 1.
- `isCycleRep`: the least label of a cycle, tested on 0..n-1 steps, enough because a cycle has at most n labels. `find?` searches 1..n, enough for the same reason; with bound n-1, 24 of 120 permutations of 5 come out wrong.
- `List.Perm` compares the lengths as a multiset. n = 0 is excluded; it would be true there too.
- The definitions translated literally agree with mine on all 874 permutations with n <= 6; Lean itself evaluated them on the 120 permutations of 5, with 0 differences. For n <= 6 `Target` is true by enumeration. CertificateCore.lean uses 0-based words; no lemma connects the two.

## NOT RUN
- Thibon, Gannon, Gessel and Reutenauer, Weiss and Rogers, Archer and Elizalde: not opened.
- The author's scripts (by rule). The author's 1 GiB and 5 s Lean runs were not repeated.
- A Lean proof of `Target`; a Loom program.
- 0324 words for n > 10; the author's sample up to n = 18.
- The comparison of the two graphs in 0324/REPORT.md:15 and the count "80 edges fail with goals only" in 0318/REPORT.md:13.

Lessons: before a finite search for an existence theorem, look for the largest easy family with inv = maj (here the words with interval prefixes) and ask which classes it meets; that question made 0318's table unnecessary.
New ideas: (PROPOSED) a Loom example that builds w from the partition by the short construction and checks it; a Lean proof of Target from the short proof, with blocks ordered by whole numbers over a common denominator; a rule for Lean finite banks to build one graph object and let each edge theorem refer to its rows by index.
