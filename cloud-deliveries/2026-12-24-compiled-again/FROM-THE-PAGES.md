# Compiling a program on Linux from the repository alone

Written before I opened a script of 0606 (I had read its one-page visitor's report). Tree: main `8ba9ad83`, the eight patches, the two shelf patches. Ubuntu 24.04, GCC 13.3, OCaml 4.14.1, Python 3.13.

**It works. Compiled and run at the first try**, with the mended prime program (16-proth-prime, 50 digits): the record of the compiled program is the evaluator's, 16,812,763 bytes, for both observers. But **no page says how**: I had it from three Python files. A visitor who reads only pages stops at place 2 below.

The whole way, in a shell (SOURCE, run as it stands here; `$T` is the tree, `$W` a folder outside):

```sh
python3 examples/run.py 16-proth-prime --prepare --records $W/starts
python3 -B compiler/m2/machine/a1_bundle.py $W/starts/16-proth-prime-input-1.start.json $W/c production
(cd $W/c && gcc -std=c11 -O0 -isystem $T/compiler/m2/editions/E3/tests/linux *.c -o p)
PYTHONPATH=compiler/m2/machine python3 -B -c "import a1_emit,sys,pathlib; sys.stdout.buffer.write(a1_emit.prepare(pathlib.Path(sys.argv[1]).read_bytes(),'ordinary')[1])" $W/starts/16-proth-prime-input-1.start.json > $W/offer
LOOM_M1_READY=3 $W/c/p 3>/dev/null < $W/offer > $W/record.jsonl
```

## Where the pages leave a visitor alone

| | Place | What helped | Page or code |
|---|---|---|---|
| 1 | README says of the compiler: "It can't be built from a clone of this repository." True of the pinned Windows build. The compiler itself is Python and runs here as it is; only GCC and the launcher are the PC's. So a visitor doesn't even try | trying | the sentence is too strong |
| 2 | `compiler/README.md` describes the first bootstrap with paths `C:\LoomBuild\…`. No page names `a1_bundle.py`, the program that writes the C text | `ls compiler/m2/machine`, its `--help` | no page |
| 3 | `windows.h` and `io.h` are missing for GCC: four errors. **Stand-ins of 30 lines lie in the repository**, `compiler/m2/editions/E3/tests/linux`, and one line of the README of edition 3's tests names them, "for the compiled side only" | the class `Compiled` in `E3/tests/run.py` | hidden |
| 4 | The program doesn't take the start. It wants an *offer*: the start without its program, with three members more. Given a start it says only "expected one nonempty JSON frame…" | `a1_emit.prepare`, a function; no command writes an offer | no page, no command |
| 5 | Without the environment variable `LOOM_M1_READY` it says "readiness pipe unavailable", exit 3. It wants the number of an open pipe or file | `ready()` in `child.c` | no page |
| 6 | `LOOM_M2_LIVE` and `LOOM_M2_CHALLENGE`, for the count of blocks at the end, are optional; that stands nowhere | `live_send` in `live.c` | no page |
| 7 | `a1_offer.child` and `a1_offer.workshop`, the team's own way, want `msvcrt` and the digest of the pinned GCC. A visitor who finds them first gives up | – | code |
| 8 | A bundle made so allows 64 open calls. Another number needs the frames measured (`--frame` for each function), and no page says how. A program whose calls nest deeper stops for its stack | `a1_bundle.finish`, INSTALL.md's rows "with a plan" | no page |
| 9 | Edition 4's own set has a runner for any command, but a compiled program is *one* start, so `--cmd` can't take it; `a4_set.py` does it on Windows alone | – | no way on Linux |

`E3/tests/run.py compiled REPOSITORY -` is the only command that compiles anything on Linux. It takes documents of edition 3's set, no file of a visitor's.

## The count of 285 against 288

**No fault in our files. It comes from the way it was built** (SOURCE, [results/count.txt](results/count.txt), made by [tools/count.py](tools/count.py)):

| | marks in `src/program.ml` | `run.py` beside it expects |
|---|---:|---:|
| main `8ba9ad83` | 285 | 285 |
| after patch 1 | 288 | 288 |

Patch 1 changes both files together. The reader took from it only the files under `src` and kept main's `run.py`; doing the same gives the same message word for word: `ValueError: program.ml: incomplete pre-entry probe regions`. With the whole patch the ordinary image and the probe image are both staged and built here. The probe image prints the same record as the ordinary one on input 2 of the prime program. The check did what it is for: it refused a mixture of two states. Its message could say so: PROPOSED "program.ml has 288 marked regions and run.py expects 285: are they of one commit?"

## The evaluator, as I built it

`linux-quickstart.py build`, SHA-256 `9100782e00667fea4664cd59ec805f34e37a42be920a3b8ff1f48738e51fe6e8` (the same bytes as in proth-and-parity's RUNS.md). All 13 older suites PASS; edition 4's set 1,686 of 1,686 match; the shelf 34 lines `MATCH`.
