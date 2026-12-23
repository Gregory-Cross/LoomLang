Reproduction with official Lean 4.34.0 and standard library only:
```sh
ulimit -v 8388608
timeout 120 lean -j1 -s131072 Pell.lean
```
The actual Linux workshop ran this with its preinstalled executable and shared exclusive build lock. No source outside bound inputs and Lean's core libraries was used.
Run separately, for the explicitly marked historical scaffolds:
`timeout 120 lean -j1 -s131072 Skeleton.lean`.
Do not interpret its `sorryAx` as a verified theorem. Skeleton-R1-INVALID.lean is historical and knowingly false (reader's counterexample).
