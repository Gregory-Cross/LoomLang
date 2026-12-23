# EXPECTED for 0234, written before the arguments of the result were read

Read so far: the title, the size of the files, and the headline verdict of REPORT.md. E3 = compiler/m2/editions/E3/EDITION.md, PI = reference/ocaml/PROGRAM-INPUT.md.
All lines are SOURCE from the pages unless marked.

What a short definition must say, or it is wrong:

1. Prices. Entry, literal, local, call (1,0) (E3:26,39,40,46). Call price does not depend on arity. add a+b+(m+1)+4p+2(m+1) work, bits(x+y) construction, p = bits(2(a+b+2)), bits(0)=1 (E3:19,23). sub a+b+a+4p+2(m+1), bits(max(x-y,0)) (E3:44). compare a+b+3+4p+1, plus 2m only when a=b, construction 2 (E3:30-31). tuple s+j+1 / j+1 (E3:47). case h+2 / 2 (E3:27). length 1+bits(j) / bits(j), also j=0 (E3:36). get inside 2+bits(i) / 0; outside and wrong kind h(t)+h(i)+1 / 0 (E3:33-35). length wrong kind h+1 (E3:37). Binary wrong kind h+h+1 (E3:24,32,45). h = width of a natural, one for every tuple and every case, none included (E3:19,49).
2. Order. Call by value, left to right, price quoted after operands, then the check (W first, then C), payment, effect. Two occurrences of one child in prim are evaluated twice (E3:15 "Repeated primitive positions evaluate anew").
3. Work short is the primary axis, both deficits known when c is known (E3:51). For add and sub with work short, C is an interval from widths only: add {a+1} if a=b>=2 else {m,m+1}; sub {1} if a<b, [1,max(1,a-1)] if equal, [1,a] if a=b+1, {a-1,a} otherwise (E3:53). With work enough and c>C: a construction cut, work hold released, nothing paid.
4. get with refused work must not reveal inside/outside (E3:51: fund common request first). Request inside 2+bits(i) and outside h(t)+h(i)+1=bits(i)+2 are the same number for h(t)=1.
5. Analysis: no event, no price; same choice and mapped number binds payload by position; same choice unmapped runs else; other subject gives admitted none, no else (E3:67; ANALYSIS.md step 2). Subject cut or failure: nothing selected.
6. Rules: the call is paid once, then heads in order, positions in order, kind and full tag (choice and number) before descent; `[]` child needs the empty tuple; first complete match; no match = failure with definition and all arguments, held [], nothing more paid (E3:69; MATCH.md; UNMATCHED.md). A refused ruled call leaves selection unreached (E3:69).
7. Catalogue: all catalogue naturals and only the ROOTED compounds are seeded; a hit keeps the name, says interned, pays in full; one counter from 1 only on misses; seeded zero is ["canonical","natural-zero"]; unseeded computed zero is ["formed",k] (E3:59). So zero is NOT preseeded. None and the empty tuple always held; builtin names only when not rooted.
8. Jump: a self call in result position of the definition replaces the activation, depth stays; ordinary calls add depth (E3:71). None of it may change prices, results or event order. INFERENCE: visible only in the private record (creator, latest incoming call), if at all.
9. Producers for a call's quote: local/literal/prim/formation: own Commit. let: its body. nested call: the Commit of the outer-most call at the caller's site. analysis: chosen body; bare none: the subject's supplying payment (E3:65). All distinct over the run, also at a refused quote.
10. Pre-entry: grounds counted; one = report, several = exit 2, zero = B14 screen (a live prim/length/get operand that ends in case_of directly or through let bodies gives exit 2) (E3:75-112).
11. Selected sample: debit and available right after the selected Commit; else (0,0) and final available (LINKED-EXACT.md; E3:116). The entry is an event.
12. Host stop: before-quote: nothing assigned nor requested; hold: full hold and release, no debit; commit: debit stands, run stops (E3:122-124). A refusal before the phase means the stop does not fire (E3:122 "a phase never reached causes no stop").
13. Guards are excluded in E3 (E3:11). On the b15 route: arguments, then guards in parameter order (1,0) each without the earlier-witness assignment, then conditions in written order, then written call; reject fails with the tag of the check (GUARDS.md).

Where I expect a short definition to go wrong (INFERENCE):
- interval of sub for a=b+1 and a=b=1; add for a=b=1 (then {1,2}).
- wrong-kind price with a tuple or case operand taken as size instead of 1.
- `con` with [] child versus an empty tuple held; a choice of the same name and other count cannot occur after admission.
- bare none in producer rules (origin and payment split), let chains around it.
- an interned hit that pays full price; formed counter; reference names by smallest or first label when a value is at more labels (excluded: unique content).
- absent limits: E3 requires both W and C for zero grounds.
- the entry can't be ruled.
- order of request check: work first even when both are short.
- host stop against an arithmetic construction refusal: no "hold" firing when c>C.

Expected main result: a correct 24-rule text gives equality with the reference on all a3 starts. If the text leaves a private-record field unsaid that is a gap, not an error, unless the text claims the record.
