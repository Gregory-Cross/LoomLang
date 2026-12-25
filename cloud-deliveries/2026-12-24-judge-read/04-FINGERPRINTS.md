# What is compared at the end

## Can two different statements have the same fingerprint?

**Not without two texts of one SHA-256**, for statements that differ in more than what follows. Argument (INFERENCE from the text of `seq`, `record`, `fingerprint`):

- `seq` writes tag, count, then each part with its length in front: from the string the parts can be read back. The tags of terms, levels, names and kinds are all different.
- `record` holds for each declaration: name, number of universes, kind, statement; for a definition or hidden one its value; for a sort the numbers, the block, the members in order; for a member its sort, place and numbers.
- the walk goes on from each constant, also from the sort of a projection, a sort's block and its members. The fingerprint is a hash over the theorem and *all* of these, sorted by code, each code with its length.
- it is made of what the kernel holds, not of the text.

**What it doesn't see, rightly**: names of bound variables; names of universes (their place counts); notes of the elaborator; heights of definitions; the proof.

**What it doesn't hold, and doesn't need**: a number or word in a term isn't followed to `Nat` or `String`; nobody else can define these.

**Tried**: 18 pairs of texts, one theorem name and two meanings each: a number, a letter, a variable, a part of a pair, two definitions down, order and number of members, what an unnamed member takes, parameter or index, hidden or open, a hidden value, two universes exchanged,
the universe of a constant, the size of a sort, implicit or not, `a.b` or `«a.b»`, 1 or "1" in a name. Each moves it. One honest pair stays. I took parts of the encoding out of the judge, or put one in, one at a time: a kept case noticed it, 16 of 16.

**The weak place is a person.** `--write` makes the list anew from whatever is there. The list says "as on that day".

A small thing, left as it is: `closures` finds a name's code by its printed form. Two names that print alike (only possible with `»` inside a name) could change places there; the code is part of the hash, so a comparison fails, and nothing false passes.

## Is the list of 120 for `E4` complete?

**Yes, against the pages.** SOURCE, `tools/named.py`: every word in code signs on every `.md` and `.html` page of the repository, at the state of patch 21, beside the names of all theorems that Lean holds.

| Folder | Kept | Theorems that a page names and the list lacks |
|---|---:|---|
| `E4` | 120 | **none.** All 61 names of `THEOREMS.md`, 7 of `README.md`, 9 of `OPERATIONS.md` are in it. (`whole` on the README is a command) |
| `E3` | 142 | none |
| `E3-shelf` | 72 | none (`least`, `rows`, `zeros`, `lastNat` on the page are definitions of the programs, not the theorems of these names) |
| `E4-shelf` | 97 | **one: `ProthShelf.proth`**, "the mathematics" of program 16. The patch adds it: 98 |

Where a page's word fits several theorems, I looked: the one that is meant is kept, for `THEOREMS.md` always the one of edition 4 itself, not the copy of edition 3 under it.
Not on any list, and named on no page: some theorems that `faults.py` uses, such as `eq_of_digits`. Nobody promises them.
