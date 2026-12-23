# A limit on live memory

**PROPOSED · Draft for review. No part of it is adopted.** This text adds a third grant, **L**, to edition 3. A *formation* is a committed event that forms one or more values. A *formed value* is a value that a formation made. A value is *held* while one of the holders of table L-b has it. It is *alive* while it is held, or stands as a field or payload in a value that is alive. An *activation* is one invocation of a definition. It is *open* from the Commit that starts it until it returns or jumps. A *place* can hold one reference. The *room* of a definition is one for the activation itself, plus the places that its parameters, bindings and waiting operands can need, read off the text (L-c). The *amount alive* is the sum of the costs of the formed values that are alive and of the rooms of the open activations. *Growth* is what an event adds to it at its Commit. L bounds the amount alive. It isn't used up: what is let go can be used again.

Everything is counted in the unit of construction: one binary digit of a number, one header or one slot.

## L-a · Domain and document

DECIDED (SOURCE: the task's statement of the owner's decisions) · A limit on live memory is defined now and added in the edition after edition 3. The binary digit stays the unit of price. The name of a value that is dead is forgotten. Edition 3 doesn't change.

PROPOSED · One new profile, **a4-live**. Read it as a3b-pair in E3-a to E3-e (`compiler/m2/editions/E3/EDITION.md`) with exactly these changes:

1. The grant has three members W, C and L, each a natural. Zero is present. If one or more are absent, that is one ground `missing-required-grant`, counted once, with the locus and members that E3-d gives it. Any other member of the grant is a document error, also where a grant is absent, since the document is validated first. Under every older profile L stays a document error.
2. Names. The k-th value formed in the run has the name `["formed",k]`, whether or not an equal value exists or existed, and also for zero, the empty tuple and none. If one event forms several values, the parts come before the value that has them, and parts of one value in the order of its slots. An event that doesn't commit uses no number. So one name is one formed value. This changes E3-c, where equal contents share one name. The member `interned` doesn't exist for any row. Values of the document keep their names.
3. What is held, and how long: L-b.
4. The amount alive and the growth: L-c.
5. The check, its place and its refusal: L-d.
6. The record: L-e.

All 25 rows keep their price, and W and C mean what they mean in edition 3.

## L-b · What is held

PROPOSED · These are all holders. Each has one value.

| Holder | From | Until |
|---|---|---|
| operand, field, payload or argument of a priced site | its child has returned | just after the Commit of that site's event, once the result has its holder. At the Commit of a call an argument becomes the parameter |
| subject of an analysis | the subject has returned | the selection, once a mapped payload or the none has its holder. If the else is taken, neither is held, and the subject ends before the else is evaluated |
| parameter | the Commit of the call, or of the entry. In a definition by rules it has no readable name, and matching looks at it | its activation has returned and the result has its holder, or the activation jumps |
| binder of a let | its initializer has returned | the body of the let has returned and the result has its holder, or the activation jumps |
| binder of a branch | the selection | the branch has returned and the result has its holder, or the activation jumps |
| variable of a rule | the rule is selected. A rule that doesn't match holds nothing | the rule's body has returned and the result has its holder, or the activation jumps |
| result | the event's Commit, or the return of a let, branch or call | it becomes one of the holders above, or the run ends |

A *binding* is a parameter, a binder of a let or a branch, or a variable of a rule. A read makes another holder of the same value.

PROPOSED · **How long a binding is held.** Until it can't be read again in its activation, and at the latest until the place that the table names. A site *reads* a binding if a local of it stands at the site or below; the sites of a called definition aren't below. What can still be read *after* a site is a set of bindings, given by the text:

| Site | Can still be read after it |
|---|---|
| root of a definition, or of a rule's body | nothing |
| a child of a call, tuple, case, add, sub, compare, length or get | what can be read after that operation, and what its later children read |
| initializer of a let | what can be read after the let, and what the body reads |
| subject of an analysis | what can be read after the analysis, and what any branch or the else reads, whichever the run will take |
| body of a let, branch, else | what can be read after the let or the analysis |

