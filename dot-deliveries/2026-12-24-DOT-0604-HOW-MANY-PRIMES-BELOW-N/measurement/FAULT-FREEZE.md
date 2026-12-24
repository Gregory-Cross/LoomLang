# Four isolated source faults frozen before launch

Packed program SHA a000b5280b9757f564cb1e5fcd1b9496d1c59668e91d0727ec30659156c7e58d.
1. strike.s6 add→sub (p−p=0 rather than2p), N=5; healthy 2, mutant1 (strikes 2 too, leaves3).
2. sieve.s2 call lt→eq, N=5; healthy2, mutant3 (p=2 has square4<5 but not equal, so skips strike of4).
3. fold.s18 add→or, N=4; healthy2, mutant1 (combines two 1 counts by OR, loses multiplicity).
4. pack.s20 literal three→two, N=2; healthy0, mutant1 (bad 0 bit initially set).
Controls four boundary N=0,1,2,3 in initial frozen panel, expected0,0,0,1. Extra malformed tuple [] should return truth.0, not a natural count; frozen supplement. All definition faults preserve shape and modify one written row only. Same exact source decoder/evaluator, same grants and caps. No tuning by measured output.
