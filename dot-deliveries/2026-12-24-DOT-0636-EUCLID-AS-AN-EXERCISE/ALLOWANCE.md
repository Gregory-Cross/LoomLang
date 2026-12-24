# A grant that always suffices (proof on paper, 13 lines)

Let n=a+b, m=bits(n) (bits(0)=1), p=bits(2(2m+2)), and grant
W=12+(n+1)(17m+16p+25), C=(n+1)(m+6).
Only admitted inputs (two naturals), sufficient physical resources, no interruption.
1. The entry costs 12/0: one entry, two local/literal/get sequences (5 each), one call.
2. Every recursive step subtracts a positive smaller argument; sum drops at least 1.
3. At most n+1 visits to definition g including its last visit.
4. Both arguments and differences have at most m digits; p bounds each row's p.
5. E3 comparison work ≤4m+4p+4, construction 2.
6. E3 subtraction work ≤5m+4p+2, construction ≤m.
7. Each visit has at most three comparisons, one subtraction, and eleven unit-work reads/call.
8. Hence work ≤3(4m+4p+4)+(5m+4p+2)+11=17m+16p+25.
9. Construction ≤3·2+m. No other node forms in g.
10. Sum over visits and add entry: the claimed pair covers all debits.
11. With holds affordable on both axes, the bound covers every unpaid reached pair too.
12. Existing checked Gcd.correct supplies exact ordinary completion at its exact price; the above bound covers that price.

For (15,6), this gives (4192,242), much more than exact (469,32).
This deliberately coarse upper grant is neither an exact price nor a physical resource/time guarantee.
