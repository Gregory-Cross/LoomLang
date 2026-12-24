# What the answers ought to mean, written before opening a proof

Written 2026-12-24T09:38:31Z from `program.json`, the inputs and the `README.md` of programs 07, 09, 11 and 13, `examples/README.md` and `examples/run.py` at c6ef29ca. No file of the two packages had been opened; only their branch names and the task text were known.
Every line below is INFERENCE from those files. "Yes" is a run that ends in the named result. None of it says that the evaluator runs the program rightly; a theorem should say which model of the evaluator it uses.

## Common to 09, 11 and 13

- The theorem should start from a run of the program itself (the bytes of `program.json`), not from a checker written again in Lean, or else prove that the two agree.
- It should hold for any input value, also a malformed one. If it takes only well-formed inputs, it must say so, and the shape must be the one that `run.py` makes.
- One way only: yes gives the claim. A no says nothing. That some certificate is accepted for each true claim is another theorem.
- It should not be true for an empty reason: some input must get a yes (input-1 does).

## 11, `planar.0(⟨⟩)` for (n, G, 0, (rotations, darts, faces, forest))

What the program checks, and so what a yes can give:

1. G is a list of m edges with both ends below n. Loops and repeated edges are allowed, and so is n = 0.
2. The 2m darts are split over the rotations: each dart stands exactly once, at the point where it starts. So the rotations are a cyclic order of the darts at each point.
3. The faces are exactly the cycles of "opposite, then next in the rotation", each listed once and none left out.
4. Two points have the same root exactly when a path of edges joins them.
5. In each connected part with an edge, points − edges + faces = 2. A part without edges is one point and no face.

So: *G has a rotation system of which each connected part has genus 0.* This is a statement about finite lists. That such a graph can be drawn in the plane without crossings is a further theorem (Heffter, Edmonds), about curves in the plane. I expect the proof not to contain it, and every page has to say so. The shelf's page says "can be drawn"; that is the program's meaning, not a proved sentence.
The results `planar.1` and `planar.2` (not planar) can't come out of `run.py`, which always sends mode 0. A theorem on `planar.0` should leave them out by name.

## 13, `code.0(⟨⟩)` for (n, G, d, 0, (coef, word), W)

1. G is a list of m rows of n bits, d > 0.
2. Some sum of rows has exactly d ones.
3. Each sum of rows other than 0 has at least d ones.
4. Therefore d is the least number of ones in a word other than 0, and also the least number of places in which two different words differ. The page says the second, so the theorem should say it too, or the step must be there: the sum of two words is a word.

"Word" must mean the sum mod 2 of any choice of rows, defined apart from the table W. The results `code.1`, `code.2` and `code.3` say other things and should not be mixed in.

## 09, `shortest.0(⟨a,b⟩)` for (n, s, t, G, (0, S, T, P, path))

1. s and t lie in 1..n; each edge has ends in 1..n and a cost given as (p, q) with p = 0 or q = 0, meaning p − q.
2. Some walk from s to t along edges of G costs a − b; it has at most n − 1 edges.
3. No walk from s to t, of any length, points and edges repeated at will, costs less than a − b.
4. a = 0 or b = 0, since `pot` checks this.

Costs may be negative, and a circuit of negative cost may exist where it can't lie on a walk from s to t. A theorem that asks for costs ≥ 0 or for no negative circuit would say less. The results `no-path.0` and `unbounded.0` are for other certificates.

## 07, all inputs

Here the claim should be an equation for every input value x, with the ending and the price:

1. x = [a, b] with numbers a ≥ b: result a − b.
2. x = [a, b] with a < b: failure "No rule fits" in `minus` with order.0(⟨⟩), a, b.
3. x a longer tuple: only the first two parts matter, so 1 and 2 hold for them.
4. x a tuple of fewer than two parts, a number, or a case; or a part that isn't a number: `get` or `compare` gives `option.0(⟨⟩)`, and no rule of `minus` takes that as an order. So failure again, with `option.0(⟨⟩)` as the first argument.
5. The price: work and construction as closed functions of x. In 1 it depends on the bits of a, b, 2^max and the result; in 4 it must use the price of a failed `get` and `compare`, and the size of what is carried into the call.
6. All that only if the allowances suffice. With less, the run stops; a theorem should say from which allowance the ending holds, best "exactly from the price on".
