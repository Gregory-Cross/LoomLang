# The checks

Written for this review. Nothing is from the author's folder. Needs gcc, OCaml, Python 3.13, and for Windows mingw and wine. Set `TREE` (a copy of the repository, with or without the patches), `WORK` (a scratch folder), `EVALUATOR` (`python3 reference/ocaml/linux-quickstart.py OUT build` makes OUT/evaluator).

| Command | Question |
|---|---|
| `same.py worker FROM COUNT OUT`, then `same.py compare OLD.. -- NEW..` | the same bytes from the old printer and the new one? |
| `limit.py PROCESSES [NAME..]` | one call below the limit, at it, one above |
| `stack.py [windows]`, `stack.py measured NAME..` | what stands on the stack beside the counted frames |
| `slow.py`, `full.py NAME`, `bytes.py` | times, and what fits into 8,000,000 bytes |
| `nested.py K` | do the tables of argument sets grow without the frame? No |
| `plants.py TREE OUT`, `kept.py TEST OUT` | which kept test sees eight faults; a kept test with this gcc |
| `older.py OLD NEW` | editions 1 and 2: the same text for the C compiler? |
| `wine.py WINRUN.EXE NAME..` | Windows images under wine (winrun.c starts them) |
| `deep_row.py FILE` | how the new row of a1_deep.json was made |
