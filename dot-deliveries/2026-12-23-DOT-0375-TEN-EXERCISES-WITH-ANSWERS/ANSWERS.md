# Answers to the ten exercises (read after trying them)

INFERENCE: hand prices from the bound Edition 3 and newcomer sheet, checked on the Linux reference evaluator. Pairs are work / construction. All starts below are complete JSON, not invented Loom syntax. The linked example files use a deliberately fixed arrangement of sites; equally correct arrangements can have different prices. The expected price was calculated before the run (PREDICTIONS.json).

## 1. Say the price first
[Complete answer](starts/e01-three.json). The only changes to first.json's arithmetic are the input name `three` and value 3, and grant W32/C3 (we also give the start a different key). Both operands have two binary digits; m=2, p=bits(12)=4. Add: 2+2+3·3+4·4=29 work, result5 has three bits, C3. Entry and two reads pay (3,0). Full price **(32,3)**, result5, exact grant leaves (0,0). This is the known sum case used again in exercise5.

## 2. Only one branch
[Input 6](starts/e02-6.json) uses sites look=case_of(test,order,[[0,low]],rest); test compares local main.x with literal six; low is literal six, rest is local main.x. Different sites for each read; only one return executes. The first equal-width comparison at x6 has a=b=m=3, p=bits(16)=5, W=3+3+4+20+6=36, C2. Entry, two comparison reads, chosen read total4 work, no construction.
| Input start | Result | Paid |
|---|---:|---:|
| [2](starts/e02-2.json) |6|29,2|
| [6](starts/e02-6.json) |6|40,2|
| [9](starts/e02-9.json) |9|35,2|
The comparison alone prices 25/2,36/2,31/2 respectively. Paid branch has low for input2, rest otherwise; case_of is structural.

## 3. A loop with a base
[Sum for input3](starts/e03-3.json). Main calls sum with its obtained local main.x (the callee parameter is sum.n). sum's root looks at compare(n,0); equal branch returns pooled zero; otherwise add a local n to the result of calling sum on the obtained subtraction n−1. This is returning self recursion, not a jump: the outer addition still waits. Each nonzero argument decreases by1, hence reaches zero.
| Input | Result | Paid | Paid calls |
|---|---:|---:|---:|
|[0](starts/e03-0.json)|0|30,2|1|
|[1](starts/e03-1.json)|1|107,6|2|
|[3](starts/e03-3.json)|6|276,18|4|
Price reasoning: entry + main local + call = (3,0), no second entry per call. Define P(n)=paid body of sum. Base P(0)=(3,0)+compare(0,0)=(27,2) (two reads and result literal). Nonzero P(n)=(6,0)+compare(n,0)+sub(n,1)+P(n−1)+add(n,(n−1)n/2), where compare/sub/add here denote only their quoted prices. Six work: two test reads, head read, two subtraction reads, recursive call. P(1)=(104,6), P(2)=(188,11), P(3)=(273,18). Add main (3,0). Four paid calls at n3 include main→sum and the three returning recursive calls.

## 4. Go through a tuple
[Three-field start](starts/e04-1.json). Main calls walk(t,0), walk compares i with length(t); equal → literal zero; otherwise get(t,i)+walk(t,i+1). Distinct reads of t and i are needed because occurrence sites, not variable names, identify written reads. The actual graph in the start shows each. For t length j the invariant while walk(t,i) enters is 0≤i≤j. Each recursive call increases i; at i=j no get is reached. Sum from the end gives a proof by induction on j−i.
| Input | Result | Paid | get visits |
|---|---:|---:|---:|
|[⟨⟩](starts/e04-0.json)|0|33,3|0|
|[⟨2,5,2⟩](starts/e04-1.json)|9|325,30|3|
|[⟨1⟩](starts/e04-2.json)|1|118,8|1|
Main costs (4,0): entry, two argument reads and call. Body price B(t,i) includes length quote L=(1+bits(j),bits(j)), compare(i,j) and fixed two reads. Base adds one result read, so B(t,j)=(3,0)+L+compare(j,j). Nonbase B(t,i)=(8,0)+L+compare(i,j)+get(i)+add(i,1)+B(t,i+1)+add(t_i,Σ_{k>i} t_k), where get(i)=(2+bits(i),0), and add/compare are quotes. The eight fixed units are test's two reads, get's two reads, recursive tuple read, two inc reads and call. For [2,5,2], B(3)=(34,4), B(2)=(133,12), B(1)=(227,21), B(0)=(321,30), plus main (4,0). Length forms new number and compare forms a case on each reached visit; construction still charged when equal. Duplicate 2 is one pool value, not two names, but both field positions are visited.

