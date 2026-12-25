# Install, for a Windows PC

PROPOSED. Windows PowerShell 5.1. **On Windows all of it is NOT RUN.** The four patches were applied and tested on Linux, on main `e4a12b5d42c3ba3f624e17a7b81fc308b78a1b55`.

| Patch | What | Author | Needs |
|---|---|---|---|
| 01 | one more file in `.gitattributes`, else Git's check of blank lines stops at 02 | Claude | nothing |
| 02 | `contrib/evaluator-rust/e4-reading`: READING.md and 19 starts, unchanged | **nnevess** | nnevess's yes, asked for in ANSWER.md; the merge is the owner's |
| 03 | the second set: `compiler/m2/development/e4_gaps.py` and `.json`. It takes the place of `e4-gaps.patch` of the branch set-guards-page, so don't install that one | Claude | nothing |
| 04 | `compiler/m2/editions/E4/QUESTIONS.md`, and one sentence in WORDS.md | Claude | **the owner's yes**: FREEZE.md asks for it, "also a note" |

01 goes before 02. 03 and 04 are independent, but the last line of 04 names a file of 03. No frozen file changes.

**0. Fetch.** Stand in the root of the repository, on main. Behind `#` stands what must be seen; if something else is seen, stop.

~~~powershell
$REPO = (Get-Location).Path
$WORK = 'C:\LoomBuild\ten-places'                                    # a new folder without spaces
$DIR = 'cloud-deliveries/2026-12-24-ten-places'
New-Item -ItemType Directory $WORK | Out-Null
git status --porcelain                                               # nothing
git rev-parse HEAD                                                   # e4a12b5d..., or a later main
git fetch -q origin claude/cloud-2026-12-24-ten-places; $LASTEXITCODE            # 0
git archive --format=zip -o "$WORK\d.zip" FETCH_HEAD $DIR; $LASTEXITCODE         # 0
Expand-Archive "$WORK\d.zip" "$WORK\d"
$P = "$WORK\d\cloud-deliveries\2026-12-24-ten-places"
~~~

**1. Apply and commit, one at a time.** The author of 02 is taken from the contributor's own public commit, so that no address has to stand in a file.

~~~powershell
git fetch -q https://github.com/nnevess/LoomLang.git 7fd268b304ad6280853870711a2c7b0f0d126ae5; $LASTEXITCODE     # 0
$WHO = git show -s --format='%an <%ae>' 7fd268b304ad6280853870711a2c7b0f0d126ae5; $WHO       # nnevess and the address of that commit
git apply --check --index "$P\series\01-attributes.patch"; $LASTEXITCODE         # 0
git apply --index "$P\series\01-attributes.patch"; git commit -q -F "$P\messages\01.txt"
git apply --check --index "$P\series\02-reading.patch"; $LASTEXITCODE            # 0
git apply --index "$P\series\02-reading.patch"; git commit -q --author="$WHO" -F "$P\messages\02.txt"
git apply --check --index "$P\series\03-second-set.patch"; $LASTEXITCODE         # 0
git apply --index "$P\series\03-second-set.patch"; git commit -q -F "$P\messages\03.txt"
git apply --check --index "$P\series\04-questions.patch"; $LASTEXITCODE          # 0. Only with the owner's yes
git apply --index "$P\series\04-questions.patch"; git commit -q -F "$P\messages\04.txt"
git log -4 --format='%an: %s'                                                    # four lines, the third by nnevess
~~~

**2. Test.** `$IMAGES` is the folder with `regular` and `probe`, with slashes. Hold the run slot; for the last line the build slot too, and the memory cap.

~~~powershell
py -3 -B compiler/m2/editions/E4/tests/run.py --check                            # whole: 895 documents, 509 in the small set
py -3 -B compiler/m2/development/e4_gaps.py --cmd "$IMAGES/regular/evaluator.exe {key} {observer} program-stdin {bytes}"     # "starts": 128, "runs": 256, ... "failed": []
py -3 -B compiler/m2/development/e4_gaps.py --cmd "$IMAGES/probe/evaluator.exe {key} {observer} program-stdin {bytes}"       # the same
py -3 -B compiler/m2/development/a4_page.py                                      # "failed": []
py -3 -B compiler/check_pins.py; $LASTEXITCODE                                   # as before the series: the patches bring no digest into code
py -3 -B compiler/m2/development/e4_gaps.py C:\LoomBuild\ten-places-programs     # "starts": 128, "programs": 512, "twins": 4, "failed": []
~~~

The number 512 is reckoned from the 480 for 120 starts and not seen. If a start fails in the last line on Windows alone, look at `compiled` in `e4_gaps.json`: it holds what is known of two starts.

**Back:** `git revert` of the commit in question. 04, 03, 02 and 01 can go in this order.
