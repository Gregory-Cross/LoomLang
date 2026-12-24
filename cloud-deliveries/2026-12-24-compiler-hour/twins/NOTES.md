# Twins of 08, 12, 16, 18, 19 (edition 4 for 16, 18, 19)

    python3 -B prep.py START.json IN.txt            # inputs/ has input-1, input-2 and the 100-digit prime already
    python3 -B p16.py IN.txt REPEAT [record]
    gcc -O2 -o bin/p16 p16.c && bin/p16 IN.txt REPEAT [record]
    python3 -B check.py [08 12 ..] --faults         # one or two programs at a time stay below a minute
    python3 -B opcheck.py

Answer on stdout (after the record, if any), seconds per repetition on stderr. Reading and converting the input is
outside the clock. `record` writes `operation operand operand result`, comparisons as less/equal/greater.
With `record` the seconds include writing; send stdout where you want that to go.

## The same as in Loom (SOURCE: opcheck.py and check.py)
Every add, sub, mul, divmod, shl, shr, and, or, xor and compare: same operands, results and order, in both twins,
for input-1, input-2 and all extra inputs (115 inputs in all). The Loom side of the comparison is a small
interpreter (trace.py), because the record has names of values, not values; for input-1 and input-2 of each program
its list of paid events was equal to the evaluator's record, site by site.

| input-1 | paid events in the record* | arithmetic | flag tests left out | lines of each twin |
|---|---|---|---|---|
| 08 | 1495 | 275 | 0 | 275 |
| 12 | 587 | 92 | 41 | 51 |
| 16 | 4915 | 1173 | 2 | 1171 |
| 18 | 1901 | 308 | 101 | 207 |
| 19 | 537 | 163 | 0 | 163 |

(*without `entry`. 12, input-2: 11715, 1708, 625, 1083.)

## Not the same
- Flag tests: Loom writes a yes/no as 1 or 0 and compares it with 1 again. The twins branch on it at once.
- `local`, `literal`, `call`, `get`, `length`, `tuple`, `case` are events in Loom, but not lines in a twin's record.
- Calls in tail position are loops in the twins; every other recursion is a recursion.
- C: comparisons that can't fail (`q >= 0`, `x == x` on 64-bit numbers) stand in the source and in the record, but gcc
  drops them from the plain run. gcc may also inline and reorder where the result is the same. Python runs them all.
- C, 08 and 12: 64-bit numbers, inputs up to 18 digits. A sum too long for 64 bits ends the run with a message
  (checked at each add), never with a wrong answer. Python has no such limit.
- C, 16, 18, 19: values and rows of digits are bignum.h; counters, shifts and spans are 64-bit. Work space is reused, so there is
  hardly any malloc after the first repetition. 18 takes up to 34 wires, 16 an e up to 10^8.
- 12 keeps Loom's pair for a signed coefficient (kind, size), its linked lists and its products by doubling; 18 keeps the linked
  list of wires and copies its front part at each change. Plain C with signed numbers and arrays would do less.
- No price, no allowance: the twins never stop because work ran out.
- Inputs of a wrong kind, for which Loom has an answer too (a tuple in place of a number, a list of 3 numbers for 16), are refused by C
  and not supported by Python.
- Python's `record` rewrites the program's own source so that each operator writes its line; the plain run has nothing added.

## Checked
check.py: 08 25 inputs, 12 29, 16 22, 18 18, 19 21, each program with negative answers; 10 of 10 planted faults noticed.
Claims that run.py doesn't offer (08 composite and unknown, 12 a product) were put into start documents by check.py.
bignum.h: 60000 operations against Python; the rare add-back step of the long division was reached (395 times in a separate run).
All C twins ran once over these inputs with gcc's address and undefined-behaviour checks, without a finding.

## Not run
No benchmark (the seconds seen on the way were on a busy machine). No 18 above 8 wires, no 19 above N = 3000.
The evaluator was run directly on the start documents, not through `run.py --evaluator`; `trace.py` was compared with the
evaluator's whole record only for input-1 and input-2, with its answer for all inputs. Nobody else has reviewed this.
