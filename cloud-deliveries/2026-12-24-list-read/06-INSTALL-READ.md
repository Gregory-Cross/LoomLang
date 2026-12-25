# INSTALL.md, read as the person at the PC

The page is careful, and `apply.py` did what it says in each case that I tried. For this PC and all nine yes it doesn't fit as it stands; [INSTALL-PC.md](INSTALL-PC.md) does.

| | On the page | Fault |
|---|---|---|
| 1 | "Shorter": four threads, then four windows | takes 8 GB and 12 GB; the PC has 6 free and one Lean at a time. With one thread: 2.7 GB for the build (22 minutes on Linux with other work beside it) and 3.9 GB for the last check |
| 2 | "In earnest", the example `--yes 1,3,4,6 --not 23` | isn't the owner's answer. All nine is `--yes all`. (7.4 hands `1,3,4,6` on whole; 5.1 wasn't tried, so quotation marks are safer) |
| 3 | `git rev-parse HEAD^{tree}`, in LIST.md | fails in PowerShell without quotation marks |
| 4 | "If the address is private, stop, set another" | no command. Now: the name that main's last commit already has |
| 5 | "`git reset --keep` to the commit before", "`git revert`, the last one first" | no commit, no command; 45 commits one by one. Now: exact, guarded, and one commit that takes all back. Tried: the old tree, byte for byte |
| 6 | table of tests, "Must end with" | no exact lines for the PC, no path of the evaluator, G only as a link. Now in blocks |
| 7 | the branch by its name | the author may push later. Now: the commit that was checked |
| 8 | nothing about patch 22 of the judge | in |

- **Tried:** block for block, in PowerShell 7.4 on Linux, all blocks marked `both`: put in, mend, quick tests, take over, back by reset, back by revert. Every output as printed.
- Archive with `core.autocrlf=true` and with `core.eol=crlf`: the same bytes. A longest path of 66 characters in the repository.
- **NOT RUN:** PowerShell 5.1, Windows, blocks marked `pc`.
- My first try of the rehearsal ran in the wrong folder, because the copy of the repository hadn't been made and PowerShell went on after the error. I stopped it before the block that merges; nothing was changed. That is why the way back now looks at the tree before it resets.
