# 13 binary code — kernel PASS

SOURCE: exact pinned `reference/lean/E3-shelf/Shelf/Code/Distance.lean` defines Binary n w, word n G S and Least n G d: two distinct codewords whose Hamming distance equals d, and d is a lower bound on all distinct pairs. `Code/Proved.lean` is the existing soundness layer. The new converse is `LoomE3.ShelfCode.complete674` in `Complete674.lean`.

Hypotheses: every generator row is a length-n binary vector, and Least n G d. Conclusion: an attaining binary coefficient vector c of length G.length, binary word w of length n, table lower674 n G G.length of exactly 2^G.length binary words that includes every mathematical word, and exact logical price p for

`Returns program (question n G d (rows [c,w]) (rows (lower674 n G G.length))) yes p`.

The recursion lower674 starts with the all-zero word and then appends the previous table XOR the next row, keeping repeats. In the page's ordering, the first row changes fastest. The four delivered Lean modules prove the attaining witness, row-by-row pairing and lower-weight bounds, full coverage, and the reverse of the source helper value computations including the actual `program.value 37` return. The final theorem joins the actual program value to `Returns` using `returns_of_value`. Thus it delivers the expected E3 mathematical result at every unmarked grant covering the exact p; `Returns` also gives the precise insufficient-grant behavior. No claim that the host/adapter admits the full mathematical input, no physical run.

The table size and row lengths are kernel checked in the final theorem. With m generator rows, evidence payload m+n+n·2^m binary fields, apart from tag/dimensions and tuple framing. The explicit lower table may be exponentially large. This is format-specific, not a general lower bound on proof length. A zero-only code has no true Least predicate; rank deficiency and repeated codewords otherwise cause no problem.

The final theorem's audit in FINAL-R0.log lists exactly propext, Classical.choice, Quot.sound. The helper had unsuccessful initial elaborations (source reverse R0–R2 and initial pure proof), fixed before the final source and audit; no early result was claimed. See logs and build history. A separately verified numerical grant formula from previous cards/drafts was not newly joined here; actual existential exact-price covering-grant theorem is the result.

Replay: stage these four Lean modules in the same root as E3 and E3-shelf as described in COMMANDS.md, then invoke the exact dependency build script with target Complete674. Kernel4.34 core only and one blocking heavy-build slot, same caps. No independent source review or evaluator installation.
