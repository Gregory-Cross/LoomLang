# Frozen before any proof was opened

Written 2026-12-24T06:44:54Z, at commit c6ef29ca759246421c4fe2946d47aae9620f1528. SHA-256 of examples/08-prime-proof-tree/program.json: adea129385bf4533a03345c9d562f4dadf60c1c510e0c8c33280a809f1ccfd5c.

Read until now: program 08 and its README, `examples/run.py`, `examples/README.md`, and `Value`, `Program`, `Price`, `Run` of `reference/lean/E3`. Of the outside worker's branches: the list of file names only.

## The theorem that would deserve the sentence "a yes means prime" (PROPOSED)

Let P be the program in Lean that the document `examples/08-prime-proof-tree/program.json` denotes: all 12 definitions, the entry `check`, the declared choices.

> For every schedule σ, every input value v, every allowance k and every outcome o:
> if `Runs P σ v k o` and `o.result = returned (prime.0(⟨⟩))`, then there are a natural n and a value c with v = ⟨n, c⟩, and n is prime.

| Question | Frozen answer |
|---|---|
| Which runs | `Runs` of `LoomE3/Run.lean`, the relation of the edition's text in Lean, from the entry. Not a function written for the proof, not a run of one helper |
| Which inputs | every `Value`; no premise that it has the form of a certificate, is small, or was made by `run.py` |
| Which allowances | every pair. A price may not be a premise |
| Which schedules | every one. For the schedule without interruption alone: a nit, if it is said |
| What is a yes | the end `returned` with the value case 0 of the choice `prime` with **one** case, payload the empty tuple. `composite.0`, `unknown.0`, `truth.1` are no yes for this theorem |
| Which number | the first field of the input itself, not a number that the proof chooses |
| Which definition of prime | n ≥ 2, and every natural d that divides n is 1 or n; `∣` and `≤` of Lean's core on `Nat` |
| Which program | equal, site by site, to the document in the repository |

Weaker, and to be named as such if found: a premise that the run is of some length; a premise on the form of v; n = "the number in the certificate"; the statement for `prime` in place of `check`.

Not asked: that each prime gets a yes, that a run ends within a price, that `run.py` or the evaluator is right.

## What must also be seen

1. Not empty: a kernel-checked run on a real certificate that ends in this yes, for a small prime and a middle one.
2. A no is possible: the same for a rejected input.
3. Three faults in the program and three in statement or definitions, each seen to fail.

## Why the program should have this property (INFERENCE, my own reading, before the proof)

- A comparison with something that isn't a natural returns `option.0(⟨⟩)`. No branch of `order` or `truth` takes that, so it travels to the end as the answer; it isn't the yes. So a yes forces every compared value to be a natural.
- `prime.0(⟨⟩)` is formed at one place only, after `prime(n, c)` returned `truth.1`.
- `prime` says `truth.1` in the leaf only for n = 2, and in the tree only if 1 < g < n, the rows are accepted against n − 1, and g^(n−1) is 1 modulo n.
- A row is accepted only if q·t = n − 1, `prime(q, …)` accepts, g^t isn't 1 modulo n, and the product of the q^k so far doesn't exceed n − 1. At the end the product is n − 1. So each prime factor of n − 1 is one of the q, and the order of g is n − 1.
- The arithmetic helpers have no bound on numbers. `mulstep`, `mmstep`, `powstep` need y ≥ p at the start for their result to be right; the callers see to it by treating 0 and 1 apart.
