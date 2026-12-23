# One exact integer/fraction library in E3
This is a source graph, not a new language syntax or an import mechanism. LIBRARY.json contains definitions, declarations and pool constants. E3 has no import. Use extract.py to copy the exact transitive call closure and no unnecessary definition.

Integer carrier: zrow.0(n) = n; zrow.1(n) = −n−1, n a natural. Thus zrow.1(0) is −1, not negative zero. Integer public names: fromnat, neg, size, add, sub, cmp, mul, div, check.
- div(a,b) returns (quotient,remainder) with 0≤r<|b| for b≠0; b=0 returns (0,a).
- check(a,b,q,r) is 1 if valid, 0 otherwise. Ordinary bad integer shape returns option.0(empty), checker bad shape 0.

Fraction carrier is a tuple (signed numerator, positive natural denominator) in reduced form, gcd=1 (zero has denominator1).
Public operations: frac_fromint, frac_read, frac_neg, frac_add, frac_sub, frac_mul, frac_cmp, frac_inv, frac_div, frac_gcdpublic, frac_harmeach, frac_harmfinal, frac_checkadd, frac_checkmul, frac_solve.
- frac_read accepts raw well-kinded pairs, reduces them; others requiring fractions demand canonical inputs.
- qout.0(value) is success; qout.1(empty) zero denominator or inverse/division by zero; qout.2(empty) wrong shape/noncanonical; qout.3(empty) singular system.
- frac_gcdpublic(a,b) accepts two naturals and returns a natural (or qout.2); harmonic functions accept natural n (H0=0).
- frac_checkadd/mul(a,b,c,u,v) return 1 iff exact relation and u·numerator(c)+v·denominator(c)=1; both u,v signed, 0 on refusal. c must be well-kinded and positive denominator.
- frac_solve(a,b,c,d,e,f) solves a x+b y=e, c x+d y=f with canonical rational inputs; returns qout.0((x,y,1)) or singular refusal.

| Call | Answer when accepted | Refusal |
|---|---|---|
| fromnat(natural), neg(z), add(z,z), sub(z,z), mul(z,z) | signed integer | option.0(empty) |
| size(z) | bare natural | option.0(empty) |
| cmp(z,z) | order.0, order.1 or order.2 (less, equal, greater) | option.0(empty) |
| div(z,z) | (quotient, remainder), both signed; divisor 0 gives (0,a), which is no refusal | option.0(empty) |
| check(z,z,z,z), frac_checkadd(f,f,c,z,z), frac_checkmul(f,f,c,z,z) | 1 or 0 | 0, the same as "false" |
| frac_fromint(z), frac_harmeach(natural), frac_harmfinal(natural) | qout.0(fraction) | qout.2 |
| frac_read((z,natural)), frac_neg(f), frac_inv(f), frac_add(f,f), frac_sub(f,f), frac_mul(f,f), frac_div(f,f) | qout.0(fraction) | qout.1 or qout.2 |
| frac_cmp(f,f) | qout.0(order.j) | qout.1 or qout.2 |
| frac_gcdpublic(natural,natural) | bare natural, without qout.0 | qout.2 |
| frac_solve(f,f,f,f,f,f) | qout.0((x,y,1)) | qout.1, qout.2 or qout.3 |

z is a signed integer, f a reduced fraction. A fraction is one argument (a pair), not two. Of several bad arguments the first one decides the refusal.
**Testing an answer.** A case analysis on a value outside its choice gives option.0(empty) and never enters else. So don't analyse the answer of add with choice option, or the answer of frac_gcdpublic with choice qout: a good answer then comes out as option.0(empty). Analyse signed answers with zrow, order answers with order and qout answers with qout. For size and frac_gcdpublic, `compare` the answer with 0: order.1 or order.2 says it is a natural.
Only public functions listed have arbitrary-admitted-value shape guards. Helpers (including frac_z_* and ladder) are NOT a public API. Calling ladder with zero divisor may consume the entire grant.

