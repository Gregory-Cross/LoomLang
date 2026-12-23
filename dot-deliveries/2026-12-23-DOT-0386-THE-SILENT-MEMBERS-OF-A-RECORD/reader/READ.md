# Simulated independent reader test: E3 records

This is a synthetic reader, not a human trial. I read only the appendix RECORDS.md and the bound E3 EDITION.md and PROGRAM-INPUT.md (hashes verified against public-inputs.json). No implementation, stored examples or other author files were consulted. My hand predictions of the entry and projection were frozen with SHA-256 before executing. See hand_notes.md for ambiguities and assumptions. The start uses a3a-pair and a caller-written pool label "two" for natural 2, main(p)=local main.p, ordinary, grant 10/10, selecting entry visit 1. Its context is supplied labels, not a deployment receipt.

## Run on Linux by Dot

Ran the existing workshop-base356/build/evaluator directly with reader386/entry2 ordinary program-stdin and the exact byte count of input.json on stdin; held loom-workshop-r5/build.lock, 1GiB virtual memory, 8MiB stack, 12s timeout. Exit 0, stderr empty, three records. No rebuild or native compiler run, no independent machine-version or full binding proof. Actual read has a [1,0] debit, prefix 2 and [8,10] availability. The input and both predictions had unchanged frozen hashes after run.

## Comparison

Hand line 1 vs actual line 1 (entry), hand line 2 vs actual line 3 (projection): recursively identical values, types, object key sets and array order; zero absent, additional or different fields in either. Both happen to be byte-for-byte equal including terminal LF, but no general canonical byte derivation or replay qualification follows. Actual line 2 is the separate local read; its debit and effect were predicted in hand_notes, but its complete record was outside this two-record exercise and is NOT RUN as a hand record comparison.

The exact shape of some entries was not fully stated in the appendix; I made explicit assumptions in hand_notes before running. Even though these happened to match, those shapes are NOT RUN as uniquely derived specifications, and the observed WorkCheck does not settle the more general PairCheck wording. Recommend naming the entry event string and exact types and shapes for initial/settled/outstanding/held_account, distinguishing which event classes use WorkCheck vs PairCheck, and giving canonical whitespace and LF conventions explicitly if the intended audience must produce exact bytes.

Bounded test only: no evidence about interrupted, refused, compound or linked-exact records.
