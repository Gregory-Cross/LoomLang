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
| `01-page-engine-delivered` | the delivery 0618, unchanged | – | `881f3800bcfafcd9068ca46823a148bca073a421` |
| `02-page-delivered` | the delivery 0618, unchanged | 01 | `492154ab9ac76a6945feffa5a222c0a34b6154f0` |
| `03-page-engine` | playground-four 1, unchanged | 02 | `3e38701f31c0b8d50c611e4cbb9995489ae44d69` |
| `04-page-words` | playground-four 2, unchanged | 03 | `e8a9d7ce444173943f961f212e049305c5060801` |
| `05-page-tests` | playground-four 3, unchanged | 04 | `784ee78be9fb653133f85d9e36f395a54555bb28` |
| `06-page-mends` | mine: mends of 03, 04 and 05 | 05 | `74d269c77cec05d9ee7b697bec7031a51cbf69b5` |
| `07-browser-runs-both` | playground-four 4, fitted; one sentence in MODEL.md added | 06; owner a | `5f76de59016f86e9686fcde21e87a788f7726e61` |
| `08-browser-runs-both-shelf` | playground-four 4, its line on the shelf's page | 06; owner b | `846d6f3443e01b00b147e0445f622fddee807a7b` |
| `09-begin-with-4` | playground-four 5, fitted | 07; a yes of the owner | `02ba62653ef7289ed293f6424b40ad8640025022` |
| `10-proved-page` | mine: mends of PROVED.md | owner i | `728ea6c4a65867d1a7225d059135fc7604499295` |
| `11-enters` | mine: a proof more | series 12 | `cf358a41a0621c3e652eacaf681e7123760dd5fe` |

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
