# From the worker's theorems to the frozen sentences

Put the files into `Mine/` beside `Shelf/` of the tree that holds the installs, 0554 and 0559; the header of each file says what it needs from the package (`Meaning`, `Reading`, `Loops`, `Planar/Rotation`, `Code/Distance`, both `Program` files, copied to `Mine/` with the namespaces `MineCode` and `MinePlanar`).

- `Statement13.lean`: `frozen13` follows from `code13_exactPairDistance`. `Statement11.lean`: `frozen11` follows from `ordinaryYesCertificate`. In each `same_program` is `rfl`: the worker's program is the one that my own reader makes from `program.json`.
- `Used.lean` lists the definitions that a statement needs, down to Lean's core. Result: `../logs/statement.txt`.
- `lean_program.py`: my reader of `program.json`; it writes the Lean text of a program.
- `cert11.py`: makes the lists of a certificate for program 11 from edges and rotations.
