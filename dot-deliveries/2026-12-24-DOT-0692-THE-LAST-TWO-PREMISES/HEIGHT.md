# Size before changing the checker

Starting from exact 0685 elementary bound, define a0=2A+1, V=2(a0+n)^n and h(a,V,0)=V, h(a,V,d+1)=(a+1)h(a+1,2V,d)+V. Use H'=h(a0,V,floor(n/2)). For monic F with non-leading coefficients bounded by A, F does not vanish at integers t≥2A+1; the geometric tail estimate gives |F(t)|≤2t^n. Each integer factor value then lies in [-V,V] at the d+1 consecutive points a0..a0+d, because its complementary integer factor is nonzero there. Successive synthetic divisions yield the height recurrence. 0692's source_coarse_height proves this for the exact signed input coefficients and actual convolution in Lean, with degree condition d≤floor(n/2).

Mathematically H' is sufficient; replacing H with H' in the source guard, centering, evaluation-base formulas needs a new exact source theorem and reader/source rebind. H' is a different bound, not a proof of the old H. Suggested new source height helper uses the recurrence above, exact naturals, no field arithmetic.

SOURCE old panel: bound 0682 CERTIFICATES.json and compare682.py. INFERENCE exact arithmetic in height-cost.py lifts each fixed base factor list to the least new p-power above 2H', checks product congruence and each smaller group (height or nonzero remainder). No Loom trace. Packed-bit count sums widths of n,p,a and each degree/packed polynomial integer at radix T=(n+1)M²+1. Omits F, tuple metadata and runtime cost.

| Panel | old exponent | new exponent | old packed bits | new packed bits |
|---|---:|---:|---:|---:|
|p01|5|16|84|238|
|p02|4|14|97|284|
|p03|3|13|59|189|
|p04|4|14|75|201|
|p05|5|20|61|183|
|p06|4|17|90|297|
|p07|6|29|86|318|
|p08|4|15|144|451|
|p09|6|32|100|415|
|p10|4|16|144|482|

Total 940→3058 packed bits (3.253×), each 2.68–4.15×, max482 bits. New evidence can remain tiny in absolute terms at these sizes. All ten mathematical checks accept; exact regenerated lifts in HEIGHT-COST.json. Some groups now require actual integer nonzero-remainder proof, not just height refusal. Price and native wall time NOT RUN. At larger degree this recurrence can grow far faster than original H; no blanket cheapness claim.

PROPOSED: worthwhile as a provable optional source design, not adopted or silently substituted. The original unmodified source theorem remains conditional on its own tight H. A future source card can instantiate the actual changed graph after proving every changed guard/helper; no changed evaluator was run here.
