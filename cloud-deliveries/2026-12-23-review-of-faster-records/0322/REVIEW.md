# Review of the measurement 0322, stack room of many branches

**Suggested verdict: PASS WITH NITS.** The author's numbers for gcc on Linux are right and I got them again with own documents, an own reading of the machine code and other
versions of gcc. No case was found in which B or gcc's `.su` number lies below the real use, for the generated programs. The nits are about how far the statements reach.

Subject (SOURCE): b7d035d (new) against its parent (old). `compiler/m2/machine` and `runtime` are the same at HEAD. Delivery: `origin/dot/0322-stack-room-of-many-branches`.
"Plain" below is gcc without the three options that Ubuntu switches on by itself (stack protector, cf-protection, clash protection); this is what the author's Debian gcc does.

## 1. Frames and limits (SOURCE, measured here)
Bytes of the frame of root, old / new. All 17 compilers and options, and more sizes, are in `summary.out`.

| compiler | flat 1000 | two-argument calls 1000 | subject 79 | subject 80 | unequal 157 | unequal 158 |
|---|---|---|---|---|---|---|
| gcc 13 and 14 plain | 72,208 / 256 | 136,256 / 336 | 5872 / 3968 | 5936 / 4016 | 4336 / 3968 | 4352 / 4000 |
| gcc 11 and 12 plain | not run | not run | 5872 / 3968 | 5936 / 4016 | 4336 / 3968 | 4352 / 4000 |
| gcc 13 as Ubuntu ships it | not run / 256 | not run / 336 | 5872 / 3984 | 5952 / 4032 | 4336 / 3984 | 4368 / 4000 |
| mingw gcc 13 (Windows ABI) | 72,224 / 288 | 136,272 / 368 | 5904 / **4000** | 5968 / 4048 | 4368 / **4000** | 4384 / 4032 |
| clang 18 | 72,200 / 248 | 168,200 / **80,248** | 5864 / 3960 | 5928 / 4008 | 4328 / 3960 | 4344 / 3992 |
| gcc 13 -O2 plain | not run / 240 | not run / 320 | 5856 / 3952 | 5920 / 4000 | 4320 / 3952 | 4336 / 3984 |

Largest size that passes `frame < 4000` / first refused (new flat has no limit up to 1000; new calls none up to 1000 with gcc):

| compiler | old flat | old calls | old subject | old unequal | new calls | new subject | new unequal |
|---|---|---|---|---|---|---|---|
| gcc 11, 12, 13, 14 plain | 52/53 | 27/28 | 52/53 | 142/143 | none | 79/80 | 157/158 |
| gcc 13, 14 as shipped; protector-strong; cf off only | 52/53 | 51/52 | 52/53 | 142/143 | none | 79/80 | 157/158 |
| mingw gcc 13 | 52/53 | 27/28 | 52/53 | 141/142 | none | **78/79** | **156/157** |
| mingw -O2 | 52/53 | 51/52 | 52/53 | 142/143 | none | 79/80 | 157/158 |
| gcc 13 -O1, -O2 | 52/53 | 52/53 | 53/54 | 143/144 | none | 79/80 | 158/159 |
| clang 18 | 52/53 | 22/23 | 53/54 | 143/144 | **46/47** | 79/80 | 158/159 |
| clang 18 -O2 | 53/54 | 52/53 | 53/54 | 144/145 | none | 80/81 | 159/160 |

- 256 / 72,208 and 336 / 136,256 are confirmed, and every limit of the author's table. The author tested the old unequal family only at 140 and 150; the limit is 142/143.
- The Windows ABI takes 16 to 32 bytes more, so there two limits are one lower. The project's own compiler (mingw gcc 16.2) was NOT RUN; its limits can lie one off the table too.
- Calls in many branches cost nothing only because gcc puts the `pass` arrays of separate blocks into one place. clang -O0 keeps one for each call: 80,248 bytes for 1000 branches. This
  doesn't touch the project's compiler. The comment in `calls.py` says that it is a property of gcc; the report doesn't.

