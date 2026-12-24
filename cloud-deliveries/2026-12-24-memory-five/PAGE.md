# E5 · A limit on what is alive at one time

**PROPOSED, all of it.** A draft in the form of an edition's page. Only two things are decided: that there is such a limit, and
that it comes with edition 5. It is written for my four leans ([OWNER.md](OWNER.md)): a last call lets its caller go, a name
keeps its value to the end of its scope, the names of waiting calls count, and a build promises room.

It is read together with E4, the page of edition 4 with the eleven patches (SHA-256
`fddf9d7dea2fd4344622e1055459ec63d9e76d45d62ea85bceec6a42b9259517`). The count comes from `PAGE.md` of
`claude/cloud-2026-12-24-memory-page` (f1b9fadc, there called A-b to A-f). What is new here: every last call lets go
(its answer 2B, which nobody had built), open calls and names are two numbers in the record, the answer stays written as in E4,
and E5-g.

**Words.** *Event*, *row*, *sized*, *paired*, *hold*, *Commit*, *width* are those of E4.

- A *cell* is the unit of construction: one binary digit, one field, one header.
- A *formed value* is what a committed event made (E4-c). Values of the start, literals, the standing zero, the empty tuple of
  a comparison and the none that an operation hands back aren't formed.
- *Last place* is the root of a definition or the body of a rule, and from there the body of a let, each branch and the else.
- A *last call* is a call in last place, **whatever definition it calls**. Every other call is a *waiting* call.
- An *open call* begins at the Commit of the entry or of a waiting call. It ends when its value is handed back, or with the run.
  A last call stays in the same open call.

Loom is written as in E4's tables; `f(x)` calls f, `o(v)` is `option.1(v)`. In the examples x is 7 unless given, a pool value.
An entry `v+c+n+g` gives the four numbers of E5-c at one check.

## E5-a · Domain

One new profile, **a5-live**: a4-pair with the changes below. All 42 rows keep price, order and result. `grant` has exactly
`W`, `C` and `L`, each a natural, 0 included. If one or more are missing, that is the one ground `missing-required-grant`. Under
the other profiles a member `L` stays a document error. All earlier profiles and their records stay as they are.

No operation gives L, or what is left of it, to the program. An answer never depends on L.

## E5-b · What is alive

A formed value is alive while it has an owner. These are the owners. A *place* is an owner of the first six rows.

| Owner | Begins | Ends |
|---|---|---|
| an operand, field, payload or argument that is ready | its part has given its value | after the Commit of its event, when the result has its owner. An argument becomes a parameter at the Commit of its call |
| the subject of an analysis | the same | at the choice, after the content has its owner |
| a parameter, also when rules have taken it apart | Commit of the entry or call | the open call ends, or a last call commits |
| a variable of a rule, also of a head that is only a variable | the match | the same |
| the name of a let | its first part has given its value | its body has given its value, or a last call commits |
| the name of a branch, also if nothing reads it | the choice | the branch has given its value, or a last call commits |
| a result on its way | Commit of its event, or the return, let or analysis that hands it on | when its next owner has it. The run's result stays to the end |
| a slot of a value that is alive | the forming | that value dies |
| an argument of a call that no rule fits | that Commit | the end of the run |

- **A name keeps its value to the end given here, whether or not anything reads it again.**
- At the Commit of a last call the arguments have moved first. Then the caller's names go, the innermost first and its
  parameters last. This is E3-c's rule for a jump, now for every last call, also one of the entry's definition.
- An else has no name and makes no place. Values that weren't formed take places too; they only have no cells.
- Two places are two owners, also of the same value. Handing on, copying and working room add none.

## E5-c · The count

The *live size* has three parts:

- **values**: the cells of all formed values alive. A number counts its width (0 counts 1), a tuple 1 and 1 for each field, a
  case 2. A value counts once however many own it. Equal contents formed twice count twice. A division by y > 0 forms three
  values, one by zero a tuple of 3 cells whose second slot owns the dividend.
