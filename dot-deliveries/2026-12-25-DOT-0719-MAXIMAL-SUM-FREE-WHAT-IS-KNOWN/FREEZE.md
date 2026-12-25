# Frozen small panel and expectations (before any enumeration)
Group elements labelled product of cyclic factors, addition componentwise modulo factor sizes. Ordinary validity forbids any a+b=c including equality and zero; distinct mode forbids only pairwise distinct a,b,c. Counts of labelled inclusion-maximal subsets, not orbits. Nine groups, all order <=9 (no larger than12). Two independently expressed validity/maximality routes: direct predicate on tuples with every one-point extension tested, and minimal forbidden-support masks and all valid masks with no valid one-bit superset. Verify lists exactly, not just counts. No further enumeration beyond frozen panel. Bounds: 60 s CPU/wall, virtual memory 256MiB, one process. No external code.

| Group | Expected ordinary | Expected distinct | hand basis |
|---|---:|---:|---|
| trivial |1|1|empty vs {0}|
| C2 |1|1|{1} vs whole|
| C3 |2|3|singletons nonzero; all pairs distinct|
| C4 |2|3|{2},{1,3}; {0,1,2},{0,2,3},{1,3}|
| C2² |3|3|pairs of three nonzero; add0|
| C5 |2|6|opposite pairs; six pairs of nonzero, four extend by0|
| C6 |5|12|ordinary odd triple and four maximal pairs; distinct four nonzero triples and eight pairs plus0|
| C2³ |7|7|seven nonzero-linear-functional cosets, add0|
| C3² |8|14|24 compatible nonzero pairs, each uniquely extended to triple, 8 facets; add0, plus 6 pairs of opposite line pairs|
