# Peak memory of two evaluators against a*(L+I)+b(P), profile a3b-pair, edition 3
Measured (one run per size, 2 at once, records to /dev/null, `ru_maxrss` by `wait4` from the static launcher `rss.c`). L = most cells alive, counted by `alive.py` at three small sizes, exactly on a line, and continued along it; I = digits of the start's pool. Linux x86-64, OCaml 4.14.1, Rust 1.97.0.
Images: **main** = reference as built by the quickstart; **patched** = the same staged sources with the one line of `3-ledger.patch`; **o=20** = `OCAMLRUNPARAM=o=20`; **rust** = `contrib/evaluator-rust`, unchanged.
Floors: launcher with an empty static program 584 KB, with an empty dynamic one 1,244 KB. Smallest runs: rust 2.2-2.5 MB, OCaml 8.3-8.5 MB.
Programs (`programs.py`): **A** f(n,p)=f(n-1,<n+1,0>), 117 cells whatever n. **B1** list of cases, 2 cells a turn. **B2** p:=<0+1,p>, 4 cells a turn; **B2r** also prints the list. **C1** 8 sums of N digits in a tuple, N grows. **C2** a list of 4,097-digit sums, its length grows. **D1** f(n)=1+f(n-1), 30 cells a waiting call (27 are its counter). **D2** f(x)=1+f(x), ended by the grant, 3 cells a waiting call.
## Slopes: bytes per TURN (A), bytes per CELL of L+I (others); least squares / last two points
| | main | main o=20 | patched | patched o=20 | rust |
|---|---|---|---|---|---|
| A | **2956 / 3236** | **1559 / 1655** | 9 / 6 (32 KB in 3,750 turns) | 5 / -14 | **0 / 0** (10^4 to 10^7 turns) |
| B1 | 1377 / 1585 | 706 / 745 | 146 / 24; larger sizes 313 | 146 / 140; larger 167 | 24.2 / 24.4 |
| B2 | 1093 / 1110 | 605 / 634 | 299 / 438; larger 394 | 172 / 216; larger 181 | 24.0 / 24.2 |
| B2r | 1572 / 1398 | 1347 / 1414 | 969 / 993 | 970 / 1018 | 31.9 / 31.8 |
| C1 | 375 / 432 | 285 / 305 | 427 / 542 | 289 / 295 | 0.2 / 0.2 |
| C2 | 30 / 17 | 9 / 14 | 20 / 6 | 8 / 10 | 0.2 / 0.2 |
| D1 | 619 / 533 | 593 / 597 | 455 / 248 | 437 / 297 | 2.7 / 2.7 |
| D2 | 5610 / 7397 | 3973 / 4758 | 4984 / 6588; larger 6051 | 3189 / 3605; larger 3816 | 21.3 / 21.2 |
## Sizes and KB (all rows with times: `ocaml.txt`, `rust.txt`)
| | sizes | cells L+I | main KB | patched KB | patched o=20 KB |
|---|---|---|---|---|---|
| A | 250 500 1000 2000 4000 turns | 173 | 8808 9132 10216 13112 19432 | 8304 8304 8312 8324 8336 | 8336 8432 8452 8432 8404 |
| B1 | 200 400 800 1600 3200 | 513 913 1713 3313 6513 | 8464 9044 9436 11572 16524 | 8416 8528 8652 9168 9244 | 8412 8544 8568 8852 9288 |
| B2 | 200 400 800 1600 3200 | 913 1713 3313 6513 12913 | 9116 9164 10768 14540 21476 | 8276 8736 9108 9284 12020 | 8480 8604 8840 9176 10524 |
| C1 | N = 1024 2048 4096 8192 16384 | 9238 18454 36886 73750 147478 | 11244 12804 17668 30000 61112 | 10944 13504 21404 30184 69188 | 10992 12364 15436 27704 48952 |
| C2 | 5 10 20 40 80 | 24709 45209 86209 168209 332209 | 18736 18560 19900 24288 26952 | 18684 20752 22296 24572 25492 | 14940 15656 16152 16188 17732 |
| D1 | 20 40 80 160 320 | 661 1261 2461 4861 9661 | 8728 10144 10792 12172 14668 | 8648 10108 10808 12024 13188 | 8756 10120 10936 11772 13164 |
| D2 | 50 100 200 400 800 | 185 335 635 1235 2435 | 9204 10952 11632 13516 22184 | 9260 10676 11668 13072 20792 | 9380 10912 11712 12800 17024 |

Larger, patched / o=20 (`more.py`): B1 L+I 12913, 25713: 11244, 15160 / 10044, 12136. B2 25713, 51313: 16552, 26396 / 12928, 17452. D2 1835, 3635: 15828, 26464 / 16036, 22744.

