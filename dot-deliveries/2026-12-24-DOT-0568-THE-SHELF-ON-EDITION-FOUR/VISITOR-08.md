# A certificate that a number is prime — draft for edition 4

Question: is 7 prime? We ask for a certificate, not a guess. In this example the answer shown by Loom is **prime.0(⟨⟩)**.

A certificate for n above 2 names a number g and a complete factorization of n−1. For each distinct factor q it supplies its positive multiplicity k, the integer t=(n−1)/q, and a certificate that q really is prime. Rows are in increasing q order. At 2 the certificate is the leaf.

For 7 the certificate says g=3 and the rows (q,k,t)=(2,1,3) and (3,1,2). The first row is the leaf 2. The second says 3 is prime by g=2, factor 2 with k1,t1 and the leaf 2. The checker verifies the product of prime powers is exactly6; it checks 3^6=1 modulo7 and 3^3=6, 3^2=2 modulo7, rather than merely believing the claims. It checks the same obligations recursively at3.

Why a yes proves prime: 3 is a unit because its sixth power is1. Its order divides6, and if a proper divisor were the order, it would divide 6/q for some prime factor q. Both corresponding powers are not1. Its order is therefore6 and the six residue powers are distinct units. Only six nonzero residues are available, so all six are units and 7 is prime. This is Lucas's primality criterion, conditional on full factorization and every recursive certificate (the Loom program checks these finite claims, not the mathematical theorem itself). For a general n, the identical argument uses n−1 distinct units.

### What edition 4 changes
Product and division with remainder are primitive operations. Modular multiplication takes the remainder of a product; exponentiation squares the base while halving the exponent by a right shift and inspecting its low bit. The proof-tree checks themselves are unchanged: complete factorization, exponent relation, recursive proof, generator bounds, and modular power tests. A wrong certificate is **not shown**, not evidence of compositeness. The underlying program also has composite and explicit unknown claim branches, but this visitor-facing shelf adapter takes prime claims only. Arbitrary ill-shaped values can end in admitted none rather than truth.0. A run that exhausts work/construction or meets a host limit is unknown, not a negative mathematical answer.

### The run, on Linux by Dot
For the exact shelf input 7, the old E3 form paid 8,626 work and 630 construction. The new E4 draft paid 5,734 and 383, yielding the same answer. Changing the first t from3 to2 yields truth.0(⟨⟩), not shown. The new form paid819 and61. A valid certificate for 1009 was beyond the old shelf's 64 MiB record cap in the measured old form (77,939,616 bytes); the new form finishes in 9,744,174 bytes, pays40,075 work and2,912 construction. Our separate streaming comparison bypassed the normal shelf's record consumer; it did not change that consumer's 64 MiB cap. Both programs completed under the separate streaming budget. This is a measured record-size crossing, not a claim the old mathematical program was unexecutable.

The human-facing data format and input adapter are the same as the shelf. program template programs/08.json plus cases and runner generate the exact a4-pair start. This is a draft for the next edition, not adoption, installation or a promise about every host's memory.
