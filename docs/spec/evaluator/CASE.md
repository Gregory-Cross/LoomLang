# Case formation on an obtained payload

**SOURCE · Domain.** A *case* `name.j(v)` is one value marked as case j of a declared choice, the coproduct as a tuple is the product (D1994, proposed; the case is one of the four basic kinds the owner adopted, decided). Its written form is `name.j(e)` (D1834). A *choice* is declared as `name has k cases`, numbered from zero, and its identity is its name and its count together; every program also has the built-in choices order (3), truth (2) and option (2) (D1996 to D2001). In a program one name means one choice (D2004, decided); a case holds exactly one value, and a case with nothing to hold holds the empty tuple ⟨⟩ (D2004, proposed). The *payload* is the held value. P-Con is DESIGN's rule for this form (D1864, proposed). Trial boundary, premises order, composition, evidence and observers are those of [TUPLE.md](TUPLE.md), with the payload in place of the fields.

**SOURCE · Standing of the price.** DESIGN gives the case row as a candidate that applies when enabled (D1964, under D1958, proposed). The owner enabled it in `b4-pair` as a trial price revisable before installation. This page uses that row.

## Admission of constructors

**SOURCE.** Refused before the run: a constructor that names a choice not declared, and a case number not below its count; every case in a literal, the input or the starting state is checked against its own name, count and number, to every depth (D2004, proposed). Declarations differ in name from each other and from the three built-ins (D2004, decided).

**PROPOSED · Rule.** Before entry, admission resolves each `name.j(e)` occurrence of every definition against the program's complete declaration map together with the built-ins. It refuses the program when the name is neither declared nor built in, or when j is not below that choice's count. The refusal is a pre-entry admission report naming the occurrence and the failed condition. It has no event, no witness of a reached event, no allowance cut and no projection under either observer. In `b4-pair` the input and literals are naturals and the starting state holds no case, so the depth check on held cases is vacuous here. The rule on two branches for one number belongs to case analysis, a later batch. This trial supplies no ordering between this refusal and another pre-entry fault. [D654, D1898, D2004]

## Argument forms with no contribution (absent row)

