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
Only public functions listed have arbitrary-admitted-value shape guards. Helpers (including frac_z_* and ladder) are NOT a public API. Calling ladder with zero divisor may consume the entire grant.

## Example: integer 2+3
The wrapper needs add, and its transitive dependencies. Run:
```sh
python3 extract.py LIBRARY.json add add-part.json add
```
`program.entry=add` in this part is a copy target, not a runnable unary start. Copy its definitions/pool/declarations into your graph and add your own unary main, e.g. one parameter pair p, with root call add and child sites for get(local main.p,literal 0) and get(local main.p,literal 1). Give main a tuple of signed inputs zrow.0(2), zrow.0(3) through the input pool/admissions. Include literal 0/1 in pool and empty tuple if required by input encoding. Each get is a separate occurrence and paid producer.
The projected result is zrow.0(5). The supplied example PROGRAM files show entire starts. When built from a matching reference evaluator, use the documented counted standard-input launch and exact batch/start key. A grant stop gives no arithmetic result.
You can choose two roots (e.g. add and frac_read); changing or repeating requested order produces exactly the same extracted bytes if entry is fixed.
Full definitions, public names, declarations and exact bound price table are supplied. The old integer main and frac_z_main are legacy command harnesses, not necessary for a direct call.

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
