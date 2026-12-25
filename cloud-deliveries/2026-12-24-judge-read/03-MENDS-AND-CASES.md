# The three late mends, and own cases

## The three mends of patch 21

| Mend | Read | Tried |
|---|---|---|
| `--under` hid names that look like Lean's helpers | Right: it now prints both groups, and `made` only sorts them. Nothing is left out | run for `LoomE3.Gcd.solves`: 237 and 153 names |
| a theorem's name in the audit was cut at `'` | Right: a name ends at a blank, a comma or `]`. The names so read are those that Lean reads, in all four folders (61, 112, 69, 94; two lists have comments between the names) | compared by a second reading. No name of today has a `'` |
| an honest lemma, which Lean's library has too, was refused | Right: only for a *theorem*, only with the same statement and universes, and it goes to the kernel under another name, then to the axioms | a false proof, a proof with an axiom, another statement: each refused, each for its own reason. The honest one passes |

The hostile texts of the first round weren't kept, so they couldn't be tried again as they were. **So I wrote a set that is kept**: `texts.py` in the patch here.

## `texts.py`: 90 cases, all judged as they should be (SOURCE, `logs/texts.txt`)

Texts that no Lean wrote, given to the judge directly. One to four minutes, by what else runs.

- 66 judged singly: 4 honest, 62 hostile. In the judge of patch 21 one went through that shouldn't: the number of parameters 2^32 + 1 (harmless, see [02](02-LINE-BY-LINE.md)).
- one of the honest: 3168 sums by the kernel's fast arithmetic (`add` to `log2`, 16 edge numbers up to 2^130) agree with Python's.
- letters: the text `"a\0b"` isn't `"a"`, nor `"a\0c"`.
- 19 pairs of texts, one of them honest, whose theorem has one name and another meaning: the fingerprint moves for 18 and stays for the honest pair.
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

## Faults planted in the judge itself

41, one at a time, in `Judge.lean`, `judge.py` and `fingerprints.py` (`tools/mut.py`, log `logs/planted.txt`): a check taken out, a refusal turned into a yes, a part left out of the fingerprint. **Each is noticed by a kept case.**

- Before this patch the kept cases were those of `false.py`. By their contents (INFERENCE, not run one by one) about 25 of the 41 would have gone unseen there: every fault in how the text is read, and most of those in the fingerprint.
- A fault in my own tests showed the same way: at first three cases couldn't fail for the part they were named after (the universe of a constant, the size of a sort, the names of variables), because something else in them differed too. They are now apart.
- Only `false.py` notices four: the first name of a block alone is looked at; axioms looked for in the declaration alone; `sorryAx` among the three; a definition in the place of the theorem. So both files are needed.

## Tried once, not kept

`tools/probe*.py`, some 40 more texts, on patch 21's judge or the mended one: helper names of the kernel through a second definition; the cut number of parameters with recursor, parts, eta and nested sorts (all behave as with the small number); universes named as the kernel names its own; sorts whose universe decides whether data may be taken out;
a constant, a sort and a universe with the empty name (they pass, and are as true as others). No falsehood.
