# The faster evaluator, read

SOURCE unless marked. "Before" is `875e89ad`, "after" is patches 1 to 6, both built with OCaml 5.5.2 on Linux. **Windows: NOT RUN.**

## 6 Patch 5: may go in

**What it rests on.** Let `sites` be the list of a definition and `site_index` the tree.

1. *The tree is always that of the list.* A definition gets its `sites` in three places: the reader, the filter for older programs, and the resolution of names. Each makes the tree anew from the same list (`index_sites`, twice through `with_sites`). There is no other place: I looked at every `sites` in `program.ml`. For the third the compiler helps: the resolution changes the kind of what a site holds, so an old tree doesn't fit. I tried to plant that fault and it doesn't build.
2. *The names in the list are distinct.* If one stood twice, the list would give the first and the tree the last. The names are members of one JSON object, and `json_in.ml`, line 99, refuses a repeated member before anything else sees it. Nothing else makes such a list.
3. *Both compare names byte by byte.* `String.compare` is 0 just when the old comparison was.
4. *The tree is only asked, never walked.* All walks, and so all orders in records and messages, still go by the list.
5. *Depth.* The tree of n sites is at most some 1.5 · log2 n deep, so no input makes it run out of stack.

From 1 to 4 each lookup gives what it gave before, so record, price, exit and message are the same. INFERENCE from reading, not a machine proof.

**Patches 1 to 4 beside it.** Patch 1 forgets old payments only in accounts of edition 3. The one line that lists them, `earlier_prefix`, belongs to an older form of program: it stood in none of 5,388 record lines of edition 3. Two messages change, as the patch says.

**Looking for an input that breaks it**

| What | Compared | Different |
|---|---:|---:|
| 5,000 drawn starts, my own generator, both observers, before, after step 4, after step 6; with cuts, stops from outside and slips in the text: whole record, exit, standard error | 17,522 runs, 1.4 GB | 0 |
| twelve starts, cut at every step: budget exact, one work less, one construction less | 1,869 | 0 |
| 300 of the drawn starts on the probe images | 1,042 | 0 |
| values 60, 3,000 and 30,000 deep; 6,001 sites in one definition, names in order and in reverse; names of 5,000 letters that differ in the last; 300 definitions with the same two names; 1 and 3,000 empty tuples (1.6 GB of record); 300 waiting calls | 22 | 0 |
| numbers of 100,000 and 200,000 binary digits, and 2^30, 2^60, 2^62, 2^63, 2^64 with their neighbours; a grant of 10^400, and of 0 | 42 | 0 |

- The generator sees planted faults: 94 differences in 300 starts for names cut to 300 letters, 24 for "take the nearest name", 162 for a lost limb.
- **Bound reached:** a number of 400,000 digits gave no answer in 55 seconds, neither before nor after.
- An earlier trial, with a misspelt profile, showed the new words of patch 4 and nothing else.

All sets pass on the image after: frozen set in four forms, 13 suites, the second set, the kept test. The source gate against the image before: 0 open guards, 2,971 rows for the owner, as reported.

## 7 Is it faster?

Processor time, least and most of three runs in turn, nothing beside them; most memory.

| Start | Before | After |
|---|---:|---:|
| **12,001 sites in one definition** | 2.32 to 2.47 s, 17 MB | **0.53 to 0.69 s**, 17 MB |
| 4,001 sites, names of 1,000 letters | 0.86 to 1.33 s, 22 MB | 0.26 to 0.29 s, 19 MB |
| 2,401 sites | 0.19 to 0.25 s, 8 MB | 0.10 to 0.12 s, 8 MB |
| 4,001 sites, all names in one bucket | 0.63 to 0.67 s, 10 MB | 0.42 to 0.67 s, 10 MB |
| **loop of 6,000 rounds** | 7.57 to 9.28 s, 23 MB | **5.49 to 5.79 s, 7 MB** |
| loop of 1,000 rounds | 1.07 to 1.20 s, 9 MB | 0.85 to 1.17 s, 7 MB |
| 100 definitions of 21 sites | 1.38 to 1.85 s, 11 MB | 1.12 to 1.28 s, 10 MB |
| the same, refused, 5 runs | 0.04 to 0.05 s, 7 MB | 0.04 to 0.05 s, 7 MB |
| smallest start, 100 runs | 0.24 to 0.25 s, 4 MB | 0.24 s, 4 MB |
| sum of numbers of 50,000 digits | 1.26 to 1.54 s, 84 MB | 1.24 to 1.34 s, 85 MB |
| value 20,000 deep | 0.37 to 0.44 s, 71 MB | 0.33 to 0.46 s, 75 MB |

**Yes: for many sites in one definition (up to four times) and for long loops (about a quarter less, and memory that no longer grows).** Small starts, large numbers and deep values are as before. **I found nothing slower.** The value 20,000 deep needs 4 MB more, 5 in 100.

## 8 Patch 6: may go in with patch 7

I planted faults of my own in the evaluator after patch 6:

| Fault | Frozen set | 13 suites | Kept test before patch 6 | After patch 6 |
|---|---|---|---|---|
| the table takes only 2,048 sites | passes | pass | passes | **seen** |
| each older profile is called unknown in a refusal | passes | 12 of 13 | passes | **seen** |
| about a quarter of the payments stays in memory | passes | pass | seen | seen |
| names cut to 300 letters | passes | pass | seen | seen |
| the upper bit of a limb gets into the lowest | **seen** | pass | seen | seen |
| **a missing site is read as the nearest name before it** | passes | pass | passes | **not seen** |

The last one runs a program that has to be refused, with exit 0, and **every test we have lets it pass**. The new test of patch 6 asks for the site `gone`, which comes before `r` and `s`, so there is no name before it. [7-missing-site.patch](evaluator/7-missing-site.patch) asks for `zone` too. With it this fault is seen, and the good evaluator passes.

So what patch 6 alone sees: a bound on the table and, among our own tests, a wrong word about older profiles.

## 9 `pin.py`: may go in as a tool of the install

Twelve trials with invented builds. It stopped, and wrote nothing, for builds in the wrong order, an image changed after its receipt, a receipt that names other sources, a `run.py` changed after the build, a row missing or there twice, and a second start.

**Can it write a wrong digest without anybody noticing? By itself yes, in two cases:**

- image and receipt are both of something else (somebody would have to do that on purpose);
- a source was changed after the build. It believes the receipt and doesn't look at the sources.

**The second build finds both**, since `run.py build` compares the sources with its own list and the new image with the pin. So never leave that step out. It can also stop between its two files if one is locked. Then `git restore` helps; the page says so.

**By eye:** three lines changed, each only in its numbers; the two digests that it printed are those of the *second* images; the one for `run.py` is that of the file. [INSTALL.md](evaluator/INSTALL.md) has a command for each. No eye and no script here sees whether another PC would build the same image.
