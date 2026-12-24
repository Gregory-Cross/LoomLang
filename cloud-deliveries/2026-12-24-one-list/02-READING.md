# What I found in the two deliveries

SOURCE: read or run here, on the finished tree with last-form's edition 4 under it. What I had expected before opening them: [01-EXPECTED.md](01-EXPECTED.md). The mends named here are in the patches of this folder; [final.py](checks/final.py) has each of them as old text and new text.

## 1. The statements, word by word

| Theorem | What it says | Beside my list |
|---|---|---|
| `Signed.…_value` | for every program that `Has` the ten, at any places. `Has` compares name, number of parameters and body, with the values of the literals and `signed` with two cases | as wanted. The page left out the last two, though other pool entries break the ten: mended |
| `stands_iff`, `compare_minusZero` | minus zero is the one second form. `compare` takes only the first | as wanted |
| `divide_value` | d > 0, x = q · d + r, 0 ≤ r < d, r a plain number | as wanted |
| price of a call | nothing, and the README says so | as wanted |
| `Colours.enough` | right evidence and at least `allowance n k`: the answer is 1, and no more than that is paid | as wanted, and the formula has both sums |
| `Colours.otherwise_wrong` | whoever gets anything else, a stop too, has wrong evidence | true. It doesn't say that wrong evidence is covered, **and it isn't**: see 3 |
| `Alike` | Q has each definition of P at the place that `place` says, same body but for names of sites, definitions and choices, and the entry goes along | as wanted. Free, and harmless for runs: the number of parameters, the declared choices, what else Q has, two equal definitions made one |
| `run_before`, `returns_after` | same value, same price; the first for any allowance and schedule of Q, and the run of P it gives has no schedule | the last was not on the page: mended |
| `run_before_choice` | a choice renamed, input and answer too. The number of its cases may change as well | then the evaluator can refuse the file (7 of 400 drawn): now on the page |
| `runs_named` | step by step, also for stops, if different sites keep different names | as wanted |

## 2. Trying to meet the conditions and still get something else

- **Names**, [names.py](checks/names.py): 200 drawn programs for each edition, renamed as freely as `Alike` allows, each with a large allowance, with exactly its price, and with one less of each. **0 differ** of 388 compared (376 with a result or failure, 12 with a stop; 5 ran over 10 s and 7 were refused, all for the changed number of cases). With one number changed, 54 of 120 differ.
- **Negative numbers**, [signed.py](checks/signed.py): 200 drawn programs of somebody else's, the ten in a drawn order between new definitions, calls inside calls, numbers up to 150 binary digits, minus zero among the inputs. **200 as Python says.** With another value in the pool entry `zero`: 40 of 40 wrong.
- **Allowance**, [allow21.py](checks/allow21.py): 56 drawn graphs with right evidence, no points and one point among them, with exactly the allowance: 56 times 1.

## 3. The pages: where a sentence says more than is so

| Page | It said | It is so | Mended |
|---|---|---|---|
| program 21 | wrong evidence: the allowance "was enough as well in all our runs, but that isn't proved" | **not in general.** The ten countries with a first row of 4000 binary digits run out of it | page, two lists of theorems, and a test |
| negative numbers | "nine of them take it for 0" | six do. The other three don't take signed numbers | yes |
| | an addition costs "up to about three times as much" | up to 3.4 for whole small runs, 3.7 for the call alone; a `subtract` up to 4.9, a `dividePositive` 4.6 | yes |
| | "change only its first definition" | also the pool, the input, and the grant for a long loop | yes |
| | a signed number in the wrong place gives none | not from `fromNat`: `signed.0(signed.1(3))` | yes |
| long loops | "entries of 40 digits: 750 and more" | true for decimal digits. The paragraph speaks of binary ones, and with 40 of these it is about 300 to 380 | yes |
| program 02 | "6 more than it would be" | true, but the table beside it shows 5 and 11 more | yes: "40 work. Of these, 6 are extra" |
| compiling | 843 starts, 650 the same, 124 not compiled | **895, 699 and 127** in edition 4's new form | yes, run again whole |
| | the ends of `SAME`; what `BROKEN OFF` leaves open | a stop ordered by the start was missing; at a guard the last line differs | yes |
| proving, exercise | "if d divides a and b − a, does it divide b?" | not if a > b: a = 4, b = 2, d = 4 | yes |
| | "right if `#print axioms` names no `sorryAx`" | an axiom of one's own would pass | yes: only the three usual ones |
| | hint 4 | left out the last argument, `rfl` | yes |
| proving, names | carry a proof of your own over | failed with "unknown module": the old proof must be compiled first | yes, with the command |

