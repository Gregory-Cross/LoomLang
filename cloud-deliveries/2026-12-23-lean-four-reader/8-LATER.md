# 8. What the way costs later

| Case | What it costs |
|---|---|
| **A new Lean version** | E3 is frozen, so a proof in it that the new Lean refuses can't be mended there. Then the newest edition must be written out whole. SOURCE: that works. My written-out E4 builds without E3 and without `borrow`, in some 30 seconds, but only when `Edition3/Real.lean` is taken out, since that needs `LoomE3` compiled by the same Lean. So from then on nothing compares the old definitions with E3 itself. README said "stands on its own feet"; `MEND.patch` says this too. INFERENCE: it will come up at the first Lean version that breaks a proof of E3, so plan for writing out, not for a chain of ten |
| **An edition that changes an old rule** | The command can do it: declare the new one, borrow around it. The proofs below break and are written in full, as with any way. What is lost is the theorem: `same_runs` is then false for programs that meet the rule, and 1,039 lines in `Edition3/` have to be cut into what still holds. INFERENCE; a full copy would have the same cost |
| **A change of the state of a run** (a limit on what is alive) | nearly every file of `Names/` and `Run` changes, and little is left to borrow. Write those files in full |
| **A chain E3, E4, E5** | each lakefile must name the folders of all older editions in `needs`, and each needs the digests of all of them. Nothing checks it. `reading` words must be found again in every version |
| **A reader who wants one whole text** | needs Lean (580 MB) and a build for `whole`; on GitHub's pages such a reader sees a line `borrow …`. `tools/expand.py` needs only Python and a second. PROPOSED: put it, or its output, beside each release |
| **Editor and search** | no jump to a borrowed name, and no hit in a search of E4 |

**Against the full copy:** it would store 11,176 lines where 4,280 do now. The copy needs no command to trust, survives a Lean version alone and can be read at once; but nobody could see what is new, and the copied lines could drift. Here I could show by terms that nothing drifted.

## Would I install it?

**Yes, `PLACE.patch` with `MEND.patch` on top.** Not `PLACE.patch` alone: I expect it not to build on Windows, and a statement that says less goes unnoticed.
The way can be left at any time: the text written out is the same text to the last term. So a mistake in `borrow` itself would not be copied for ever.