- **calls**: 1 for each open call.
- **names**: 1 for each place that a *waiting* open call keeps: its names, its parameters, and what is ready in it for the
  unfinished events around the call. The arguments of that call have moved and aren't among them. The open call that is
  running has 0 here. The caller turns from running to waiting at the Commit, so it asks for its places in g.

An event asks for its *growth* g:

| Event | g |
|---|---|
| every event with construction c > 0 | c |
| the entry | 1 |
| a waiting call, also one that no rule will fit | 1 + the places that the caller keeps |
| everything else: a last call, a read, `get`, every wrong kind | 0 |

## E5-d · The check

An event with g > 0 has a **LiveCheck**; no other event has one. It passes if values + calls + names + g ≤ L. The three parts
are taken at that instant: operands and arguments are still owned.

| Row | Phases up to the check |
|---|---|
| entry, waiting call | Quote, WorkCheck, LiveCheck |
| paired (E4-b) | Quote, PairCheck, LiveCheck |
| sized (E4-b) | Quote, WorkCheck, WorkHold, SizePass, LiveCheck. The far row of `shr` has no SizePass |
| last call, every other row | as in E4, without a LiveCheck |

After a LiveCheck that passes, everything goes on as in E4: FullHold, Stage, Commit.

**Order.** Work, then construction, then room. A refusal for work or construction says nothing of room, and there is no
LiveCheck then. A stop planned before the quote comes before every check. A refusal for room comes before a stop planned at
`hold` or `commit`.

**A refused run.** The run ends there. The event pays nothing, forms nothing, opens no call and takes no number; a WorkHold is
released. What was paid before stays paid. The refusal says that this start had too little room, and nothing about the answer.

## E5-e · The record

All as in E4 and MEMBERS, with the profile's name `a5-live`, and:

1. Every LiveCheck, passed or not, is a fragment with exactly `affordable`, `calls`, `deficit`, `growth`, `limit`, `names`,
   `phase`, `values`. `deficit` is max(0, values + calls + names + g − L).
2. A refusal for room has `phase` `"LiveCheck"`, `requested` [w,c] and `deficits` [0,0]. `terminal.stop` has `axis` `"live"` and
   that phase. If there was a WorkHold, a Release of [w,0] follows the LiveCheck, and the pair stands in `holds_reached` and
   `holds_released`; else both are `[]`. A refused call to a definition by rules is followed by its `rule-selection` line with
   `unreached` and this phase. The projection has `"stop":{"axis":"live"}`.
3. All pairs stay [work, construction]. L stands in `start_context.grant` and in the LiveChecks.
4. The projection's line has `largest_alive`: the greatest values + calls + names + g of the checks that passed, also if a stop at
   `hold` followed; 0 if none passed.

The lines don't say where a let or a branch ends, so the count can be checked only with the start beside the record (as E4-e
already asks).

## E5-f · Six examples

Worked out by hand before any program counted them; 1, 4 and 6 follow examples of `memory-page`, which I had read.
(The sentence on larger x in 2 was wrong at first. The second counter found it, and it is mended.)

**1. A last call and a waiting one.** `i(y) = y`.

| `main(x)` | Checks | Greatest |
|---|---|---|
| `let t = ⟨x⟩ in i(x)` | entry 0+0+0+1, tuple 0+1+0+2. The call is a last call and has no check; t dies there | **3** |
| `let t = ⟨x⟩ in ⟨i(x)⟩` | entry 0+0+0+1, tuple 0+1+0+2, call 2+1+0+3 (itself, and main keeps x and t), tuple 2+1+0+2 | **6** |

**2. Two definitions in turn.** `ping(n) = case n compare 0 of order.1 → 0 else pong(n − 1)`; pong the same with ping.
`main(x) = ping(x)`, x = 2. Entry 0+0+0+1; compare 0+1+0+2; 2 − 1: 0+1+0+1; compare 1+1+0+2; 1 − 1: 1+1+0+1; compare 1+1+0+2.
Greatest **4**. For larger x it is bits(x − 1) + 1 + max(2, bits(x − 2)): 21 for x = 1000. If the caller waited, it would grow with x itself.

