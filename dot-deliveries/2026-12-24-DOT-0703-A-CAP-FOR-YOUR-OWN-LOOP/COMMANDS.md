Use Lean 4.34.0 core only. The example source is in this packet; E3 modules at base are named in input bindings. In an isolated directory, copy exact reference/lean/E3/LoomE3 tree and five new .lean modules into source root. Create olean; set LEAN_PATH to its absolute path. For each module in order:

    LoomE3/Value
    LoomE3/Program
    LoomE3/Price
    LoomE3/Run
    LoomE3/Total
    LoomE3/Admission
    LoomE3/Allowance
    LoomE3/Width
    LoomE3/Refused
    LoomE3/Rules
    LoomE3/Programs/Lemmas
    LoomE3/Programs/TupleSum
    LoopKit703
    TupleAgain703
    Countdown703
    Uniform703
    Checks703

Acquire shared build slot, make olean subfolder matching module directory, then run:
    (ulimit -v 8388608; timeout 150s lean -j1 -s65536 -o "olean/$module.olean" "$module.lean")
Release before next module; lock wait limit 180 seconds. No extra libraries or network fetch. Inspect exit and printed axiom audits. All five new modules passed. No evaluator invocation.
