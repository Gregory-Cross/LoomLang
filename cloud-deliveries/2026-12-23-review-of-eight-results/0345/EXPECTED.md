# 0345: expected before opening the author's pages (2026-12-23T09:06:04Z)

- E1. A fresh Linux box has no OCaml. The page must say how to get 5.5.2 (opam or source) and what that costs in time; a compiler from source is the likeliest break of "ten minutes".
- E2. `run.py build` checks the pinned Windows distribution, so on Linux it must refuse; the page must go round it (direct ocamlopt or a helper) and say so.
- E3. The records of the suites should have the digests bound in run.py although the executable differs.
- E4. The page must say in plain words: not the pinned build, so no receipt, no conformance claim.
- E5. Likely literal breaks: a missing package (opam, m4, unzip, bubblewrap), a path that only exists on the author's machine, a branch not on main, network limits.
- Planted faults: a changed source file and a changed start must each make the digest comparison fail.