**3. A sum that waits.** `f(n) = case n compare 0 of order.1 → 0 else n + f(n − 1)`, `main(x) = f(x)`, x = 2.

| Event | values | calls | names | g | sum |
|---|---:|---:|---:|---:|---:|
| entry | 0 | 0 | 0 | 1 | 1 |
| 2 compare 0 | 0 | 1 | 0 | 2 | 3 |
| 2 − 1 | 0 | 1 | 0 | 1 | 2 |
| f(1): keeps the parameter and the operand | 1 | 1 | 0 | 3 | 5 |
| 1 compare 0 | 1 | 2 | 2 | 2 | 7 |
| 1 − 1 | 1 | 2 | 2 | 1 | 6 |
| f(0) | 2 | 2 | 2 | 3 | 9 |
| 0 compare 0 | 2 | 3 | 4 | 2 | **11** |
| 1 + 0 | 1 | 2 | 2 | 1 | 6 |
| 2 + 1 | 1 | 1 | 0 | 2 | 4 |

**4. Shared and equal.** `let t = ⟨x,x⟩ in ⟨t,t⟩`: 0+0+0+1, 0+1+0+3, 3+1+0+3, greatest **7**.
`⟨⟨x,x⟩,⟨x,x⟩⟩`: 0+0+0+1, 0+1+0+3, 3+1+0+3, 6+1+0+3, greatest **10**. The two answers are equal.

**5. A division forms three.** `(x divmod 2)[0]`: 0+0+0+1; 7 = 2·3 + 1, so the tuple has 3 cells, 3 has 2 digits, 1 has 1:
0+1+0+6, greatest **7**. The `get` asks nothing; after it 2 cells are left. By zero, with a computed dividend:
`let d = (x + 1) divmod 0 in ⟨⟩`: 0+0+0+1, 0+1+0+4, 4+1+0+3, 7+1+0+1, greatest **9**: 8 stays alive in d.

**6. A refusal.** `length(⟨x⟩)`: 0+0+0+1, 0+1+0+2, 2+1+0+1. With L = 4 it returns 1 and `largest_alive` is 4. With L = 3 the third
check fails. The fragment is

~~~json
{"affordable":false,"calls":1,"deficit":1,"growth":1,"limit":3,"names":0,"phase":"LiveCheck","values":2}
~~~

`requested` is [w,1], `deficits` [0,0], `largest_alive` 3, the balances are those before the event.

## E5-g · What a build promises

1. **A build that finishes counts exactly as this page**, whatever it stores, shares or frees.
2. **Every last call hands over.** E4 lets a compiled program choose; here it must, with one exception: the frame of the entry may stay. So
   its frames are never more than `calls` + 1.
3. **Room is asked for before the entry.** A compiled program names three numbers α, β, γ in its manifest and asks for
   α·L + β·I + γ bytes, I being the size of the start's values in cells. If it doesn't
   get them it is incomplete before the first line. Once it has written a line, it never breaks off for lack of storage or for too
   many open calls. A bound on time, and a failure of the output, stay what they are in E4-e.

3 is a claim about a build that needs its proof or its measurement ([THEOREM.md](THEOREM.md)). No build makes it today.

## E5-h · What follows (INFERENCE)

"The same run" means the same events, payments, names, requests and ending.

1. *Threshold.* Let M be `largest_alive` of a run that wasn't refused for room. Then every L ≥ M gives the same run, and every L < M is
   refused for room.
2. A refused run tells what its *next step* needs, not what the program needs.
3. *An L that always suffices.* Let P be the most places that any path of any definition can hold at once. Then
   L = C + (P + 1)·W is never the reason for a refusal: values never exceed the construction paid, and each open call was
   paid with at least 1 work and keeps at most P places.
4. The answer, if there is one, is that of a4-pair on the same start without L. So room turns an answer into no answer, and never into
   another one.
5. L is no number of bytes. The start's values, the names of the running call, working room, the record and the program aren't in it.
   E5-g.3 is the only bridge.

Not in this edition: counted loops, memo, changing sequences, handlers. Each must say what it owns before it can join this profile.
