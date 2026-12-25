# Arithmetic invariant component
SOURCE: exact Program25Original.lean body_place at s22/s23 computes n*t+d (digits processed from the end), and body_poly s49/s51, s54/s56, s59/s61 updates A, B, C with a*2^u, b*2^u and a+b. The frozen FORMULA.md defines I=t^N−1, E=sigma*I, B=b0+2E.

INFERENCE (kernel checked independently in WidthMath.lean):
* place_step and place_mul_step bound both the product and committed accumulator increment; horner_bound and placed_bound extend the recurrence to all valid digit lists, in processing order. Reversal preserves length and digit validity. index_bound bounds sigma times the returned place.
* poly_budget_step keeps A+B+H·2^E ≤ K·2^(2E) and C+H≤K while subtracting a+b from the remaining coefficient budget H. The only additional hypothesis is u≤E. All quantities are natural; individual shifts and the intermediate partial totals are bounded by the nonnegative final totals.
* weighted_products establishes the unweighted combined product bound (A+B)^2 ≤ G²·2^(2E). Each nonnegative product term individually fits, including the two cross-products.
* square_budget_step spends weight w·G² from remaining coefficient-square budget H and replaces accumulators by A+w·(a*b+a*b), B+w·(a²+b²). Each is bounded by the combined budget; w=0 is included, with unweighted temporary bound supplied separately by G²≤K.
* magnitude_width turns x≤K·2^(2E), K<2^b0 into x<2^(b0+2E).

The arithmetic theorems do not prove E4 operational pricing, evaluator termination, admission, structure, or run exactness. For a full result, sound connection of each reached typed graph site to these recurrence hypotheses and the frozen price cap is still needed.

Command from workspace:
    flock <SHARED_LOCK> -c "ulimit -v 8388608; timeout 45 <LEAN_4.34> -j1 <SCRATCH>/lean/WidthMath.lean"

Run exit 0; audit uses only propext and Quot.sound. The first attempt had a type-inference error in magnitude_width; fixed by making the exponent argument explicit. No more than 8 GiB virtual memory and 45-second timeout for each run while holding shared build lock.
