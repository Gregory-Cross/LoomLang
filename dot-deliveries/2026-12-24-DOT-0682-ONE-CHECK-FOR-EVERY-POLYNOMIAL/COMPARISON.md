# Frozen ten-case exact comparison

A=max(1,abs coefficients), old H=(A+2)^n; tighter grid uses H_k=(A+2)^k at each degree. F counts candidate monic factors, not complete bytes. Lift evidence fields unpacked: p,a and all coefficients of each lifted factor (n+s+2 naturals). The actual source packs the coefficients and stores p,a plus s (degree,packed) pairs. Producer grouping reason table is human audit only, not needed by verifier. Actual E4 native prices are whole run W/C, not model predictions; the source model matched them separately.

|Case|n,A|Old grid F|Tighter grid F|p^a|Factor degrees|Groups|Irred trials|Unpacked evidence nat fields/bits|Actual packed evidence nat fields/bits|Native W/C|
|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|
|p01|2,44100|3889972809|88205|11^5=161051|2|0|11|5/25|4/82|347445/15832|
|p02|4,10|1720051202|83546|5^4=625|2,2|2|10|8/27|6/94|312493/16875|
|p03|4,1|26732|368|3^3=27|2,2|2|6|8/24|6/56|150906/9885|
|p04|4,2|263682|1098|3^4=81|1,1,2|4|3|9/26|8/72|182014/11214|
|p05|4,1|26732|368|2^5=32|4|0|6|7/10|4/58|264401/15896|
|p06|5,2|4200450|1098|3^4=81|1,4|1|12|9/38|6/87|643261/37069|
|p07|5,3|39081252|2612|2^6=64|1,4|1|6|9/35|6/83|382483/22563|
|p08|6,2|550024298499|2147787|5^4=625|2,2,2|3|15|11/54|8/141|581247/31387|
|p09|6,1|3107875719|166743|2^6=64|6|0|14|9/12|4/97|1485263/83123|
|p10|6,3|30521484562503|15815863|5^4=625|2,2,2|3|15|11/50|8/141|592455/31700|

Each old-grid candidate needs two numerical q/r witness fields if delivered as in 0678, so those row counts imply at least twice as many natural fields (plus actual bit widths/framing). This comparison counts rows, not a lower bound for other formats. Prime-power certificates contain only O(n+s) coefficient fields, but checking irreducibility by trial may still be exponential in the worst modular degree. Recombination is exponential in s, not necessarily in n or coefficient bound alone; in this panel s≤3 and sparse group count was 0–4. For large s a more advanced exact recombination method may be valuable. No speed claim vs an actual polynomial library.

Native data were all 10/10 actual completed normal Linux offers, graph independently decoded, exact source-matched prior reference. Paid pairs and ordinary outputs matched the separate source model. See native and model JSONL, no raw event records.
