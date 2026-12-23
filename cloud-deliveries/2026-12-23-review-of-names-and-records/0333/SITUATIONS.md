# My list of situations in choosing a rule

Written from EDITION.md alone, before I opened the author's table, forecast or panel. SOURCE for each: the section in brackets.

**How a head is tried (E3-b `match.heads`, E3-c)**
- S01 first rule matches at once (nothing rejected)
- S02 first rule fails, a later one matches; `rejected` in order
- S03 two rules would match; the first written one wins (order, not detail)
- S04 no rule matches: paid call kept, unmatched line, failure
- S05 a rule after an all-variable head is dead but is resolved and never tried
- S06 one rule only, matching; one rule only, failing

**Kind and tag of one pattern against one argument**
- S07 a variable takes a natural; S08 a tuple; S09 a case; S10 a bare none
- S11 constructor pattern meets a natural: non-case
- S12 constructor pattern meets a tuple (also the empty tuple): non-case
- S13 same choice, other number: different-tag, with expected and observed
- S14 other choice, same number and count: different-tag
- S15 built-in choices in heads: option, order (from compare), truth
- S16 childless pattern, payload empty tuple: matches; S17 payload natural; S18 payload nonempty tuple; S19 payload a case: non-empty-payload one deeper
- S20 variable below a constructor binds the payload, with its origin and depth; S21 also when the payload is the empty tuple
- S22 constructor under constructor: match; S23 inner non-case; S24 inner different tag; S25 depth two or more
- S26 constructor pattern meets a bare none: option.0(empty) matches, option.1 differs

**Several parameters**
- S27 first parameter fails, later ones not looked at; S28 first matches and binds, second fails: bindings discarded, none survives in the next rule
- S29 third or later parameter fails; S30 the same variable name in different heads
- S31 the same argument value in two positions; S32 bare none in one position beside a paid one

**After the choice**
- S33 body reads a variable (`bound_at_prefix`), pays again; S34 body reads none; S35 variable read twice
- S36 body is another ruled call: activation numbers, visits of the call site
- S37 body calls itself in whole-result position (jump, no mark), choice from rule 0 again; S38 self call inside an operand (depth grows)
- S39 the body's selected continuation or let makes the jump
- S40 the result of a ruled call is an operand, a field, a payload, an analysis subject, a let initializer, an argument of a call
- S41 a ruled body returns a bare none, used as an argument or a subject

**Failure**
- S42 at the root; S43 inside an operand: enclosing quote suppressed; S44 inside a let, a tuple, an argument, a subject (no subject cut); S45 through a plain call and through a ruled body
- S46 failure after a jump: latest incoming call, not the first; S47 duplicate arguments kept; S48 failure argument that is a tuple or case (accesses numbered by argument); S49 failure argument that is a bare none
- S50 failure while an analysis subject is open around a different call

**Refusal and interruption at the ruled call**
- S51 work too small: unreached, phase WorkCheck, no callee_activation; S52 with an open subject: unreached and then the cut
- S53 before-quote, S54 hold, S55 commit interruptions: no matcher line; S56 with an open subject; S57 aimed at the second visit; S58 target never reached
- S59 stop within the body after the choice; S60 exact funding (boundary)

**Observation**
- S61 linked-exact sample on the ruled call, on an event before it, after it, never reached
- S62 selection of a site inside a rule body
- S63 context: `head_coverage`, `possible_effects`, meaning_manifest, one or several ruled definitions, also unused ones

**Before entry**
- S64 each located ground: empty rules, head arity, repeated variable, undeclared pattern choice, number out of range (also deep in a dead head)
- S65 several grounds: exit 2; S66 missing-operation-row in a3a-pair for each ruled definition, also unused; S67 a choice with count zero in a pattern
- S68 undeclared choice of one name in two rules; two same variables in one head with a read in the body
- S69 B14: analysis under arithmetic behind a ruled body: live up to the first all-variable head, dead after it
- S70 document errors: a site of a rule off every path, a parameter read in a ruled body (hidden), a nullary ruled definition called, an unresolved label

**Work done**
- S71 the accesses of a try: what was read at each head, in order
- S72 the entry itself ruled? "one plain unary entry" excludes it: a refusal
