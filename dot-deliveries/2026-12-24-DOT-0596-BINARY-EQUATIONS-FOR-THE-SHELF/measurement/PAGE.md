# Binary equations: solution or contradiction

All arithmetic here is modulo two: 1+1=0. A row has one coefficient per unknown, followed by its right-hand side. For example, with x₀,x₁,x₂, the row [1,0,1,1] means x₀+x₂=1.

Write a system as in system-sat.json, with explicit n (number of unknowns), or system-unsat.json. The plain Python finder uses elimination; it is not trusted for the result. The Loom program checks what the finder supplies.

From this directory:
```sh
python3 -B finder.py system-sat.json > certificate.json
python3 -B start.py certificate.json > start.json
python3 -B /path/to/LoomLang/reference/ocaml/linux-quickstart.py /path/to/new-build build
python3 -B /path/to/LoomLang/reference/ocaml/linux-quickstart.py /path/to/new-build run start.json ordinary
```
Use the E4 reference on the named base with last-lines-four's applicable evaluator patch, not the old E3 evaluator. Build once, then only repeat the last command for a new start. The Linux quickstart's finite record-file and host limits may stop long runs; that is incomplete, not an answer. The start's default grant is generous; set both allowance axes by adding W C to start.py's argument list.

The packed certificate is [n, augmented rows, mode, witness]. Each row is the natural ∑ coefficientᵢ·2ⁱ plus RHS·2ⁿ. A bit above position n makes the row invalid; the program rejects it, rather than silently truncating it. A short row naturally has zero high bits. Mode 0 gives a solution natural with xᵢ in digit i, strictly below 2ⁿ. Mode 1 gives a selection natural of row indices, strictly below 2^(number of rows). The finder rejects incorrectly written row lengths before packing; you can test the Loom width guard by editing the packed certificate directly.

- `linear.0(⟨⟩)`: exactly this witness assignment satisfies every input equation.
- `linear.1(⟨⟩)`: exactly these selected input rows sum to the row of all-zero coefficients and RHS one; therefore no assignment satisfies all equations.
- `truth.0(⟨⟩)`: this submitted certificate did not pass. A wrong-kind malformed input can instead return `option.0(⟨⟩)`. Neither is an accepted certificate. It is **not** a theorem that the system lacks a solution.

For system-sat.json the finder chooses x₀=0,x₁=x₂=1, witness 6 (witness 1 is another solution). The three packed rows are 13,6,11. In system-unsat.json the third row has RHS zero, so all three rows sum to 8, selection 7. Change the submitted solution's low bit, or use selection 0 for the inconsistent example, and Loom must reject. Likewise a row of 29 in a three-variable system is too wide and must be rejected. Running out of W or C is a stop, not acceptance or mathematical rejection. Try writing a system of your own, then check both an honest and an edited certificate.
