# 4. Is the reader the same function as before?

**Yes, as far as it can be said: one part is proved, the other tested. No proof of it can exist in Lean as things stand.**

| Change in `Decode.lean` | Same for all inputs? |
|---|---|
| `s.contains '.'` became `s.toList.contains '.'`, three places | **Proved now**: `Decode.dot_same`, in patch 35 |
| `==` of trees, derived by Lean, became `J.same`, written out | `J.same` is proved to be equality (`J.same_iff`, there before). **The derived one is opaque to Lean**, so "both agree" has no proof. Tested: all pairs of 3,014 trees, 9,084,196 pairs, 0 differ; with a planted change 108 do. Kept as check 10, `checks/Trees.lean` |

INFERENCE, by reading: `==` on trees is used at seven places, and each time one side is `null` or a fixed text, or (at the operands of a `prim`) the left side has just been read as the name of a site. So only the kind of a tree and one text ever decide.

**The whole reader, old beside new:** 21,562 documents, the 1,562 of the repository and the first 20,000 of [02](02-written.md) (seeds 1 to 4); each answer whole, with the words of every refusal: 0 differ. Old is the reader after step 30 of the whole list.

## Older theorems and fingerprints

- **No older statement moved**: `checks/statements.txt` of `E4` only grows.
- **Eleven older fingerprints of `E4` do move.** The report says none did. It was right for its tree, where `E4` had no such list; the whole list brings one (step 28). They are `Decode.documentOfBytes_ok` and the `_text` and `_unique` of `expr`, `pattern`, `read`, `reservedGrounds` and `rootGrounds`.
- Why, looked up declaration by declaration for all eleven: under the six of `read`, `reservedGrounds` and `rootGrounds` **nothing of ours has changed**. Lean numbers a helper (`_sparseCasesOn_1`) by the first text that needs it, and that is now `J.sameItems`. Under `expr`, `pattern` and `documentOfBytes_ok` stand the two changes themselves, as they should.
- **No older fingerprint of the shelf moves**: see [05-build.md](05-build.md).
- The list of `E4` must therefore be written anew with this patch; patch 35 does it. Whoever applies 33 alone sees check 3 fail with exactly these eleven and the names that are new.
