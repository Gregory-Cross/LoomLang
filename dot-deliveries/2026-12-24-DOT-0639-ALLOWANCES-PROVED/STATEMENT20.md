# 20 bounded packed colouring — frozen intended theorem
SOURCE 0631 PriceJoin631.lean: theorem priced_exists (x:Value): ∃ p, Priced program (.enter x) (.nat (mainCode x)) p
SOURCE 0631 PriceJoin631.lean: theorem priced_iff_returns (x:Value)(p:Pair):Priced program (.enter x) (.nat (mainCode x)) p ↔ Returns program x (.nat (mainCode x)) p
SOURCE 0631 Price631.lean: theorem nK_grant_returns {P x v p xs n k} (h : Priced P (.enter x) v p)
 (hs : debitSum xs = p)
 (ht : ∀ a ∈ xs, a.2 ≤ nKTariffs n a.1)
 (hc : ∀ i, eventCount i xs ≤ nKCounts n k i) :
 ∃ o, Runs P none x (nKGrant n k) o ∧ o.result = .returned v ∧ total o.trace = p
Gap: the exact packed graph source-specific construction of a count-bounded and width-bounded bill, with actual price equality. No new source graph.
PROPOSED theorem: right-kind is a tuple [n,k,r,c,q], n,k natural k≤n, lists r,c,q of naturals lengths n,n,k, each row<2^n and all colour/clique numbers have width ≤bits(max(n,5)). Does not assume the certificate is mathematically correct. Then ordinary unmarked logical run returns the exact code under nKGrant and total paid pair ≤nKGrant. If proof easier on narrower valid evidence, label that scope explicitly and do not claim full formula on all bounded fields.
For a person: A=n(n−1)/2, B=k(k−1)/2, r=max(1,n), l=bits(max(5,n)), p=bits(4l+4). Multiply counts by tariffs, sum each axis:
unit 115+105n+42k+66A+33B at (1,0);
get 5+5n+k+5A+3B at (2+l,0);
length 4 at (1+l,l);
compare 31+21n+9k+9A+5B at (4l+4+4p,2);
row compare n at (4r+4+4bits(4r+4),2);
subtract 4n+2k+2A+B at (5l+4p+2,l);
shift-right 2n+3A+B at (3r+2l+4bits(2(r+2)),r);
AND n+3A+B at (r+4+4bits(2(r+3)),1).
Known prior five sizes exact measured ratio ≤1.48W/1.43C. No physical memory/time or arbitrary malformed bound. Need kernel source-to-cost premise join. 20 first.
