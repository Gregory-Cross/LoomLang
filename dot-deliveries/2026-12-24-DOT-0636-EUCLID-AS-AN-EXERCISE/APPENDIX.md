
## Exercise · Greatest common divisor

On two whole numbers a,b:

    if a=0, return b
    if b=0, return a
    if a<b, go on with (a,b−a)
    if a=b, return a
    otherwise go on with (a−b,b)

The answer g should divide both a and b, and every common divisor
should divide g. What does that mean for (0,0)? Prove this
algorithm ends and every answer is right.

<details><summary>Hint 1</summary>Trace (15,6). Write the pairs and a natural number that strictly decreases on each call.</details>
<details><summary>Hint 2</summary>For a≥b use a=(a−b)+b in both directions. Write one sentence that stays true about common divisors.</details>
<details><summary>Hint 3</summary>State the induction hypothesis for all pairs with smaller sum; cover the three return lines and both recursive lines. Bound the number of visits.</details>

<details><summary>Solution</summary>

The pairs are (15,6), (9,6), (3,6), (3,3). The positive smaller
number is subtracted at each round, so the sum decreases.
Common divisors do not change, by the two directions in Hint 2.
At a return, the common divisors are precisely the divisors
of the returned value. For both zero, every natural divides zero:
zero is greatest in this divisibility sense, not by ordinary size.

[EuclidProof.lean](prove/EuclidProof.lean) uses induction on the
decreasing sum. Its generated program is exactly the already
proved E3 graph. The proof of the returned answer and its exact
price reuses that graph's theorem.
[A sufficient allowance, with proof](prove/euclid-allowance.md)
covers the finite chain even if you do not know its exact price.

After the page above (in the prove folder):

```sh
cd ../../..
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/prove/euclid.json
```

```text
Result: 3
Paid in all: 469 work and 32 construction.
```

```sh
cd docs/start/prove
python3 prepare.py euclid
lean EuclidProof.lean
```

```text
Same program: 2 definition(s).
EuclidGenerated.lean is ready.
{ W := 469, C := 32 }
'Exercise.greatest' depends on axioms: [propext, Quot.sound]
'Exercise.everyReturn' depends on axioms: [propext, Classical.choice, Quot.sound]
'Exercise.answer' depends on axioms: [propext, Classical.choice, Quot.sound]
```

E4 could replace subtraction rounds by division with remainder.
That is a different program, proof and price. A cut or host
interruption is still no answer.

</details>
