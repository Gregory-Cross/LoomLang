# Reading of patch 1 (the evaluator) and patch 2 (the pins)

**Verdict.** Patch 1 does what L-a to L-e say in every place I read and in every run I made, with one fault: the room is computed along every path of the text, so a short program can keep the evaluator busy for days where edition 3 answers at once. The fix is small. Everything else is a nit. Patch 2 holds only pins.

INFERENCE marks what I derived or ran. SOURCE names a section of `text/EDITION.md` unless another file is named. Line numbers are those of the patched `program.ml`. "Base image" is the unpatched one.

## Findings

### 1 · FAULT · The room of a definition takes time 2 to the depth (line 4307, `room`)

INFERENCE. `at` walks the text as a tree. L-c lets both positions of one operation name the same child ("A child written in both positions of one operation counts in both"), so the text is not a tree but a graph with shared children. Each such level doubles the walk. The admission of edition 3 walks that child once (line 1636), and a branch that isn't taken costs edition 3 nothing.

Smallest case: `starts/doubled-40.json`, 44 sites. The branch taken returns a literal. The other branch, never taken, is `a0 = add(a1,a1)`, …, `a39 = add(a40,a40)`, `a40` a literal.

| Depth of doubling | a4-live, patched | a3b-pair, patched | a3b-pair, base |
|---|---|---|---|
| 16 | 0.055 s | 0.004 s | 0.004 s |
| 20 | 1.26 s | 0.004 s | 0.004 s |
| 22 | 5.3 s | 0.004 s | 0.004 s |
| 24 | 19 s | 0.003 s | 0.003 s |
| 26 | 77 s | 0.007 s | 0.009 s |
| 40 | stopped after 30 s | 0.005 s | 0.005 s |

Derived, not run: 40 levels take about 77 s · 2^14, near 15 days. It happens before the first check, so W = 0 and L = 0 don't help: both were also stopped after 30 s. (With W = 0 edition 3 ends at once.) The limits exist to bound a run, and here they can't.

The number itself is small and right. Only the way to it is long. PROPOSED fix: remember r(e) per site within one definition. r(e) depends on the site alone, so nothing else changes:

```
let measured = Hashtbl.create 16 in
let rec at occurrence = match Hashtbl.find_opt measured occurrence with
  | Some n -> n
  | None -> let n = form occurrence in Hashtbl.add measured occurrence n; n
and form occurrence = match site_node d occurrence with (* the cases as they are *)
```

INFERENCE: I built that. `doubled-40.json` ends in 0.008 s with `largest_alive` 44, which is also what the rule gives by hand: r(a0) = 41, the branch 42, the analysis 42, the room 1 + 1 + 42.

The same pattern may be in any other program that computes a room (a compiler, a checker). PROPOSED for the text: one sentence in L-c, "r(e) is a number per site and is computed once per site".

### 2 · NIT · The same function doubles the cost of a long definition and uses more of the host's stack

INFERENCE. `site_node` looks a site up in a list, so one more walk is one more quadratic pass. Dead branch of 12,000 nested tuples of one field: 2.7 s against 1.5 s. 12,000 nested lets: 10.9 s against 5.5 s. 24,000 nested lets: more than 40 s against 22 s. Edition 3 is already quadratic here.

`at` is an ordinary recursion of the host. 6,000 nested tuples of one field, with the host's stack cut to 384 KB: a4-live ends with exit 5, a3b-pair returns. With 512 KB both return, with 192 KB both fail. For two-field tuples and for lets both fail at the same size. So under the usual 8 MB only a chain of very roughly 130,000 one-field tuples could show it (derived by proportion, NOT RUN).

### 3 · NIT · The comparison with L is outside the repository's marked comparisons

INFERENCE. The checks of W and C carry `(* guard Natural … *)` marks, from which the probe build traces and mutates them. `Nat.compare amount limit <= 0` in `live_check` carries none, and patch 2 adds no row. So the project's own planted-fault runs can't touch the new limit. The probe line `account-grant` also shows W and C but not L, and the presence of L is tested without the probe's `grant-presence` read. PROPOSED: mark the comparison, add L to the line.

### 4 · NIT · One wrong sentence in PROGRAM-INPUT.md