If both positions of one operation name the same child, it is run twice, and the first time it is itself the later child. So nothing that was bound outside it ends in its first run.

A binding ends at the first of these moments:
1. When it begins, if the root, body or branch that is its scope doesn't read it. For a parameter that is just after the Commit of the call or entry.
2. Just after the Commit of a read of it, once the result has its holder, if it can't be read after that site.
3. At the selection of an analysis, once the payload or the none has its holder, if neither the chosen branch or else reads it nor can it be read after the analysis. If the subject is no case of the choice, nothing is chosen, and only what can be read after the analysis counts.
4. For the parameters of a definition by rules: when a rule is selected and its variables have their holders.

So before the event of a call in whole-result position all bindings of its activation have ended. A value doesn't end with a binding if an operand, a result or another value still has it.

PROPOSED · At an event its operands and its result are held together, and the operands go only after that. If an event forms several values, each of them is its result or stands in its result. The parts have no holder of their own. At the check they don't exist yet: their cost is in the growth, not in V.

SOURCE · E3-b: "Retain results before releasing operands." E3-c: "Release subject after acquisition"; at a jump "Stage all arguments, release nested binders then parameters in reverse". The table says for each binding what these sentences need.

PROPOSED · **A jump** is a call that names the definition in which it is written and stands in whole-result position: at the root, or the root of a rule's body, or below it reached only through bodies of lets and through branches and elses of analyses. A site has only one way down to it, except the child that both positions of one operation name, and that child is an operand. So the text alone decides which calls are jumps. Every other call is ordinary, also one from the last place of a definition to another definition. When the jump has committed and the run goes on, before anything else happens all bindings of the old activation end that haven't ended yet, the innermost first and then the parameters from the last to the first. A stop at "commit" comes before that. The arguments are then the parameters of the new activation. If the definition has rules, matching starts after that. The jump doesn't return to the old activation. The result of the new one is the result of the first of the chain.

## L-c · The amount alive

PROPOSED · **Cost.** A formed value costs what its row asks in construction: a number of width n costs n, a tuple of j fields 1+j, a case 2. If an event forms several values, each has its own cost and their sum is the construction of the event. No row of a3b-pair does that.

**Values.** V is the sum of the costs of all formed values that are alive, each counted once, however many holders and slots reach it. Two formed values with equal content count twice. A value of the document counts nothing: the input, a pooled literal, the empty tuple inside an answer of Compare, the none of a wrong kind or of an analysis. It counts nothing as a field either, but the slot that names it is part of the tuple's cost.

**Rooms.** Let D be a definition with k parameters. For a site e let r(e) be

| Form of e | r(e) |
|---|---|
| local, literal | 1 |
| let with initializer i and body b | max(r(i), 1 + r(b)) |
| analysis with subject s, branches bodies b₁…bₙ and else body d | the largest of r(s), 1 + r(bᵢ) for every branch, and r(d) if there is an else |
| any other form with children e₁…eₙ in written order (call, tuple, case, add, sub, compare, length, get) | the largest of 1 and (i − 1) + r(eᵢ) for i = 1…n |

Then room(D) = 1 + k + r(root), and for a definition by rules room(D) = 1 + k + the largest of v + r(body) over its rules, v being the number of variables in the rule's head, read or not. A variable written twice in a head is refused before entry. With no rules this maximum is 0. All branches and rules count, also those that no run takes. A child written in both positions of one operation counts in both. The room depends on the text of D alone. Its *one* also stands for the second reference that a single step needs for a moment, as when an event has its result and still its operands.

R is the sum of the rooms of all open activations. At a jump the new activation takes over the room of the old one.

**The amount alive** is A = V + R. Before the entry it is 0.

**Growth** g of an event at its Commit:

| Event | g |
|---|---|
| every event whose construction c isn't 0. In a3b-pair: add.natural, sub.natural, both compare rows for two naturals, length.tuple, tuple.form, case.form | c, the sum of the costs of all values that it forms |
| top.entry | the room of the entry |
| call.ordinary that isn't a jump | the room of the definition called |
| a jump, local.read, literal.read, get with every row, every wrong-kind row | 0 |