**The exercise** was done by a subagent that didn't have the solution and opened no hint: `everyReturn` as stated, Lean's three axioms. **The carrying over** too, with a program of its own: three definitions, all names new, another order, one more. `place` worked as the page says. **The library** in three programs of its own: a loop over signed numbers, several inputs, the ten in another order: 26 answers predicted, 26 right.

## 4. The script that compiles

**No false `SAME` with the true evaluator**: 73 attacks by a subagent ([attack_script.py](checks/attack_script.py)), and for 895 starts with each of six compilers the verdict stood beside a comparison of my own ([set895.py](checks/set895.py)): never another one. The four mends hold.

Not mended, for whoever goes on with it:

- One `SAME` that shouldn't be needs a false evaluator: if *it* writes a record of edition 3 that ends at a stack guard, two equal guards are called `SAME`.
- If the compiled program ends at a guard, and that same line also names another step, the script says `BROKEN OFF` and not `DIFFERENT`. The author knew it.
- A folder from which nothing may be run, and a memory limit below 4 GB, give a Python traceback and no plain sentence. Neither gives a `SAME`.
- clang 22 beside two versions of gcc: the build's `-Werror` turns its warning into `NOT COMPILED`, and the script's test breaks off.

The script's test had no case with a second record behind a whole one. It has now.

## 5. Planted faults

Four for each, none taken from the authors' lists. All in new lines, each test seen healthy first ([faults.py](checks/faults.py), [log](logs/faults.txt)).

| Fault | Noticed by |
|---|---|
| A: (−a) · (−b) comes out negative, in the file | `signed_check.py`; the audit |
| A: the ten must stand right behind `main`; all proofs mended | fingerprints; the audit |
| A: `otherwise_wrong` only for more than one point | fingerprints; the audit |
| A: the solution forgets that g divides b | `check_page.py` |
| B: `Alike` asks for as many definitions as before; all proofs mended | fingerprints; the examples in `Carried.lean` |
| B: `run_before` says nothing of the price; proof mended | **the fingerprints of `E3` alone**, and its list didn't have this theorem as delivered |
| B: `SAME` though a program wrote to standard error | the script's test |
| B: `prepare.py` compares a file with itself | **nothing, as delivered.** Now `check_page.py` |

## 6. What didn't fit together

- **Edition 3's own check 5 failed with the names as delivered**: `checks/fingerprints.py` in `reference/lean/E3` named six new theorems and ended with exit 1. I read the six statements and wrote the list anew.
- The third reader's list stopped at patch 13 on last-form: one line of a README had changed (843, now 895 documents). Fitted.
- `23-names` and the third reader's 13 and 17 all write the digests of edition 3's files: written anew.
- q and v change the same line of `check_page.py`: one patch for each case.

## 7. My own corrections, read by somebody else

A subagent read them with the install page and the owner's page, and found twelve things; all twelve are taken. Three of them mattered: my sentence in two README files said again more than is so (a *colour* with 4000 digits too many is still covered for the ten countries); the owner's question 6 left out that 127 starts weren't compiled; question 3 didn't say what it needs. Nobody but me has read the words as they are after that ([mends.diff](checks/mends.diff)).
