# 5. Used: from the bytes to the claim

SOURCE, proved in Lean, in `reference/lean/E4-shelf/Shelf4/FromFile` after [patch 21](series/21-shelf-from-files.patch). The files are `starts/….json`, the documents that `examples/run.py NAME --prepare --records FOLDER` makes of the first inputs; the check makes them again and compares the bytes.

| Program | Theorem | Says |
|---|---|---|
| 08 | `prime_file` | if a run of these 29,726 bytes returns `prime.0(⟨⟩)`, then **7 is prime** |
| 10 | `pell_file` | if a run of these 48,510 bytes returns `pell.0(⟨⟩)`, then **3, 2 is the least solution of x² − 2y² = 1** |
| 13 | `code_file` | if a run of these 42,832 bytes returns `code.0(⟨⟩)`, then **3 is the least distance of the code with the row 111** |
| 01 | `sum_file` | these 758 bytes have a run, and **every run returns 5 and pays 32 work and 3 construction**. No "if": the kernel has run the reader |
| 08 | `run08` | the file of 08 has exactly one run |

**The better theorems are the general ones**, `prime_any`, `pell_any`, `code_any`: for *every* file that carries the program, whatever its question and its allowance are, a yes means that the number *in the file* is prime, and so on. They need one computation for each program, not for each file. So a user with another question has a theorem already and need not run Lean.

**How long, and could it stand beside each proof?** Yes. A program and its file cost 15 to 53 s and about 45 lines, most of them the statement. Beside that the shelf's library takes minutes. For all 25 programs I expect 5 to 8 minutes (INFERENCE). The longest definition decides: 12 has one of 237 sites, 11 of 111.

**Seen to fail:** [checks/shelf_faults.py](checks/shelf_faults.py), results in [results/shelf-faults.txt](results/shelf-faults.txt).
