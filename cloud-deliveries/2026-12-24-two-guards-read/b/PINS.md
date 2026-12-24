# Which hand-written pins can go?

PROPOSED. Nothing is removed by the patch.

**Can go**, once the list is in and somebody has read it against them one last time: the examples in `E3-shelf/checks/Audit.lean` that only unfold a definition so that it can't change unseen.
- 08: `Good`, `GoodRows`
- 09: `Input.encode`, `encodeCert`, `noPathCert`, `negativeCert`, `finiteResult`, `edges` and `path`, `Walk`, `cost`, the three kinds of answer
- 10: `floorBound`, `checkedRows`, `rowOK`, `inputV`
- 11: `points`, `edges`, `faces`, `Step`, `tail`, both on `Chain`
- 13: `word`, `distance`

That is about 60 lines. The two faults "written otherwise, though it means the same" in `check.py` are then noticed by the fingerprints.

**Stay:**
- the statements of the main theorems, written out: a digest can't be read, and they say what must be true;
- `named` in both audits: it gives the names for the list;
- the comparison of the programs with the shelf's files, and that of `programs.jsonl`: a file isn't under a theorem;
- the axioms, the forbidden words, the kernel's second reading;
- `E3/checks/pins.json` and `quotes.py`: the pages aren't Lean.

**What a removal costs:** the examples say in Lean what the definitions mean, a second time. Who wants to keep that as reading matter loses nothing by keeping them.
