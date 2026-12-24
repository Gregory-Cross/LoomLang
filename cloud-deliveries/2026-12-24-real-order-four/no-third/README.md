# If the owner says no to sentence 3

[no-third.patch](no-third.patch) takes the sentence out of `EDITION.md` and gives the Lean text the new digest. It changes these two files and nothing else, so the eight patches stay as they are. After step `8-old-gaps`, in section 1 of INSTALL.md:

```powershell
git apply --index "$P/no-third/no-third.patch"; git commit -q -m 'Leave out the sentence on other exits'; Names      # 1f980bf a2db4bd a4531a7 d90c98a 69f7669
```

| Where | In place of | Print |
|---|---|---|
| SHA-256 of `EDITION.md` (DAY, row 2; read/README) | `a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d` | `41ecb21425df168fecee86482f4f5713575e8c77abaf52a2cce6193c3a03be73` |
| name of `editions` after this step | `07edb0d` | `1f980bf` |
| INSTALL 1, count of commits | 8 | 9 |
| INSTALL 6, `committed sheet` | `cec79bb 58fd292 07edb0d` | `6dbbd85 58fd292 1f980bf` |
| INSTALL 7, count of commits | 12 | 13 |
| INSTALL 7, `Whole HEAD` | `14BA87CD...` | `BD74E65E05A40311EF3109EC86EDC2F0639B4EC18C0D42936D3321F235EE4ADD` |
| DAY, block 10, `$SEEN` | `[7]`, the eighth commit | `[8]`, the ninth |
| DAY, block 10, `Whole $SEEN` | `C72478BF...` | `B1627D5FB4DC5BECD3BC837586703AD3357DF97B226199D19E38523A18A8E924` |
| FREEZE.md, point 6 | "; so has every run with an exit other than 0 and 2, also where a refusal is due (E4-f)" | nothing |
| read/README, row E4-f | "Nor does any exit other than 0 and 2, also where a refusal is due." | nothing |

The half sentence in `tests/README.md`, "refused the document with another exit than 2", stays: it says what the runner does, and that doesn't change.

SOURCE: with the patch the checks of quotations and digests of `reference/lean/E4`, `run.py --check`, `run_test.py` (62), `a4_page.py` and `a4_descriptor.py` pass.
