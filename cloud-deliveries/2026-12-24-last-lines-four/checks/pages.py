"""pages.py OLD-FOLDER NEW-FOLDER TREE : INSTALL.md, DAY.md and read/ of the delivery before this one, with my changes, each at one place"""
import sys,re,hashlib,shutil
from pathlib import Path
A,B,T=map(Path,sys.argv[1:]); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(name,*pairs):
    t=(A/name).read_bytes().decode()
    for a,b,*n in pairs:
        assert t.count(a)==(n[0] if n else 1),(name,t.count(a),a); t=t.replace(a,b)
    (B/name).write_bytes(t.encode())
new=sha(T/"compiler/m2/editions/E4/EDITION.md"); old="a583288611b8ec70906c3166bd6a4a2fa5266d9be51dd8d8ce45f12b785c8131"
put("INSTALL.md",
 ("claude/cloud-2026-12-24-edition-four-final","claude/cloud-2026-12-24-last-lines-four"),("cloud-deliveries/2026-12-24-edition-four-final","cloud-deliveries/2026-12-24-last-lines-four"),
 ("the INSTALL.md of `edition-four-last`","the INSTALL.md of `edition-four-final`"),
 ("(../2026-12-24-edition-four-final/e3-words.patch)" if 0 else "[e3-words.patch](e3-words.patch)","[e3-words.patch](../2026-12-24-edition-four-final/e3-words.patch)"),
 ("(DRIVERS.md)","(../2026-12-24-edition-four-final/DRIVERS.md)"),
 ("$FORM = 'series'\n","$FORM = 'series'\n$env:PYTHONUTF8 = '1'                                                # for this window: some tests print letters that the Windows code page lacks, and would stop\n$env:GIT_CONFIG_COUNT = '1'; $env:GIT_CONFIG_KEY_0 = 'core.autocrlf'; $env:GIT_CONFIG_VALUE_0 = 'false'      # for this window: else patch 1 writes CR LF and its step stops\n"),
 ("function Step($Name, $Message, $Tests) {\n","function Step($Name, $Message, $Tests) {\n  if (git status --porcelain) { \"STOP: the tree isn't clean, $Name was not begun\"; return }\n"),
 ('if ($LASTEXITCODE -or (git status --porcelain)) { "STOP: the commit of $Name"; return }','if ($LASTEXITCODE) { "STOP before the commit of ${Name}: git commit"; return }; if (git status --porcelain) { "STOP: $Name IS committed, but the tree isn\'t clean"; return }'),
 ("The window doesn't stop by itself after a `STOP`.","The window doesn't stop by itself after a `STOP`: paste the next `Step` only when the one before it printed `committed`."),
 ("and the first two blocks of section 1, without the calls of `Step`. For DAY set `$COMMIT` too.","and the first block of section 1. A `$WORK` of your own you set before all this. `git log --oneline \"$BASE..HEAD\"` shows which steps are in. Section 3 always begins again at its first line, with the old folders renamed: `$BAD` is lost with the window. For DAY set `$COMMIT` too."),
 ("git diff --stat $BASE -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3      # nothing",'git rev-parse "${BASE}^{commit}"; git diff --stat "$BASE" -- :/compiler/m2/editions/E1 :/compiler/m2/editions/E2 :/compiler/m2/editions/E3      # 40 characters, then nothing'),
 ('$BAD += $LASTEXITCODE                      # PASS\n','$BAD += $LASTEXITCODE                      # last line PASS. "OTHER WORDS: 4 refusals of 2 documents" and a table before it are right, here and in the next three\n'),
 ("- `$WORK` can stay. Nothing in the repository points to it.","- **A second try of a line that makes a folder:** first give the old folder, and its `.txt`, another name, such as `Rename-Item \"$N/a1_hand\" a1_hand.old1`. No tool here writes into a folder that exists, and in section 2 that refusal looks like the 1 that is expected.\n- `$WORK` can stay. Nothing in the repository points to it. After \"Back\" take a new one."),
 ("`f3135a7`","`b0f96aa`",3),("`237f7f9`","`07edb0d`",4))
put("DAY.md",(old,new),
 ("(its text stands below the table)","(its text stands below the table: block 8)"),
 ("Block 9:\n\n```powershell pc\n","Block 8, after the row is put in with an editor that keeps UTF-8 without a mark and LF (not with `Set-Content` or `>`):\n\n```powershell pc\ngit diff --stat; git diff --check                                     # one file, 1 insertion\ngit add docs/design/DECISIONS.md; git commit -q -m 'Enter the decision on L in the register'; $LASTEXITCODE      # 0\n```\n\nBlock 9:\n\n```powershell pc\ngit fetch -q origin main; git merge-base --is-ancestor FETCH_HEAD HEAD; $LASTEXITCODE      # 0. If 1, main has moved: don't push\n"),
 ("$SEEN = Read-Host 'commit of the last reviewed patch'","$SEEN = @(git -C \"$WORK/seen\" rev-list --reverse \"$BASE..$COMMIT\")[7]; $SEEN                        # 40 characters: patch 8 is the eighth commit"),
 ("git diff --stat $BASE $COMMIT -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3      # nothing",'git rev-parse "${BASE}^{commit}" "${COMMIT}^{commit}"; git diff --stat "$BASE" "$COMMIT" -- :/compiler/m2/editions/E1 :/compiler/m2/editions/E2 :/compiler/m2/editions/E3      # twice 40 characters, then nothing'),
 ("`RECORD` stands for the path of a file with an answer of the owner; there can be more than one.","The records are files with answers of the owner. Give all on which the six points of FREEZE.md rest: the script can't notice a missing one."),
 ("Block 16:\n","Block 15, before step 5 of FREEZE.md:\n\n```powershell pc\n$IMAGES = \"$WORK/images\" -replace '\\\\', '/'; Test-Path \"$IMAGES/regular/evaluator.exe\", \"$IMAGES/probe/evaluator.exe\"      # twice True\n```\n\nBlock 16:\n"),
 ('if it does, take back all commits ("Back") and begin again at row 3 with a new `$WORK` and a new `$BASE`.','if it does, stop. "Back" alone doesn\'t help then: its reverts lie beside the new main, so no fast-forward push is possible any more. Begin again at row 3 in a fresh clone of main, with a new `$WORK` and a new `$BASE`.'))
for a,b in (("EDITION.md","EDITION.md"),("tests/README.md","TESTS-README.md")): shutil.copyfile(T/"compiler/m2/editions/E4"/a,B/"read"/b)
put("read/README.md",(old,new),(sha(A/"read/TESTS-README.md"),sha(B/"read/TESTS-README.md")),
 ("A line begins at the start of the stream or after an LF.\" Before","A line begins at the start of the stream or after an LF, and its bytes are compared: with a capital letter, with a blank or a byte order mark before the word, or in UTF-16 it doesn't count.\" Before"),
 ("In place of \"Where one cannot tell","\"Nor does any exit other than 0 and 2, also where a refusal is due.\" In place of \"Where one cannot tell"),
 ("**EDITION.md**\n\n| Where | Now | New here |\n|---|---|---|\n","**EDITION.md**\n\n| Where | Now | New here |\n|---|---|---|\n| Words, *document error* | \"The first gives exit 2 and no line **of a record**.\" | yes |\n"))
print(new)
