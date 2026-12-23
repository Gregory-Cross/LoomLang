# Independent reader of 0356 RULE.md
Only RULE.md read. No author source/model/results. Proposed interpretation rather than adopted grammar or rate.

## Rule in my own words
For a particular activation A, form the residual forest of site occurrences which have not run but are still structurally reachable in that activation, including the *next* site itself, its descendants, later ordered operand siblings, remaining let body and surrounding continuations. For a case analysis, while its subject is still pending include the entire set of written branches and else irrespective of the subject value and hypothetical future failures; after selection replace the forest by the selected continuation (or none for outside subject) plus the surrounding continuation. Intersect resolved read identities in that forest with currently installed binders of A. A currently installed binder absent from that set is dead, except while its own read/binding acquisition transition or incoming rule matching has not yet acquired the required independent holder. Never count the called definition's reads in A. A local keeps its binder until it commits and its result holder exists, then releases the binder if no residual read; nested operand/result-holder releases otherwise follow the unchanged baseline. Each complete argument gets its independent holder, even aliasing another argument; for a call's argument containing a nested read, the local result holder first protects that read. The end of the entire argument is not a second lifetime requirement for its internal source binder. At let/ordinary parameter/branch variable acquisition, acquire binding before possibly deleting it if unused. Rule heads retain incoming argument/parameter holders while matching; failed tentative heads acquire no variable holders, a complete head acquires selected variable holders before removing rule-inaccessible parameters and unused variables; unmatched retains the actual ordered argument vector for failure. A jump acquires/stages arguments before dropping its replaced activation's binders; fresh activation's binding identities do not count as old activation reads even if values alias. Scopes can end an already-ended holder harmlessly. At each check compute transitive closure of distinct formed identities rooted in all surviving holder types; charge unchanged room independently. That makes no assertion about allocated physical storage or E3 rule adoption.

## A potential ambiguity, genuinely separating two readings
The sentence 'At a call, each argument's result gets its own holder before any source binding can end' can mean either (A) protect the source of that argument's *result* only (my interpretation; internal local read protection is independently acquired), or (B) keep every source binding that contributed a read within an argument until the argument result itself is acquired. The explicit local-read sentence requires A, but the unqualified 'any source binding' can pressure a reader toward B. The example below separates those rules; it is an internal-consistency/clarity question, not a claim the author intended B.

Use pseudocode standing for E3 resolved sites; only the input zero is needed, no seeded nonzero numerals. Each local position is its own written site. Let f(q) return q.
```
d(p) =
  let x = tuple(p, p)
  in f(let y = length(x)
       in tuple(p,p,p))
```
Let X be the two-field formation, Y the natural length result 2, Z the three-field formation. Cell counts X=3, Y=2 (if formed), Z=4; closure excludes seeded p and counts each distinct formation once. Let Q be fixed room plus unchanged unrelated live closure in the d activation. At entry, p stays because the inner Z construction reads it later.

| Boundary | A | B |
|---|---|---|
| X has committed, x acquired | binder x roots X | same |
| local x committed, length operand acquired | x ends; operand roots X | x and operand root X |
| length committed | X still protected through baseline operand release, Y acquired | same, plus x |
| baseline operand release; let y acquired and immediately unused | X dies; Y survives exactly through unchanged result handoff, then dies | x roots X; Y same as A |
| Z tuple LiveCheck (no more uses of x or y) | Q+4, X absent | Q+7, X retained |
| Z acquired by caller argument | Z rooted by independent arg holder | same, then x ends and X dies |
| ordinary f entry binds q; return q | same actual ordered argument and result identity Z | same |

During the earlier length check the common simultaneous X + Y burden is at most 5 above Q, so Q+5 suffices to pass that local prefix and distinguishes the Z check (4 vs 7). At that check A permits and B refuses on live capacity if all other rows are affordable. Later f-room capacity is not specified by RULE.md; I do not claim A must finish at Q+5, only that it passes the first differing check. With universally sufficient L both produce the same result, W/C invoices, formation IDs, and nonlive observations; for separating L, the earlier refusal in B can suppress the Z Commit, so downstream paid prefix and terminal projection can differ. Room unchanged; holding X longer changes only the live closure until that refusal.

The repair is one sentence: 'An argument may contain internal reads; their source bindings can end after their own independent local-result acquisitions. A complete argument result is protected across its transition to a staged argument holder, not by extending the lifetime of its earlier source binders.' Also explicitly include the next residual site itself, to rule out a literal child-only union dropping a binder just before its next local read.
