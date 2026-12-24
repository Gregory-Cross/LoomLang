# Definition map: exact program.json, 53 definitions in source order

SOURCE: definition IDs and direct call dependencies from exact source JSON. INFERENCE: typed intended meaning and malformed-input boundary; entries are not kernel assertions unless explicitly named in report. All 53 have exact P.value equations, which are partial in general (Option.none is absence of return, Value.none is a returned value). Wrong input behavior is not globally total; helper calls are not standalone validators.

|ID/name|Sites|Direct calls|Typed calculation/check|Untyped behavior/guard needed|
|---|---:|---|---|---|
|0 size|6|—|absolute magnitude of encoded Z: pos n→n, neg n→n+1|wrong tag→none; malformed payload may be forwarded in pos or wrong-kind none in neg|
|1 mixed|18|—|signed x−(y+1), x,y natural; output canonical signed value|wrong compare operands→none|
|2 add|22|mixed|signed integer addition on canonical zrow operands|wrong tag→none, malformed payload may propagate none or malformed constructed case|
|3 cmp|16|—|integer order by sign and reversed magnitudes for two negatives|wrong tag→none; cross-sign comparisons may ignore malformed payload|
|4 ladder|79|ladder|natural multiple accumulator and residual: for step>0 doubles step and weight; quotient of n/step times w, remainder|step=0 can recurse indefinitely; wrong-kind compare→none; untyped w may produce none|
|5 nmul|39|ladder|natural product via ladder with step=1 and w=a|zero operand returns zero, wrong kind may yield none; zero scanning not general type check|
|6 mulmix|22|nmul|x·(−y−1), x,y natural, zero separately|wrong compare→none; malformed second argument may be ignored at x=0|
|7 mul|24|mulmix, nmul|signed product, sign parity, natural magnitudes|wrong tag→none; malformed payload may yield nested none|
|8 q_nat_eq|4|q_order_eq|1 iff both are naturals of equal value, else 0|total with given two operands, wrong-kind compare yields none then wildcard returns 0|
|9 q_isnat|3|q_nat_eq|1 iff operand natural (q_nat_eq self)|wrong kind→0|
|10 q_rem|39|q_rem|natural remainder n mod d, d>0, doubles divisor then folds one subtraction|d=0 can recurse indefinitely; wrong-kind compare→none|
|11 main|25|f_claim, f_monic, q_nat_eq|exact arity-2 input, monic guard, dispatch claim|wrong length/shape rejects; wrong-kind case may return none|
|12 f_valid|118|f_bridge, f_valid, q_isint, q_nat_eq, size|canonical signed linked list, no trailing zero, empty is zero polynomial|non-list/invalid coefficient rejects; recursion only on 2-tuple tail|
|13 f_len|20|f_len, q_nat_eq|linked list length|malformed non-list tail can recurse on admitted none; no global totality|
|14 f_top|20|f_top, q_nat_eq|last coefficient of nonempty linked list|empty/wrong-kind tail can recurse indefinitely|
|15 f_monic|47|cmp, f_bridge, f_top, f_valid, q_nat_eq, q_order_eq|valid canonical list, length≥2, top integer +1|wrong shape fails guards; does not accept degree0|
|16 f_cons|35|f_bridge, q_nat_eq, size|prepend signed coefficient, normalize singleton zero to empty|not a general shape validator, malformed nested value may be formed|
|17 f_add|84|add, f_add, f_cons, q_nat_eq|canonical integer coefficient sum aligned from low to high|malformed linked tail can recurse or propagate wrong-kind none|
|18 f_scale|78|f_bridge, f_scale, mul, q_nat_eq, size|multiply coefficients by signed scalar; zero scalar gives empty|malformed scalar may produce none; unchecked polynomial shape may recurse|
|19 f_mul|80|f_add, f_cons, f_mul, f_scale, q_nat_eq|canonical integer convolution via scale + X times recursive product|malformed shape may fail to terminate; depends on signed arithmetic and normalization|
|20 f_eq|107|cmp, f_eq, q_nat_eq, q_order_eq|exact canonical coefficient equality|wrong-type comparison produces equality false, malformed tails can diverge|
|21 f_shift|44|f_add, f_cons, f_mul, f_shift, q_nat_eq|substitute X+1 via Horner recursion|non-list tail can recurse indefinitely|
|22 f_prime|212|f_bridge|membership in allowed finite set 2,3,5,7|natural outside set→0; nonnatural comparison may return none|
|23 f_remint|19|q_rem, size|canonical signed residue mod positive prime p|wrong tag→none; invalid p=0 can diverge in q_rem|
|24 f_eisenlower|54|f_bridge, f_eisenlower, f_remint, q_nat_eq|divisibility of every lower coefficient, not leader|assumes nonempty canonical list; malformed tail may diverge|
|25 f_eisen|98|f_bridge, f_eisenlower, f_prime, f_remint, f_shift, nmul|allowed p and shift 0/1, lower divisibility, constant nondivisibility by p²|guards reject wrong p/shift; relies on validated input polynomial|
|26 f_res|30|f_remint, f_res, q_nat_eq|map integer coefficients to fixed-length residues, retain zeros|malformed list may diverge; invalid p=0 may diverge|
|27 f_nlist_eq|103|f_nlist_eq, q_nat_eq|equal length and equal natural values positionwise|non-list tail may diverge; wrong coefficients decline equality|
|28 f_resvalid|78|f_bridge, f_resvalid, q_nat_eq|well-formed natural linked list all coefficients <p|wrong case shrinks only validated tuple tail; wrong comparison gives none/reject|
|29 f_natpoly|26|f_natpoly, q_nat_eq|inject natural residue-list into signed integer list|wrong element may become malformed signed case; non-list tail may diverge|
|30 f_zeros|17|f_zeros|fixed-length list of k natural zeros|nonnatural k→none|
|31 f_nz|32|f_nz, q_nat_eq|1 iff a fixed-length natural list has any nonzero coefficient|wrong kind may yield none; non-list tail may diverge|
|32 f_addmod|15|—|one subtraction of p from a+b if needed; equals residue if a,b<p|out-of-range natural may still yield ≥p; wrong-kind compare→none|
|33 f_submod|15|—|one wrap if a<b, otherwise a−b; equals residue if a,b<p|when a≥b ignores malformed p; out-of-range not generally canonical|
|34 f_mmul|23|f_addmod, f_mmul|repeat addmod a b times, b natural and a<p|b=0 returns zero irrespective of a,p; out-of-range inputs not general modular multiplier|
|35 f_step|52|f_mmul, f_step, f_submod, q_nat_eq|Horner remainder step mod X^k+d: (c,r0,…,r[k−2])−t*d, fixed k coefficients|d empty returns empty; otherwise assumes list lengths and bounded residues; malformed can diverge|
|36 f_fieldrem|43|f_fieldrem, f_step, f_top, f_zeros, q_nat_eq|Horner loop over low-to-high f, tail first, zero vector base, top previous remainder cancels monic high term|requires d nonempty, k=d.length, bounded f; malformed tail may diverge|
|37 f_enum|24|f_digits, f_fieldrem, f_nz|all monic degree-k divisors by enumerating k low digits, check each remainder nonzero|requires k,n counters and proper prefix; malformed calls not admission guards|
|38 f_digits|53|f_digits, f_enum|enumerate next digit i=0..p−1 by prepending; conjunction until mismatch|i>p (unreachable) recurses increasing forever; wrong-kind guard can return none|
|39 f_irdegrees|43|f_enum, f_irdegrees|all possible proper factor degrees 1..floor(n/2)|requires positive k, proper degree n; malformed compare may return none|
|40 f_irred|64|f_bridge, f_irdegrees, f_len, f_resvalid, f_top, q_nat_eq|well-formed nonconstant monic residue polynomial, exhaustive no proper monic divisor|validates shape/residues; wrong kind rejects/none; relies on p allowed by caller|
|41 f_factorsok|56|f_factorsok, f_irred, q_nat_eq|each supplied linked factor is monic nonconstant and irreducible mod p|validates 2-tuple list spine; wrong entry rejects|
|42 f_factorprod|29|f_factorprod, f_mul, f_natpoly, q_nat_eq|integer convolution product of all lifted factors; one identity for empty list|unchecked list may diverge; proven factor list guard needed|
|43 f_rowok|62|f_bridge, f_factorprod, f_factorsok, f_nlist_eq, f_prime, f_res, q_nat_eq|allowed prime, nonempty factors, factor validity, exact residue product equality|length checks and row guards; wrong shapes reject/none|
|44 f_rowsok|56|f_rowok, f_rowsok, q_nat_eq|every row valid and list spine canonical|malformed row/list rejects|
|45 f_subset|237|f_len, f_subset, q_nat_eq|subset of factor occurrences whose degrees sum to k, multiplicities retained|k=0 true without inspecting rows; relies on factor guards and exact lengths|
|46 f_allallow|42|f_allallow, f_subset, q_nat_eq|every prime row permits degree k as subset sum|empty rows true; caller nonempty guard essential; malformed can recurse|
|47 f_exclude|45|f_allallow, f_exclude|for each k≤n/2, some row excludes it|requires k starts 1 increment; empty row conjunction would allow so not proof alone|
|48 f_mod|47|f_bridge, f_exclude, f_len, f_rowsok, q_nat_eq|degree≤6, nonempty rows, all rows valid, intersection excludes all proper small degrees|caller f_monic; wrong rows reject|
|49 f_claim|86|f_bridge, f_eisen, f_eq, f_mod, f_monic, f_mul, q_nat_eq|claim0 exact factorization; claim1 Eisenstein; claim2 modular exclusion; answer tag or rejection|wrong claim case→none, malformed certificates no asserted result|
|50 f_bridge|1|—|identity, for all Value|returns exactly same value, even malformed|
|51 q_order_eq|2|—|1 iff order/3 tag1 empty payload; wildcard 0|total with one given operand; malformed tag/payload false|
|52 q_isint|5|q_isnat|1 iff zrow/2 tag0 or tag1 with natural payload|wildcard false; malformed payload false|

Total 2599 written sites; names and dependencies derived by map.py.
