# Independent pre-run forecast

I wrote ten expression trees from the pages, then used my own JSON site serializer to assign distinct names, not to evaluate programs. Both starts per task have identical programs, pools and all fields except admissions. Pool values have one name per natural; paired inputs differ.

|Task|Algorithm|First expected|Second expected|Page text that led there|
|---|---|---|---|---|
|T01|a + (b-a), truncated difference|11|13|LONG-LOOPS: The larger of a and b is a + (b − a).|
|T02|3*a + 2*b|26|18|WORDS: A product ... with 6 and 7 gives 42; EDITION E4-b product xy.|
|T03|If b=0 return 0; otherwise divmod and add one iff remainder nonzero|4|0|WORDS: Take them out with get at 0 and at 1. E4-b: x = yq + r and 0 ≤ r < y.|
|T04|shr x by k then and with 7|6|0|E4-b: shr is floor(x/2^y); and is digit by digit, without a fixed width. 90>>2=22, 22 mod 8=6.|
|T05|Compare x to 0; construct none with empty tuple, else option.1 with sub x 1|option.0(⟨⟩)|option.1(8)|SHEET: None is option.0(⟨⟩). MODEL: tuple [] and case option.|
|T06|Loop position i<n, add entry and 1 bit-mask to cumulative total|3|0|LONG-LOOPS: walk(i, sum, list, n) = if i < n then... and So carry what you have so far as a parameter. WORDS: bitwise digits.|
|T07|Loop until n=0; add n and 1 bit-mask then shr n by 1|4|0|WRITE: The loop is a definition that calls itself. WORDS: shr drops low digits. 45=101101 binary.|
|T08|While b nonzero recurse with b and divmod remainder|6|0|WORDS: divmod returns pair; EDITION E4-b definition. 48 mod 18=12, 18 mod 12=6, 12 mod 6=0.|
|T09|i=0, j=n-1 saturated. If i<j compare fields; mismatch returns 0; matching moves both inwards. At i>=j return 1.|1|0|LONG-LOOPS: Leave early. A branch may be another case_of. Also With the empty list n is 0 guided saturated length-1 check.|
|T10|Check b positive, r<b, and arithmetic equality a=b*q+r|1|0|E4-b divmod relation, mul gives product; WRITE compare answers order labels; RUN certificate example distinguishes bad certificate from false theorem.|

Shared assumptions: offered unary input and tuple reads valid; case_of may nest in a selected branch and can use a call argument but not as a primitive operand. Each site must have exactly one parent and every literal must name a pool entry (WRITE/MODEL). Names s0, s1 etc. E3 visitor material says multiplication/division unavailable, but E4 WORDS says Seven more operations of prim and E4-a explicitly says a4-pair covers the old and new rows; I followed the latter. MODEL's template provides all top-level members, profile changed to E4. I used 1,000,000 W and 100,000 C, far more than these short tests need (not a guarantee for arbitrary input sizes). I predict no refusals, but have not used a real Loom evaluator before this experiment. In particular I don't know whether literal empty tuple construction and nested arithmetic/compare in recursive call arguments encounter a further static checker restriction. For T09 no gets are reached on empty because 0−1 saturates to 0. Ordinary observation assumed; selection names main.s0, potentially unpriced, but SHEET says ordinary ignores selection. No record-generation cost prediction attempted; tasks do not require exact costs.

Pages read: START-HERE/TASKS, RUN, WRITE, ENDINGS, MESSAGES, RECORD, CHECK-A-RECORD, LONG-LOOPS, SHEET, examples README index, MODEL, E4 README, WORDS, descriptor and operative beginning/E4-a/E4-b rules. No shelf programs, other reader, web or implementation consulted. EDITION's record-specific remainder, MEMBERS and DIVISION-PRICE not necessary to write these programs.
