# Prime proof tree
prime.0(empty) establishes that the named integer n is prime for this
accepted certificate. truth.0 means this witness failed; it does not
establish composite. Nothing here generates a certificate.

This input is a tree: n=7, proposed generator g=3, and complete factorization
7−1=2·3. A row q,k,t supplies the prime q, multiplicity k and exponent
t=(n−1)/q for testing g^t mod n. Each q has its own recursive proof.
The leaf is prime 2. For 7, 3^6≡1, 3^3≡6, 3^2≡2 modulo 7.
The stored t is 3 and 2 respectively, not the resulting residue.
For 3, g=2 and the single q=2 has exponent 1.
Each tested proper factor of n−1 fails to give order 1; hence the order
of g is n−1. All nonzero residues are units, so n is prime.

Input 2 changes the first exponent t from 3 to 2; its witness is invalid.
The accept in input 1 and reject in input 2 are about the exact n and tree.
Try changing n from 7 to 8 without repairing the tree: expect rejection.
The answer does not assert a primality oracle for all inputs.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":"prime.0(⟨⟩)"}`, [8626, 630].
- [input-2.json](input-2.json): `{"result":"truth.0(⟨⟩)"}`, [1124, 86].

Run from root: `python -B examples/run.py 08-prime-proof-tree --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.
