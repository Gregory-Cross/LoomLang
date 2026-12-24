# 0548 decimal-digit hand addendum

The previous hand sheet interpreted “digits” as binary, consistent with price definition. This addendum deliberately covers n with **10, 11, 12, 13, 14 decimal digits**, not merely bit widths. Only stated chain cost definition used; no lead tables/results inspected. Arithmetic below is by explicit doubling and addition/subtraction chains, not searched values. F(L)=L(L+1)/2−1 lower bound from first attainment of every bit width. Every listed cost is a constructive upper bound; even-target detours that beat a *chosen* n chain would not contradict the law without proving C(n) lower.

## A. Scaled 191: genuine low-excess witnesses across decimal widths

Chain 1,2,3,6,12,24,48,96,95=96−1,191=96+95 costs 2+2+3+4+5+6+7+7+8=44=F(8)+9. Doubling j times from 191 constructs n=191·2^j with cost F(8+j)+9, then doubling once obtains 2n. These are exact construction costs of the exhibited lists, no optimality claim. Subtracting before last add costs one less than constructing192 then subtracting1; the signed detour scales without extra repeated correction.

| Decimal digits | n | 2n | j | bits(n) | witness cost n | witness cost 2n |
|---:|---:|---:|---:|---:|---:|---:|
|10|1,602,224,128|3,204,448,256|23|31|504|536|
|11|12,817,793,024|25,635,586,048|26|34|603|638|
|12|102,542,344,192|205,084,688,384|29|37|711|749|
|13|1,640,677,507,072|3,281,355,014,144|33|41|869|911|
|14|13,125,420,056,576|26,250,840,113,152|36|44|998|1043|

Check first decimal value: 191·8,388,608=(200−9)·8,388,608=1,677,721,600−75,497,472=1,602,224,128; remaining rows multiply by 8,8,16,8 respectively. No strict failure apparent from these lists.

## B. Power-plus-one: high-excess attempt at an even detour

Take n=2^k+1, a=2^(k−1). Powers only to a, form a+1 then add a+(a+1) to n. Fresh a+1 has bit width k; final n width L=k+1. Exact witness cost F(L)+k, one less than powers to 2^k then +1. Continuing by doubling yields 2n at F(L+1)+k. Try a different chain avoiding n: powers to M=2^k, form M+2, add M+(M+2)=2n. Here M+2 width L; witness F(L+1)+L, **one higher** than early-add path then doubling. An odd-odd detour (M+3)+(M−1) costs F(L+1)+2L+1 after extra 3, M+3 and M−1, worse. These are two meaningful even-target alternatives, neither defeats witness n.

| Decimal digits | k | n | 2n | bits(n) | n witness | 2n by n then double | 2n detour M+(M+2) |
|---:|---:|---:|---:|---:|---:|---:|---:|
|10|30|1,073,741,825|2,147,483,650|31|525|557|558|
|11|34|17,179,869,185|34,359,738,370|35|663|699|700|
|12|37|137,438,953,473|274,877,906,946|38|777|816|817|
|13|40|1,099,511,627,777|2,199,023,255,554|41|900|942|943|
|14|44|17,592,186,044,417|35,184,372,088,834|45|1078|1124|1125|

The potential high-excess regime matters because neither F(L) nor a hand upper bound on n excludes other much cheaper chains.

## C. Decimal all-nines: a high-excess multiplicative-pattern trial

This is still a pure straight add/sub chain, no multiplication primitive. Build 10^r from A=10^(r−1) through 2A,4A,5A=4A+A,10A=2·5A. Let w_r=bits(10^r); since 5A=10^r/2, stage cost = (w_(r−1)+1)+(w_(r−1)+2)+(w_r−1)+w_r = 2w_(r−1)+2w_r+2. For r=0..14 bit widths are 1,4,7,10,14,17,20,24,27,30,34,37,40,44,47. Summed costs P_r for r=1..14 are 12,36,72,122,186,262,352,456,572,702,846,1002,1172,1356.

For n=10^r−1, omit the last doubling of a=5·10^(r−1); instead create a−1 (same width w_r−1) then n=a+(a−1) (width w_r). This yields P_r+w_r−1; then doubling gives 2n at P_r+2w_r. A different even-target chain builds 10^r then subtracts2 to get 10^r−2, adds these to get 2n. Cost P_r+w_r+(w_r+1)=P_r+2w_r+1, again one worse. All intermediate sums are available and distinct (a−1 is above earlier 4·10^(r−1)).

| Decimal digits | n | 2n | w_r | n witness | 2n by doubling | alternative 2n detour |
|---:|---:|---:|---:|---:|---:|---:|
|10|9,999,999,999|19,999,999,998|34|735|770|771|
|11|99,999,999,999|199,999,999,998|37|882|920|921|
|12|999,999,999,999|1,999,999,999,998|40|1041|1082|1083|
|13|9,999,999,999,999|19,999,999,999,998|44|1215|1260|1261|
|14|99,999,999,999,999|199,999,999,999,998|47|1402|1450|1451|

No counterexample: none of these 15 genuine decimal-range cases produces an even witness below a rigorous half lower bound + bit width of target. Structured witnesses explain how early ±1 correction saves a digit but do not establish that arbitrary best even chains can be halved. The exact decimal range requested is now tested by hand, not silently substituted with binary width.