Nothing that happens between two events makes A larger.

## L-d · The check

PROPOSED · An event whose growth isn't 0 is checked against L, and no other event is. The check comes last, after W and C were found sufficient, and before the full hold. Let V and R be the sums at the quote. The operands of the event are then still held, and so is all that hangs on them. The event passes if V + R + g ≤ L. Else it is refused.

| Event | Phases if it commits | Refused by L after |
|---|---|---|
| entry, ordinary call | Quote, WorkCheck, LiveCheck, FullHold, Stage, Commit | LiveCheck |
| tuple, case, compare of two naturals, length of a tuple | Quote, PairCheck, LiveCheck, FullHold, Stage, Commit | LiveCheck |
| add, sub of two naturals | Quote, WorkCheck, WorkHold, SizePass, LiveCheck, FullHold, Stage, Commit | LiveCheck, Release of [w,0] |

**Order of the three limits.** W refuses first, then C, then L. An event that is short in W or C is refused exactly as in edition 3, writes no LiveCheck and says nothing about L.

**A refusal by L** pays nothing, forms nothing and opens no activation. It ends the run like a refusal by W or C. The holders are then released in the usual order.

**Interruption.** "before-quote" comes before every check. "hold" is after the full hold, so after a passed LiveCheck. So where both could happen, a refusal by L wins over the stops at "hold" and "commit", and a stop at "before-quote" wins over the refusal.

PROPOSED · What a build may do. A build may let go of storage earlier than L-b says, or share storage of equal values. That changes neither A nor any check.

## L-e · The record

PROPOSED · In the order of keys that E3-d fixes:

1. Every LiveCheck is a fragment `{"affordable":…,"deficit":max(0,V+R+g−L),"growth":g,"limit":L,"phase":"LiveCheck","rooms":R,"values":V}` at its place among the fragments of L-d. An event with growth 0 has none.
2. A refusal by L has `phase` "LiveCheck", `requested` [w,c] in full and `deficits` [0,0]. Its `terminal.stop` has `axis` "live", `phase` "LiveCheck" and the other members of a refusal. `holds_reached` and `holds_released` are [[w,0]] for add and sub, else [].
3. A call to a definition by rules that is refused by L is followed by its rule-selection line "unreached", whose `phase` is "LiveCheck".
4. The projection of such a run has `{"stop":{"axis":"live"}}`.
5. The public-projection line has one member more, `largest_alive`, beside `private_projection_accesses`, for both observers. It is the largest V + R + g of a committed event that was checked against L, and 0 if there is none. That is the largest amount alive at any instant of the run. An event refused by L or stopped at "hold" isn't in it, so a run stopped at "hold" can need a larger L than this number.
6. `start_context.grant` has all three grants. Every pair stays a pair of work and construction: L is a height and not a balance, so nothing is debited from it.

INFERENCE · A stranger checks V and R from the document and the record, taken as a pair: the record names its program by a label only. Each Commit gives its operands and its result by name, the lines between the events give bindings, selections and matched rules, and a jump and a room are read off the text.

## L-f · The rest of a run in brief

This section restates edition 3 as far as the limit needs it. For a start that E3 admits, it is meant to be enough for the result, every price, every amount alive and every refusal by W, C or L. The full conditions for a start and the other members of the record stand only in E3. Where it differs from E3, E3 holds.

**Values.** A natural; a tuple of values; a case `name.j(payload)` of a choice, which is a name with a count, 0 ≤ j < count. The choices option (2), order (3) and truth (2) are always there. *none* is option.0(empty tuple).

