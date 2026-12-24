# Report: a shorter way to write programs, read

**Verdicts**
- **The 0622 form: don't take it as the way people write Loom.** It does what it says for its ten programs, but it is the document without quotation marks: 23 lines and 18 invented names for a sum that needs 6 lines and none. Two faults of its own: an invisible character in a remark can add a line to the program, and ten kinds of wrong text pass without a word.
- **A nested form in its place: take it, as a provisional tool beside the edition.** [Tool](tool/loomtext.py), [page for writers](WRITE-TEXT.md), [design](DESIGN.md). Edition, document and record don't change.
- **For the owner:** [one page](FOR-THE-OWNER.md) with six choices. The one that is dear to change later is the rule for the names that nobody writes.

**Still open**
1. The owner's six choices. Nothing is installed; no page of `docs/start` was changed and no patch for them was made.
2. **No peer has read the tool.** I wrote it and its checks, so all results below are the author's evidence.
3. No person has written with it. The page for writers was mended after the trial and has had no fresh reader since.
4. The tool isn't as small as asked: one file, plain Python, but 764 lines. About a quarter of it writes documents back as text.
5. NOT RUN: Lean (that a proof can be used again after names change is INFERENCE from the rules' wording); Windows; compiled programs; the browser playground; the edition once it is frozen.

## What was asked, and what came out

| | Result |
|---|---|
| 1. Three programs before the delivery was opened | [wish/](wish/README.md), pushed as `19455f8`. I had seen that the branch exists, not what is in it. They run today with only `edition 4`, `input` and `grant` added: [programs/](programs) |
| 2. The rules of 0622 | Each text has one document. The way back exists for ten programs only; its writer fails at shelf 13 and 14. Look-alikes and wrongly taken texts: [DELIVERY.md](DELIVERY.md) |
| 3. One name for each expression, or nesting | Nesting. It costs nothing in price or steps; records grow by 1 to 10 % |
| 4. Names | Mine stay when a `let` is added elsewhere (0 of 25,925 changed). A guard changes 0.5 %, a wrapped expression 1.2 %. Any edit makes another program all the same, so the theorem has to be checked again; its proof can probably be used again |
| 5. The design | [DESIGN.md](DESIGN.md) |
| 6. The tool | next table |
| 7. The trial | [TRIAL.md](TRIAL.md), with three writers in place of two. Right at the first try: JSON both programs, my form both, 0622 one of two. Time 27 s, 14 s, 46 s. So the text was shorter and quicker, **not** more correct |
| 8. The owner's page | [FOR-THE-OWNER.md](FOR-THE-OWNER.md) |

## The tool's checks (SOURCE: `results/`, run on Linux by me)

| Check | Result |
|---|---|
| Texts against documents written by hand | 16 of 16. A trip there and back can't see a mistake that both ways share; this can |
| The shelf there and back, byte for byte | 15 of 15 |
| Drawn documents there and back, byte for byte | 1,000 of 1,000, half of them with odd names |
| The shelf from texts without the old names, in the evaluator | 30 of 30 runs: ending, price and steps as before |
| Drawn documents against their texts without old names, in the evaluator | 965 runs, 113,915 steps, 0 differ. For 35 there was no such text, because an old name is one that the rule makes |
| Wrong texts | 33 of 33 refused with the right line and words (20 asked) |
| Planted faults | 12 of 12 noticed (10 asked). `<` and `>` exchanged on both ways: only the documents written by hand saw it |
| Texts with random damage | 4,000: none breaks the tool off; 3,600 refused with a line, 400 taken, and the evaluator takes all 400 |
| The starts of `docs/start` | 7 of 9 can be written; the other two have their own labels or a planned interruption, and the tool says so |

**The evaluator** was built from commit `8ba9ad83` with the eight patches of `86e5a53b`, OCaml 4.14.1, in a scratch copy. The shelf has 15 programs with these patches, 14 without.

**Corrected on the way.** The first version printed names in front of `t[i]` wrongly, confused a rule's variable with a `let` of the same name, and lost the one site that stands twice in an operation. The shelf and the drawn documents showed all three.

**Next, PROPOSED, in this order:** the owner's choices 1 and 3; a peer reads the tool; two or three people write a program each; then patches for `docs/start`, and the playground shows the same form.

Lessons: a trip there and back proves little by itself, since both ways can share a mistake; a few answers written by hand catch it. And look for characters that nobody sees before trusting any text form.
New ideas: `paid` (the price of a run beside the lines of the program) would help on the playground and in `RECORD.md` without any new form; refuse hidden characters in the names of JSON starts too, or at least warn of them; `checks/draw.py` draws admitted programs with all ten operations and could feed the comparison of the evaluator with the compiler and the Rust evaluator.
