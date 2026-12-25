# 4. What the messages say

*My start was refused, or it stopped. What do I change?*

The messages here are those of the reference evaluator on Linux. The playground checks the same rules in words of its own. This page has the slips that a beginner is likely to make, not every message.

## Which ending is it?

| It says | Meaning |
|---|---|
| `Refused:` | The file breaks a rule. Look for the message below. |
| `Refused before the run:` | The file can be read, but this run isn't allowed. See [the last table](#refused-before-the-run). |
| `Stopped:` | An allowance ran out: work is `W`, construction is `C`. This is a proper ending, not a mistake. Raise it in `grant` if you want to allow more. If that doesn't help, your loop may never end: check the numbers of the branches in `case_of`, and remember that subtraction stops at 0. |
| `No rule fits:` | No rule of the called definition fits its arguments. The call itself was paid. |
| `No answer:` | The run was ended from outside, usually because it took too long or its record grew too large. This says nothing about the program's result. Your loop may never end: check it as for `Stopped:`, or grant less. |
| `Ended:` | The start itself asked for the run to be cut off at one step, under `schedule`. |
| `Result:` | The program ran to its end. If the answer is `option.0(⟨⟩)`, an operation may have got the wrong kind of value. |

Most messages end with a place, such as `/program/definitions/main/sites/sum/1`. That is a path into the file: a name or a position after each `/`, and positions count from 0. If your message isn't on this page, go to that place first.

## The JSON itself

| Message | What to do |
|---|---|
| `expected ',' or '}' at byte …` | A comma or a brace is missing after the value at that path. A decimal point does it too: there are only whole numbers. |
| `expected '"' at byte …` | A name in double quotes was expected. Look for a comma before a closing brace, or for single quotes. |
| `unexpected byte at byte …` | No value begins like this: a minus sign, `true`, single quotes, or a comment. |
| `noncanonical natural at byte …` | Remove the zeros in front: 20, not 020. |
| `repeated member five at byte …` | The name stands twice in one object. Keep one. |

A byte is a place counted from the start of the file, from 0. It can be on the line after the slip.

## Names and values

| Message | What to do |
|---|---|
| `unknown member grnat at …` | Correct the spelling. |
| `missing member grant at …` | Add it. [first.json](first.json) shows what it looks like. The next row is an exception. |
| `…; the profile "a3b-pari" is unknown, check its spelling` | Whatever stands before it, correct `profile` first, under `descriptors` in `context`: it is `a3b-pair` for edition 3 and `a4-pair` for edition 4. (`a3a-pair` is edition 3 without `case_of` and rules.) |
| `missing member fixture_key …`, `unknown B8 primitive …` | Don't add anything. `profile` is missing under `descriptors` in `context`, or empty. Write `a3b-pair` there, or `a4-pair` for edition 4. |
| `this edition defines the label K0 only at …`, `… H0 only at …` | Put `"K0"` back at `canonical` and `"H0"` at `hash`, in `context`. |
| `expected a natural at …` | Write a whole number without quotes. |
| `expected a string at …` | A name in double quotes belongs here. An expression names a pool entry, never a number. |
| `expected reserved roots at /builtin_pool` | Add `"builtin_pool": []`. |
| `expected 3 elements, found 4 at …` | The list has too many or too few entries. The two parts of a `prim` are one list: `["prim", "add", ["a", "b"]]`. |
| `unknown pool entry form at …` | A pool entry is a number, or a list that begins with `"tuple"`, `"case"` or, for a number in binary, `"natural"`. |
| `two pool references hold one natural: …`, `… hold one value: …` | Two pool entries have the same value; the place shows the second. Remove it and use the other name. |
| `admission to an unknown pool reference … at …` | The input isn't in the pool. Correct the name or add the entry. |
| `literal outside the pool at …` | The same, for a `literal`. |
| `the walk of the admitted roots reached its bound of 100000 entries at …` | The input and the literals are too large together, or what `builtin_pool` names is. Of the input and the literals an entry counts each time it is reached, so a small pool can do it too. The place is only where the count ended. |
| `the reserved roots have more than 100000 faults, …` | Cases below the entries of `builtin_pool` have a wrong choice or a number that is too large. The place is only where the count ended: look for the wrong case below it. |

## Definitions and sites

| Message | What to do |
|---|---|
| `unknown site main.lft at …` | Some expression, or `root`, names a site that isn't there. The place shown is the missing site, not where it is named: search for the name. |
| `unknown definition tims at …` | The same, for a call or `entry`. |
| `unbound local x at main.left at …` | Write the definition too: `main.x`. Other names: [the sheet](SHEET.md#names-in-local). |
| `… a unary entry with one offered handle only at …` | The definition that `entry` names takes one input, and `offered` holds one name. Put several values into one tuple and read them with `get`. |
| `argument count at …` | The call has more or fewer arguments than the definition has parameters. |
| `unknown site form at …` | The first word of the expression is unknown. Add, sub, compare and the seven operations of edition 4 go into `prim`: `["prim", "mul", ["a", "b"]]`. If the word is `length` or `get`, check the spelling of `profile` under `descriptors` in `context`. |
| `unknown pattern form at …` | A pattern begins with `"var"` or `"con"`. |
| `unknown E3 primitive at …` | You get this message, with E3 in it, under edition 4 too. If the word is `mul`, `divmod`, `shl`, `shr`, `and`, `or` or `xor`, write `a4-pair` as `profile`, under `descriptors` in `context`. If you stay with edition 3, use a loop as in [times.json](times.json). Any other word is misspelt: `prim` takes `add`, `sub`, `compare` and those seven. |
| `site main.left has two parents at …` | Two expressions use this site. Write a second one with the same content. |
| `parameter name "x" in main at …` | A site has the same name as this parameter. Rename one of them. |
| `analysis as a live primitive operand at …` | A `case_of` can't be an operand of `prim`, `length` or `get`. Put it into a definition of its own and call that. |
| `unreachable site in main at …` | No expression uses this site. Remove it or use it. |
| `definition main has either a root site or a list of rules at …` | It has none of the two, or both. Keep one. |
| `the entry must be a definition with a root, not one by rules at …` | Give the entry a `root` that calls the definition with the rules. |
| `the start has 2 pre-entry faults; …` | Several things from the next table are wrong, and the message doesn't name them. Look first for a choice that is missing or misspelt in `declarations`, then go through the next table. |

## Refused before the run

| Cause | What to do |
|---|---|
| `unadmitted-handle` | The name in `offered` isn't the one in `admissions`. |
| `missing-required-grant` | `grant` needs both `W` and `C`. |
| `missing-operation-row` | The profile has no price for this expression. `case_of` and rules need `a3b-pair` or `a4-pair`. |
| `choice-descriptor-outside-program`, `undeclared-choice`, `undeclared-analysis-choice`, `undeclared-pattern-choice` | Check the spelling of the choice. If it is your own, declare it in `declarations`, with the same number of cases everywhere. |
| `case-number-out-of-range`, `branch-number-out-of-range`, `pattern-alternative-out-of-range` | The number of the case is too large. Cases count from 0. |
| `incomplete-case-coverage` | The last part of a `case_of` is `null`, but a case has no branch. |
| `unknown-occurrence`, `structural-selection`, `visit-zero` | Only with `linked-exact`: `selection` must name a site that has a price, and count from 1. |
