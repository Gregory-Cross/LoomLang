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
| INSTALL 7, count of commits | 14 | 15 |
| INSTALL 7, `Whole HEAD` | `CB4685E9...` | `174DB4A4CDDB1B02BBA031ADBB549B94250DE9346C94F122E631F6B648C7F39A` |
| DAY, block 10, `$SEEN` | `[7]`, the eighth commit | `[8]`, the ninth |
| DAY, block 10, `Whole $SEEN` | `C2880A60...` | `E3D54C71EA51FF1190FCB606B515D99BADB3CDF6EE5C3AD11BBC957A1B219E5C` |
| FREEZE.md, point 6 | "; so has every run with an exit other than 0 and 2, also where a refusal is due (E4-f)" | nothing |
| read/README, row E4-f | "Nor does any exit other than 0 and 2, also where a refusal is due." | nothing |

The half sentence in `tests/README.md`, "refused the document with another exit than 2", stays: it says what the runner does, and that doesn't change.

SOURCE: with the patch the checks of quotations and digests of `reference/lean/E4`, `run.py --check`, `run_test.py` (62), `a4_page.py` and `a4_descriptor.py` pass.