"An event that forms a value or opens an activation has the fragment `LiveCheck`". A jump opens an activation (L-b: "the parameters of the new activation") and has none (L-c, growth 0). PROPOSED: "An event that forms a value, the entry, and a call that isn't a jump have …". The page also says `the text of the limit on live memory` without a path.

### 5 · IDEA · A jump without arguments would crash, if such calls were ever admitted

INFERENCE. The jump looks for the lowest argument holder with `position (List.length completed - 1)`. With no argument that is `position (-1)`, an internal error. It can't happen today: every call without arguments is refused before entry under both profiles ("nullary call … is outside the priced trial", three programs run). L-f doesn't list that refusal. Whoever lifts it must handle this line. PROPOSED: add it to "Refused before entry, among others" in L-f.

## Hunk by hunk

"Others" says whether a profile other than a4-live can notice the hunk.

| Hunk (line) | What it does | Sentence it carries out | Right? | Others |
|---|---|---|---|---|
| `live`, `e3_rules`, `e3` (287) | names the profile and puts it in both older groups | L-a "Read it as a3b-pair" | yes | no: for each older name both functions give what they gave |
| `rows` (391) | same rows as a3b-pair | L-a "All 25 rows keep their price" | yes | no |
| `only [...] grant` (1000) | L is a member only under a4-live | L-a 1 | yes. -1, 1.5, "5", true, null, [] are document errors; 0 and 10^40 are taken | no: L under a3a, a3b, b11 and an unknown profile gives the same error bytes as the base image |
| `configuration` (2413) | a missing L is the same one ground | L-a 1 "counted once" | yes: L missing, all missing. A foreign member with all missing is a document error | no |
| `e3_rules` at 2883, 4258, 4530, 4741, 5050 | five old tests `= "a3b-pair"`: no missing-row report, analysis counters, manifest, producer cell, holder looked up before the quote | L-a "Read it as a3b-pair" | yes, each is needed | no |
| `whole` in `env` (3797) | carries where a whole-result position returns to | L-b, a jump | yes | always `None` |
| `cost`, `alive` (4090, 4137, 4225) | V: add at the Commit of a formation, subtract when a body has let go of its last field | L-c, values | yes. `retain` copies the record with its cost. A value still held by another is not subtracted. Nothing is checked while a release is under way, and `live_check` refuses to work if one were | computed for a3a and a3b too, never read there; one more addition per formation |
| `prepare_owners paid cost` (4736) | passes the construction of the event | L-c "costs what its row asks" | yes: `Make` is staged only by formations, wrong kinds stage `Acquire` | no change |
| `limited`, `limit`, `rooms`, `opens`, … (4298) | state of the limit | L-c, L-d | yes. L is read only if limited, after admission | constants |
| `room` (4307) | the table of L-c | L-c, rooms | right numbers, form by form; **finding 1**, finding 2 | never called |
| `interned` (4355) and its four uses | no member `interned` | L-a 2 | yes | the lists were split without changing the order; bytes equal |
| `largest`, `pending_amount` (4764) | largest amount of a committed, checked event | L-e 5 | yes. A passed check followed by a stop at hold isn't counted, one followed by a stop at commit is | stays 0, unread |
| `live_check` (4778) | V + R + g ≤ L, the fragment | L-d, L-e 1 | yes | returns `true, []` |
| `event_with_check` (4794, 4888, 4900) | takes and clears `opens`; check after W and C, before the hold | L-d, table and "Interruption" | yes. `opens` is set only just before the event it is for and cleared by the next event, so nothing is left over | `[check]` and `quoted :: check` give the old list `[quoted; check]` |
| `quoted :: check` at 4917, 4931, 4949, 4961 | the same list in the stop and Commit records | L-e 1 | yes | equal bytes |
| `finish_binary` (5174) | check after PairCheck for compare | L-d, second row of the table | yes; wrong kinds have construction 0 and so no check | no |
| `formation` (5246), `found` (5607), length (5816), tuple and case (6757) | a new name for each formation, also 0, the empty tuple, none | L-a 2 | yes | old path kept |
| `arithmetic_wrong_kind_field` (5379) | the profile joins the list | L-a | yes | no |
| `run_arithmetic` (5569) | check after SizePass, then Release of [w,0] | L-d third row, L-e 2 | yes: requested [w,c], deficits [0,0], both hold lists [[w,0]] | no |
| `eval`, `let whole = …` (5877) | a child loses the whole-result position; the body of a let, a branch, an else and a call's own `invoke` get it back | L-b, a jump | yes: subject, initializer, arguments, fields and operands never have it | `whole` is `None`, `env` is the same object |
| `invoke`, `jump`, `opened` (6320) | a jump opens no room | L-b, L-c | yes | `None`, 0 |
| phase of the unreached rule line (6434) | "LiveCheck" if L refused | L-e 3 | yes: axis "live" can only be this limit | other axes keep "WorkCheck" |
| after the call's Commit (6449) | adds the room; at a jump drops the old bindings under the moved arguments | L-b "the innermost first and then the parameters from the last to the first" | yes, see below | adds 0 |
| `return` (6462, 6516) | gives the room back; the new activation of a jump returns where the first would have | L-b "The result of the new one is the result of the first of the chain" | yes | subtracts 0 |
| two `eval` calls with `whole` (6526, 6685) | root and rule body are whole-result positions | L-b | yes | `None` |
| entry (6796, 6819) | room of the entry; `finished` was the old inner function, now named | L-c, growth of top.entry | yes; also an entry that calls itself | same code |
| `largest_alive` (6968) | one member more, both observers | L-e 5 | yes, seen for both observers | list split, same order |

