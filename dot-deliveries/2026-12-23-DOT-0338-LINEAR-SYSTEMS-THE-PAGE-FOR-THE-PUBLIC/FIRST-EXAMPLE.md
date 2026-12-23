# Believing “no solution” without redoing the search

Do these equations have a solution in rational numbers (fractions)?
```text
 x + 2y + 3z = 1
4x + 5y + 6z = 1
7x + 8y + 9z = 2
```
Somebody says no. They give you three numbers: (1, -2, 1).
Multiply the three equations by these numbers and add.
On the left the coefficients become (0,0,0); on the right, 1-2+2=1. No solution can satisfy 0=1.
Those numbers are a certificate: evidence you can check without repeating the search.
Finding it may be expensive or done by a program you don't trust. Checking this one requires a few exact products and sums.
If the multipliers are instead (1,-2,2), their left sum is (7,8,9). That is not a certificate.
The system still has no solution. The refusal says something about the offered evidence, not the opposite of the claim.

## What the checker establishes

Write A for the matrix of integer coefficients and b for the vector of right sides.
There is always at least one certificate of exactly one of these kinds (not necessarily a unique witness):
- A solution: integer numerators z and a positive integer denominator d, with Az=db. The answer is x=z/d.
- A contradiction: integer row multipliers u, with uA=0 and ub≠0.
If Ax=b had a solution, then 0=(uA)x=u(Ax)=ub≠0. Contradiction.
Rational row reduction either supplies a solution or records a row combination giving zero on the left and nonzero on the right.
Clear denominators in either case. This is about rational solvability, not about integer-only solutions.

Our Loom program receives the system and a candidate certificate. It checks lengths, number shapes, all coefficients and witness conditions before accepting.
It never searches for a certificate. The [proof on paper](PROOF.md) explains why its two accepting conclusions imply those equations.
The proof is not machine-checked; you still rely on the evaluator implementing Loom's rules, and on supplying the system you meant.
You need not rely on who found the certificate. The [written program and its definitions](PROGRAM.md) explain the checker.

The checker uses named choices, written name.number(payload). The payload may be ⟨⟩, the empty tuple (ordered group of values).
These are actual results from the reference evaluator (the program implementing Loom's stated rules):
| Input | Returned value | Meaning |
|---|---|---|
| multipliers (1,-2,1) above | contradiction.0(⟨⟩) | certificate accepted: no rational solution |
| multipliers (1,-2,2) above | truth.0(⟨⟩) | not accepted: wrong certificate or malformed input |
| x+y=1, x-2y=0, z=(2,1), d=3 | solution.0(⟨⟩) | certificate accepted: x=2/3,y=1/3 |

An option.0(⟨⟩) result also means not accepted (wrong form). A stop for work or construction means no conclusion yet.
Neither refusal nor exhaustion proves the opposite claim.

## Try a system yourself

On Linux with Python 3, Bash and flock installed, use the regular reference evaluator from
[the first-program tutorial](https://github.com/Gregory-Cross/LoomLang/blob/d792b867b08b381315fa38de1f5d9bf52577144b/dot-deliveries/2026-12-22-DOT-0311-YOUR-FIRST-LOOM-PROGRAM/FIRST-PROGRAM.md).
The evaluator must already exist. This is the shortest tested route here; a browser playground may be shorter but wasn't tested for this page.
Download this tutorial folder from [its branch](https://github.com/Gregory-Cross/LoomLang/tree/dot/0338-linear-systems-the-page-for-the-public),
and copy the files into an empty working folder on your machine. Keep make-start.py, PROGRAM-FULL.json and run.py together.
Set these shell variables, replacing the example paths with your actual workshop paths:

```sh
EVALUATOR="/your/loom-workshop/build/evaluator"
LOCK="/your/loom-workshop/build.lock"
```
Both variables are ordinary file paths. The lock is a shared file used to serialize runs using that workshop, not a Loom value.
It ensures that only one run uses the evaluator build slot at a time.
The following commands were run from a newly created empty folder after copying the packaged inputs and tools.
No new machine or fresh toolchain install was tested.

```sh
python3 make-start.py example.json example.start.json
flock "$LOCK" python3 run.py "$EVALUATOR" example.start.json example.record.jsonl linked-exact
```

The input [example.json](example.json) is:
```json
{"A":[[1,2,3],[4,5,6],[7,8,9]],"b":[1,1,2],"certificate":{"multipliers":[1,-2,1]}}
```
Edit a copy or write your own JSON file with integer rows of equal length, b with one integer per row, and multipliers with one integer per row.
For a solution use "certificate":{"numerators":[2,1],"denominator":3} (length = number of columns).
The 72-line [make-start.py](make-start.py) uses only Python's standard library; PROGRAM-FULL.json is the unchanged checker data.
It writes a new start document, the exact program and input with allowances. It rejects malformed shapes with words, not a traceback.
It prints a Python arithmetic preview, not the Loom result. A well-formed but wrong certificate still gets a start so you can see its refusal.
Optional W,C set the logical work/construction allowances; default ten million each. These are prescribed effort and new logical cells, not seconds or RAM.
For large numbers the checker is slow: multiplication is repeated addition, number of iterations based on the smaller factor's numeric value.
The wrapper also caps memory at 1GiB, output at 8MB per stream and elapsed time at 8 seconds; a cap is incomplete, not acceptance.
Try the wrong evidence without changing the system:
```sh
python3 make-start.py wrong.json wrong.start.json
flock "$LOCK" python3 run.py "$EVALUATOR" wrong.start.json wrong.record.jsonl linked-exact
```

## What the record shows — keep its start with it

The actual first run returned contradiction, spent [6682,455] = [work,construction], and paid 1366 events.
The wrong evidence returned truth.0, spent [3406,227] and paid 726 events. This does not prove the wrong evidence's system solvable.
A record gives individual events and the final visible answer; the observer linked-exact also reports the selected event's debit and balance.
Here selection is the entry event, so a displayed available balance is **after entry**, not final remaining allowance.
The full record names the input by a label in the start document; it need not include the input's contents.
Here is a separate proof of that limitation: supplied scalar starts [0x=6](scalar-6.start.json) and [0x=7](scalar-7.start.json).
Both use multiplier 1, same labels and same small restricted checker. Both validly prove no solution.
```sh
flock "$LOCK" python3 run.py "$EVALUATOR" scalar-6.start.json six.record.jsonl linked-exact
flock "$LOCK" python3 run.py "$EVALUATOR" scalar-7.start.json seven.record.jsonl linked-exact
cmp six.record.jsonl seven.record.jsonl
```
The complete scalar records were byte-identical (both 161565 bytes); the exact start documents differ.
The full checker actually recorded different private digit fields for the two full zero-row starts, although its answer and prices were the same.
Neither record's label alone is a general binding to the intended system. Keep the actual start bytes and check its ordered A,b separately.
run.py writes a separate receipt with SHA-256 fingerprints of the exact input and record; those identify bytes for audit, not mathematical equality.
The [paper proof](PROOF.md) tells you what a correct implementation establishes; an internally consistent record is not proof the machine was sound.
No native-compiler acceptance or outside-machine/build claim is made here.