## 5. A proper stopped ending
Use exact answer from1. Before the addition the earlier paid prefix is (3,0). Both 2 and3 have two bits; any two such numbers sum to 4…6, width3, so requested construction is exact even when work is too short to read digits. Arithmetic quote (29,3).
| Start and initial allowances | Ending | Top-level requested | Deficits | Paid in all | Left |
|---|---|---:|---:|---:|---:|
|[W31,C3](starts/e05-work-0.json)|work stop|29,3|1,0|3,0|28,3|
|[W32,C2](starts/e05-construction-1.json)|construction stop|29,3|0,1|3,0|29,2|
|[W31,C2](starts/e05-work-2.json)|work stop|29,3|1,1|3,0|28,2|
|[restored W32,C3](starts/e05-restored.json)|result5|29,3|0,0|32,3|0,0|
The request in the table is the top-level requested field: the earlier Quote fragment at a work stop can be [29,null] before the width evidence settles the request to [29,3]. All three stops have event_debit=[0,0], not the deficit. Construction-only refusal may first hold work and size result, then release the work hold; it does not commit a charge. Normal stop is not an invalid JSON/start and process exit0 does not by itself mean returned value.

## 6. First matching rule
[Some7](starts/e06-0.json). pick parameters p; rules:
 first patterns [[con, option, 1, [[var,v]]]], body found;
 second patterns [[var,other]], body nothing.
These are shorthand for the actual quoted JSON in the link. found is local pick.r0.v, nothing literal zero. A variable rule matches everything, so if written first, later option rule isn't tested. In that reordered file the unused first rule variable name changes with ordinal; check the actual variable references.
| Input / order | Ending | Paid |
|---|---|---:|
|[option.1(7)](starts/e06-0.json)|7|4,0|
|[none](starts/e06-1.json)|0|4,0|
|[plain7](starts/e06-2.json)|0|4,0|
|[plain7, first rule only](starts/e06-no-rule.json)|failure (pick,[7])|3,0|
|[option.1(7), catch-all first](starts/e06-reverse.json)|0|4,0|
Entry, local argument read, call are paid (3,0) even on failure; other starts additionally one selected result read. Matching itself is structural, not free execution of multiple bodies.

## 7. A certificate, not a search
[Valid witness start](starts/e07-6-3.json). Main nests two lets bound to sites n,q; each gets the input tuple field via a local input and literal zero/one. Root final look compares q+q with local main.n, equal branch literal true otherwise false. Pool holds the cases truth.1(empty) and truth.0(empty). The example tests supplied q only.
|Input|Ending|Paid|
|---|---|---:|
|[⟨6,3⟩](starts/e07-6-3.json)|truth.1(⟨⟩)|80,5|
|[⟨6,2⟩](starts/e07-6-2.json)|truth.0(⟨⟩)|80,5|
|[⟨7,3⟩](starts/e07-7-3.json)|truth.0(⟨⟩)|80,5|
Fixed work15: entry1, two field acquisitions each (two reads + get3)=5, two q reads, n read, selected literal. Add q+q quote29/3, compare2q,n quote36/2 on these values. Total80/5. Rejecting q2 for n6 does not rule out certificate q3.