| rust | cells L+I (A: turns) | KB |
|---|---|---|
| A | 10^4 10^5 10^6 4*10^6 10^7 | 2172 2348 2492 2356 2344 |
| B1 | 100113 200113 400113 800113 1600113 | 4528 6840 11568 20904 39980 |
| B2 | 200113 400113 800113 1600113 3200113 | 7100 11640 21260 39588 77456 |
| C1 | 294934 589846 1179670 2359318 4718614 | 2348 2556 2492 2868 3276 |
| C2 | 1029209 2054209 4104209 8204209 16404209 | 2384 2748 2992 3632 5044 |
| D1 | 1500061 3000061 6000061 12000061 24000061 | 6376 10356 18024 33608 64844 |
| D2 | 150035 300035 600035 1200035 2400035 | 5588 8632 14964 27524 52324 |
## Causes
1. **OCaml main leaks per paid event**: `reference/ocaml/src/core.ml:210` `reversed_entries`; 12 events a turn in A, so 130 to 270 bytes an event. No bound a*(L+I)+b(P) holds for main. The patched line ends it; its output is byte for byte main's on 109 of the 434 edition documents with both observers (97 runs entered or reported, 121 refused).
2. **OCaml, what is left** is mostly short-lived: one record line is built whole as a JSON tree and then as text (`program.ml:80-94`). Measured longest line: 320 bytes per waiting call in D2; 111 bytes per digit of a wide sum. So D costs 11 to 18 KB per waiting call, and C costs per digit of the WIDEST number (1.6 KB at o=20 for one sum, its operand included), not per digit kept. A kept digit costs about 10 bytes (32 against 8 sums; `core.ml:5`, a `bool array`, 8 bytes a digit, plus the decimal text). INFERENCE from source and slopes, no heap profile.
3. **Rust, families A to D**: no growth with turns; it writes no record at all and keeps two visit counters only (REPORT.md "The event record: left out"). Not the same work as the OCaml one, so the slopes do not compare the languages.
4. **Rust, two cases that break the bound although A is flat** (`dead.py`; both have 3 cells per waiting call by `alive.py`):

| per waiting call | rust KB at 5000, 20000, 80000 | bytes a call | with `slots.patch` |
|---|---|---|---|
| E: 1 let in a branch never taken | 2872 4324 9876 | 95 | 7392 KB at 80000 |
| E: 200 nested lets in a branch never taken | 18576 66728 258648 | **3276** | 7456 KB |
| F: a let of a 65-digit sum, over before the call | 3036 5440 14884 | 161 | 7392 KB |
| F: the same with 8193 digits | 7940 25024 93656 | **1171** | 7508 KB |

   E: `machine.rs:421` gives each call slots for the deepest nest of lets of its definition (16 bytes each), so storage is L times the size of P, not L plus it. F: `machine.rs:200` and `:371` never empty a slot when its scope ends, so a value that is no longer alive stays until the call returns; with wide numbers the factor has no limit. The patched OCaml one shows neither (`dead.txt`): E grows alike with 1 and 200 lets; F with 8193 digits grew 1.1 MB over 60 more calls, and the held digits alone would be 3.9 MB.
   Small change, tried in the copy (`slots.patch`, 37 changed lines in `machine.rs`): slots as a stack, given back at the end of a scope. Both gone, A to C the same, D1 2.1 instead of 2.7 bytes a cell, no slower. Answers, messages and exit codes equal on all 434 documents with both observers (release and debug build; 404 runs entered or reported, 464 refused), 19 unit tests pass. It leaves the field `slots` of `code.rs:81` unused (a warning).
## Verdict
Within these families the bound fits **patched OCaml** with a about 6 KB a cell (4 KB at o=20), set by D2, b about 8.4 MB; it is false for **main**, and false for **Rust as it stands** (E, F), where with `slots.patch` a is about 24 to 32 bytes in A to F.
## Not run, limits
- Other forms (rules, analysis binders kept over calls, tuples of one field, shared parts printed in full); Rust a tuple of one field should cost 40 bytes a cell (INFERENCE from its layout). Rust's printing of a value held in many places can be far longer than its cells, NOT RUN.
- Observer linked-exact, OCaml 5.5, Windows; repeats of a run; OCaml sizes above 20,000 waiting cells or 4,000 turns of A. The slopes show growth over these sizes, they prove no bound.
- B with OCaml at small sizes is hidden by the collector's free room: use the larger sizes. One script run of the four OCaml series takes 205 s, Rust 7 s, a few single runs 21 to 31 s: over the wished limits.
- The patched image was compiled from main's staged sources without a digest check. Both patches are PROPOSED; nothing in the repository was written. Scripts: `build_patched.py`, `programs.py`, `bench.py` (`try` = changed Rust), `more.py`, `causes.py`, `dead.py`, `same.py`.
