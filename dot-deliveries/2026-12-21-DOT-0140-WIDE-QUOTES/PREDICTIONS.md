# Predictions before the modeled check

**SOURCE.** `METER.md` lines 7–9, 18–20 and 28–34 specify positive measured natural widths using `ell(0)=1`, a four-component provisional invoice, and no lookup or construction on shortfall. For positive widths `a,b` and `m=max(a,b)`, the predicted (A,R,T,W) are Add `(a+b,m+1,0,m)`, Sub `(a+b,a,0,m)`, Mul `(a+b,a+b,0,a*b)`.

**INFERENCE.** The source selectors should match all 147 ordered invoices, 49 per operation. Write C for total cost. A fresh meter at C−1 should stop with zero failed debit, preserve its entire accounting, and not call the counting callback; at C and C+1 it should pay exactly C and call the callback once with the committed accounting visible. This gives 147 shortfalls, 294 successes and 294 callback invocations in 441 payment requests. All nine inputs involving width zero should raise before a bill or payment, with no callback or fuel stop.

**INFERENCE.** With H=2^100+3, the largest charge is Mul(H,H): H^2+4H = 2^200+10·2^100+21; the largest balance is one more. Both have 201 bits; no value hits 256 bits. The smallest charges are Add(1,1)=5, Sub(1,1)=4 and Mul(1,1)=5.

**PROPOSED controls and predicted separation.** These change only the model, never the source:

- Widths as counts modulo 2^62: Add(2^62,1) changes from a known invoice to invalid width. Add(2^62+1,1) changes from charge 3·2^62+5 to 5; at balance 5 the genuine quote stops and the wrapped quote succeeds.
- Reversing the left/right widths in the Sub reservation: Sub(1,2) changes charge 6 to 7 and refuses at 6, while Sub(2,1) changes charge 7 to 6 and succeeds at 6. The unaffected A, T and W are identical in those two orders.
- Replacing product by maximum in Mul: (2,2) changes charge 12 to 10 and pays at 10.
- Dropping the extra reserved part in Add: (1,1) changes charge 5 to 4 and pays at 4.
- Comparing strictly at equality: Add(1,1) keeps charge 5 but incorrectly stops at 5.
