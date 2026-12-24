# Install

PROPOSED. Nothing is installed. The times are from Linux with four processors, taken beside other work; Windows is NOT RUN.

## What must be true before

1. **Edition 4 is frozen**, with the prices, names and operations of the eight patches of `last-lines-four/series`. If the freeze changed only wording, go on. If it changed a price or an operation, stop: prices stand in Lean, in `answers.json` and on the pages.
2. These are in, in this order, on `main` at `8ba9ad83`: the eight patches; way A of `three-proofs-read` (`clean/01` to `clean/06`, `series/02` to `series/04`, `clean/10`, `clean/11`); `words.patch` of `proofs-go`; `e3/01` to `e3/06` and `e4/01` to `e4/06` of `proofs-joined`. The tree of the repository is then `5aaaaca99706a5c65e1807b8f9804ac1210fbdab`.
3. If `main` has moved elsewhere, that name differs, but `git rev-parse HEAD:reference/lean/E4-shelf` must say `0ead96d4e5042cf0bb71dcf78f624f76d072da20`, and `HEAD:examples` must say `ceca762a2c30cdba5ce82687d54c8b8226aada97`. If not, the series has to be fitted.

Don't take patches of `good-for`, `proth-and-parity`, `honest-rivals`, `count-flow-shelf`, 0605 or 0609 as well. What the shelf needs of them is in here.

## The series

In this order, for each: `git apply --index series/NAME.patch`, then `git commit -F series/NAME.msg`. Digests: `series/SHA256SUMS`. All twelve together take seconds. The trees of the two folders in full: [trees.txt](trees.txt).

| After | Tree of the repository | `reference/lean/E4-shelf` | `examples` |
|---|---|---|---|
| `01-proofs-16` | `ec553afdc9ffcba2a449009b838754122a886088` | `1fd8357d48d2` | `ceca762a2c30` |
| `02-proofs-17` | `fc85962f2129583400d2710199717af334afd012` | `029c3bb5f098` | `ceca762a2c30` |
| `03-proofs-17-converse` | `774b0b5d1386da475a92f2481cef62fef170e9ca` | `65bc3a48fa5a` | `ceca762a2c30` |
| `04-proofs-17-price` | `0bca6e3b716b4f968df2e64f7591e6d29f08ad55` | `7c8af048e231` | `ceca762a2c30` |
| `05-proofs-18` | `3ffdf9ce8c8fc967eba4f05f4412d49ab4f24747` | `880d1a794a81` | `ceca762a2c30` |
| `06-proofs-19` | `253f65f5482c3c53f34f1114bb251c6620bc13de` | `ea08d5af308c` | `ceca762a2c30` |
| `07-second-form-of-10` | `ab7f13afc39c5449acebb268376df18a4308f527` | `ea08d5af308c` | `e306e5dc3c12` |
| `08-program-16` | `46d7e5b721fec96c466d31131d784a6e40a3378b` | `ea08d5af308c` | `78af5345bc11` |
| `09-program-17` | `c6638b9e400f7eb5e076a00dd00db008ae87dd03` | `ea08d5af308c` | `7901ba51ecff` |
| `10-program-18` | `041389f64021aa955b0574796f429599ae242324` | `ea08d5af308c` | `74f81fb6fcec` |
| `11-program-19` | `7cfb8a9cd134e208554f02f4b24c1ec594eecb01` | `ea08d5af308c` | `c7b6517d1606` |
| `12-check-and-readme` | `d9cedf0e7ec3fa470e45630d4ae98e440aa037de` | `57eb32fc29f6` | `c7b6517d1606` |

| Patches | They need | Test after them | Time |
|---|---|---|---|
| 01 to 06, proofs | each other, in order | `lake build Shelf4` in `reference/lean/E4-shelf`: no warning | 7 min for all, from nothing |
| 07 to 11, programs | the one before. Not the proofs, but their pages say that there are some | `python3 examples/run.py all`: 34, 36, 38, 40, 44 lines, all `MATCH` | 12 s |
| 12, check and README | all before it | in `reference/lean/E4-shelf`: `python3 -B checks/check.py --fresh` | about 12 min, one thread |
| | | after a `lake build` there: `python3 -B checks/check.py --faults`, 51 of 51 noticed | about 10 min in two halves side by side |
| at the end | the evaluator of `docs/start/RUN.md` | `python3 docs/start/check_pages.py`: 0 not | 2 min |

`tools/rehearse.sh NEW_FOLDER [a-page] [b-front-page] [c-larger-grants]` makes a fresh clone from GitHub, applies everything and compares the trees. The tests come after it, by hand.

## The three patches for the owner

They are in `owner/`, each made for the tree after patch 12. The series needs none of them, and none needs another. Any choice and order works.

| With | Tree of the repository |
|---|---|
| `a-page` alone | `724c6d351518aa9c7277539525fb847745a9c2a2` |
| `b-front-page` alone | `75182bc4ad6f6ec882c4ed248ee2f7e8a5615e3b` |
| `c-larger-grants` alone | `0dbfce768778444b55f4d57ed2c06b2a7c506f83` |
| `a-page`, `b-front-page` | `e6a9d1e787a07d7c3e97d66d0f0d9d587eb7d7c1` |
| `a-page`, `c-larger-grants` | `afeb6f8fed33b383c9e42172ddd57a216da499ac` |
| `b-front-page`, `c-larger-grants` | `4471501d3c028466680e3e18c3786cb0234236de` |
| `a-page`, `b-front-page`, `c-larger-grants` | `3538eb4df30ba4e90878971f5e3b05091a255849` |

| Patch | If the owner says no |
|---|---|
| `a-page`: `docs/start/EDITION-4.md`, four starts (one of 1.2 MB), one name in `check_pages.py` | nothing else changes; no page of the series links to it |
| `b-front-page`: `examples/README.md` | the shelf's page stays as patch 11 leaves it, one table from 01 to 19. It is complete and right that way |
| `c-larger-grants`: one number in `run.py`, a prime of 100 digits, two lines on page 16 | page 16 says that a prime of 100 digits needs more than `run.py` allows. The proved allowance of program 17 lies above the limit from 54 equations with 54 unknowns on. The runs need far less |

**The public sentences** of `three-proofs-read` are a question of their own. `public/shelf`, `page-11` and `page-13` still apply after this series, `public/shelf` also after `b-front-page` (`git apply --check`).

## Back

`git revert --no-edit` of the commits, the last one first. Never one from the middle: 08 to 11 change the same three files.
