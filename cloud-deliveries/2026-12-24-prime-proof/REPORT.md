# The prime proof: reviewed and packaged

**The theorem: PASS.** Whenever a run of the shelf's program 08 on edition 3, as `reference/lean/E3` states it, returns `prime.0(⟨⟩)`, the input was a question about a number n, and n is prime: for every input, allowance and schedule. It is what I had frozen before I opened the proof, a little stronger.
**The package: PASS WITH NITS**, by a fresh reader. All ten nits are mended except one PROPOSED below; the mended text passed all checks but wasn't read a second time.

**Open**
- Owner: five sentences on pages, a patch each: `package/06` to `10` (10 is the front page).
- The package stands on commits 07 to 11 of the three installs, which aren't on main yet.
- **I am the author of most of the packaged proof** (section 7). The theorem is the outside worker's, the shorter way to it is mine. Independent are the kernel and the reader, not I.
- The credit to Lehmer is from memory; his paper (1927) couldn't be opened from here.
- NOT RUN: Windows; the reference evaluator and `examples/run.py`; a second reading of the mended package; the six faults against the package (it has its own 17).

## 1 and 2. The statement

SOURCE: `FROZEN.md` was pushed before I read any proof or report of the worker. `statement/Statement.lean` writes the frozen sentence out and derives it from the worker's `ordinaryYesPrime`. Its definitions, followed down to Lean's core, are in `Value`, `Program`, `Price` and `Run` of `../E3` and in the 12 definitions of the program, nowhere else (`logs/statement.txt`). *Prime* is: n ≥ 2, and each divisor is 1 or n. No premise on the input, the price or the schedule.

Not empty, computed step by step by the kernel (`runs/Yes.lean`): a yes for 7 at the price 8626 and 630, which is that of the shelf's page; for 101; for 1009, which `run.py` can't finish. The shelf's wrong certificate for 7 gets `truth.0` at 1124 and 86.

## 3. The program

SOURCE: `program-equality/`: my reader in Python and my printer in Lean give the same 829 lines, 811 of them sites. Same result for the packaged program.

## 4. The build as delivered

SOURCE (`logs/as-delivered.txt`): the 66 patches on the installs, from nothing, one thread: 3 min 8 s, no error. `leanchecker` read 105 modules of the shelf and the 15 of `LoomE3` under them again: exit 0. Axioms: `propext`, `Classical.choice`, `Quot.sound`. No `sorry`, `native_decide`, `unsafe`, `implemented_by` or kernel option. The worker had marked this build NOT RUN.
INFERENCE: these patches would not pass the folder's own check, which refuses warnings: their modules give 86.

## 5. Six faults

SOURCE: `faults/six.py`, `logs/six-faults.txt`. For each the kernel shows a run that makes the theorem false, the same file fails without the fault, and the proof no longer builds.

| Where | Fault | Run that refutes it |
|---|---|---|
| program | a row may have q·t > n − 1 | yes for 15 |
| program | g^(n−1) may be more than 1 modulo n | yes for 9 |
| program | a product that is too large counts as n − 1 | yes for 15 |
| statement | prime means at least 3 | yes for 2 |
| statement | the answer no counts as the yes | no for 4 |
| definition of a run | numbers with equally many digits are equal | yes for an input of three fields |

My first forms of four faults were wrong (another site, another binder, a fault that made no false yes, one that `E3` itself caught) and were replaced.

## 6. The general tool

SOURCE: 0554 proves for any program, input, allowance and schedule: a run that returned v has a finite derivation of v, without prices; the derivation determines v; and what the rules of `../E3` compute is what it gives. That is the missing way back, and it is right.
It isn't yet enough for all later proofs: a derivation has to be taken apart by hand at each site, and nothing leads from a derivation to a run. So the worker still proved all arithmetic forward, with prices: most of the 1.4 MB.

Added in the package (`Shelf/Meaning.lean`): a function `P.value f vs`, what a call returns. It satisfies the equation that the body of f writes down; a run that returned gives its value; and a value gives a run at some price. Right and wrong inputs are one equation.
Limits: no formula for a price; no statement about runs that are refused, interrupted or fail at a call; that a recursion ends must be shown in each proof.

**Would 09 and 10 be shorter?** 10: yes, tried. SOURCE (`trial-program-10/`): both final theorems again in 302 lines, 16 KB, where 16 files have 4,935 lines, 981 KB; the old statements follow word for word; the kernel read it. 09: INFERENCE, probably also; NOT TRIED.

## 7. The package

`package/INSTALL.md`, ten patches. In place of 66 patches with 1.4 MB there are eight files with 107 KB, 38 of them the program. `yes_iff_good` is new: exactly the right certificates get the yes.
Kept from the worker: the theorem, the derivations and the way back, the idea of the mathematical proof, the certificate condition. Written anew: the arithmetic, the reading of rows and tree. Left out: the worker's five faulty programs (the folder's check has its own faults) and the wrapper for `power_demo`, which `check` never calls.
Program 06 of 0544: its answer on every input, and its price on two numbers. Left out: which axis is short with one unit too little; that some q gets a yes exactly if n is even.
SOURCE: check passed, 1,099 theorems, 54 files read again by the kernel; 17 of 17 planted faults noticed; commits 1 to 3 build one by one (before the reader's nits); all patches apply with and without commit 12 of the installs. `check_pins.py` gives 2 here with and without the package. The findings: `READER.md`.
PROPOSED: pin the statements on 09 and 10 in `Audit.lean` too; put program 10 on the tool, which takes about 1 MB out of the folder; move `Meaning.lean` to `../E3`.

## 8. In plain words

What is proved: If this program says yes to a number, the number is prime, whatever was handed in with it. And it says yes to every certificate that is right, if it may work long enough.

What isn't: That the machine on which you run it follows the rules without a mistake. And that every prime has such a certificate, or that a no means anything about the number.

## 9. Whose mathematics

The page of program 08 names nobody today. SOURCE: Pratt, *Every prime has a succinct certificate*, SIAM J. Comput. 4 (1975), 214–220; and D. H. Lehmer, *Tests for primality by the converse of Fermat's theorem*, Bull. AMS 33 (1927), 327–340, exists and starts from Lucas (both by web search). INFERENCE, from memory: the criterion is by Lucas, but the form used here, with only the prime factors of n − 1, is usually credited to Lehmer. So "by Lucas" alone would be a little short; patch 08 names all three, with "usually credited". The reader recalls that Kraitchik (1926) is sometimes named too; not checked. Nothing here is claimed as new.

Lessons: Before many cases are proved with prices, prove once that a definition's value satisfies its own equation; right and wrong inputs then fall to the same lines (1.4 MB became 107 KB). And a check that looks at names of theorems doesn't see a weakened statement: pin the statement.
New ideas: program 10, then 09, on `P.value`; the same function for runs that fail at a call, so that program 07 can be proved; a script that writes the Lean program and its equations from any `program.json`, so that programs 11 to 13 start from there; the words `implemented_by`, `extern`, `csimp`, `unsafe` also in the check of `../E3`.
