# The 18 places, the ten sentences, and what else is open

**Verdict (INFERENCE).** None of the 18 places leaves a number open once edition 3's page is read beside the text. 14 are settled by the text alone. Four need E3 (1, 10, 11, 17). At all 18 the evaluator took the reading of the text. I found five more places where L-f says something other than E3 and the evaluator, or keeps silent where a reader goes wrong; `text.patch` closes them. No number of L-b to L-e has to change. None of the ten proposed sentences should be taken over.

Words. *L-x* is a section of the reviewed `text/EDITION.md`. *E3-x* is a section of `compiler/m2/editions/E3/EDITION.md`. *Largest* is the member `largest_alive`. V, R and g are as in L-c. "Exit 2" means that the evaluator refuses the document and writes no record. Unless another limit is named, W = C = L = 9999. `p` is the input, 2 (two digits). Numbers of "the other reading" are derived by hand; all others were run on the patched image. The scripts are in `runs/`.

## 1. The 18 places

"Text" = settled by the text alone. "Text + E3" = settled only with edition 3's page.

| # | What was in doubt | The sentence that decides (SOURCE) | Settled | Smallest document; evaluator / other reading |
|---|---|---|---|---|
| 1 | spelling of a number | L-f: "`["natural",w,s]` with s the w binary digits of the number, the lowest first". E3-a: "Binary s has exactly w positive-length low-bit-first digits, high digit one except single zero" | Text + E3 | input `["natural",3,"010"]`: exit 2, "noncanonical high zero" / runs as 2 |
| 2 | are operands counted beside the result? | L-b: "At an event its operands and its result are held together, and the operands go only after that." L-d: "The operands of the event are then still held, and so is all that hangs on them." | Text | `add(add(p,p),p)`: V = 3 at the outer add, largest 10 / 7 |
| 3 | who holds a result on its way | L-b, row *result*: "it becomes one of the holders above, or the run ends" | Text | none: no check lies between |
| 4 | which variables count in a room | L-c: "v being the number of variables in the rule's head, read or not" | Text | `f` with two heads (x,y), bodies `x` and `(x,x,x)`: room 8, largest 12 / 7 and 11 |
| 5 | what is a jump; its room | L-b, *A jump*: "reached only through bodies of lets and through branches and elses of analyses"; "Every other call is ordinary, also one from the last place of a definition to another definition". L-c: "At a jump the new activation takes over the room of the old one." | Text | loop `g(q,s)` that forms a pair in a let and calls itself below the let: largest 17, R stays 11 / at least 21. `g` calls `h` in last place: R grows, 3, 6, 9 |
| 6 | when a visit is counted | L-f: "A site is *visited* when its children have returned" | Text, for priced sites. For analyses see 3.1 | `f(some x) = (f(x))`, stop "before-quote" at `f.r`, visit 1: 8 events paid, activation 3 / 9 events, activation 2 |
| 7 | has a jump a LiveCheck? | L-d: "An event whose growth isn't 0 is checked against L, and no other event is." L-c: a jump has g = 0 | Text | the loop of 5 with L = 20: returns / refused, 3 + 11 + 7 = 21 |
| 8 | price for mixed kinds, and for `get` outside | L-f, rows "get, tuple of j fields and natural i … or none if i ≥ j" and "add, sub, compare, get, length on other kinds" | Text | none: both rows give the same W. `get((2,1),9)`: 6 = 1+1+4. `add(9,(2,1))`: 6 = 1+4+1 |
| 9 | does a stopped event count in `largest_alive`? | L-e 5: "the largest V + R + g of a **committed** event that was checked against L" | Text | `add(p,p)`, stop at "hold": 4 / 7. Stop at "commit": 7. Entry refused, or stopped at "hold": 0 |
| 10 | keys, phases, amounts of a refusal | L-e 2 and the table of L-d for L. L-d: "refused exactly as in edition 3" for W and C. E3-e, "Use [work,construction] for all pairs …" | Text + E3 | `add(p,p)`, L = 6: `requested` [29,3], `deficits` [0,0], although the Quote says [29,null]. L-e 2 says "in full" |
| 11 | "before-quote" and "commit" | L-f, *Interruption*. E3-e: "For \"before-quote\" … no request, assignment, hold or debit"; "Interrupt before normal drops or transfer" | Text + E3 for the lines; numbers by the text | `add(p,p)`, L = 6, "before-quote": the interruption ends the run, not L |
| 12 | no rule matches | L-f: "the run ends in a failure with the definition called and the arguments, and the whole call stays paid" | Text; the line "unmatched" is E3-e's | `f(some ()) = 1`, called with a formed 4: failure, arguments [4], largest 10 |
| 13 | wrong kind though there is an else | L-f: "For any other subject the answer is none, without a price, also where there is an else." | Text | analysis of `(p)`, else 1, as a field: field `option.0(⟨⟩)` / 1 |
| 14 | values of the document inside a formed tuple | L-c: "It counts nothing as a field either, but the slot that names it is part of the tuple's cost." | Text | `(2,1)` from two literals: largest 7 / 10 |
| 15 | order of work, size, C, L; what is released | L-d, tables and "W refuses first, then C, then L" | Text | `add(p,p)`, C = 2, L = 4: refused by C, no LiveCheck. L = 6: … WorkHold, SizePass, LiveCheck, Release |
| 16 | two holders of one value | L-c: "each counted once, however many holders and slots reach it" | Text | `let k = (p) in f(k,k)`: V = 2 / 4 |
| 17 | which starts are refused | L-f: "**Refused before entry**, among others". E3-a, E3-d | Text + E3 | see 3.2 to 3.4 |
| 18 | arguments of a definition by rules | L-b, row *parameter*: "its activation has returned …", for every activation; row *argument*: "At the Commit of a call an argument becomes the parameter" | Text | `f(some x) = add(x,x)`, called with `some(add(p,p))`: V = 5 in the body, largest 18 / 3 and 16 |