**SOURCE · Earlier `b4-pair` scope.** The edition of D1958 used by this trial supplied the digit count for a natural and one for an obtained tuple or the built-in none. It supplied no amount for other cases. Under D1927 a missing row rejects the profile for that operation before execution. That pre-entry refusal supplies no reached-event witness. See [Case contribution one](#case-contribution-one) for the new decision.

**INFERENCE.** D2054 identifies the built-in none with option.none holding the empty tuple, written `option.0(⟨⟩)` here (D2001). D1846 gives this immutable content one node. Its contribution is one whether it was selected or explicitly constructed. The admitted choice identity, alternative and validated empty-tuple metadata suffice to recognize it. Any other case, including another choice's alternative zero holding an empty tuple, has no argument contribution in this descriptor. This applies when that case is used as a tuple field or case payload.

**PROPOSED · Rule for `b4-pair`.** For these frozen programs only, admission fixes the form of every tuple field and case payload from their resolved syntax, their actual call contexts, their known natural inputs and their resolved declarations. Classify each occurrence in its call context. One written site can have different forms in two contexts. If a tuple field or case payload is a case other than the built-in none, the profile is rejected for that operation before execution. For the named G28 graph below this gives a pre-entry profile report naming the descriptor, the enclosing operation's occurrence and the operand's occurrence, with no event and no projection.

## Transition

**SOURCE · Premises.** Evaluate the payload in the current activation; it contributes its obtained reference and the updated pair. A cut in the payload propagates from its original site and visit. [D1862, D1864, D1866, D1898]

**PROPOSED · Paired instance of P-Con.** Let the payload deliver v with remaining pair K = (W,C). Its argument contribution a(v) is the validated width of a natural, one for a tuple, and one for the built-in none (above). Quote q = (a(v)+2, 2). PairCheck is one recorded fragment that runs DESIGN's order: first the work test against W; then, with the exact construction size the header gives, the construction test against C; and only when both pass, the hold. No hold is taken before both tests pass. If the work test fails, the event is refused with work as the primary axis; if only the construction test fails, it is refused on construction. On either refusal nothing is held, staged, debited or built, and the record keeps both deficits, max(0, a(v)+2−W) and max(0, 2−C). If both pass, hold q, stage the case header, which refers to the admitted declaration and alternative as one identified tag, and one payload slot referring to v's node, and commit q, the value and the mandatory record together. The returned reference is the node holding `name.j(v)`. The quote reads a(v) from validated size metadata and the size 2 from the header: no digit or payload read and no size pass. [D1846, D1848, D1864, D1888, D1927, D1935, D1942, D1952, D1956, D1958, D1964, D1972, D2054]

**PROPOSED · Equal content.** The rule of [TUPLE.md](TUPLE.md), section on equal content, applies unchanged: a case formation pays its full quote on every occurrence, even when an equal case is already held. [D1846, D1946]

## Price and evidence

**SOURCE · P1 classification.**

| Edge | P1 class | Source |
|---|---|---|
| Case formation on a natural, tuple or built-in none payload | Candidate awaiting review, enabled by the owner as the `b4-pair` trial price, revisable before install | D1964 under D1958, proposed; enabled for this trial |
| Case formation on a payload that is a case other than the built-in none; tuple formation with such a field | Absent under `b4-pair`. For an edition using the new rule see [Case contribution one](#case-contribution-one). | D1958, D1927 |
| Constructor admission | Not a price edge: a pre-run refusal, no step of E | D2004: refusals proposed; distinct declaration names decided |

**PROPOSED · Resource and origin.** A paid case formation stages one header and one reference slot and reserves the mandatory record privately. The case tag stands for an already accounted identity, so no name bytes are read or copied. Physical backing and clean host-stop qualification need their own evidence, as on [TUPLE.md](TUPLE.md). [D1935, D1952, D1956]

## Fragments for this trial

**PROPOSED · Complete private fragment grammar.** The table gives the entire ordered sequence. Settlement is the rule of [TUPLE.md](TUPLE.md): no hold and no release on refusal, the pre-attempt balances kept; on payment the hold reserves q, Commit debits q and leaves (W−a(v)−2, C−2), and **no fragment follows Commit**. [D1888, D1927, D1952, D1956]

| Reached event | Pair insufficient | Pair affordable |
|---|---|---|
| Case formation | Quote → PairCheck | Quote → PairCheck → hold → stage case header and payload slot → Commit |

**SOURCE / PROPOSED · Observable record.** As on [TUPLE.md](TUPLE.md). A returned case is written in full as `name.j(v)` with its resolved choice, alternative and payload content. [D643, D651, D1864]

## Governing DESIGN passages

**SOURCE.** The following DESIGN excerpts give the cited principles and keep their original standing.

> D1864 · (P-Con) If $e \Downarrow^{k \to k_1} v$ and $k_1 \ge c_{\mathsf{con}}(v)$, then `name.j(e)` $\Downarrow^{k \to k_1 - c_{\mathsf{con}}(v)}$ `name.j(v)`.

> D1935 · A case header refers to the admitted declaration and alternative as one identified tag.

> D1942 · | Case of an admitted choice | $2$, the case header naming its choice and alternative, and one payload slot |

> D1964 · | Form a case from an obtained payload, when the row is enabled | argument contribution plus $2$ | $2$ |

> D2004 · Refused before the run: a constructor, a `case` or a branch that names a choice not declared; a case number not below its count; two branches for one number.

> D2054 · `none` is the built-in `option.none` holding the empty tuple.

## Missing contribution outside the frozen report domain

An established ordinary case other than the built-in none has no contribution in this descriptor. This rejects the profile for the enclosing operation. Outside the named frozen report domain it supplies neither a new price nor an exact profile-report form. The program reader gives its tool diagnostic for the uncovered operand alone or beside one otherwise reportable ground. With several independently established grounds it gives the several-ground diagnostic. A form that has not been established supplies no uncovered-contribution ground. A sole independently established reportable ground may still give its report in that case. [Program admission](CHOICE.md)

For B4/G28 the located report belongs to the named P09 graph on `b4-pair`, with its single `ch0` declaration of count two, unary entry `d0(p0)` and an admitted natural argument. In the entry context the outer operation `d0.n0` forms `ch0.0` from the inner operand `d0.n1`, which forms `ch0.1` from the parameter read at `d0.n2`. Identify the descriptor, outer operation and inner operand in the pre-entry profile report. The natural's numerical value may vary. A consistently renamed inner site or a change to an offered non-natural leaves this named-report premise. Check each change separately. [Frozen program and start](CASES-TUPLE-CASE.md)

<a id="case-contribution-one"></a>

## Case contribution one

**SOURCE · Owner decision.** An ordinary case is any case other than the built-in none. Wherever a step charges an argument contribution, an ordinary case contributes one work unit, just as a tuple does. Take the contribution when the value arrives. Admission need not predict the value’s form for this purpose. `[decided]` [Decision and answered page](../../design/DECISIONS.md#decisions-of-2026-12-19) · D1958.

**PROPOSED · Scope.** `[proposed]` A descriptor specifies the rules for a run. Use the edition it binds, including any rules it imports. Every newly frozen descriptor that permits an ordinary case as an operand binds this section for that case wherever a step charges for that argument. The first planned use is milestone 2's A-3 edition, E3. A descriptor bound to the earlier rules keeps their domain, reports and records even on a later replay. Examples include `b1-pair`, `b4-pair`, `b8-pair`, `b11-pair` and `b12-pair`. Keep the `b4-pair` refusal of G28. For a new or mixed descriptor, state which edition governs each imported row before using it. If the binding is missing, the applicable rule still needs to be specified. This section supplies no missing operation, no price for a different kind of value and no authority to change a frozen descriptor.

**PROPOSED · Amount.** Write a(v) for the contribution at an argument position, also written h(v) on the wrong-kind pages. For a natural use its validated binary width, with bits(0) = 1. For a tuple or any case use one. The same case contributes the same amount however obtained. The following instances assume that the selected descriptor admits the operation and the indicated values. Extend the domain of the existing formulas only for the missing case contribution.

* In a [tuple](TUPLE.md), accumulate a(v) at every field position as the fields arrive in written order, including repetitions. For j fields with sum s the quote remains (s+j+1, j+1). When case formation is enabled its quote remains (a(payload)+2, 2).
* On a binary wrong-kind edge charging a(x)+a(y)+1, count a case in either position or both. This includes the applicable [arithmetic](WRONG-KIND.md) and [comparison or divmod](WRONG-KIND-B8.md) edges. The same substitution applies to any other row using the contribution. Keep its own [dispatch](DISPATCH.md), construction charge and result.
* For [tuple get](GET.md) the quote on all three routes is (a(t)+a(i)+1, 0). A case as the first operand, or as the index of a tuple, takes the wrong-kind route. Both range outcomes require a tuple and a natural. An in-range get charges for those operands and returns the selected field without charging for its content. A later use of that field can have its own charge. For [length](LENGTH.md) on a case the wrong-kind quote is (a(v)+1, 0).
* Passing a case to an [ordinary call](CALL.md) or using it as an [analysis](ANALYSIS.md) subject adds no contribution to that step. Keep the payments for evaluating the arguments or subject and the step’s own rules.

**PROPOSED · Admission and evidence.** Omit the earlier proof of form solely for this contribution, including its context bound and diagnostics. Neither an established ordinary case nor an unresolved return form by itself gives a contribution fault. In particular the nested case in G28 no longer gives that pre-entry report under this rule. Check all independent grounds under the selected edition, including declaration and root validity, supported operations, evidence of origin and the handling of simultaneous faults. A cut or [unmatched call](UNMATCHED.md) that delivers no operand gives no quote for the unfinished enclosing formation.

Use validated metadata or facts already recorded by paid events (D1952). No payload traversal is needed for the one unit. The amount alone identifies neither a kind nor an origin. For example, 0, `option.0(⟨⟩)` and `K.0(⟨⟩)` for a different declared choice K all contribute one. Only the middle value is built-in none, identified by the choice, alternative and validated empty-tuple metadata. A bare none returned by Q-CaseNone keeps its structural origin. Where the analysis rules admit it as a field, payload or subject, that origin still applies. Its contribution supplies no new Commit for a written [call argument](CALL.md#prepayment-check) or [application argument](FUNCTION-APPLICATION.md).
