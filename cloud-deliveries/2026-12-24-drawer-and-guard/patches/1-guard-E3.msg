Let the guard of the proofs find axioms file by file

If one file has an axiom and another a theorem of the same name, Lean keeps the theorem when both are read together. Two such files can prove each other's axiom, and no axiom is left to be seen. So the list of each file is read by itself. One planted fault more, 68 in all.
