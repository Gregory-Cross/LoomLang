# Install

PROPOSED; nothing is installed. Tried on Linux only.

1. First the whole of after-the-freeze, as its INSTALL.md says. It makes a new clone CLONE. Its series 12 and its patch `i` hold all of first-five (B); don't install first-five beside it.
2. Then, before the tests of step 3 there:

~~~
python3 -B apply_more.py CLONE [--begin-with-4]
~~~

It looks at CLONE for what the owner said yes to, leaves out what then has no place, names it, and stops at the first patch that doesn't fit. The commits carry git's own name.

| Patch | From | Needs | Tree after it, with all of the owner's patches |
|---|---|---|---|
| `01-page-engine-delivered` | the delivery 0618, unchanged | – | `9e24a325b6cc18798ef86e14924e52f98b44707f` |
| `02-page-delivered` | the delivery 0618, unchanged | 01 | `c636238971a9385d340a7802917f48c128c81c1c` |
| `03-page-engine` | playground-four 1, unchanged | 02 | `c55327219eb4e0036065c7132a924bf8afbef453` |
| `04-page-words` | playground-four 2, unchanged | 03 | `98b333e6908a928f2436403a8daaccccae13f146` |
| `05-page-tests` | playground-four 3, unchanged | 04 | `a86d902089831ff027f9330655b45ce813d6e28c` |
| `06-page-mends` | mine: mends of 03, 04 and 05 | 05 | `7faee58a296889f8bd6786d1deeedc6ebb3f9101` |
| `07-browser-runs-both` | playground-four 4, fitted; one sentence in MODEL.md added | 06; owner a | `be3af9166ed344a9a5c9c3d551ef6ade0ebee992` |
| `08-browser-runs-both-shelf` | playground-four 4, its line on the shelf's page | 06; owner b | `a59a99ff76a7dea07a7e6eeb49364a37a6b6faab` |
| `09-begin-with-4` | playground-four 5, fitted | 07; a yes of the owner | `569496dfb9d9e7bf1b469260ea424d76797da6f4` |
| `10-proved-page` | mine: mends of PROVED.md | owner i | `10a7c32b1fb82c7f706be89a43bee3cab50f77d5` |
| `11-enters` | mine: a proof more | series 12 | `c4590e5e3befe59ca23081c2f31b2b1241084188` |

- 06 belongs to 03: don't stop between them. 11 may be left out: `--without 11`.
- If the owner said no to `g`, the script takes `variants/07-without-g.patch` by itself.
- Without a yes to `a`, 07 and 09 stay out. README.md then goes on saying that the browser runs edition 3 only.

**Tests**, besides those of after-the-freeze:

| Command | Must end with |
|---|---|
| `node playground/test/edition4.mjs` | `all as worked out by hand` |
| `node playground/test/compare.mjs --reference EV` | nine parts, `0 differ` in each |
| in `E4-shelf`: `checks/check.py --fresh` | `kernel again: 107 files passed` |
| there, `checks/check.py --faults` | 70 of 70 (after-the-freeze alone: 69) |

**Back:** nothing is pushed: delete the clone. After a push: `git revert`, the last commit first.