No closing sentence is needed for places 2 to 9, 12 to 16 and 18. Places 1, 10, 11 and 17 have one common cause: L-f promises "that the text can be carried out alone". That is true of numbers and not of admission or the record. The new opening of L-f (3.5) says so.

**Can the text be carried out alone? (INFERENCE)** Yes, for amounts. I ran the 41 starts of 0344's evaluator on the image. 36 were accepted, and in all 36 the events, visits, V, R, g, deficits, the largest amount, the payment and the way the run ends are the same. By outcome: 25 returns, 3 refused by L, 2 by W, 2 by C, 3 interrupted, 1 without a rule. The image refused five (A, B, C, D, J), since two parents named one site or a site stood on no path. I copied the shared sites and dropped the unused ones; then these five agree too (41, 41, 81, 41 and 4 checks).

## 2. The ten proposed sentences

| # | Judgement | Why |
|---|---|---|
| 1 | right in aim, wrong as written | It replaces "Where it differs from E3, E3 holds" by "inherited from E3 except where explicitly overridden". So a slip in L-f could count as an override, which turns the order round (3.1 and 3.4 are such slips). And L-f isn't written for an "example interpreter". PROPOSED instead: 3.5 |
| 2 | right for priced sites, not enough | It leaves out that analyses are counted at their start. PROPOSED instead: 3.1 |
| 3 | wrong as a rule for every event | A call and the entry have no result at their Commit; there an argument becomes a parameter. The text is right |
| 4 | unneeded | The arguments are holders already (row *argument*). A second set of "staging holders" would be a holder outside the closed list of L-b. It would also replace the one sentence that says that the arguments are then the parameters |
| 5 | right, unneeded | L-c says it in two sentences |
| 6 | harmless, unneeded | It drops the reason for the *one* in the room |
| 7 | **wrong if read as it begins** | "Every positive-growth event has exactly one LiveCheck" is false for an event refused by W or C, and for one stopped at "before-quote". `add(p,p)` with C = 2, L = 4 has g = 3 and no LiveCheck. The condition behind it repairs this only if one reads "after" as "if". L-d is clear |
| 8 | right, unneeded | L-e 5 says "committed" |
| 9 | numbers right, unneeded | Both rows give the same price (place 8). But "tariff" and "typed" aren't defined, Loom has no types, and the row would lose the names of its operations |
| 10 | **wrong** | (a) At the Commit the arguments are parameters and no longer staged; after a jump the old bindings are gone before matching starts. (b) It says no more that the run ends in a failure, nor that the call stays paid. (c) The projection gives the arguments' contents, not names: `"arguments":[4]` |

## 3. What the 18 places missed

### 3.1 The visits of an analysis (fault in L-f, small)
SOURCE · L-f: "A site is *visited* when its children have returned, and its visits are counted from 1". E3, opening: "An analysis is reached when it starts, before its subject, and has a count of its own."
INFERENCE · The two differ when an analysis is reached again inside its own subject. `g(x) = case x of 0 → n0 | 1(y) → case g(y) of …`, input option.1(option.1(option.0(⟨⟩))): the outer inner-analysis `g.w` has visit 1 and the one within its subject visit 2. L-f's sentence gives them the other way round. This changes `visit` in the lines analysis-enter and analysis-select, no amount.
PROPOSED · "A site with a price is *visited* when its children have returned, before the checks and also when a stop comes there, and its visits are counted from 1 over the whole run. An analysis is counted too, but when it starts, before its subject."

### 3.2 An analysis as an operand of a primitive (gap in L-f)
SOURCE · E3-d, B14: "A resulting analysis gives exit 2 and no records even with zero work." L-f doesn't mention it, and it is the refusal that a reader can guess least.
INFERENCE · `add(case some(2) of 1(y) → y | else 1, p)`: exit 2, "analysis as a live primitive operand". By L-f alone the answer is 4. The same through a let. As a field of a tuple it runs. Through a call it runs. In a definition that nobody calls it runs.

