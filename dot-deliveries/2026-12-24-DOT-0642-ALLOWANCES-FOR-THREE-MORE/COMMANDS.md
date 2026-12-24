# Proposed command, with visitor recipe
Not an adopted change to examples/allow.py. Preserve the existing no proved number rows for 08/10/12. Add a draft-only entry for each using candidate.py, with exact count optional. Do not print draft as "enough". The separate script is the proposed addendum, no existing files changed. The inputs are the bound programme and public adapter in the card's base plus the explicitly listed allow-this-much owner/a-allow.patch's exact model, instrumented only for aggregate tariff categories.

Recipe (replace CARD_DIR by the verified input staging directory; these commands use the delivery files as working directory):
    python3 -B candidate.py CARD_DIR 08 CARD_DIR/inputs/examples/08-prime-proof-tree/input-1.json --count
    python3 -B candidate.py CARD_DIR 10 CARD_DIR/inputs/examples/10-pell-least-solution/input-1.json --count
    python3 -B candidate.py CARD_DIR 12 CARD_DIR/inputs/examples/12-irreducible-polynomial/input-1.json --count

These are ordinary E3 starts (a3b-pair), full base 8ba9ad8342462a56fa6176ba742d27f7528db4ee. The input adapter is examples/run.py from the base. Its shape rules are significant: prime tree q,k,t, recursively proof; t=(n−1)/q, leaf exactly true; Pell positive least solution, triples (m,q,a) and a full first period, a0=floor sqrt(d), plus means +1 and least positive solution; polynomial coefficients constant first, monic, signed, p=2/3/5/7, shift 0 or 1. Mathematically wrong but correctly shaped evidence can return rejection, and draft estimation should not decide validity. Wrong input type/shape is an adapter refusal, not a result. Model count is capped at 5,000,000 steps; it computes exact-price predictions in an author model, has no native safety or validity promise and can time out independently. If it completes, its pair is the suggested concrete run allowance; match actual reference result and price. If no count, no exact number. The command is a separate scratch prototype, not yet installed. Examples:
- 08 n=7 base input: draft W105996 C7996; exact model W8626 C630; observed native yes.
- 10 d=2 base input: draft W38304 C3272; exact model W5445 C433; observed native yes.
- 12 x²+2 base input: draft W18963 C1372; exact model W2897 C234; observed native yes.
- 12 modular claim: draft null / no proved number; count may complete, no invented allowance.

Reader's three examples were exact duplicates of primary rows 08-5,10-3,12-3. Replay separately under the draft grants: 48849/3694, 67767/5944, 22391/1618. Their model prices are respectively 4111/293, 7200/575, 3407/276. See EXTRA-NATIVE.log. The page-only reader could not derive these numbers and properly refused to certify them. This recipe fills the missing invocation, not a new proof or a second reader verdict.

Proposed supplemental sentence for shelf page: "A draft estimate may be displayed separately from a proved allowance; it is not a guarantee and its exact bound proof is still open. For one shaped input, --count reports a model count only if it completes." Keep the visitor sentences in PAGE.md with the input definitions above.
