# The three late mends, and own cases

## The three mends of patch 21

| Mend | Read | Tried |
|---|---|---|
| `--under` hid names that look like Lean's helpers | Right: it now prints both groups, and `made` only sorts them. Nothing is left out | run for `LoomE3.Gcd.solves`: 237 and 153 names |
| a theorem's name in the audit was cut at `'` | Right: a name ends at a blank, a comma or `]`. The names so read are those that Lean reads, in all four folders (61, 112, 69, 94; two lists have comments between the names) | compared by a second reading. No name of today has a `'` |
| an honest lemma, which Lean's library has too, was refused | Right: only for a *theorem*, only with the same statement and universes, and it goes to the kernel under another name, then to the axioms | a false proof, a proof with an axiom, another statement: each refused, each for its own reason. The honest one passes |

The hostile texts of the first round weren't kept, so they couldn't be tried again as they were. **So I wrote a set that is kept**: `texts.py` in the patch here.

## `texts.py`: 84 cases (SOURCE, log in `logs/texts.txt`)

Texts that no Lean wrote, given to the judge directly. About a minute and a half.

- 64 judged singly: 5 honest, 59 hostile. In the judge of patch 21 one went through that shouldn't: the number of parameters 2^32 + 1 (harmless, see [02](02-LINE-BY-LINE.md)).
- one of the honest: 3168 sums by the kernel's fast arithmetic (`add` to `log2`, 16 edge numbers up to 2^130) agree with Python's.
- letters: the text `"a\0b"` isn't `"a"`, nor `"a\0c"`.
- 15 pairs of texts whose theorem has one name and another meaning: the fingerprint moves, and stays for the honest pair.
- 5 for the tool around the judge: another Lean, a file left out, a judge that prints and goes on, one that ends badly, and the honest one.

## Where the kernel trusts what it is given

| I tried | Result |
|---|---|
| terms with false notes | impossible through the text |
| built-in names with another meaning | refused by name |
| the kernel's own helper names taken before | the kernel steps aside |
| numbers beyond a machine word | one is cut silently (above); others refused |
| quotient constants replaced | refused by name |
| compiled code | not there, and the axiom would show |

NOT RUN: a level 2^24 deep as a text; texts so large that memory ends (Lean would be stopped: a refusal).
