# What the second check says about prime-proof trees
The shelf asks a precisely bounded question: for the supplied natural n and proof tree, does this Loom checker accept its evidence? A positive ending `prime.0(⟨⟩)` means the checker returned that value; a negative ending is not a proof that n is composite. With the mathematical invariant for the checker established separately, the positive ending can justify primality. A resource stop is not an answer.

In this experiment we obtain the exact generated C text without compiling it. A separate restricted reader checks the metadata, operation, binder, child and rule identities against the written source; it checks the token structure of the emitted bodies and tracks ownership, arithmetic and records in its own model. The actual reference evaluator on Linux supplies a separate stream. We compare every byte, not just the final bit or the total cost. The input, grant, edition and observer are fixed. A parse failure, mismatch or incomplete run is not a pass. A covered positive comparison therefore gives evidence that this particular text and reference run agree under this restricted interpretation.

It does not prove a general compiler-correctness theorem, that arbitrary C is safe, that the compiler runtime's physical execution matches this model, or that every proof offered to the checker is valid. We did not execute the generated C in this experiment. The reader is not a full C semantics or a production verifier, and its source binding also matters; a shared wrong premise could fool both.

After reproducing the bound input tree, patch chain and Linux reference build using REPORT.md, one command runs the comparison for shelf prime input 1, ordinary observer:

```sh
python -B q0574/delivery/shelf-check.py q0574 08 1 3 ordinary
```

Look at the explicit `exact`, `parse`, `exit`, `steps`, byte counts and stream SHA fields. This comparison is separate from any installed compiler run.

From the outer card scratch directory, the arguments after the script are card directory, shelf program number, input number, edition (3 or 4) and observer. `parse=YES` means the restricted reader took the text; `exit=0` is the actual evaluator exit; `exact=true` means complete byte-for-byte model/reference agreement. `steps` counts abstract model instructions, not reference work or elapsed time. The comparator removes the old 2,000 instruction ceiling but retains time/memory/stream limits. These are separate axes: exact agreement on a negative answer or a semantic allowance stop is not a positive mathematical answer. A host/transport incomplete run is not exact. In the recorded example 08/1/3/ordinary the reader returned parse YES, exact true, exit 0 and prime.0(⟨⟩), with 5,210 model actions; see PANEL.jsonl for its data.
