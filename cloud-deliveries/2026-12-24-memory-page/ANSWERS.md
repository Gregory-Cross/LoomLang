# The questions: what changes, what is open, what is missing

SOURCE unless marked: numbers from `tools/answers.py`, `tools/names.py`, `tools/calls.py` (`results/answers.txt`, `names.txt`). D = `docs/design/DESIGN.md`, X = `docs/design/DECISIONS.md` on main, with the line.

## What programs see

Largest A+g. An answer that asks for more refuses more runs at the same L. W, C, results and formed names stay the same under every answer.

| Program | page (1A 2A) | 1B text | 1C calls | 2B replaces | 2C last read |
|---|---:|---:|---:|---:|---:|
| `let t=⟨x⟩ in i(x)` | 6 | 9 | 4 | 3 | 3 |
| `let t=⟨x⟩ in ⟨i(x)⟩` | 6 | 9 | 5 | 6 | 3 |
| `⟨g(x),g(x)⟩`, `g(y)=y+1`, x = 3 | 10 | 14 | 10 | 10 | 10 |
| prime proof (shelf 08, input 1) | 113 | 182 | 39 | 113 | 45 |
| shortest walk (09, input 1) | 77 | 122 | 18 | 44 | 31 |
| two definitions in turn: 100, 200, 400 turns | 879, 1,951, 4,295 | 1,084, 2,356, 5,100 | 678, 1,550, 3,494 | **15, 17, 19** | 105, 205, 405 |

2B never asked for more than 2A in 2,991 drawn programs that finish, and for less in 784.

## Which sentences change

| Answer | Sentences of the mended PAGE.md |
|---|---|
| **1B**, the most that the text could hold | A-c "Open calls" with its examples: "An open call counts 1 + its parameters + the most places on any path of its text, from its Commit to its return." In the table of g the entry and a call ask for the size of the definition *called*. INFERENCE under it: what the running call holds now shows. A-f.4 needs another reason, A-f.6 loses "the names of the running call". Nearly every number changes, from the entry on |
| **1C**, calls only | "An open call counts 1." g of a call is 1. The places of A-b stay, since they decide what is alive. Numbers change only where a call waits |
| **2B**, a call in last place replaces its caller | *Words*: "A jump is a call in last place" without "of the same definition". The two sentences on calls of another definition and on E4-a go. The last INFERENCE under "Open calls" goes. The examples that end in such a call change: `let a = x in let b = x in i(x)`: 1; `g(x)` by a rule: 1, and a new example for the variable of a rule is needed; `case x of o(v) → i(v) else 0`: 1. `k(⟨x⟩)`, `k(y) = ⟨⟩`: 1, 1+2, 3+1; the call that no rule fits: 1, 1+2; `go(x,x)`: 1, 1+2, 3+2. The rest stay |
| **2C**, to the last read | A-b: the ends of the parameter, the variable and both binders become "when no read of it can follow on any path of the text from here". "Whether or not it is read again" goes. A definition of *can follow* is needed, with branches. The SOURCE sentence under the table no longer holds, and the origin of a rule's variable needs an owner of its own |
| **3B**, in full | A-e.6 goes. A-f.6 gains: "the answer can be larger than any function of L". No number of a check changes |

2B is the shortest page of all: one definition loses a condition.

## Is each question open?

| Question | Finding |
|---|---|
| 1, what a call costs | **Open.** D 2007 marks the size of a frame `[open]` and *proposes* 1B with another measure. The page departs from that proposal. D 2836 has "with values and stack frames" under a `[decided]` tag, but the owner's record in X 923 decides the time only |
| 2, how long a name lasts | **Open.** D 2007 proposes the ends of the page. X 909 and D 1499 give the *stack* promise to self calls alone; D 1499 says that it says nothing of the heap. So they don't decide 2B, but they lean to 2A. 2B is no contradiction to E4-a, where a build chooses its hand-overs: the count is logical. It would be the first edition in which the reference must let go there |
| 3, the printed answer | **Decided for edition 3** (E3-e, "Size of the answer"), open for a new profile. The owner should hear that A departs from a decision |
| 4, when older images are rebuilt | **Falls away.** The line in question (keep only the last payment) is in patch `06-1-ledger` of `claude/cloud-2026-12-23-three-installs`, on which the series of edition 4 is built. The owner's yes to those installs answers it. DOT-0563's wording is wrong besides: the repair changes the memory of the evaluator, no charge |

## Missing questions

- **What does a hand-over in last place cost?** That was the missing one. Edition 4 lets such calls run without a deeper stack, but by the page a program of two definitions in turn is refused by any L after enough turns. Neither the draft nor the mended package says so. The draft's own B still charged 1 for each turn (405 at 400). Now part of question 2.
- **Working room before a size is known.** No question for the owner. D 1907 `[decided]`: a primitive prepays a bound on its result *and whatever it needs meanwhile*, and D 1911 and E4-b put that into work. INFERENCE from table E4-b: beside fields of a few digits it is at most a+b for a product, about a for a division, and nothing that grows with the operands elsewhere. The operands are alive or of the start, so a build can bound it. One sentence in A-d.
- **Input.** D 2007 proposes that the start doesn't count. INFERENCE: counting it would add one constant to every request, since the start has an owner to the end. So it is a matter of telling, not of rules, and stands in OWNER.md as something the limit doesn't promise.
- **Output.** That is question 3. The record itself is "the first wall" (D 2009): 200 waiting calls make a record of 64 MB at A+g = 2,151. L doesn't touch it.
- **Is L required?** D 667 `[decided]` for the two allowances: no implicit unlimited grant. The page extends this to L. Fine.
- **When?** The page wrote DECIDED for "the edition after the seven operations". The public register has "after edition 3" and leaves the rest open (X 923). The mended page says so. A row is needed.
