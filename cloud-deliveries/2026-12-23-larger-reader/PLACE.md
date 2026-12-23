# Where the next edition stands

`PLACE.patch` goes onto main **by itself**, at 9703460 and also at 1c991f7, where edition 3 has been frozen since: it adds the folder `reference/lean/E4` and changes no file. It holds what the extension and patches 1 to 4 make of the text, so those need not be installed. PROPOSED, all of it.

## The ways, for ten editions

| Way | For | Against |
|---|---|---|
| one folder that grows (the extension) | one text | edition 3 would be frozen in a folder that changes, against DECISIONS.md |
| a full copy for each edition (the author's advice) | simplest to read; each stands alone | 7,700 equal lines at once, some 70,000 after ten. A reader can't see what is new, and an old proof made better must be carried over by hand |
| files imported by both | no tool at all | nearly nothing can be shared: only `Value` and `Names/Named`, 346 lines, speak of no operation, row or program. All else speaks of edition 3's own types |
| the language as a parameter | most elegant; one proof for all | a new general text beside E3, which must stay. Each frozen edition would then rest on a part that still changes, and the next change known (a limit on what is alive) alters the state of a run, so the parameter itself |
| a script that writes one from the other | little is stored | what Lean checks isn't what is stored; a step before each build |
| **borrowing, built here** | only the difference is stored, `lake build` alone does it, and the theorem is about the files of E3 | one command of 120 lines; all editions in a chain need one version of Lean |

**I would maintain the last.** It is the script without the script: `borrow "E3/LoomE3/Total.lean" until Op.priced_work` stands in a file of E4, and Lean itself reads those declarations in E3 at build time and checks them anew under the name `LoomE4`. The kernel sees them like any others, so the command need not be trusted for truth, only read for meaning.

## What was built and seen

| | |
|---|---|
| lines of Lean stored | 4,280 instead of 11,176. 16 of the files are nothing but one borrowed file |
| the same text? | **yes:** written out whole (`lake exe whole`), all 36 files that could be compared equal the reviewed text after patch 4, but for the name and empty lines. `Checks.lean` was split in two by hand |
| E3 | byte for byte as on main; Lean only writes its `.lake` there, which Git ignores |
| "a program of edition 3 behaves as before" | a theorem between the two texts. `Edition3/Text.lean`, 25 lines instead of a copy of 682, reads the definitions out of E3's own files. `Edition3/Real.lean` then compares them with the compiled library `LoomE3`, term by term: 1,023 constants read, 210 shared, all the same |
| if E3 is changed | Lake builds E4 anew, and check 6 says that what E4 reads of it is not the pinned text |
| a fifth edition | tried: 33 files that each borrow one of E4's, which borrow from E3, build in 73 seconds. Not delivered |
| checks | those of E3 are used from there where they fit; the numbers stand in [logs/place.txt](logs/place.txt) and [logs/place-faults.txt](logs/place-faults.txt) |

**What the theorem says exactly.** `same_runs` speaks of `LoomE4.Edition3.Program`, not of `LoomE3.Program`. The two are the same term of Lean under two names, which `Real.lean` checks but which is no theorem inside Lean. Values, pairs and schedules are shared with E4 for this reason; otherwise every sentence would need a translation of numbers and tuples too.

## What it costs

- **One version of Lean for the chain.** E3's proofs can't be mended for a newer Lean, since E3 is frozen. The way out is there: write the newest edition out whole once, and it stands alone.
- **An error in borrowed text** is shown beside the name of the borrowing file with the line of the borrowed one. A second message names the file.
- **Reading needs two files.** `whole` helps. If most of a file changes, write it in full.
- **The time:** 75 seconds from nothing on four processors for both.

If the owner prefers a full copy after all: `4-READER.patch` on top of the other four gives that text.
