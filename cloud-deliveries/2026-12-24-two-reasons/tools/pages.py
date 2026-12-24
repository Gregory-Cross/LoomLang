"""INSTALL and DAY of a series with the ninth patch: each change as an old and a new text, each at one place.
python3 -B tools/pages.py LAST-LINES-FOUR GUARD-EXIT     folders of the two deliveries; writes the four pages beside tools/"""
import re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent; ME = '2026-12-24-two-reasons'
def put(t, *pairs):
    for a, b in pairs: assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    return t
def pages(folder, tail, editions):
    base = folder.resolve().name if folder.resolve().name.startswith('2026') else {'': '2026-12-24-last-lines-four', '-guard-exit': '2026-12-24-guard-exit'}[tail]
    link = lambda t: re.sub(r'\]\((?!\.\.|http|#)(?!DAY\.md|INSTALL\.md)([^)]+)\)', lambda m: '](../%s/%s)' % (base, m[1]), t).replace('](DAY.md)', '](DAY%s.md)' % tail).replace('](INSTALL.md)', '](INSTALL%s.md)' % tail)
    t = (folder / 'INSTALL.md').read_bytes().decode()
    t = put(t, ('**Eight patches, then one commit', '**This page is that of `%s` with one patch more, `9-two-reasons`, from the branch of this folder.** Everything else is as there.\n\n**Nine patches, then one commit' % base[11:]),
        ('function Names {', '''git fetch -q origin claude/cloud-%s; $LASTEXITCODE                 # 0. The ninth patch has a branch of its own
$A9 = git rev-parse FETCH_HEAD; $A9                                   # 40 characters: write them down
git archive --format=zip -o "$WORK/d9.zip" $A9 cloud-deliveries/%s/series; $LASTEXITCODE      # 0
Expand-Archive "$WORK/d9.zip" "$WORK/d9"
$P9 = "$WORK/d9/cloud-deliveries/%s/series"
Sums $P9                                                              # 1 OK
Copy-Item "$P9/9-two-reasons.patch" "$P/$FORM"
function Names {''' % (ME, ME, ME)),
        ("without the lines `New-Item`, `git fetch`, `git archive`, `Expand-Archive` and the last one; set `$BASE` and `$A` to the names", "without the lines `New-Item`, `git fetch`, `git archive`, `Expand-Archive` and the last one; set `$BASE`, `$A` and `$A9` to the names"),
        ("Step '8-old-gaps' 'Add a kept test of edition 3 for what its frozen set cannot see'\n", "Step '8-old-gaps' 'Add a kept test of edition 3 for what its frozen set cannot see'\nStep '9-two-reasons' 'Add 52 starts in which two reasons to end meet to the set of edition 4, and one for edition 3' ($SET + $PLAN)\n"),
        ('git rev-list --count "$BASE..HEAD"                                                                     # 8', 'git rev-list --count "$BASE..HEAD"                                                                     # 9'),
        ('843 documents, 1686 runs: 1686 match', '895 documents, 1790 runs: 1790 match'), ('"cases": 470', '"cases": 474'),
        ('"match": 2492, "incomplete": 12, "refused": 730, "no image": 12,', '"match": 2688, "incomplete": 12, "refused": 730, "no image": 24,'), ('| 2 | section 1: eight steps |', '| 2 | section 1: nine steps |'))
    row = next(l for l in t.split('\n') if l.startswith('| `8-old-gaps` | `')); t = t.replace(row, row + '\n' + re.sub(r'^\| `8-old-gaps` \| `\w+`', '| `9-two-reasons` | `%s`' % editions, row))
    (HERE / ('INSTALL%s.md' % tail)).write_bytes(link(t).encode())
    d = (folder / 'DAY.md').read_bytes().decode()
    d = put(d, ('the digests of the eight patches', 'the digests of the nine patches'), ("`8 OK`; each step", "`8 OK`, then `1 OK`; each step"), ('that of patch 8.', 'that of patch 9.'),
        ('"$BASE..$COMMIT")[7]; $SEEN                        # 40 characters: patch 8 is the eighth commit', '"$BASE..$COMMIT")[8]; $SEEN                        # 40 characters: patch 9 is the ninth commit'))
    (HERE / ('DAY%s.md' % tail)).write_bytes(link(d).encode())
pages(Path(sys.argv[1]), '', '7ed8c98'); pages(Path(sys.argv[2]), '-guard-exit', 'ee146c2')
