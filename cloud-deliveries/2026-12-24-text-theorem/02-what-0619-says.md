# 2. What 0619 says

SOURCE: `proof/Whole619.lean`, `proof/TextContract619.lean`, `measurement/compare-r1.py` at `c6dcfd00`. All seven Lean files build here without an error, in the order of its `recheck619.sh`; its audit counts 868 declarations and Lean's three axioms ([log](logs/proof0619.txt)). Nothing in it is false. The question is what it is about.

## The statement, unfolded

`emitted_macro_theorem` has eight variables. With every definition written out:

- `p` is four things: a name d, a place s, and two *leaves*, each of them "x, read at place a" or "the number n, read at place a". Its program is `d(x) = left + right`.
- `ts` is a list of *macros*. There are four kinds: `enter place`, `read leaf`, `add place`, `returnResult`.
- `decode ts = some t` says: `ts` is `[enter e, read l, read r, add s, returnResult]`, and `t` is (e, l, r, s).
- `Related p t` says: e is d's entry, l and r are p's leaves, s is p's place. So **`ts` is fixed by p**: the quantifier over texts runs over one text.
- `r` is six functions, and `LocalLaws r` says of each which function it is: `read` gives the leaf's value, the three `invoice`s are the three rows of the price table, `addValue` is +, `transact` is `charge`. So **`r` is fixed too**.
- `charge σ s q l` is the rule for one event: stopped before the quote, or short of work, or short of construction, or stopped under the hold, or paid, and then perhaps stopped after the commit.

What remains when the fixed things are put in:

> For every such program, natural x, allowance k and schedule σ: do `charge` for the entry, then for the left leaf, then for the right leaf, then for the sum of the two values, and stop at the first that isn't paid; else return the sum. The run of `d(x) = left + right` that edition 4's Lean text defines ends in exactly this outcome, and in no other.

That is a true theorem about **edition 4's evaluator in Lean**: a closed form of its runs on one addition, with every way to stop. It has no compiled text in it.

## What ties the "macro text" to the C text?

In Lean: nothing. No C text occurs in any of its Lean files, and no file is generated from one. Outside of Lean: a Python script with four regular expressions, run on three emitted texts. Its report says so itself ("Universal emitted-C tokenization/parse relation" stands under "Still not proved here"), and so does its first line, PARTIAL.

What the four macros leave out matters most: `add place` doesn't say *which two values* are added. In the C text that is what can go wrong: row 3 names rows 1 and 2, they name cells 1 and 2, and `a1_release` must not empty them before. A list of macros can't be wrong in this way.

## Would it still hold if the emitter wrote something else?

Yes, whatever the emitter writes: the theorem doesn't mention the emitter. Tried with its own first program, x + 2 at x = 5. I changed the emitted text, compiled it with GCC on Linux and ran it (SOURCE, [log](logs/changes0619.txt), [script](tools/changes0619.py)). Without a change the image gives the evaluator's record byte for byte.

| Change of the text | Record then | 0619's proof | 0619's Python script |
|---|---|---|---|
| A: the lines `a1_step 1` and `2` exchanged | 7, but `d.b` before `d.a` | doesn't notice | notices |
| B: row r says `SUB` | 3 instead of 7 | doesn't notice | notices |
| C: `a1_move` hands out cell 1 | breaks off, exit 2 | doesn't notice | notices |
| D: row a has the place `d.b` | 7, the event at a wrong place | doesn't notice | **doesn't notice** |
| E: one line more, `#define a1_move(...)` | 5, and one event more | doesn't notice | **doesn't notice** |

"Doesn't notice" for the proof needs no run: its files have no text as input. D and E show that the script isn't a reader in the sense of [01](01-statement.md): it looks for what it expects and doesn't look at the rest.

Against my statement of part 1: the right side is as it should be, the contracts speak of single calls as they should, and refusals and stops are in. The left side is missing.
