# Two finite group tables: when do they describe the same group?
PROPOSED educational checker. We use labels 0,1,…,n−1; identity is 0.
Each table entry at row x, column y is the product xy.
Supply a table, a two-sided inverse for every label, and a proof of associativity.

## The group laws
The checker first checks a nonempty square table with all entries in range.
It checks both identity equations and both inverse equations at every label.
Associativity can be checked directly for all n³ triples.
Or give generators and a list that constructs each label from a previous label
times one of the generators, beginning with identity.
The checker checks all constructions and all labels, with no duplicates.
Now check (ab)g=a(bg) for every a,b and every generator g.
If associativity holds for third operand y, then
(ab)(yg)=((ab)y)g=(a(by))g=a((by)g)=a(b(yg)).
It holds for third operand identity, so by the supplied list it holds for every label.
This saves checking many triples when the generator set is small.

## "Yes" by a map
For two checked groups of the same order, supply a bijection M between their labels.
Check every pair: M(xy)=M(x)M(y).
The inverse exists as a set bijection, so this proves the groups isomorphic.
A missing label or duplicate image is refused before multiplication preservation.

## "No" by a number
Supply a positive k≤n and the two claimed unequal counts of labels of exact order k.
For each x repeatedly multiply by x, starting at identity.
The first positive exponent returning to identity is its order.
An isomorphism preserves identity and every power, hence all these counts.
If the counts really differ, the groups cannot be isomorphic.
For the cyclic group C4 the counts are one of order1, one of order2, two of order4.
For the Klein four group V4 they are one of order1, three of order2.
A certificate k=2, counts1 and3 proves they differ.
Their tables both have 4 rows and columns, so table size alone is not evidence.

## Where this certificate runs out
C4×C4 and Q8×C2, both order16, have 1 of order1,3 of order2,12 of order4.
They are not isomorphic: the first is abelian, the second is not.
Our current "no" certificate cannot express this difference.
A separate all-pairs commutativity proof and a noncommuting pair would suffice.
Failure to find a certificate says nothing about whether the groups are isomorphic.

## Try a small supplied table
SOURCE: Linux E3 reference evaluator from workshop0302, no accepted installation.
This packet includes start-C1-iso-1.json for the one-element group with itself.
Set E3 to the matching reference binary in this packet's directory:
```sh
E3=/absolute/path/to/build/evaluator
ulimit -v 1048576
"$E3" DOT0346/C1-iso-1 ordinary program-stdin "$(wc -c < start-C1-iso-1.json)" < start-C1-iso-1.json > record.jsonl
```
The final record gives isomorphic.0(⟨⟩); a successful negative gives nonisomorphic.0(⟨⟩).
truth.0 or option.0 is a refusal, not "no isomorphism".
Loom prices each paid step in work and new logical construction cells.
Running out of either resource or a machine limit establishes no conclusion.
The supplied checker verifies evidence; it does not search for a map or a group.
See RUN.md for replay and PRICE-TABLE.tsv for the finite cost comparison.
