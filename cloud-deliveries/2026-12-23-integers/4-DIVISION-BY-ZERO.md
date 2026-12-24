# What does an integer divided by zero give?

SOURCE, `docs/design/DESIGN.md:2060`: "Open: what the division of an integer by zero gives. With $(0,\text{number})$, as for the naturals, a negative number would have a negative remainder." and "No primitive fails. `[decided]`"

Let D(x,y) be the division. For y ≠ 0 everybody agrees: x = yq + r, 0 ≤ r < |y|, and there is just one such pair.

| | The pair ⟨0,x⟩ | `undefined.0(⟨⟩)` | The run ends |
|---|---|---|---|
| −7 by 0 | ⟨0,−7⟩ | undefined | no result |
| x = yq + r | holds always | holds if there is a pair | holds if there is a result |
| r ≥ 0, decided by the owner | **fails for x < 0** | holds if there is a pair | holds if there is a result |
| r < \|y\| | fails | holds if there is a pair | holds if there is a result |
| "No primitive fails" | holds | holds | **has to be given up** |
| price | 3 cells and w = a+b+4, as for naturals | [a+b+1, 0] | that of a refusal, or a new kind of ending |

## What programs from mathematics look like

**Extended Euclid** stops when the remainder is 0, and then never divides. All three answers give the same program. The test for 0 is needed anyway.

**Exact elimination** divides by the last pivot. A pivot is never 0 if the program is right. If it is wrong, the pair gives quotient 0, and a determinant comes out that is wrong and looks right. Undefined gives none in the next operation and none at the end: the mistake shows. An ending shows it at the very place.

**"Does y divide x?"** One writes: the remainder is 0. For y = 0 the pair gives yes exactly for x = 0. That is the right answer by accident of the definition: 0 divides only 0. With undefined, `get` gives none, and the program has to treat 0 by itself.

**Walking through many numbers,** such as "all fractions x/y that are whole": with the pair or with undefined the walk goes on. If the run ends, one bad y spoils all the others, and what was paid is lost.

To tell the pair from undefined, a definition with two rules is enough, at no price besides the call:

```json
"rules": [
  {"patterns": [["con","undefined",0,[]]], "body": "by-zero"},
  {"patterns": [["var","qr"]], "body": "go-on"}]
```

`case_of` alone can't do it: a tuple is no case of `undefined`, so its answer would be none and the else isn't run. The program can also test y first.

## What a proof must carry

- **Pair:** the law x = yq + r needs no condition. But r ≥ 0 and r < |y| do, and for x < 0 the first is false at y = 0. So every use of "the remainder is never negative" carries y ≠ 0 or x ≥ 0. Forgetting it isn't noticed by the program.
- **Undefined:** one statement for all x and y: *either y = 0 and the answer is undefined, or it is ⟨q,r⟩ with all three properties.* Each use splits into the two cases, or shows y ≠ 0 once and drops the first.
- **Ending:** statements speak only of runs that return: "if the run gives a result, then …". Whoever wants to say that there is a result shows y ≠ 0 at each division. And all that is known about programs without rules, that they end in a result or for lack of allowance, needs a third case.

The first two are proved in [lean](lean/README.md).

## The question to the owner

**You decided that a remainder is never negative. What shall −7 divided by 0 give?**

1. **An answer of its own that says "undefined".** The rule on remainders holds wherever there is a remainder. The program goes on and can ask for it. *We lean to this one.* It costs one more built-in choice, `undefined`, next to `option`, `order` and `truth`.
2. **The pair of 0 and −7,** as for naturals. Then the rule has an exception, and a wrong division looks like a right one.
3. **The run ends.** Then a division can break a run, which nothing in the language does so far, and the sentence "No primitive fails" goes.

One thing speaks against our lean: 7 by 0 then gives ⟨0,7⟩ with `divmod` and undefined with `idivmod`. The two series would differ on naturals in this one place besides subtraction. Whoever wants them alike would have to change `divmod`, and edition 4 is to be frozen with ⟨0,7⟩.
