# Independent author-side hypothetical model errors
Frozen candidate mistakes before reading ACTUAL/MODEL output or checker source, and before searching TESTS for separating IDs:

M1. Reject n=2 even with a valid base prime certificate (wrong verdict: unknown).
M2. Accept n=1 as prime unconditionally (wrong verdict: prime).
M3. Accept a composite claim on a proposed divisor without testing exact divisibility, still require 1<d<n (wrong verdict: composite).
M4. Accept a claimed prime certificate for n>2 when factor rows omitted entirely, without checking product n−1 or generator order (wrong verdict: prime).
M5. On a prime certificate for n>2, ignore the witness's proper-order exclusions and only require the witness satisfies the full Fermat power, with the rest of the certificate intact (wrong verdict: prime for otherwise-invalid witness).

The mistakes are isolated changes to a hypothetical mathematical model, not changes to any executable or proof.

## Inspection results

Frozen initial note SHA-256: f9eab27e1164a96195fd7c24adccaef938e5dff380fe6da65162de7dea51d52b. Then searched 310+ TESTS entries by exact fields; read the earlier bound 0319 PROOF.md, section "Data and whole-certificate check", for the contract. No checker source run or edit. All stand-alone mistakes are defined as explicit hypothetical output behavior, not actual program mutations.

| Mistake | Existing separating TESTS ID | Exact expected | Wrong output | Hand derivation | Classification |
|---|---|---|---|---|---|
| M1 | p2 | prime | unknown | Input [2,["claim",0,["pcert",0,[]]]]. The n=2 empty leaf is the valid base by the proof; the hypothetical rejection is incorrect regardless of fuel here. | DETECTED by label |
| M2 | unknown1 | unknown | prime | Input [1,["claim",2,[]]]. This claim offers no evidence and must return unknown; n=1 is not prime. M2 unconditionally mislabels it. | DETECTED by label |
| M3 | bad-factor15 | refused | composite | Input [15,["claim",1,[4,4]]]. Both factors pass proper-factor range, but 4×4=16≠15 and 4∤15. The hypothetical range-only acceptance omits evidence. Although 15 is composite, this particular claim does not establish it. | DETECTED by label |
| M4 | p17-missing-row | refused | prime | Input [17,["claim",0,["pcert",1,[3,[]]]]]. Empty list violates nonempty rule and its product is 1 rather than n−1=16. The specified shortcut accepts it. | DETECTED by label |
| M5 | p17-fermat-only | refused | prime | Input [17,["claim",0,["pcert",1,[4,[[2,4,8,["pcert",0,[]]]]]]]]. Everything except proper-order witness is valid: 2^4=16; 2×8=16; child valid. 4²≡−1 mod 17, so 4⁴≡1, 4⁸≡1 and 4¹⁶≡1. Fermat passes but excluded power 8 fails; omitted check lets it through. | DETECTED by label |

M3 specifically means range-only factor acceptance (no exact equality retained), not deletion of a redundant modulus test while still checking exact product. M5 retains all other gates; g=4 lies in range, unlike g=1 controls, so it isolates the missing order test.

Checked baseline artifact coverage only after freezing choices. ACTUAL.jsonl has matching completed p2 and unknown1 (result prime.0 and unknown.0 respectively), and MODEL.jsonl has complete p2 and unknown1 for each E3/E4. No row for bad-factor15, p17-missing-row or p17-fermat-only in either current baseline artifact. Thus **5/5 existing test labels distinguish the hypothetical mistakes, only 2/5 have current baseline actual/model rows**. The other three are test-inventory coverage, not current execution evidence. Earlier bound proof is the source for hand answers, not an independent new E3 trial.

This is author-side desk evidence, not an independent external review, genuine mutation run, performance claim, or cryptographic suitability claim.
