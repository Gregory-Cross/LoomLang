# Does the statement mean what the page says?

No kernel answers this. A kernel says that the statement follows; whether it says what we meant, only a reader can. What a machine can do is
three things: show the reader *everything* that has to be read, keep it from changing afterwards, and show that it isn't empty.

## Which statements rest on definitions that nobody pins? (SOURCE, counted here)

Today, in the tree of third-reader:

| Folder | Theorems with a fingerprint over all definitions under them | What was open |
|---|---:|---|
| `E3` | 142: all that the audit or `THEOREMS.md` names | nothing |
| `E3-shelf` | 69 | three theorems that its README names had none: `refusesTwice`, `writes_price_fixed`, `rank_injective_fixed` |
| `E4-shelf` | 94 | three: `mem_primesBelow`, `primesBelow_nodup`, `RowsMath.contradiction_sound` |
| `E4` | **0** | **all 740.** `statements.txt` holds a hash of 32 bits of each statement's own words. "A definition that changes under the same words isn't seen here", it says itself. Those definitions that the shelf's theorems need are pinned from there; the rest by nobody |

The patch gives `E4` a list of its own, 120 theorems: all that its audit names and the eight more in `THEOREMS.md`. The six of the shelves are added.
The lists were written today, by a machine, from the text of today. **A fingerprint says "as on that day", not "right".** No theorem's old fingerprint moved.

What still has none: theorems that no page and no audit names. The kernel checks them; nobody promises anything about them.

## How is a reader shown the definitions?

By lists made by hand, "What to read" in the README of each shelf, and by `checks/Audit.lean`, which writes the statements out once more. I compared the list of `E3-shelf` with
what lies under ten main theorems as the kernel holds them. The definitions that carry the mathematics are there (`PrimeNat`, `Walk`, `Irreducible`, `distance` …). **Three gaps:**

1. **`Behaves` and `Returns` weren't on it**, though every statement of the form "returns this answer at this price" (01 to 05, 07, 14) is made of them. They stand in
   `Refused.lean` and `Rules.lean`, and the page sent the reader to four other files.
2. For program 10 `least`, `Row`, `rowOK` and `checkedRows` were missing: what "the right first period" means.
3. The list isn't checked by anything, so it can fall behind.

The patch mends 1 and 2 in the text, and for 3 brings a command: `fingerprints.py --under THEOREM` names every definition of ours under a statement. It is long, since it
leaves nothing out: 237 names for `LoomE3.Gcd.solves`, most of them the rules of Loom, which are read once for all theorems. Under
one theorem of `E3` lie at most 312 of our definitions, 649 under all of them; in the shelves 820 and 1,180, the texts of the programs included.

What else a reader should ask: *can the assumptions be met at all?* Both shelves have, for the main definitions, an example where each holds
and one where it doesn't. I didn't check each one again. And the programs: that the program in the theorem is the one in the shelf's file is compared by the audit,
**which runs beside the code of the proof files**. The program as the kernel holds it is under the fingerprint, so it can't change unseen; but whoever writes a
fingerprint anew should run that comparison on a tree that they trust.

PROPOSED, not built: compare the programs outside too, by letting the judge write out `program` and Python read it beside `program.json`.

## What may be said in public

> **"Proved" means: Lean's kernel has checked, step by step from its basic rules and three usual axioms, that under the written rules of Loom, as we put them into Lean, this program does what the statement says, for every input that it speaks of.**
> **It doesn't say that a compiled program or your computer does the same; nor that the statement says what you would want, so read it, with the definitions under it.**
> **You still have to trust Lean's kernel and the Lean that you downloaded, a judge of a few hundred lines that hands it every proof anew, our writing of Loom's rules in Lean (compared with the pages and with many runs, not proved), and the machine that ran the check.**

"Checked by Lean", without the second and the third sentence, promises too much.