## 2. Is an estimate ever below the real use?
| estimate | against | result |
|---|---|---|
| `.su` | own reading of the machine code (`frames.py`: every path of every function, pushes, allocations in the middle, probe loops, `___chkstk_ms`) | gcc and mingw: equal in all 5,442 functions. clang: 8 bytes too low in all 750, as clang leaves the return address out |
| B | least rsp at the calls that generated code makes, at run time (`water.c`) | gcc -O0 and -O2: equal to B in 662 of 698 runs that entered root; lower in 36, all stopped early by a small grant; never above. clang: above by 8 for each frame, up to 512 at 64 frames |
| round_up16(24 * cells + 128), a fit in the report | `.su` of roots without calls | plain gcc -O0: exact. **Too low** by 16 on Ubuntu's gcc and by 16 to 32 on mingw |
| round_up16(24 * cells + 152), frozen before the author's runs | the same | above plain gcc by 16 or 32, as the author says. **Too low** by 16 on mingw for about half |
| 1 MiB for what lies below the last frame | pattern in the stack below root | at most 2,240 bytes on Linux. The whole process from `main` used at most 249,240, with B = 246,288 |

- The two formulas guard nothing: the compiler takes measured frames, and the report says that the fit is not portable. So the last two "too low" are no fault of the compiler.
- `static.py`: by the machine code, our own functions below root need about 2,100 bytes at most at -O0 in the Linux and in the mingw image, and none is recursive. The C library of
  Linux, the system's DLLs and one indirect call on Windows are outside that number.
- I looked for a call whose arguments are pushed in the middle of a function. With nine arguments gcc counts the pushes too (`.su` 64 "dynamic,bounded", code 64), and
  `stack_report.py` refuses every kind but "static". Generated code has at most four arguments in a call, so this doesn't arise there. On the Windows ABI the room is part of the fixed frame.
- Runs that end at the depth guard (64 frames) reach B exactly and no more.

## 3. Planted faults (`faults.out`), all noticed
A frame understated by 16 (the reading and the depth at run time both notice; `finish` takes it, as it must trust its input); a function left out (`finish` refuses too); a push in the
middle of a function that `.su` doesn't know; two branches exchanged in the generated text (stdout differs from the evaluator).

## 4. Runs against the reference evaluator (SOURCE)
940 runs with gcc 14, clang 18, gcc 13 and gcc 13 -O2, both observers: 888 equal the evaluator byte for byte. The other 52 are chains deeper than 64 frames, which stop with "stack guard"
where the evaluator returns, as the author describes. 346 pairs of old and new program print the same. New flat 1000 and calls 1000, branches 0, 500 and 999, both observers:
12 of 12 equal with gcc 14, 12 of 12 with clang. The calls image of clang is above the 4000 rule, so it would not be admitted; it ran here only to compare what it prints.

## 5. The author's statements
Counts taken again from the raw logs (`author.out`): 188 measured designs, 808 functions with `.su` equal to the prologue, 45 and 79 admitted, 787 rows, 327 pairs equal, 4 rows per side
that differ from the evaluator (chains 64 and 65). All as reported.
Nits:
1. "No observed old/new byte difference": true for 327 pairs, but 109 of them are refusals before entry and take no branch, and 4 are stops at the guard. 214 pairs show a returned value.
2. The first lines give 256 and 336 without "Linux, gcc". On the Windows ABI it is 288 and 368 with gcc 13, and two limits are one lower.
3. The constant size for calls depends on gcc's sharing of arrays (see 1).
4. "different ABI/compiler" is given as the reason for 72,224 and 272 against 72,208 and 256, without a check. mingw gcc 13 gives 72,224 and 288, so the ABI explains the first, not the second.

## Expectations that were wrong
EXPECTED.md 2 said that every compiler keeps the new size constant (clang -O0 doesn't, for calls) and that a limit moves by three steps at most (old calls move from 27 to 51 with the stack protector).

## NOT RUN
The project's mingw gcc 16.2; any Windows program (no Windows here), so the depth at run time and the 1 MiB on Windows; -m32; the author's families "nested" and "held"; old 1000 with
every compiler; the 1 MiB with a planted deep helper.

## Commands
With S an empty folder and REF the evaluator's binary (`../shared/build_reference.sh`):
```
for v in old new; do mkdir -p S/$v; done; git archive b7d035d^ compiler | tar x -C S/old; git archive b7d035d compiler | tar x -C S/new
for p in edges panel; do for v in old new; do python3 -B measure.py S $v $p & done; wait; done     # 1 and 2 minutes
for v in old new; do python3 -B emit_runs.py S $v & done; wait; python3 -B runtime.py S REF         # 4 minutes with 2 workers
python3 -B summary.py S; python3 -B static.py S; python3 -B faults.py S REF; python3 -B author.py FOLDER_OF_THE_DELIVERY
```
