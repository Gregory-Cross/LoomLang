# Can a weakening move no fingerprint?

SOURCE: tried with small modules, a base and a change each ([checks/kinds.py](checks/kinds.py), [results/kinds.txt](results/kinds.txt)): 14 kinds that must move, 6 that may stay. INFERENCE where marked.

| Kind | Moves? |
|---|---|
| Another instance; a second instance that is chosen from now on | yes |
| Notation with another meaning | yes: the kernel's term counts |
| Body of an `opaque` constant | yes |
| Reducibility (`@[irreducible]`) | no, and nothing is weaker: the term is the same |
| Axiom in the statement, or under it | yes |
| Axiom under the proof only | no. The audits refuse every added axiom |
| Numbers, texts, another field of a structure | yes |
| A private definition with the same name and another body | yes |
| The definition moves to another module and is emptied there | yes. Two modules with one name can't be imported together (INFERENCE) |
| One more constructor three definitions down; a condition inside a definition | yes |
| One more hypothesis | yes |
| `implemented_by`, body of a `partial` function | no: the kernel knows neither. A theorem doesn't speak of that code. In `reference/lean` this concerns the reader, `Decode.lean`. The shelf's check refuses the word `implemented_by`, that of E3 doesn't |
| A traversal that ends early | no way found: it has no bound, and what is missing or unknown stops the program |
| **An instance in the checked folder that the program itself then uses** | **Dot's: no.** It imported the folder and wrote numbers with `toString`, so an instance of `ToString Nat` that writes the new number as the old one hid the change. `eight.py` plants instances of the same sort against the audit |

**Mended:** the program imports Lean alone and reads the modules as data (`importModules` without extensions). Encoding and digest are Dot's, so the values can be compared: for all 180 theorems of my list my program and Dot's give the same value.

Dot's list was made elsewhere and on an older base; all 168 of its entries that I take over are the same on way A. Left out are its 14 names that end in `brecOn…eq`: Lean makes them, nobody claims them.
