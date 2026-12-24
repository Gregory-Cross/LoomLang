# Second question, draft statement only
Can I certify a nontrivial idempotent residue modulo m? The supplied pair [m,e] gives modulus and purported witness.
For every admitted Value x and every actual returning run of the draft:
- x is exactly two naturals [m,e] with 1<e<m: returned value equals `orderOf ((e*e)%m) e`. Equality certifies idempotence and nontriviality; either other order tag rejects this witness.
- Otherwise returned value is none (invalid domain/shape).
A stopped run is not a no. A valid witness does not require existence of a nontrivial idempotent in every composite modulus; the checker is not a finder. Example m=6,e=3: 9 mod6=3 gives yes; m=6,e=2 would give no. Precise mathematical fact e²−e divisible by m follows from the equality. No evaluation, proof, exact price, or admission result for this second draft has been run.
