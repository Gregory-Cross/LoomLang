# Storage of compiled Loom programs on Linux (edition 3, profile a3b-pair)

Base 97034608, unpatched, unpacked in `src/`. gcc 13.3 `-O0` with the shim and `lab.py` of `b/how-deep/checks`, glibc malloc, production mode unless said. Windows, pinned gcc 16.2: NOT RUN.
Paths below: `R/` = compiler/m2/runtime, `M/` = compiler/m2/machine. RSS: the child's own peak (`meter.c`, wait4). Heap: peak of live malloc chunks (`heap.c`, preload, headers counted; second run of the same image). Grants 10^9 / 10^9.

## A. Doubling (`doubling.py`)

| k | exit | stderr | stdout bytes | of it the last line | peak RSS KiB | peak heap bytes | blocks |
|--:|--:|---|--:|--:|--:|--:|--:|
| 6 | 0 | | 82,197 | 30,632 (result) | 1,628 | 46,032 | 9 |
| 10 | 0 | | 577,393 | 493,356 (result) | 1,988 | 549,896 | 13 |
| 12 | 0 | | 2,074,353 | 1,974,084 (result) | 3,424 | 2,147,624 | 15 |
| 13 | 0 | | 4,056,773 | 3,948,388 (result) | 5,320 | 4,277,688 | 16 |
| 14 | 3 | `m1 child: projection bytes` | 116,503 | 1,942 (last paid event) | 5,456 | 4,347,440 | 17 |
| 18 | 3 | same | 148,979 | 1,942 | 5,580 | 4,348,272 | 21 |
| 20 | 3 | same | 165,217 | 1,942 | 5,588 | 4,348,560 | 23 |
| 24 | 3 | same | 197,693 | 1,942 | 5,476 | 4,349,136 | 27 |
| 40, 60 | 3 | same (built without the size step; the repository's `finish` REFUSES them: "root frame reaches stack probe boundary") | 328,579 / 492,519 | 1,960 | 5,484 / 5,624 | 4.35 M | 43 / 63 |

- The value is shared in memory: k+3 blocks. The same program returning `length(ak)` (`RETURN=length`): exit 0, k = 6, 14, 20, 60: heap 16,640, 17,808, 18,672, 24,432; RSS 1.6 to 1.8 MB.
- Only the printing unfolds it: `walk_value`, R/a1_records.c:873-911, called from `a1_project`, :913-947. It prints a shared child at each place (:870-871).
- Yes, the last line is built whole in memory first, in two growing buffers (accesses `l`, text `text`; doubling realloc :23-33; the text is copied into the line at :938). It is sent only when complete (`finish_line` :735-745 -> `a1_transport` :711-734). So past the cap no byte of the result line goes out.
- The cap: 4,000,000 bytes, `A1_RECORD_BYTES` R/a1_records.c:12 = `A1_PROJECTION_BYTES` :844, set :919-920, tested before growth :18. In `l` the accesses reach it first (each at least 87 bytes, :846). Exit 3 from R/../integration/child.c:580. The buffer cannot pass 4 MiB (4,194,304), so the peak stops growing at k = 14.
- The result is not priced: work and construction grow linearly in k, the printing as 2^k.

## B. Memory against live blocks (`loops.py`, `deadlet.py`, `extra.py`)

| Program | n | peak heap | peak RSS KiB | blocks made (all freed at the end) |
|---|--:|--:|--:|--:|
| const: turn(x,l) = turn(x-1, tuple(x,x)) | 100 / 1,000 / 10,000 | 17,184 / 21,712 / 21,728 | 1,816 / 1,816 / 1,820 | 306 / 3,006 / 30,006 |
| list: turn(x-1, tuple(x,l)), its length returned | 100 / 400 / 1,600 / 6,400 | 40,960 / 113,728 / 402,768 / 1,559,232 | 1,880 / 2,016 / 2,264 / 3,420 | 308 / 1,208 / 4,808 / 19,208 |
| chain1: turn(x-1, tuple(l)) | 100 / 400 / 1,600 / 6,400 | 27,888 / 61,488 / 195,888 / 733,488 | 1,820 / 1,828 / 1,948 / 2,464 | the same |
| listout: list returned whole | 100 / 400 / 1,600 / 6,400 | 105,040 / 387,608 / 1,516,312 / 6,019,248 | 1,828 / 2,076 / 3,008 / 6,728 | 307 .. 19,207 |
| listout | 12,800 | 7,499,312, exit 3 `projection bytes` | 8,920 | 38,407 |
| const, DEVELOPMENT mode | 100 / 1,000 / 4,000 | 48,528 / 336,528 / 1,296,528 | 1,888 / 2,084 / 3,104 | 306 / 3,006 / 12,006 |

- Dead storage is reused: yes in production (reference counts; `expire` R/a1_runtime.c:90-96 calls free at once). No in development: freed blocks go to a quarantine until close (:94, R/a1.h:261), 320 bytes a turn here.
- Per list element, from 1,600 to 6,400: 240.9 bytes for pair + natural (112 + 96 + 32); 112.0 for a one-slot tuple. This agrees with the structs.
- **A let's value stays until the let's body ends, not until its last use.** With a list of 1,600: list once 402,768; `let a = list in length(list)` 788,832; `let a = list in let b = length(a) in length(list)` 789,312; the same with the first let closed, `let b = (let a = list in length(a)) in length(list)` 403,216.
- Every turn also writes about 28 to 30 KB of records to stdout (const, 10,000 turns: 288 MB). They are sent and freed one by one.

Cost of one live block (`sizes.c`): `block` is 88 bytes (R/a1.h:32-48), allocated at R/a1_runtime.c:84 as 88 + 8 for each slot; the digits of a natural are a second allocation of 4 bytes for each 32 bits (R/a1_nat.c:29-41).

| Kind | bytes asked | glibc chunk |
|---|--:|--:|
| natural up to 32 bits / up to 64 / 1,024 bits | 88+4 / 88+8 / 88+128 | 128 / 128 / 240 |
| tuple of 0 / 1 / 2 / 3 / 4 slots | 88 / 96 / 104 / 112 / 120 | 96 / 112 / 112 / 128 / 128 |
| case; result of `compare` (allocated R/a1_order.h:88) | 96 | 112 |

The runtime asserts at most 92 bytes for each unit of construction paid (R/a1_case.h:37-40, bytes asked, without malloc's overhead).
A *frame cell* costs 24 bytes on the stack (`cell`, R/a1.h:50), plus 112 bytes for each `ticket` (R/a1.h:52-64) in a static table (`loom_a1_tickets[T]`, M/calls.py:1459), T = 1 + the largest sum of cells over a chain of up to 64 frames (M/calls.py:802-857). chain: go has 8 cells, main 3, T = 508, 56,896 bytes; const: T = 15. It is zeroed memory (bss), reserved whatever the run does.

## C. Frames (`frames_F.py`)

`Definition.cells` = parameters + sites + surplus (M/calls.py:51-53). The surplus adds one cell for each let or arm variable, takes away the body of a let (it shares the let's cell), and lets the paths of one analysis share (:48-50, set :368-369). So: a cell for every operand site, none reused between operands that are not alive together. Printed as `cell frame[cells]={0}` (:1218, :1222).

| f(x) = | n | F | sites | cells | frame bytes (-fstack-usage) |
|---|--:|--:|--:|--:|--:|
| add(..add(add(x,1),1)..,1) | 1 | 4 | 3 | 4 | 256 |
| | 5 | 4 | 11 | 12 | 448 |
| | 10 | 4 | 21 | 22 | 688 |
| | 20 | 4 | 41 | 42 | 1,168 |
| | 40 | 4 | 81 | 82 | 2,128 |
| | 75 | 4 | 151 | 152 | 3,808 |
| | 80 | 4 | 161 | 162 | 4,048: REFUSED, "definition_1 frame reaches stack probe boundary" |
| add(1,add(1,..x)) | 10 / 40 | 13 / 43 | 21 / 81 | 22 / 82 | 688 / 2,128 |
| let a0=x; ..; x (n names alive) | 10 / 40 / 70 | 13 / 43 / 73 | 21 / 81 / 141 | 22 / 82 / 142 | 688 / 2,128 / 3,568 |
| let a=(let a=..a) in a | 10 / 40 | 4 | 21 / 81 | 22 / 82 | 688 / 2,128 |

In every row frame = 24 * cells + 160. For the first family cells = 2n+2, frame = 48n + 208, F = 4.

**Does F bound the compiled frame by a constant factor today? NO.** The only bound is the refusal of a frame of 4,000 bytes or more (M/a1_bundle.py:33, :150). It bounds the frame absolutely, by refusing programs, not through F. Whether a compiler with cells reused in stack order would need F cells: not tested.

## D. The 65th open frame (`guard65.py`, `extra.py`)

DEPTH = 64 counts the root (M/a1_emit.py:25-26, "the root being the first"). chain(62) has 64 frames: exit 0, result 62. chain(63) and chain(70) ask for the 65th (the 64th call): exit **0**, stderr empty, live status `done`, all 131 blocks freed. The refused call's record has terminal
`"stop":{"after":"hold","cause":"stack guard",..,"committed_pair":[4828,442],"outstanding_at_stop":[1,0],"phase":"HostStop","scheduled_stage":"after_full_hold","site":"go.n6","visit":63}`
and the last line ends `"projection":{..,"stop":{"cause":"stack guard"}}`.

Order in `event_step`, R/a1_runtime.c: the arguments have been evaluated and paid; visit counted (:1524-1526); argument check (`check_call` :1572); **work** (:1574-1575); then **the guard** (test :1579, line of the stop prepared :1581, acts :1582); then the activation limit (:1599); then record and commit (:1614, :1667). So the guard comes after the work check and before the call is paid.
Tested: at chain(63) with W = 4,829 the end is `stack guard`; with W = 4,828 the same call ends with `"axis":"work"`, phase WorkCheck (both exit 0). A self tail call (`tail`) never meets the guard (:1579; const with 10,000 turns ran).

## Commands

In this folder, `ulimit -v 6000000`, each under `timeout 58`; outputs in `out/`:
`gcc -O1 -Wall -o meter meter.c; gcc -O1 -Wall -shared -fPIC -o heap.so heap.c`
`python3 -B doubling.py 6 10 12` ; `python3 -B doubling.py 13 14 18 20 24 40 60` ; `RETURN=length python3 -B doubling.py 6 14 20 60`
`python3 -B loops.py const 100 1000 10000` ; `.. list|chain1 100 400 1600 6400` ; `.. listout 100 400 1600 6400 12800` ; `.. nat 100 1600 6400`
`python3 -B deadlet.py` ; `python3 -B extra.py` ; `python3 -B guard65.py`
`gcc -w -I src/compiler/m2/runtime -I ../b/how-deep/checks/shim sizes.c -o sizes && ./sizes`
`python3 -B frames_F.py left 1 2 5 10 20 40 60 70 71 72 73 74 75 80` ; `.. right 1 10 40` ; `.. lets 1 10 40 70` ; `.. letsin 1 10 40`

Limits: heap peaks don't count the short moment in which realloc holds both the old and new copy; RSS does, as far as pages were touched. The images were built by `lab.image`; the repository's own size step (`finish`) was run for A and C, not for B and D. NOT RUN: Windows, linked-exact, the patched compiler, comparison with the reference evaluator, the check of the image (`check_image.py`).
