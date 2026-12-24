<!-- PROPOSED: the head of examples/README.md, as patches/after-17/03-front-page.patch puts it in. Links hold only there. -->
# 7. A shelf of small programs

*What do Loom programs look like, and what is one good for?*

Any computer algebra system answers these small questions at once. The point here is the record: every run leaves a list of its steps and what each cost, and somebody else can check that list, today [in part](../docs/start/RECORD.md#what-you-can-check).

You need the evaluator from [page 1](../docs/start/RUN.md#the-reference-evaluator-on-linux). In the folder `LoomLang`, name a program:

```sh
python3 examples/run.py 01-add-and-budget
```

```text
01-add-and-budget input-1.json | Result: 5 | 32 work and 3 construction | MATCH
01-add-and-budget input-2.json | Stopped: work ran out | 3 work and 0 construction | MATCH
```

Every program has two inputs. A run pays *work* for effort and *construction* for each new value, out of an allowance that the input sets. `MATCH` means that how the run ended, and what it paid, are those in the folder's `answers.json`. `all` in place of the name runs the whole shelf.

**Begin with three:** [01](01-add-and-budget/README.md), an addition, and the same one with too little to pay for it. [18](18-primes-below/README.md), how many primes are below N. [08](08-prime-proof-tree/README.md), a certificate that a number is prime. Then choose by what you want to see:

| You want to see | Programs |
|---|---|
| **how the language works,** one thing in each | [01](01-add-and-budget/README.md) a price · [02](02-larger-number/README.md) a choice · [03](03-recursive-sum/README.md) a definition that calls itself · [15](15-divisible-by-three/README.md) three that call each other · [04](04-tuple-sum/README.md) a list of any length · [05](05-first-rule/README.md) a definition by rules, tried one after the other · [07](07-exact-difference/README.md) rules that leave an input out, so that the run fails · [06](06-check-a-double/README.md) a yes or no |
| **an answer computed** | [14](14-changing-table/README.md) a table with changes · [18](18-primes-below/README.md) the primes below N |
| **a claim checked.** Somebody hands in the claim and a *certificate*, a few numbers from which it follows; the program checks them | [08](08-prime-proof-tree/README.md) a number is prime · [16](16-large-prime/README.md) one of 100 digits is · [09](09-shortest-walk/README.md) no walk is shorter · [10](10-pell-least-solution/README.md) no solution of x² − d·y² = 1 is smaller · [11](11-planar-triangle/README.md) a graph can be drawn without crossings · [12](12-irreducible-polynomial/README.md) a polynomial has no factors · [13](13-code-distance/README.md) any two words of 0s and 1s in a list differ in at least d places · [17](17-rows-as-numbers/README.md) equations in 0 and 1 have no solution |
| **what edition 4 changes:** one question, a program for each edition | [10](10-pell-least-solution/README.md) less than half the work · 08 and [16](16-large-prime/README.md) a ninth of the work for a prime of 10 digits · [17](17-rows-as-numbers/README.md) and [18](18-primes-below/README.md) a shorter record, but more work |

An *edition* is one fixed set of operations and prices. 15 to 18 are written for edition 4, which can also multiply, divide and join numbers digit by digit; 01 to 14 for edition 3. Where a page has a second program for the other edition, it says so.
