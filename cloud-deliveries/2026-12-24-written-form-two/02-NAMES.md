# The name rule of the delivery, beside mine

Read at `88662c21`. SOURCE: the tool's `place`. A part is called by its way from the nearest name that the writer gave: `body-left`, `n-is-right`. A `let` line and what follows a guard add nothing to the way; guards are counted, `body-if1`, `body-if2`; the text after `=` is `body`, a rule's is `rule-0`.

**It is my rule P**, which I had leaned to before reading ([01](01-NAMES-BEFORE.md)), with one thing better than mine: a `let` line inserted anywhere changes no other name.

## What an edit does

One edit at each place of 17 texts (shelf 01–08, 14, 15, the author's three, the four of my trial). "Gone": the old name names nothing now, so one notices. "Taken": the old name is still there and names **another** part, so nobody notices. The author counted both as one. SOURCE: [results/names.txt](results/names.txt), `checks/names2.py`.

| Edit | parts looked at | way: gone | way: taken | kind and count: gone | kind and count: taken |
|---|---:|---:|---:|---:|---:|
| a `let` line | 19,468 | **0** | **0** | 0 | 3.1 % |
| a guard | 19,468 | 0.6 % | 0.6 % | 0 | 4.0 % |
| E becomes E + 0 | 49,714 | 0.8 % | 1.1 % | 0 | 3.7 % |
| E becomes 0 + E | 49,714 | 0.8 % | 1.1 % | 0 | 4.3 % |
| a new first rule | 1,154 | **11.1 %** | **9.0 %** | 0 | 4.5 % |
| a `let` gets another name | 1,162 | 4.0 % | 0 | 1.9 % | 0 |
| a new first field in a tuple | 283 | 6.4 % | 4.2 % | 0 | 7.1 % |

Here the wrapped part itself counts as looked at. The last three rows rest on 10, 14 and 2 edits only.

I had written that after an edit P's old names mostly cease to exist. **That was wrong:** half and more of the changed ones are taken by another part. In `x + 1` the name `body-left` is `x`; in `x + 1 + 2` it is `x + 1`.

## Records, proofs, two versions, clashes

- **A record read by a person.** `main.body-if2-look-left` says where, not what. `sites` and `paid` lead back to the line, and that is what a person needs. A name can be at most 400 signs long, a limit without a derivation: a sum of 78 terms in one line passes, one of 90 is refused.
- **A proof that speaks of names.** It breaks loudly if the name is gone and silently if it is taken; then the statement is about another part. PROPOSED: whoever states something about a line of a record gives that part a name (`let`, or `small:if …`). A name given by hand never changes.
- **Two versions compared.** Compare the texts, not the documents. Where records must be compared, name the parts first.
- **Clashes.** All are refused with a line, none passes silently. The common one: `body` can't be a parameter or, outside rules, a `let`. `main(body) = body` is refused, with a sentence that explains it. In a definition by rules the made parameters `p1`, `p2` take these names from a `let`: "p1 is a parameter already", which nobody wrote.

## The smallest program where each is annoying

| Rule | Program | What annoys |
|---|---|---|
| way (theirs, my P) | `<x, 7>`, then `<0, x, 7>` | `body-0` was `x` and is now `0`; `body-1` was 7 and is now `x` |
| way, rules | `f(option.0) = 0`, `f(option.1(v)) = v`, and a new rule on top | everything below moves by one. Cure: `f(option.0) = none:0` names the rule's part |
| way, spelling | `if x = 0 then 1 else 2`, or the same as a guard | same steps and price, other names: `body` or `body-if1` |
| kind and count (my K) | `x + x`, then `1 + (x + x)` | `add` is now the new sum. And `let` lines move the names after them |
| digest of the content | `(x + 1) + (x + 1)`, change the first 1 | the changed part, all around it, and the twin's number |

## The question is larger than parts, and cheaper than feared

**Larger.** SOURCE: the tool makes other names too, and they too stand in documents or records: the labels of values (`5`, `truth.1`, `<1, 2>`), their order in the pool (constants first, then by first use), `p1`, `p2` for a definition by rules, `mine/program` for the run, `A0`, `M0`, `B0`, `P0` for the context. Whoever changes one of them gives every text another document, just as with the names of parts. The decision should name them all.

**Cheaper.** The owner's page calls a wrong rule dear, since every text would then give another document. That holds only as long as a text doesn't say which rule it was written for. PROPOSED: a line `form 2` for whatever comes after today's rule, and the promise that **a text without this line is form 1 for ever**. The tool then keeps the old rule beside the new one; an old text keeps its document, its record and its proof. Nothing has to be built today: `form` in column 1 is refused today, so no text can have it yet. The same line covers other changes of the grammar, a new meaning of `-` too. And old documents can always be written with their old names (`name:expression`).

**My lean: their rule, as it stands,** with the promise about `form`, and with all the names above in it. A wart to mend or to keep on purpose, but to settle before the rule is fixed: guards are counted from 1, rules, fields and arguments from 0.
