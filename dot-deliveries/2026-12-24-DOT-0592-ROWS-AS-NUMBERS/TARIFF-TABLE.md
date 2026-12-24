# Numeric instantiation of the frozen tariff forecasts (not a whole-program fit)
Both forecasts use identical packed full-width XOR bound, two local reads, with actual C≤n. Our tuple columns count the old/new scalar helper bodies plus one tuple formation, not get/address/loop cost. The independent reader defines a different explicit unrolled row body of direct compare/literal or direct XOR, two actual gets at each index, then tuple formation. Both formulas are derived before measurement and neither predicts all the matrix checker fees. Reader's explicit get boundary is closer to the actual tuple representation, but still excludes loops and matrix/witness validation.

|n|author E3 helper+tuple|author E4 helper+tuple|reader E3 unrolled|reader E4 unrolled|packed E4 full-width W/C≤|
|--:|--:|--:|--:|--:|--:|
|1|34/4|26/3|38/4|34/3|23/1|
|2|67/7|51/5|75/7|67/5|27/2|
|4|133/13|101/9|153/13|137/9|39/4|
|8|265/25|201/17|317/25|285/17|59/8|
|16|529/49|401/33|661/49|597/33|95/16|
|32|1057/97|801/65|1381/97|1253/65|163/32|
|64|2113/193|1601/129|2885/193|2629/129|295/64|
|128|4225/385|3201/257|6021/385|5509/257|555/128|
|256|8449/769|6401/513|12549/769|11525/513|1071/256|
|512|16897/1537|12801/1025|26117/1537|24069/1025|2099/512|

Bit test/shift formula agreement: x&1 W=a+4+4bits(2(a+3)), C1; shr(x,1) W=3a+2+4bits(2(a+2)), C=max(1,a−1); shl(x,1)>0 W=3a+4+4bits(2(a+3)), C=a+1. Reader additionally computed far/near arbitrary shifts and x=0 special W16/C1. In direct width-n popcount, scan work sums at least 4a each iteration, giving leading 2n(n+1), construction sum includes shrinking shift results ≈n²/2. A row combine is linear width, a repeated popcount by shift is quadratic; this distinction is observed rather than contradicted by the complete checker table. The proof uses exact arithmetic parity, not natural add of rows.
