# 0378: what I expect

Written 2026-12-23T12:07Z, after reading the five patches as source and program.ml around them, before the author's REPORT, INVARIANTS and checks, and before any run.

Five parts: **sites** (a table of a definition's sites), **defs** (positions of definitions), **scope** (binders in scope by spelling), **distinct** (repeated names), **branches** (branch numbers).

1. **Regular image: no byte changes.** The JSON reader refuses a repeated member, so site and definition names are unique before any table exists; and every table keeps the first entry, as the list search did. A miss gives `None` in both, and the message is built by the same `fail`.
2. **Order of two errors.** No table build can fail, so it can't come before another error. The fields added to the decoded record are constants, so the order in which OCaml evaluates the other fields stays. If I am wrong anywhere, it is here: documents with two faults in different fields must show it.
3. **B8 (shared sites).** After the filter of unreached sites the table must be rebuilt; it is, twice.
4. **Scope.** `sort_uniq` follows the search, so only the set of binders counts. Same set. The key of `checked` stays the plain list; were the map in the key, equal scopes could compare unequal.
5. **Branches.** `Nat.equal` is `Nat.compare = 0`, so the map agrees with the search. First wins for find; every later one is reported.
6. **Equal hashes** cost time only: `Hashtbl` compares keys.
7. **The probe image is the weak place.** `program-sites.json` instruments pieces of program.ml by their text. Changed lines leave the table, so the image won't build until the table and the pins in run.py are made anew, and the bound probe streams may lose lines for reads that no longer happen. `distinct` runs the old search in the probe image and the new one in the regular image: then the probe image no longer shows what the regular one does.
8. **Gain.** Nothing on the committed starts (small documents). Much from some hundred sites on, where the searches are quadratic: a factor, not a percentage. `sites` should bring most for one long definition, `defs` for many definitions, `scope` for long chains of let; `distinct` for large pools; `branches` little.
9. **What I would take before measuring:** sites, defs; scope if the gain is large; not distinct as written.