**The jump inside a pending operand.** The search stops at the first holder that isn't a binding of the old activation. In a whole-result position no operand of the old activation can lie between its bindings, and the caller's operands and bindings have another activation number or none. So exactly the old bindings go. INFERENCE: in `starts/jump-in-operand.json` the caller holds a formed tuple of cost 2 while its second field is a loop of four activations. After each jump V at the next formation is 2 plus the new argument (4, 3, 3), and it is 3 when the caller goes on: its own tuple and the result.

**A long loop.** 8,194 jumps: 15.6 s against 14.4 s under a3b-pair. It returns with L = 36, its largest amount, and is refused with L = 35.

**Integers of the host.** r(e) grows by at most the number of children per level, so a room is below the square of the document's length, and R is that times the open activations. No overflow is possible before the memory is gone. The amount itself is a natural of any size.

**Places that name profiles and were not changed.** In the OCaml sources only `program.ml` names a3b-pair; the driver and `admission.ml` don't. All remaining lists of profiles in `program.ml` name older ones and are right as they are. In `reference/ocaml` no Python file names a3b-pair. The compiler's tools and the playground name it often; they don't know a4-live. The patch doesn't claim they do.

**What the text demands and isn't done.** I found nothing.

## Patch 2

INFERENCE. It touches four files: the start and end numbers and the bound digest in `program-sites.json` and `guard-sites.json`, sizes and digests in `reference/ocaml/run.py` (five lines), and the digest of `run.py` in `compiler/m2/development/stream_reference.py`. No other key, name or row changes, and none is added or removed. I applied both patches to a copy: all 1,529 program sites cut out the same text before and after, the regular sources staged by `run.py` have the pinned digests, and the regular and the probe build compile. The probe image prints the same standard output as the regular one on 9 starts.

## Other runs

- The start files of the repository that hold whole documents, both observers, base image against patched image: 704 runs of the profiles a3a, a3b, b2, b3, b4, b8 and b13, no byte differs. 86 of them were b13 documents that both refused for their key. With the right key: 86 runs, no byte differs. There are no start files for a1, a2 and b11: read, NOT RUN.
- One program with all formations and wrong kinds. Every L from 0 to one above its largest amount, every event, each of the three stops: 2,001 runs. The projection and `largest_alive` are what L-d and L-e say in all of them. A refusal beats hold and commit, before-quote beats the refusal.
- W or C short together with L: W wins, then C, and no LiveCheck is written.

## The 24 faults

`faults.py`. All compile. Each changes the output of at least 2 of 138 starts of mine; the field `shows` says which kind of program shows it. `l-under-a3b` needs a start under a3b-pair with an L, `one-observer` the observer linked-exact, `hold-stop-wins` a stop at the very event that L refuses. A comparison that only runs a4-live with the ordinary observer can't see the first two.

NOT RUN: a1, a2 and b11 programs; the 8 MB stack case; the author's checks; the full 40 levels of finding 1.