### 3.3 One site, one place (gap in L-f)
SOURCE · E3-a: only "the two positions of one prim argument list may name the same child"; "A site on no such path is a document error."
INFERENCE · `(a,a)` and `get(a,a)` with one site a: exit 2. `compare(a,a)`: runs. This stopped five of the 41 starts of 0344. L-b and L-c say "one operation", which a reader may take to include `get`.

### 3.4 A case with a wrong count that nothing reaches (fault in L-f, small)
SOURCE · L-f refuses "a case whose count isn't the declared one". E3-a: "No unrooted choice ground."
INFERENCE · Pool entry `["case","option",3,0,"empty"]` that nothing names: runs, result 2. Read by a literal, or named in `builtin_pool`: report `choice-descriptor-outside-program`.
PROPOSED, for 3.2 to 3.4 · in the list "Refused before entry": "a case whose count isn't the declared one, if the input, a written literal or `builtin_pool` leads to it; a site that two places name, except the child that both positions of one add, sub or compare name, or a site that no way down leads to; an analysis that is an operand of add, sub, compare, length or get, also below bodies of lets, where E3-d (B14) looks for it;"

### 3.5 The promise of L-f
PROPOSED · "This section restates edition 3 as far as the limit needs it. For a start that E3 admits, it is meant to be enough for the result, every price, every amount alive and every refusal by W, C or L. The full conditions for a start and the other members of the record stand only in E3. Where it differs from E3, E3 holds."

### 3.6 The subject when the else is taken (the one opening in L-b)
SOURCE · L-b, row *subject*: until "the selection, once a mapped payload or the none has its holder". With an else there is neither. E3-c, "Release subject after acquisition", doesn't say it either.
INFERENCE · `case option.0((p)) of 1 → 1 | else (p)`, with the subject formed. At the last tuple the evaluator has V = 0, largest 8. If the subject stayed to the end of the else: V = 4, largest 10. So with L = 8 one reading returns and the other refuses. "The selection" speaks for the evaluator.
PROPOSED · "… has its holder. If the else is taken, neither is held, and the subject ends before the else is evaluated"

### 3.7 Tested and in order (INFERENCE, all run)
| Place | What the image does |
|---|---|
| branch taken, subject formed | the outer case ends, the payload stays: V = 2, not 4 |
| wrong kind, subject formed | the subject ends at the selection: V = 0 at the next formation |
| jump in a definition by rules | old variables and parameters end first, then matching: V = 2 and not more at the second turn, R stays 11 |
| jump that then matches no rule | the call stays paid, the failure names the new arguments |
| the entry jumps to itself | R stays 4 over three activations; the site `entry` isn't visited again |
| call by rules refused by L | line "unreached" with phase "LiveCheck". Refused by W: "WorkCheck". Inside a subject: event, then "unreached", then analysis-subject-cut with axis "live" |
| call by rules, stop at "commit" | no selection line, as E3-e says |
| `[…,[]]` as a pattern against a **formed** empty tuple | matches; so the content counts and not the name |
| formed `(2,1)` equal to nothing or something in the pool | costs 3 in each case; two formed `()` count 2 |
| formed zero while the pool has one | a value of its own: V = 1 |
| L-refusal after SizePass | order Quote, WorkCheck, WorkHold, SizePass, LiveCheck, Release; `holds_reached` = `holds_released` = [[29,0]]; for a tuple both are [] |
| L missing; all three missing | one report `missing-required-grant` |
| L missing and an unknown member; L a string; L = −1; L under a3b-pair | exit 2 |
| L missing and an observer selection with visit 0, linked-exact | two grounds, exit 2, no report. L-a says "one ground" of the grant only, so this is right |
| linked-exact, refusal by L | the projection has `selected_debit` and `available` beside `stop`, as in E3 |
| the final release | no event follows it, so no number depends on it |

### 3.8 Two nits that I left out of the patch
- L-c: "A value of the document counts nothing: an operand, a pooled literal, …" can be read as "an operand counts nothing". L-d says the contrary, so nothing is open. "the input, a pooled literal, …" would read better.
- L-b: after the Commit of a jump the old bindings end "before anything else happens". E3-e: a stop at "commit" comes "before normal drops or transfer". With both at one event the order differs, but nothing in the record shows it (run: stop at "commit" on a jump).

## 4. The patch

`text.patch` changes four lines of `text/EDITION.md`: the row *subject* in L-b, and in L-f the opening, the refusals and one sentence in *Order*. `patch -p1 --dry-run` accepts it. It changes no price, no amount and no check. The image was not rebuilt; it does already what the new words say.

NOT RUN: a build other than the reference evaluator; a storage or send failure; the author's own scripts; reading every price row against E3 for large widths.
