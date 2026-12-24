# Card 0626 — independent statement reader

**Verdict: PASS (bounded hand-statement model only).** No author program, page, test, input generator, proof, tariff or run record was inspected. I read only the specified STATEMENT.md. This is an independent Python mathematical-model check, not execution or review of the actual Loom implementation.

The statement's soundness follows because a proper assignment to k classes gives an upper bound k, and a k-clique has pairwise distinct colours in any proper assignment, giving a lower bound k. Therefore chi(G)=k. The empty case gives chi=0. This does not imply completeness for certificates of chromatic number; C5's proper three-colouring does not supply a triangle. Rejection does not refute the chromatic number.

## Protocol and results

- Seed 62620261224. freeze.py wrote full inputs, expected classifications, both independently encoded representations, and the hash before the checker was written or run.
- Frozen SHA256 e6f918f2d6036fdf3f13684796c62898b0681ab488c4f16748d7b203bb70c0e2.
- 200 graph draws: 120 planted-clique proper-colouring constructions (n from 4 through 16; k from 2 through n-1), each with a valid witness and one single-category defective witness; 80 arbitrary random graphs with a selected guaranteed non-edge, n distinct colours and false full-clique evidence.
- Eight cyclic single-defect mutations to planted graphs: wrong colour tuple length, loop, asymmetric deleted arc, out-of-range colour, monochromatic known edge, out-of-range clique vertex, duplicate clique vertex, missing clique edge (symmetric deletion).
- Five own controls: triangle+leaf correct, its false clique and false colouring, a correct C5 three-colouring with a false triangle, and the empty graph.
- Total 325 paired evidence cases, 650 records. The independent checker decodes packed rows by repeated divmod (the generator used shifts), maps both formats to directed arc sets and checks each mathematical condition with set membership, not a colouring search.
- 650/650 classifications agreed with the preregistered predictions. 325/325 format pairs agreed. Codes 1/2/3/4/5: 244/30/60/62/254 records, respectively. No mismatches.

## Limits

The model selects malformed-kind/size first, graph validity next, then colouring and clique evidence. The statement explicitly leaves combined-defect priority dependent on order; the frozen cases avoid competing categories. Classification of an overlarge packed natural or a plain entry greater than one could be read as row-shape vs graph validity; the model uses 3, but no test depends on that choice. The model uses JSON lists as tuple surrogates; it is not a Loom value decoder. No exhaustive search, native run, price/meter/stop probe, graph identity check, proof-kernel check or universal implementation claim. No comparison with an author output was made. The stated theorem itself is elementary and conditional on evidence validation.
Python 3.12.16
