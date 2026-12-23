# Diary of an outsider

Machine: Ubuntu 24.04 on x86-64, Python 3.13, Bash, flock, Git, GCC and the distribution's OCaml 4.14.1 present. The branch of 0338 was unpacked with `git archive` into an empty folder. Everything below was done in this order. SOURCE: page = FIRST-EXAMPLE.md; tutorial = FIRST-PROGRAM.md of result 0311, linked on page line 46.

**1. Reading, lines 1-41.** The first 25 lines are clear and I believe them after a minute with a pencil. Words I had to guess: "witness" (20, 27), "malformed" (37), "stop for work or construction" (40, explained only at 75), "supplying the system you meant" (29, explained at 100).

**2. Line 46, get the evaluator.** The link opens (a file on a fixed commit). The page says "The evaluator must already exist" and does not say that making it is the long part. The tutorial has 247 lines; I need its section 1. It asks for Git, GCC, curl, Python 3.12, Bash, make, tar and "may exceed half an hour".

**3. The tutorial's commands, literally.**
```
git clone --bare https://github.com/Gregory-Cross/LoomLang.git loom-public.git      works, 5 s, 65 MB
REPO=... PACKETREL=... git archive ... | tar -xf -   PACKET=... WORK=...             works
bash "$PACKET/install-tools.sh" "$WORK"                                              STOPS, exit 22
```
The script fetches four archives; the second, from gmplib.org, is refused by the network rules of my machine (403). This is my surroundings, not a fault of the page. But GMP, m4 and Zarith are fetched and built for nothing here: `evaluator/build.sh` links none of them. INFERENCE from reading build.sh and from step 4.
The commands also use the name `python`, which a plain Ubuntu does not have (only `python3`).

**4. A guess the page should have made for me.** build.sh wants a folder with bin/ocamlopt of version 4.14.1. Ubuntu 24.04's own OCaml is that version. So:
```
python3 -B "$PACKET/evaluator/prepare.py" --git-dir "$REPO" --out "$WORK/prepared"   "245 public dependency files verified ... 18 regular staged source locks match"
bash "$PACKET/evaluator/build.sh" "$WORK/prepared" /usr "$WORK/build" "$WORK/build.lock"   exit 0, 2 s
```
An evaluator in two seconds instead of half an hour. From here on I used this one, not the prepared one. Later I compared the two: same record of the example, byte for byte.
A side road, playground/test/build_reference.py ("compiles the same locked sources with any OCaml"), fails with 4.14.1: `Unbound value List.find_index`.

**5. Lines 48-50, the folder.** "Download this tutorial folder from its branch": GitHub offers a ZIP of the whole branch (20 MB), not of a folder. "copy the files into an empty working folder": I copied all files of the folder. "Keep make-start.py, PROGRAM-FULL.json and run.py together": with only these three the first command says `No such file or directory: 'example.json'`.

**6. Lines 53-54 literally** (unchanged paths): `flock: cannot open lock file /your/loom-workshop/build.lock`. With real paths fine. I am alone on my machine; I don't see why I need a lock.

**7. Line 62, the first command of the page. It fails.**
```
$ python3 make-start.py example.json example.start.json
Cannot write start: [Errno 17] File exists: 'example.start.json'                     exit 2
```
The folder I was told to copy contains example.start.json and wrong.start.json already. The page doesn't say so. Line 80 fails in the same way.

**8. Line 63.** Works, on the shipped start:
```
{"available": [9999999, 10000000], "later_readable_state": {}, "public_actions": [], "result": "contradiction.0(⟨⟩)", "selected_debit": [1, 0]}
Paid [work,construction] [6682, 455] commits 1366
```
I find "contradiction" because the table on line 36 named it. The page shows no sample output and does not say which part is the answer. The page says "events", the program "commits".

**9. The trap.** In a second fresh copy I edited example.json before the first command, to the solvable system with right sides 1,1,1 and x=(-1,1,0). Then lines 62 and 63 as printed. Line 62: "File exists". Line 63: `contradiction.0(⟨⟩)`. A visitor reads "no solution" for a system that has one. The checker is right: it judged the shipped old system. Nothing on the screen says so.

**10. My own systems.** Where do I get the certificate? The page doesn't say; I wrote my own elimination (solve5.py).
- 2x+3y-z=1, x-y+2z=2, 3x+y+4z=0, x+4y-3z=-1. x=(16/5,-12/5,-9/5): numerators (16,-12,-9), denominator 5.
- 2x-y+3z=3, x+4y-2z=1, 5x+2y+4z=7, 4x-11y+13z=8. Multipliers (-3,2,0,1): left 0, right -9+2+8=1.

| File | Answer | Work, construction, events |
|---|---|---|
| mine-solution | solution.0(⟨⟩) | 10179, 784, 1790 |
| mine-none | contradiction.0(⟨⟩) | 8676, 607, 1730 |
| the first with numerator -11 | truth.0(⟨⟩) | 4573, 332, 906 |
| the second with last multiplier 2 | truth.0(⟨⟩) | 4286, 289, 905 |

All as I expected. A second try with the same names: two refusals, "File exists" and "Output already exists".

**11. Something a little larger.** 5 equations in 5 unknowns, digits up to 9: `Incomplete or refused before record; see receipt and stderr`. stderr is empty; the receipt shows 8000000 bytes and a negative exit. The record hit the page's 8 MB limit. The largest square systems of this kind that passed were 4x4 (size5.log). The page warns of slowness for large numbers, not of this.
A wrong path to the evaluator gives a traceback and leaves two files behind, so the corrected second try says "Output already exists".

**12. Lines 94-96.** As printed. cmp silent, 161565 bytes each.

**13. The browser playground**, which the page only mentions as "may be shorter". Opened from disk in Chromium, every one of my start documents loaded; answers, prices and step counts equal those above. Also the 5x5, an 8x8 and 300x=90000, which run.py cuts off. No installation. For the shipped example not even Python is needed.

## What differs by system
| | Linux | macOS | Windows |
|---|---|---|---|
| playground | works (run, Chromium) | nothing in it depends on the system; NOT RUN | same; NOT RUN |
| make-start.py | works (Python 3.11 to 3.13) | only the standard library; NOT RUN | command may be `py`; a file saved with a byte mark at its start is refused; NOT RUN |
| flock | present | not part of the system | none |
| run.py | works | sets a limit on address space, which that system may refuse; NOT RUN | cannot start: Python's `resource` module does not exist there (I imitated its absence: ModuleNotFoundError) |
| reference evaluator | 2 s with OCaml 4.14.1 at hand; else half an hour or more | no instructions | a recorded special toolchain; the tutorial calls it unsupported |

The page says "On Linux". That is true and honest, but it sends away the visitors whom the playground would serve.
