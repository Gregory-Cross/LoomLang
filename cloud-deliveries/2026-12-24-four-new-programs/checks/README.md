# The checks of this delivery

EV is the built evaluator of edition 4 (`reference/ocaml/linux-quickstart.py`). Python 3.10 or later, nothing else. Run them in this folder.

| Command | What it does | Here |
|---|---|---|
| `drawn.py EV a` (b, c, d) | 300 drawn questions for one program, judged by itself | under a minute each |
| `plant.py EV a` (b, c, d) | three faults in that program; `drawn.py` must notice each | one to two minutes each |
| `table_c.py EV` | program C with a wrong table, and the table compared with a plain search | 5 s |
| `euclid.py EV` | program D: the certificate against Euclid | 20 s |
| `inputs.py EV 8 10 12` | the inputs of the two chosen programs, and B with more and more input lines | seconds; 16 lines take two minutes |
| `axioms_by_file.py FOLDER` | in a built `reference/lean/E4-shelf`: the axioms under each of the ten new files | 5 s |

`../programs` holds the programs as they were delivered. The files on the shelf have the same content, set in shorter lines.
