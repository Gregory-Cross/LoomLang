# Installing the Lean text of edition 4

One patch, `patch/E4.patch`. It adds 73 files under `reference/lean/E4` and changes none.

**When.** After the nine patches of edition 4 (claude/cloud-2026-12-23-edition-four at `1e2c98c`). It applies to `4f07c55` alone too, but then checks 1, 2 and 9 fail, since the page isn't there. PELL.patch may go in before or after.

**Needed.** Python 3.9 or later, `elan`, 2.5 GB of free memory for each Lean. All paths of the folder are at most 52 characters long, from the root of the repository.

## 1. Apply

In Git Bash, at the root of the repository, `P` being the folder of this delivery:

~~~sh
sha256sum "$P/patch/E4.patch"              # the digest in REPORT.md
git status --porcelain                     # nothing
git apply --check "$P/patch/E4.patch"      # nothing
git apply --index "$P/patch/E4.patch"
sha256sum -c "$P/patch/SHA256SUMS.txt"     # 73 times OK
~~~

Don't make or copy the patch with `>` in PowerShell: that changes its bytes.

## 2. On Windows, run this first

It asks whether the text finds edition 3 by the paths that Windows gives. It builds two small files and takes about a minute, more if `elan` has to fetch Lean 4.34.0 first.

~~~
cd reference\lean\E4
lake build LoomE4.Value
~~~

**It must end with this line,** and the exit code must be 0:

~~~
Build completed successfully (4 jobs).
~~~

Lines with ✔ may stand before it, with other times and numbers. In a console that isn't set to UTF-8 the sign ✔ looks odd; that does no harm.

**If it goes wrong:**

| It says | Then |
|---|---|
| `LoomE4/Value.lean:3:0: E3/LoomE3/Value.lean: …\E3/LoomE3/Value.lean:8:16: error: unexpected token '\'` | the paths are read wrongly. Stop and send me this line and the output of `cd` |
| `Expression … did not evaluate to true`, in `Borrow.lean` | one of the examples of paths at the head of `Borrow.lean` fails. Stop, as above |
| `… stands in no folder above …` | `reference\lean\E3` isn't beside `reference\lean\E4` |

SOURCE, my run: I ran this with Lean 4.34.0 **for Windows under Wine** on Linux. Lean gives the paths there as `c:\L\reference\lean\E4\Borrow.lean`, and the command printed the line above. With the reading of `\` taken out, it failed with the first line of the table ([logs/windows.txt](logs/windows.txt)). On Windows itself it is NOT RUN.

## 3. The nine checks

In `reference/lean/E4`. On Windows write `py` for `python3`. From nothing, the build takes some minutes with one thread.

~~~sh
python3 -B checks/quotes.py                  # 1  quotations: 43 found in 4 pages, 0 faults
python3 -B checks/pins.py                    # 2  pins: the 4 files of edition 4 are the pinned ones, …
python3 -B checks/build.py                   # 3  build: passed … audit: passed … kernel again: 44 files passed
python3 -B checks/compare.py                 # 4  132 documents, 360 events, 0 with a difference
python3 -B checks/later.py                   # 5  305 documents, 0 differences … 52 of 52
python3 -B checks/edition3.py                # 6  … all of these the pinned ones
lake env lean checks/Statements.lean         # 7  statements: 674, the pinned ones
lake build @loomE3/LoomE3
lake env lean checks/Beside.lean             # 8  Here with the same statement: 484
python3 -B checks/testset.py                 # 9  test set: 552 documents, and only "same"
~~~

Each ends with exit code 0. If PELL.patch is in, check 6 names the files that it brought or changed, and check 8 its 30 theorems. Both pass.

`python3 -B checks/faults.py` plants the 42 faults of the folder. It takes long, about 20 minutes with four processors, and needs no repeating at the install.

## 4. Commit

With the message in `patch/COMMIT.txt`. **Back:** `git restore --staged --worktree reference/lean/E4` before the commit.
