# A result as a list of parts, each once: the exact form

**The author's form is right in substance and I keep it.** Added here: a full rule for order and digits, what a checker does, and the older editions. `tools/parts.py` has it all in about 70 lines.

**One thing was not said to the owner.** Edition 3 has a DECIDED paragraph "Size of the answer": "The projection writes every value in full, a shared part again at each place where it stands". The list changes a decision for the new edition. OWNER.md now says so.

## The form (PROPOSED)

`projection` has `blocks` exactly if it has `result` or `failure`. It is there also for a small result, so that there is one form and not two.

| Entry | Written |
|---|---|
| natural | `["natural",n]`, n a JSON number in decimal, without sign, leading zero, point or exponent, of any length |
| tuple | `["tuple",[p1,…,pk]]`, also with k = 0 |
| case | `["case",c,m,j,p]`: name of the choice, number of its cases, which one from 0, place of the content |

1. A *place* counts from 0. Every place in an entry is smaller than the entry's own.
2. No two entries are equal. Since parts stand as places, equal entries mean equal contents, and the other way round.
3. *Order.* Walk from the result, or from the first argument to the last. Visit the parts of a value from left to right, then finish the value. Contents that are finished already are passed over. The k-th one finished has place k.
4. `result` is a place. For a result it is always the last one. `arguments` is a list of places over one common list.
5. No name of a formed value stands in the list. Bytes are those of all lines (E3-e), without spaces.

**Equal results print equally.** INFERENCE. The walk passes over a value only if its contents are finished, and then all its parts are too. So skipping adds or loses no entry, and the list is that of the unfolded tree, which contents alone fix. Names, sharing and history don't enter. The other way round, entries unfold to one content only. So comparing two results is comparing `blocks`. `private_projection_accesses` stays outside this: it speaks of names, and equal results may differ there.

**Digits.** A JSON number of any length is what edition 3 has for a natural at the top. The trap is a reader that turns it into a float: 2^53+1 is changed in silence. A checker must read whole numbers exactly. The other choice, digits in quotes, is safer for browsers but gives naturals two forms in one record.

## What a checker does

Without unfolding, in one pass: form of each entry and `m` against `choices` of `start_context`; places smaller; no entry twice; then the walk of rule 3, where each entry finished must be the next one, and all must be reached. It must never unfold first: 200 entries can stand for 2^200 characters. `size` gives the length of the unfolded text without writing it, so a viewer can decide; I propose the usual form up to 1,000 characters.

SOURCE, run here: 98 lists of drawn runs pass. Of 361 damaged ones 352 are refused (an entry doubled, one that nobody needs, a wrong root, a wrong case, neighbours exchanged). The other 9 were exchanges of two numbers, which is a correct list of *another* result: no check of form can see that.

## The records of older editions

- They stay as they are, byte for byte. Edition 1 to 3 go on printing in full; the list belongs to the new profile alone.
- **Comparing across editions:** turn the old text into a list, never the list into text. The text lacks only the number of cases of a choice, and that stands in `choices` of the same record. SOURCE, run here: 90 drawn results printed under a3b-pair give the same list as under a4-live, and the lists unfold to the same text.
- Tools that read `result` as a value must learn the new form: `docs/start/read_record.py` (prints it as it is), `reference/ocaml/linux-quickstart.py`, `examples/run.py`, the comparers under `compiler/m2/development/`, the playground.