**Document.** One JSON object. `pool` maps labels to a numeral, `["natural",w,s]` with s the w binary digits of the number, the lowest first, `["tuple",[labels…]]` or `["case",name,count,j,label]`. `declarations` is a list of [name,count]. `admissions` maps handles to labels, `offered` has one handle: the input. `grant` is an object as in L-a. Its members are numerals and not strings. `program` has `entry` and `definitions`, an object from name to definition. Each definition has `parameters`, a list of names, `sites`, an object from name to form, and either `root` or `rules`, a list of `{"patterns":[…],"body":site}`. The entry has one parameter and a root. `selection` names an event for the observer; it changes nothing in the run. `context.schedule` is "no-external-interruption" or `{"selection":[definition,occurrence,visit],"after":a,"cause":c}`.

**Forms.** `["local",binder]`, `["literal",label]`, `["let",init,body]`, `["call",definition,[args…]]`, `["tuple",[fields…]]`, `["case",name,j,payload]`, `["case_of",subject,name,[[j,body]…],elseOrNull]`, `["prim",op,[left,right]]` with op add, sub or compare, `["length",t]`, `["get",t,i]`. Children are names of sites. In definition d the binder of parameter p is `d.p`, that of the let at site l is `d.l`, that of the n-th written branch, from 0, of the analysis at site s is `d.s.bn`, and that of variable x in rule n, from 0, is `d.rn.x`. In a definition by rules the parameters have no readable name.

**Refused before entry**, among others: a site named `entry`; a name that two binders in scope share; a variable twice in one head; an analysis without else that lacks a number of its choice; a case whose count isn't the declared one, if the input, a written literal or `builtin_pool` leads to it; a site that two places name, except the child that both positions of one add, sub or compare name, or a site that no way down leads to; an analysis that is an operand of add, sub, compare, length or get, also below bodies of lets, where E3-d (B14) looks for it; a call without arguments; a scheduled stop at a let or an analysis.

**Order.** Children are evaluated in written order, each time anew. Then the site has its event. A site with a price is *visited* when its children have returned, before the checks and also when a stop comes there, and its visits are counted from 1 over the whole run. An analysis is counted too, but when it starts, before its subject. The entry has the site `entry` of the entry definition and is the first event. A let evaluates the initializer, binds, and evaluates the body. An analysis evaluates its subject. If that is a case of its choice (same name and count) and its number has a branch, the branch's binder gets the payload and the branch is evaluated. If the number has none, the else is evaluated. For any other subject the answer is none, without a price, also where there is an else. A call evaluates its arguments, pays, and evaluates the body. For a definition by rules the rules are tried in order. Pattern `["var",x]` matches everything. `["con",name,j,[]]` matches the case with this choice, count and number whose payload is the empty tuple, `["con",name,j,[q]]` that case if q matches its payload. If no rule matches, the run ends in a failure with the definition called and the arguments, and the whole call stays paid.

**Prices.** bits(x) is the binary length, bits(0) = 1. a and b are the widths of the operands, m the larger one, p = bits(2(a+b+2)). h(v) is the width of a natural and 1 for a tuple or a case.

| Event | W | C | Result |
|---|---|---|---|
| entry, local, literal, call | 1 | 0 | |
| tuple of j fields | 1 + j + sum of h of the fields | 1 + j | the tuple |
| case | h(payload) + 2 | 2 | the case |
| add of two naturals | a+b+(m+1)+4p+2(m+1) | bits(x+y) | x+y |
| sub of two naturals | a+b+a+4p+2(m+1) | bits of the result | x−y, or 0 if x < y |
| compare of two naturals | a+b+3+4p+1, and 2m more if a = b | 2 | order.0, order.1, order.2 of the empty tuple for less, equal, greater |
| length of a tuple of j fields | 1 + bits(j) | bits(j) | j |
| get, tuple of j fields and natural i | 1 + 1 + bits(i) | 0 | field i, counted from 0, or none if i ≥ j |
| add, sub, compare, get, length on other kinds | 1 + sum of h of the operands | 0 | none |

W is checked first, then C, then L as in L-d. The first that doesn't suffice refuses, nothing is paid, and the run ends. A paid event reduces W and C by its price.

**Interruption.** At the scheduled visit of the scheduled site the run ends: "before-quote" before the checks, unpaid; "hold" after all checks, unpaid; "commit" after the payment. A visit that never comes stops nothing.