## Example: integer 2+3
The wrapper needs add, and its transitive dependencies. Run:
```sh
python3 extract.py LIBRARY.json add add-part.json add
```
`program.entry=add` in this part is a copy target, not a runnable unary start. Copy its definitions/pool/declarations into your graph and add your own unary main, e.g. one parameter pair p, with root call add and child sites for get(local main.p,literal 0) and get(local main.p,literal 1). Give main a tuple of signed inputs zrow.0(2), zrow.0(3) through the input pool/admissions. Include literal 0/1 in pool and empty tuple if required by input encoding. Each get is a separate occurrence and paid producer.
**Names meet.** The closure brings private names without a prefix (diff, mixed, mulmix, nmul, ladder, packneg, divpp, checkpos and others) and the pool labels zero, one, two, empty. If your program has another definition of such a name, copying by hand silently replaces one of the two and wrong numbers can come out: with your own diff(x,y) = zrow.0(x−y), sub(2,5) returns zrow.0(0). Two labels for one pool value are refused before entry. Use `--into`, which refuses the first and mends the second:
```sh
python3 extract.py LIBRARY.json add mine-with-add.json add --into mine.json
```
**Grant.** Unspent grant costs nothing, so give plenty, for example W = C = 10^12. Largest work seen in seeded samples with all numbers w bits wide (samples, no bound): for w = 32 / 128 / 512, add 595 / 2318 / 6419, mul 29487 / 379978 / 5504905, div 19553 / 214018 / 3363697, frac_read 53959 / 665762 / 9541088, frac_add 177944 / 3903498 / 58601354; frac_solve 19630447 / 329160662 for w = 32 / 128. Construction stayed below a quarter of the work.
The projected result is zrow.0(5). The supplied example PROGRAM files show entire starts. When built from a matching reference evaluator, use the documented counted standard-input launch and exact batch/start key. A grant stop gives no arithmetic result.
You can choose two roots (e.g. add and frac_read); changing or repeating requested order produces exactly the same extracted bytes if entry is fixed.
Full definitions, public names, declarations and a table of proved but astronomically large price bounds (PRICE.md, too large to write as a grant) are supplied. The old integer main and frac_z_main are legacy command harnesses, not necessary for a direct call.

The complete EXAMPLE-START.json contains this wrapper and exact funded grants. On Linux after building the compatible reference evaluator:
```sh
./evaluator DOT0332/example-add ordinary program-stdin "$(wc -c < EXAMPLE-START.json | tr -d '[:space:]')" < EXAMPLE-START.json
```
Look at the last public projection: result zrow.0(5). This launch is separate from obtaining/building the evaluator.

## Minimal wire envelope (the missing step found by the reader)
Copy the **complete** EXAMPLE-START.json and substitute graph/pool/input/grants with your own. The essential top-level keys are the following (not a standalone JSON file; placeholders indicate fields to copy):
```text
batch, start: strings (the command key is batch/start)
context: admission, admission_map, build, descriptors {canonical, hash, profile:"a3b-pair"}, export:"b", program, schedule:"no-external-interruption", scope:"serial-root"
pool: named naturals / ["tuple", [labels]] / ["case", name, count, index, payload-label]
admissions: {"input": input-label}, offered: ["input"]
grant: {"W": work-natural, "C": construction-natural}
declarations: copied choices; program: {"entry":"main","definitions":...}
selection: ["main","entry",1], builtin_pool: copied list
```
Use byte length exactly and EOF; the full EXAMPLE-START.json is the definitive exact wire example. It contains the required context strings, actual pool labels, named admission, one offered handle and executable graph, not placeholders.

For frac_gcdpublic(0,0) the documented natural convention is 0; only the solve operation may return singular qout.3. The package's conditional theoretical bounds are not useful as practical grants. The copier checks collisions between caller/library definitions, choice counts and pooled value content; it does not certify arbitrary malformed caller documents or full edition admission.
