# E3 · Cases, comparison, analysis and rules (draft for review)
Two profile names: a3a-pair has 22 rows; a3b-pair has 25, adding analysis and rule selection plus unmatched failure.
Bind the exact E3 descriptor independently; no missing, extra or changed rows or prerequisites.
Values: naturals; ordered tuples (possibly empty); a case with resolved choice, ordinal and one payload.
Natural zero has one bit; pooled binary digits are low-bit-first, with high bit one except zero.
Built-in choices: option/2, order/3, truth/2; resolve other declared choices by name in UTF-8 byte order; ordinals from zero.
Reserve empty tuple and option.0(empty); reuse equal rooted constants; never treat an arbitrary unrooted compound as a root.
Use pool labels for seeded values; catalogue zero is canonical natural-zero.
The k-th committed formation miss is value k (["formed",k]), from 1; hits and seeded catalogue zero do not advance the counter.
A tuple's equal keys use ordered child identities; a case key uses resolved tag and payload identity; natural keys use exact digits.
One start: a plain unary entry, one offered/admitted handle, a serial-root context, grant object with W and C naturals for admission (missing either gives a ground), one selection triple.
Definitions have parameters, sites, and either root or ordered rules; child names are local occurrence IDs. Rules have ordered patterns and body.
All written sites must be on a root/rule-body path, even when untaken; resolve scopes, declarations and call arity before entry.
Both profiles: ["local",binder], ["literal",label], ["let",init,body], ["call",definition,[args…]].
Both profiles: ["tuple",[fields…]], ["case",name,j,payload], ["prim",op,[left,right]] for add, sub, compare.
Both profiles: ["length",t], ["get",t,i]; a3b only: ["case_of",subject,name,[[j,body]…],elseOrNull] and ordered rules.
Bind d.p for parameter; d.l for let; d.s.b0 for first written branch; f.r0.x for rule 0 variable x.
No nullary call; only the two positions of one primitive may share a child site, evaluated anew per position. Tuple aliases require distinct written sites.
## Quotes: W / C
bits(x) = binary length, including bits(0)=1; a,b operand bit widths, m=max(a,b), p=bits(2(a+b+2)).
h(v)=width for a natural, 1 for any tuple or case; j=number of tuple positions, s=sum h over positions with repetitions.
Entry: 1/0, bind input once; no second entry for a call.
Literal read: 1/0, pooled reference; local read: 1/0, resolved binding; every reached read pays.
Call: 1/0 after all k≥1 arguments returned; includes callee entry, no second entry charge.
Tuple: (s+j+1)/(j+1); header + j slots, even on a hit. Empty tuple 1/1.
Case: (h(payload)+2)/2; tag + one slot, even on a hit.
Add naturals x,y: (a+b+(m+1)+4p+2(m+1))/bits(x+y). Result x+y.
Sub naturals x,y: (a+b+a+4p+2(m+1))/bits(max(x−y,0)). Result truncated difference.
Compare naturals of unequal widths: (a+b+3+4p+1)/2; equal widths add 2m to W; result order.0/.1/.2 for less/equal/greater over empty.
Add, sub or compare with ≥1 non-natural: (h(x)+h(y)+1)/0, return admitted none.
Length tuple: (1+bits(j))/bits(j); count all positions, even aliases, form natural j.
Length wrong kind (natural/case): (h(t)+1)/0, return none.
Get inside (tuple and natural i<j): (2+bits(i))/0; return zero-based field i.
Get outside (tuple and natural i≥j) or wrong kind: (h(t)+h(i)+1)/0; none, no field read; wrong kind does not test position.
## Evaluation order and endings
Obtain children left to right; a child stop suppresses later children and enclosing quote.
Let is structural: initializer once, bind in same activation, body, discharge and forward; a body read pays separately.
Tuple fields/case payloads retain the operand reference, origin and contribution once received; stopped child contributes nothing.
Binary arithmetic/compare reads headers at quote after both operands; no invented operand-width read on an earlier stop.
Each call position needs its own distinct earlier paid event, not reused across run; nested call uses caller Commit, let uses body, outside analysis uses subject payment.
Analysis is structural: one subject; same choice mapped ordinal reads one slot/binds and runs branch; same choice unmapped runs else without slot read.
Other-choice/non-case subject gives structural none, skips else; bare none allowed in fields, payloads, subjects and call arguments.
Ordered rule heads restart at each paid call; rule {"patterns":[pattern…],"body":site}; ["var",x], ["con",name,j,children], constructor has zero or one child.
Match kind and full tag before descending; no child requires empty tuple payload; discard tentative substitution on failure.
First full match installs substitution (priced reads separate); no match keeps paid call and all ordered arguments with empty semantic held set.
Nearest unmatched call propagates without later children or enclosing quote; real cuts close pending subjects inside out.
Self tail jump only through whole-result root/let body/selected continuation with no residual action; replaces activation, preserves depth; ordinary calls increase depth.
Priced site visit counts reaches after operands return; analysis visit before subject; entry activation null and first body activation 1.
Known request: deficits max(0,w−W), max(0,c−C); work first; failure pays nothing.
Natural add/sub work short: no digit access; keep possible construction-width/deficit set (singleton exact). Otherwise hold work, measure exact construction read-only, fail without debit if short.
Get funds common request before deciding position; only inside reads slot; retain result before releasing operands.
Host schedule: no-external-interruption or target [definition,occurrence,positive visit] plus after and cause; after is before-quote, hold or commit.
Before quote no request/hold/debit; after hold release once without payment; after commit preserve debit and sample.
Return, work/construction stop, interruption, or unmatched-call failure; pre-entry report, tool/document error and incomplete storage/transport are not returns.
Admission checks whole document, then independent grounds: one report, several exit 2, none proceed to the B14 screen.
B14 follows live calls and rule bodies through first all-variable head inclusive; refuses direct/let-peeled analysis as live arithmetic/compare/get/length operand, not through calls.
Ordinary sees terminal projection, ignores selection faults after syntax; linked-exact adds selected Commit debit and immediate availability, or zero debit/final availability if never committed. Render top-level natural as number; tuple text ⟨fields⟩; case text name.ordinal(payload).
## A whole one-site returning start
{"admissions":{"h0":"v0"},"batch":"E3","builtin_pool":["e","none"],"context":{"admission":"A0","admission_map":"MLocal","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"a3a-pair"},"export":"b","program":"PLocal","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[["a",2]],"grant":{"C":0,"W":2},"offered":["h0"],"pool":{"e":["tuple",[]],"none":["case","option",2,0,"e"],"v0":0},"program":{"definitions":{"d":{"parameters":["p"],"root":"n0","sites":{"n0":["local","d.p"]}}},"entry":"d"},"selection":["d","n0",1],"start":"SheetLocal"}
Entry 1/0 + local 1/0 = 2/0; return natural 0, selected debit 1/0, availability 0/0.
