# Simulated reader B — before marked versions

Started QUESTIONS.json only at 11:09:40Z; no author proof or marked files. I use "scope begins/ends" for lexical availability in evaluation structure, not a memory lifetime or last use. A structural last read is a syntactic read occurrence in the expression tree, counting a repeated child edge separately. A last-read site is not necessarily a last reference to its already-obtained value. I see only program texts and names, no prescribed marker notation.

| Case | Target | Scope begins | Scope ends | Structural last read |
|---|---|---|---|---|
| 0 | main.p | entry into main, before x0 | end of main body l0 | x0 (then held while z0 obtained and used by val0) |
| 0 | main.l0 | after val0 obtained, enter l0 continuation l1 | exit l1, then l0 finishes | x1 (held as operand until val1) |
| 1 | main.outer | after a obtained, enter outer continuation twice | exit twice, after both inside child positions and add | old in inside; second child-position occurrence of inside, not first (the same written site twice) |
| 1 | main.inside | after q obtained, enter continuation use, independently in each inside child occurrence | exit use for each occurrence | use once each; first inside result remains held as add operand while second inside occurs |
| 2 | main.outer | after a obtained, enter continuation choice | exit choice (both potential branches are inside outer scope) | yes in branch 0; no read on else path |
| 2 | main.choice.b0 | chosen branch 0 only, after subject obtained and matched | exit yes branch | none (yes reads outer, not the case payload binding); absent on else |
| 3 | test.p | argument position staged on test call/entry; no lexical local name available in a rules body under rule-pattern bindings (if parameter slot is called a scope instead, it is active around matching) | no local lexical availability; if argument slot lifetime meant, at test body return or as soon as matcher/body no longer needs slot, not defined by text | none |
| 3 | test.r0.v | after successful matching of rule 0, before body | end of body of rule 0 | body |
| 5 | main.a_name | after a obtained, enter continuation c_name | exit c_name / its continuation out | old in tuple, after arg read, helper call, and c binding; arg already held across call and then no need for that particular read slot |
| 5 | helper.x | on helper invocation before x1 | end of helper.return | x1 (held while vv obtained and until add) |

Distinctions: Scope is not occurrence count. Case 1 has two inside evaluations with equal written identifiers but distinct child-position paths; old reads same outer binding twice, use reads distinct inner bindings. A held first result does not require continuing lexical availability of the local binding. Case 5 has read-reference held as call argument, then helper reads its own parameter; they denote same obtained value if no conversion, not the same binding. Case 2's last structural read is contingent on selected path, not necessarily a committed event. Case 3 is ambiguous without a rule specifying whether "scope" includes staged parameter slots that pattern bodies cannot read (the given syntax suggests pattern-bound variables are the accessible names).