## 8. Why a yes is right
[Triple checker](starts/e08-6-2.json): add two q reads, then a third q read; compare with n, keep true only on equality.
Paper proof under the input assumption:
1. Each get obtains exactly the intended whole-number field, and the two lets bind those values.
2. The two addition events form the exact natural (q+q)+q=3q.
3. Compare returns order.1 exactly for equal natural operands; only that branch returns truth.1(⟨⟩).
4. Therefore a yes implies n=3q for this input certificate. A no rejects this q; a stopped ending gives no verdict. This is not proof of behavior on other shapes or of the reference implementation.
|Input|Ending|Paid|
|---|---|---:|
|[⟨6,2⟩](starts/e08-6-2.json)|true|114,8|
|[⟨6,1⟩](starts/e08-6-1.json)|false|93,6|
|[⟨7,2⟩](starts/e08-7-2.json)|false|114,8|
|[⟨0,0⟩](starts/e08-0-0.json)|true|88,4|
Fixed work16 adds one q read to previous arrangement. For 6,2, quote add(2,2)=29/3, add(4,2)=33/3, compare(6,6)=36/2, plus16 gives114/8. Other rows substitute their exact widths and result widths.

## 9. Give a bound before running
Let b≥1 bound the input whole-number widths. Let B=b+2. The widths of q+q and 3q are ≤b+1 and b+2 respectively. Every compared or added natural here has width ≤B and p≤bits(4B+4). Each quote for add costs ≤5B+3+4bits(4B+4) work; compare costs ≤4B+4+4bits(4B+4), at most the same cap for B≥1. For the exact arrangement (not any program computing 3q), overhead16 as above, two adds and one compare:
 W≤16+3(5B+3+4bits(4B+4)),
 C≤(b+1)+(b+2)+2=2b+5.
At b=3, B5 and bits24=5, cap per quote48, grant **W160,C11**; a tighter work cap can use compare's separate formula and gives156. This bounds all valid described starts, not physical CPU or RAM capacity. It follows from each width and definite reached-event count; testing three inputs only sanity-checks the reasoning.
|Input/allowances160,11|Ending|Actual paid|
|---|---|---:|
|[⟨6,2⟩](starts/e09-6-2.json)|true|114,8|
|[⟨7,2⟩](starts/e09-7-2.json)|false|114,8|
|[⟨7,7⟩](starts/e09-7-7.json)|false|128,11|
Last actual construction reaches bound, work remains. Same grammar only: adding unused syntax or extra reads doesn't automatically satisfy this bound.

## 10. A checker of your own (one worked example, not the only answer)
I check a claimed total of a tuple, with input ⟨t,n⟩ where t is a tuple of natural numbers and n a natural. First two lets extract t,n by position. Use the walk definition from4, call walk(t,0); compare its returned sum to n and choose the pooled true/false case. This checks a proposed total, not a general arithmetic solver.
Proof: for i=j, walk returns0 (empty suffix); if i<j and recursive result is sum of fields from i+1 to j−1 then get retrieves field i and add yields precisely the suffix from i to j−1. By induction on j−i, walk(t,0) returns the total; only equal compare gives yes. Thus true certifies the claimed total under the shape/natural premises, false rejects the claimed total, stopped is unknown. Termination for valid input follows because i increases within finite j.
| Input | Ending | Paid |
|---|---|---:|
|[⟨⟨2,5,2⟩,9⟩](starts/e10-0.json)|true|377,32|
|[⟨⟨2,5,2⟩,8⟩](starts/e10-1.json)|false|377,32|
|[⟨⟨⟩,1⟩](starts/e10-2.json)|false|69,5|
|[⟨⟨⟩,0⟩](starts/e10-3.json)|true|69,5|
|[valid witness but W376/C32](starts/e10-stop.json)|work stop|376,32|
Exact price is (16,0)+B(t,0)+compare(Σt,n), where B from4. For valid 9, B321/30, compare40/2, total377/32. On stopped run final literal is unpaid, none of these stops establishes the certificate's truth. Conservative general bound optional: let j=len(t), b bound widths of each field and claimed n, B=b+bits(j), U=5B+3+4bits(4B+4). Every suffix sum and index fits B, each add/compare work ≤U. Base walk W≤4+B+U; every nonbase W≤11+2B+3U. Outer checker W≤16+U. Hence W≤20+B+2U+j(11+2B+3U), C≤j(3B+2)+B+4. For j3,b4 use formulas or sharper widths, but the bound is conditional on declared j,b and this exact graph, not universal fixed fuel.
A good alternative choice remains one of the five exercise suggestions: maximum, sortedness, quotient/remainder, matching tuples, or the total above. Start with a small independent certificate check and proof, not a broad solver.
