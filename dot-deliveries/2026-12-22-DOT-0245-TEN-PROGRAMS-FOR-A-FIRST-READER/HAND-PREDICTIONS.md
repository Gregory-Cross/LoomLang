# Before running: hand predictions and scope

All charges follow proposed E3-b, not any historical installed tariff. bits(0)=1; h(tuple/case)=1. Entry and each literal/local read cost (1,0); structural let/analysis cost no separate debit. W/C are logical counters, not time or RAM.

|Start|Hand calculation|Return / stop|Paid W,C|
|--|--|--|--|
|01|entry + input read|7|2,0|
|02|2 and 3 each have width 2; p=4; addition 4+3+16+6=29; entry + two reads|5|32,3|
|03|1+2 quote 1+2+3+16+6=28; 3+3 quote 29; four reads and entry|6|62,5|
|04|widths 1,3,4; tuple quote 8+3+1=12, C=4; entry and three reads|<1,4,9>|16,4|
|05|pooled tuple and input position 2; get q=2+2=4; entry, read, read|9|7,0|
|06|compare 2 and 5, widths 2,3, p=4; quote 5+3+16+1=25; two reads and entry|order.0(empty)|28,2|
|07|same comparison then only chosen branch's read|5|29,2|
|08|one C2 table multiplication body: three reads and two gets of (3,0) = 9; args and call add 3. Nested product costs 12+11=23. Each triple has two products (46), then same-width comparison (24,2); eight triple tests; final tuple has eight case contributions (1 each), charge (17,9); entry costs 1.|8 copies of order.1(empty)|578,25|
|09|entry/input/literal/call = 4. g(6,4): compare 36+2 reads=38, sub 37+2 reads then other local and call=41. g(2,4): compare 25+2=27; sub 32+2 then other local and call=36. g(2,2): compare 28+2 then return local=31. Five formed values, width or tag construction 2 each.|2|177,10|
|10|same start as 02 but grant (32,2), three paid unit events; arithmetic work adequate (29 remaining), exact size 3 insufficient by 1; no debit for attempted addition.|construction allowance stop|3,0|

Grants 1000/100 for complete cases; 32/2 in case 10. One ordinary logical result and predicted linked sample per start, not emitted records. Program 08 explicitly exhausts all triples of C2; it is finite, not a general theorem prover. Program 09 proves no universal law merely by running. Scope: no native execution, descriptor bytes not supplied. Source SHA verification must pass before model. Model limited to these forms and concrete cases. No other input. Written before any model run.
