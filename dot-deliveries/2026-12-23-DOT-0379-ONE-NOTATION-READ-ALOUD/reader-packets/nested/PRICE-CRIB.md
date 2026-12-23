# Common E3 price crib (SOURCE bound EDITION §b)
Entry, local/read, literal/lit, ordinary call each 1/0. A call has no separate callee entry charge. Structural let, choose/analysis, rule selection pay nothing themselves; children/selected body still pay. A self-tail call is the ordinary call row with replacement (no new special price).
a,b = bit widths of natural operands, m=max(a,b), p=bits(2(a+b+2)), bits(0)=1. h(v)=natural width, else1.
- add: a+b+3(m+1)+4p / bits(x+y).
- sub truncated at zero: 2a+b+2(m+1)+4p / bits(max(x−y,0)).
- compare: a+b+4+4p (+2m when equal widths) / 2. Order 0 less,1 equal,2 greater.
- tuple j fields sum h=s: s+j+1 / j+1. make case payload v: h(v)+2 / 2.
- get tuple index i: 2+bits(i) / 0, length j fields: 1+bits(j) / bits(j). Field index begins 0.
- wrong-kind arithmetic/get or outside get: h(left)+h(right)+1 / 0; length wrong kind h(v)+1 / 0; none.
An operation obtains children first left to right. Only branch selected runs. Price on committed formation even when equal content shares name. No charge for refused event; paid prefix remains. If work is short, add/sub can quote exact W with C unknown (null), possible width set from a,b: add {a+1} if a=b≥2 else {m,m+1}; deficits from available C. Thus C deficit may be exactly zero even when exact result width unknown. Ordinary observation result/stop/failure; pre-entry refusal is separate. Work first if both short. B14 prohibits direct/let-peeled analysis in arithmetic/get/length operands; explicit call boundary is priced. 
