# 7. The fit on both bases

SOURCE, RAN: Linux, four processors, 15 GB, Lean 4.34.0 (the release on GitHub, zip, sha256 5f14e0f3...e3adb4), each check on one processor, two or three things beside each other.

| | main 24500252 alone | with the whole list, `--yes all` |
|---|---|---|
| The delivered `E4-text-main.patch` | applies; from nothing, all texts in one go: exit 0, 687 s, 5.6 GB ([log](logs/fresh-main.txt)) | applies; exit 0, 698 s, 5.6 GB ([log](logs/fresh-whole.txt)) |
| The delivered `link-in-README.patch` | applies | **doesn't apply**: the whole list has rewritten that row. Mine takes its place |
| My series | 01 to 04 and `main-alone/06`: exit 0, 643 s ([log](logs/series-on-main.txt)) | 01 to 06: exit 0, 744 s, 5.5 GB ([log](logs/series-on-whole-list.txt)) |
| Theorems compared | 53, 0 moved | 53, 0 moved |
| Links of the README files | 43, all lead somewhere | 59, the same |

- `--texts --fresh` in one go was NOT RUN by the author; it passes.
- The list of fingerprints is the same file on both bases: the whole list changes nothing under these theorems.
- 48 of the 53 moved when I closed the two holes, since they rest on `laid`. The five others don't name it. I read the two clauses; no other definition under them changed but those.
- The longest path has 46 characters in the repository, and the largest file added is 80 kB.
- Tree after 01 to 06 on the whole list: `7d66804a6e63a7dda38a7131c3f85b00ce7d024f`.

**By steps, one processor** (series on the whole list): build 132 s, 2.8 GB · `textcheck4` some 20 s · the other texts 139 s, 5.5 GB · audit 24 s, 1.8 GB · the kernel again, seven parts, about 7 min, up to 5.5 GB.

**On the PC with about 6 GB free** (INFERENCE from these numbers; Windows NOT RUN): first `check.py` alone, 2.9 GB, which is the whole theorem; then `check.py --texts`, with nothing else open. The two moments that matter are `Three` in the build and in the judge. Order and what must be seen: [INSTALL.md](INSTALL.md).

**NOT RUN:** Windows, PowerShell, macOS; the choices of the whole list other than "all"; `docs/start/check_pages.py` (it needs a built evaluator); each patch of the series alone, but for 01, which is the delivered folder, and the last state.
