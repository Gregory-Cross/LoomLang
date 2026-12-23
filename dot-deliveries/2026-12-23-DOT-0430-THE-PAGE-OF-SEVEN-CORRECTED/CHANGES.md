# Current E3 93fd → E4 proposed old/new ledger

No repository edit; full old paragraph/row retained as bound, replacement only for a4-pair. Where E3 source page names another file whose content is not bound, only the exact quoted extract in 0415/PAGE/NOTES can be mapped; comprehensive original evaluator-page sentences NOT AVAILABLE.

## E3 line 9

OLD: PROPOSED · Older pages. Where PROGRAM-INPUT.md or a page under `docs/spec/evaluator/` limits a rule to other profiles, to a mode that this edition refuses or to a trial, the limit stays, and this edition's own rule holds here. A rule that this edition or its contract cites counts as its own. Five places are easy to misread. A formation makes a new value with the next number (E3-c), also where an older page returns a value that is already held, and no line has a member `interned`. An operand that ends in an unmatched call passes the failure on, and no start is refused before entry for it. A bare none may be a written call argument, and the payment of the outside subject supplies it. The record of a bare none names its structural origin alone. Only among the arguments of a call, from that call's quote on, does the payment stand beside the origin. A let writes `let-extension` under both names. If another page differs from this one for these two names in any other way, whether it names them or not, report it and rely on neither.

NEW: E4 retains E3 caveats; formation is fresh; seven extensions in E4-c. No inherited interned member.



## E3 line 11

OLD: PROPOSED · Use descriptor.json exactly as supplied, SHA-256 `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17`. Its JSON uses UTF-8, sorted object keys, no spaces outside strings and one final LF. Bind this digest independently. Require the closed rule case-contribution-one. Reject an absent, extra or changed row, unknown rule, changed condition, prerequisite or edition digest at the binding check, even at identical prices. For each name take exactly the union of prerequisites of its listed forms. Both names cover entry, literal, local, let, call, tuple, case, add, sub, compare, length and get. **a3a-pair** has 22 rows. **a3b-pair** adds analysis and rule-selection, bringing in choice.analysis, match.heads and match.unmatched for 25. Include ruled coverage and possible failure only in the latter meaning manifest. An installed descriptor disagreement invalidates replay. The descriptor's members standing and revision say how things stood when the file was written. A later freeze is recorded outside it. A program asking for a missing operation receives E3-d.

NEW: Bind new a4-pair descriptor with its own digest, 25 inherited rows and 16 new rows, all closed rules; old digest not reused.



## E3 line 15

OLD: One start document per file, as in mixed/MixA.json and MixB.json. It has no member `format`. Use the image child framing from E2, nonempty UTF-8 JSON followed by LF and EOF, at most 8,000,000 bytes including LF. A non-LF after 7,999,999 payload bytes ends intake incomplete (3). Empty, missing LF within bounds or trailing data is invalid (2). This framing belongs to the standard input of a compiled image. The reference evaluator takes a counted text (PROGRAM-INPUT.md), where spaces, tabs, LF and CR after the document are allowed and not needed. Preserve independent transport and storage faults. No corresponding new reference limit. Bind batch/start, one serial-root context, export b, one admission map, one offered handle, a required grant object containing any subset of W and C with natural values (a start without W or without C is refused before entry, E3-d), one plain unary entry, descriptors and schedule. The label `canonical` is K0 and the label `hash` is H0. Any other text there is a document error. The receipt binds actual bytes. Reject admission_mode, rule_mode, guard_mode, reading, loop, divmod, guards, nullary calls and answer adapters. Resolve both profiles' entire documents before checking rows. Apply PI 15’s reader rules and preserve written member order. Require selection [definition,occurrence,visit] with two strings and a natural, for both observers. Retain the ordinary document and context fields of the examples. Require builtin_pool as a list of reserved catalogue labels, possibly empty. Every label must resolve. This list does not select the B8 reader. A label may stand in it more than once, and each place is a root of its own. Use the bare batch/start key. Omit fixture_key, statement and result_maps as well as the three mode fields and reading. Reject their presence. In the start document the top-level object, its context, descriptors, grant and program, each definition and each rule admit only the members that this edition names or keeps from PI 15 and 19–31. This edition's exclusions still apply. Any other member is a document error. So is a value of another form or kind than the one that this edition names or keeps, such as an unknown form of node, pattern or pool entry, another export or scope, or an entry definition with other than one parameter. The image offer keeps its own framing and fields. Reuse rooted constants first, then install any absent constant under E3-c. The descriptor digest is bound outside the purchase key.

NEW: All document fields and exclusions remain. divmod becomes only a prim operation (not a top member); E4 descriptor profile a4-pair. Preserve counted strict UTF-8.



## E3 line 19

OLD: Definitions give parameters, sites and either root or ordered rules with patterns and body. Child names are local occurrence IDs. Use ["local",binder], ["literal",label], ["let",init,body], ["call",definition,[args…]], ["tuple",[fields…]], ["case",name,j,payload], ["case_of",subject,name,[[j,body]…],elseOrNull], ["prim",op,[left,right]] for add, sub and compare, ["length",t], ["get",t,i]. Check scope, unique resolution, tree shape and positive matching call arity. A definition other than the entry may have an empty parameter list. Every call to such a definition, also one that no run reaches, is a document error. Repeated primitive positions evaluate anew. Bind d.p for a parameter, d.l for a let, d.s.b0 for the first written arm and f.r0.x for rule zero's variable. Subjects and else do not see the arm binding. A written name is not the binder: `f.r0.b0` can be rule zero's variable b0 and also the first arm at r0 (PROGRAM-INPUT.md, Words). Keep the two apart, also when that arm stands in the body of rule zero. Patterns ["var",x] and ["con",name,j,children] permit zero or one child for a constructor. Hide parameters in ruled bodies. Resolve every head, body and constructor, including dead ones. Keep PI 53’s tree and scope rule except that the two positions of one prim argument list may name the same child. Check that subtree in its written scope, count each written site once for admission and evaluate each reached position separately. Do not prune a disconnected site or enable arbitrary sharing. Every written site lies on a path down from the root or from a rule body of its definition. A site on no such path is a document error. A site on such a path that no run comes to, as in a branch that is not taken, is no error. Reserve occurrence entry for the top entry event. Preserve PI’s name restrictions. Definition keys, site keys, parameter names and pattern variable names are not empty. The parameters of one definition have distinct names, none of them `entry`, also in a ruled definition and also when no local reads them. A breach is a document error. A choice name, pool label, handle, batch or start may be any string that PI 15 accepts, including the empty one. As an exception for declared choice names only, a declared choice name must contain none of the marks `.`, `(`, `)`, `,`, `⟨` and `⟩`. A breach is a document error. This rule serves the printed form, in which two values could otherwise read alike. It may be loosened once such names are printed in quotes.

NEW: Add seven prim op names; retain scope/tree/shared-child rules and all other syntax.



## E3 line 23

OLD: SOURCE · D695 PRICE.md and row-audit.json give the 18 pairs. S3 A09–12 supplies the timing. For natural x let bits(x) be binary length with bits(0)=1. Write a,b for operand widths, m=max(a,b), p=bits(2(a+b+2)), h for natural width or one on every tuple and every case. j counts tuple positions and s sums h with repetitions. Each pair below is work / construction. Exact arithmetic only.

NEW: Append E4-b 16 rows to existing 25. No old tariff changes.



## E3 line 53

OLD: Obtain children in written order. On receipt each field or payload saves its reference, actual origin and one contribution read. A stopped child contributes nothing. Binary Add, Sub and Compare wait until both values and the before-quote boundary have passed, then read both headers at Quote. A stop inside operand two retains operand one's origin without its amount. Close the child frame when both return. Never reconstruct absent reads. Omit builtin_none from mixed case contributions. No payload or tag discrimination for h. Wrong kind returns the admitted none on payment. Compare uses R=3 and T=4p, pays construction 2 once and produces order.0, .1 or .2 over admitted empty for less, equal or greater. Equal widths scan from m−1 down through the first difference or bit zero. Unequal widths read no digits.

NEW: Extend binary header-read and operand-origin discipline to seven; no quote if operand stops/fails.



## E3 line 55

OLD: For a known request (w,c) preserve both positive parts of (w−W,c−C), work first. Check pairs before holding, or work alone for work-only events. Failure pays nothing. For get, fund the common request before deciding the position. Skip the index body at j=0 or bits(i)>bits(j), otherwise test it under hold. Only an inside hit reads a slot. Retain results before releasing operands.

NEW: divmod.zero/short paired, six nondivision natural sized rows plus funded divmod; shl certificate null request, same priority/release rules.



## E3 line 57

OLD: SOURCE · Natural arithmetic alone measures after work funding (E1-d, ADD 7–11, SUB 24–35, U 11). Quote w from headers. If W<w retain w−W without digit access. Possible construction widths S for Add are {a+1} if a=b≥2, otherwise {m,m+1}. For Sub use {1} if a<b, [1,max(1,a−1)] if equal, [1,a] if a=b+1 and {a−1,a} otherwise. Intervals are inclusive. Keep D={max(0,s′−C) for s′ in S}, min D, sufficient if max D=0, short if min D>0, otherwise undetermined. A singleton gives an exact deficit. Bind the symbolic max(0,bits(result)−C) to descriptor, row, event, ordered operands and effective C. Otherwise hold (w,0), measure exact c read-only even at C=0. If short, write a ConstructionCheck fragment, report (0,c−C) deficits and release without debit. A size that fits writes no such fragment. Else complete the full hold, stage and commit.

NEW: E4-b applies same sized funding rule with its own S and D, including explicitly enclosing division interval, symbolic certified shl and far shr header-only sizing. Old Add/Sub fees/width sets unchanged.



## E3 line 59

OLD: Apply S3 A09 within that sequence. For formation, arithmetic, Compare, get and length prepare the complete stop line after successful checks and before full hold, with WorkHold still live if sizing occurred. Storage failure releases that hold once, sends no event, runs O9 then checks zero at S1. Under full hold prepare Stage privately, including paid record and sample. Every formation has fresh backing. Preflight counts, destinations and tickets before joint publication. Discard private reservations without dropping borrowed slots. On normal success drop operands in reverse.

NEW: Extend prepare/preflight/atomic commit/stop rule to all seven and their formations; failure incomplete not a semantic cut.



## E3 line 63

OLD: SOURCE · A06–08, with the entries that the change of names rewrote. Seed every catalogue natural and the rooted compound closure. Reuse equal rooted constants first. Name other installed constants ["builtin","empty-tuple"] and ["builtin","none"]. Use pool labels except that any catalogue zero has only ["canonical","natural-zero"], including inside compounds. One case slot means one edge even for empty payload.

NEW: For a4-pair only, standing canonical zero available in divmod.zero even without catalogue zero; start_context canonical_zero still pool-dependent.



## E3 line 65

OLD: PROPOSED · Names of formed values. The k-th value that a run forms is called ["formed",k]. A formation is a committed event of add.natural, sub.natural, length.tuple, tuple.form, case.form, compare.same-width or compare.different-width. It makes one value and takes the next number of one counter, which starts at 1. It does so whatever the contents are, so also if an equal value is alive, has died or stands in the catalogue, and also for a zero, an empty tuple and a none. Nothing else moves the counter. Entry, literal, local, call and get hand on a value that has its name, and a wrong-kind row hands on the admitted none. An event that is refused, stopped before its quote or under its hold, or without storage for its records takes no number. A stop after Commit leaves the number given. So the names of the formed values are ["formed",1] to ["formed",n] in the order of their Commits, n being the number of committed formations.

NEW: E4-c adds natural mul, shifts, Boolean each one; divmod.zero one tuple; positive divmod three values in proposed quotient/remainder/tuple order in one Commit; formation count is number of values, not events. Nothing on refusal/early stop.



## E3 line 67

OLD: PROPOSED · What a name says. Two names may stand for equal contents. Equal names prove equal contents, different names prove nothing. So a test for zero, for the empty tuple or for a none goes by contents. Equal values are values with equal contents, as before, and no price, selected branch, matched rule or result of this edition depends on a name. Nothing is kept about a value that has died, neither contents nor header. Only its number may still stand in a line: the evidence of a branch binder names in `subject_reference` the case that the binder's value was taken from, also after that case has died. For a variable of a rule the member is `argument_reference`. It names the argument in which the value was found, and the parameter keeps that argument for as long as the variable, so it has not died. In editions 1 and 2 equal contents have one name, so a formation may return a name that is already in use, and their member `interned` stays. This edition names a formed value by its place in the order of forming.

NEW: Keep death/provenance and value-content equality. Fresh name does not attest physical release; divide-by-zero checks contents via header zero mark, not identity.



## E3 line 122

OLD: B14 starts at entry. Follow calls at live sites to a fixed point. Within reached definitions visit the plain tree or all rule bodies through the first all-variable head inclusive, including alternatives regardless of predicted outcomes. At each live Add, Sub, Compare and get inspect both operands, and at each live length inspect its operand, peeling any sequence of let bodies. A resulting analysis gives exit 2 and no records even with zero work. Do not look through calls for this test. Keep earlier profiles unchanged.

NEW: Extend live B14 primitive operand screen to all seven, peeling let bodies; no dead-site semantic gate.



## E3 line 134

OLD: PROPOSED · No line of this edition has a member `interned`. A Stage fragment and the publication of a formation give the new name under `reference`. For a tuple or a case, also the order case of a Compare, they give the children's names under `slots`. For a natural they have no `slots`. They do not say whether an equal value was there before.

NEW: Add E4 atomic division publication with nested natural_stages and tuple reference; names fresh, division order proposed. Preserve all inherited references.



## E3 line 138

OLD: The exact after strings are "before-quote", "hold" and "commit". These denote before Quote, after full hold and after Commit respectively. Preserve the same after in terminal.stop with phase "HostStop", cause, site, definition, occurrence, visit, committed_prefix, committed_pair and outstanding_at_stop. The member scheduled_stage stands in terminal.stop. For "before-quote" omit scheduled_stage, keep pending frames, use no fragments and no request, assignment, hold or debit. For "hold" use scheduled_stage "after_full_hold", record the outstanding full pair and release it exactly once. No Stage or Commit is published. For "commit" use scheduled_stage "after_commit" and place stop beside commit in the same paid terminal. Preserve the publication, debit and sample with no outstanding hold. Interrupt before normal drops or transfer. A ruled call interrupted at any of these boundaries gives no matcher line. A WorkCheck refusal of a ruled call still emits unreached under B13, directly after the refused event and before the subject cuts. Unwind only the holders live at the boundary under O9. Apply B08 below.

NEW: Before-quote preserve open ancestor pending frames, no primitive of own event.



## E3 line 195

OLD: PROPOSED · The members of a private-event line are batch, start, observer, kind "private-event", start_context, definition, occurrence, site and these.

NEW: Current private-event envelope and complete source even at stops preserved; add seven event names to enumeration at 201.



## E3 line 201

OLD: | event | "entry", "literal", "local", "call", "tuple", "case", "add", "sub", "compare", "get" or "length" |

NEW: Add mul, divmod, shl, shr, and, or, xor to event enum.



## E3 line 202

OLD: | source | see below. It is complete also for a refused event and at every stop |

NEW: Source remains complete on all reached paths, with new ordered binary operands; no invented children/origins.



## E3 line 205

OLD: | requested, deficits | see E3-e. In every other case requested is [w,c], and deficits is the pair of positive parts of E3-b, which is [0,0] for a paid event and at a stop under the hold. At a stop before the quote both are null |

NEW: Requested/deficits per E4-b: certified shl null work, unknown construction represented as exact singleton or null; preserve exact work-first rule and null at before quote.



## E3 line 214

OLD: | holds_reached | a list of the pairs held, in their order: [] at a stop before the quote and after a refused PairCheck or WorkCheck, otherwise [w,c], for Add and Sub on two naturals [w,0] and then, if the size fits, [w,c] |

NEW: holds_reached list uses WorkHold/FullHold for all sized E4 rows incl far shr; paired divmod.zero/short only FullHold; no hold on first refusal.



## E3 line 220

OLD: | pending_primitives | the open frames of Add, Sub, Compare, get and length. Left out when there is none, except at a stop before the quote |

NEW: pending_primitives adds all seven, retain open frames including outer callers at before quote (empty list if none).



## E3 line 223

OLD: | primitive | only for Add, Sub and Compare, and not at a stop before the quote, see below |

NEW: primitive also present for seven except before quote; E4-b/e route semantics.



## E3 line 245

OLD: | tuple, Add, Sub, Compare, get, length | operands |

NEW: Add seven ops to source.operands completed list; existing call child_sites strings unchanged.



## E3 line 249

OLD: PROPOSED · Fragments. Each has phase, which is its name. A paid event has Quote, one check, FullHold, Stage and Commit. Add and Sub on two naturals have WorkHold and SizePass between the check and FullHold. A get of a tuple by a natural has PositionCheck between FullHold and Stage. An event refused by its first check ends with that check. A refusal for a measured size ends with SizePass, ConstructionCheck and Release. A stop under the hold ends with FullHold, HostStop and Release.

NEW: Sized E4 rows have WorkHold and SizePass except far shr header-only; paired divmod.zero/short; existing check/PositionCheck unchanged.



## E3 line 253

OLD: | Quote | requested. A call has also prepayment, a list of ready arguments. A tuple or case has also arity, the number of its children, and contribution_reads. Add, Sub, Compare, get and length have also operand_headers, and the first three a price |

NEW: New binary Quote has operand_headers and e4_price, header_size for far shr, divisor_classification where required; no other change.



## E3 line 254

OLD: | PairCheck | work_affordable and construction_affordable. It is the check of tuple, case, length of a tuple, and Compare on two naturals |

NEW: Add divmod.zero/short to paired checks.



## E3 line 255

OLD: | WorkCheck | affordable. It is the check of every other event. When it refuses Add or Sub on two naturals it has also size_pass "unreached" and width_evidence |

NEW: Add sized new rows to refused WorkCheck width evidence and shl certificate.



## E3 line 257

OLD: | SizePass | construction, which is c, and digit_reads: for each index from 0 up the left digit, then the right, where they exist |

NEW: For a4-pair replace digit_reads by E4-b digit_ranges; division funded adds measured widths. Far shr omits SizePass.



## E3 line 270

OLD: | Add, Sub on two naturals | natural_add_price, natural_sub_price | left_width, right_width, m, p, T, which is 4p, R, which is m+1 for Add and the left width for Sub, and work, which is w |

NEW: Append e4_price shapes per MEMBERS; retain old price object names and fields, including 271–272.



## E3 line 274

OLD: width_evidence has classification, which is "sufficient", "short" or "undetermined" (E3-b), minimum, which is min D, exact_width and exact_deficit, each the only member of S or of D, or null if there are more, possible_widths, which is S, deficit_image, which is D, and symbolic_deficit. S and D are written as kind "set" with members, ascending and each once, for Add, and for Sub if a≥b+2. For every other Sub they are written as kind "interval" with lower and upper, also if both are equal. D always has the kind of S. symbolic_deficit has the three members of a site object, visit, C, operands, which are the two references, profile, which is the name in the context, price_row, which is "add" or "sub", and expression, which is "max(0,bits(left+right)-C)" or "max(0,bits(max(left-right,0))-C)", letter for letter.

NEW: E4-b S,D explicit set/interval/point-interval, symbolic ends and certificates. Add/Sub old mathematical sets unchanged.



## E3 line 283

OLD: | Add, Sub on two naturals | natural, width, binary_digits, which is a string with the highest digit first, reference, and accesses, always two: access "natural-payload", phase "Stage", position 1 and then 2, and reference |

NEW: Extend Stage table for new operations. Add/Sub Stage accesses replaced with digit_ranges only in a4-pair.



## E3 line 291

OLD: slots are references. For unequal widths order_witness has method "width", widths, which is [a,b], and digit_reads []. For equal widths it has method "digits", first_difference, which is an index, or null for equal numbers, and digit_reads from the highest index down, left then right, through the first difference. The digits that Add and Sub read again under the full hold are not listed. In a Stage, result_source has just the members kind and reference. Beside it the Stage has the same reference once more, and the other members of its row. The payload_source of a Compare too has just kind and reference, and order_witness stands beside it.

NEW: Compare order_witness uses digit_ranges in a4-pair (empty on unequal widths); Add/Sub Stage includes range evidence. Existing refs and payload_source intact.



## E3 line 293

OLD: PROPOSED · primitive has position_check, result_source, which for a paid event is a result source, and route. position_check is always "unreached", and a paid Compare on two naturals leaves it out. Without a Commit the other two are "unreached" as well, but at a stop under the hold Add and Sub on two naturals have the route of the table.

NEW: Seven route row names and result_source extensions, no primitive at prequote, unreached under hold except inherited natural Add/Sub route.



## E3 line 297

OLD: | Add on two naturals | "natural-add" | "constructed-sum" |

NEW: Append route mapping after existing rows297–300: mul constructed-product, divmod formed-tuple, shl/shr constructed-shift, and/or/xor constructed-bits, wrong kind admitted-none.



## Evaluator-page clauses (exact extracts available, not exhaustive full-source sentences)

DIVMOD.md old gamma 8a(b+1)+2R (peer blind NOTES 16) → exact 2B+2K(3B+1)+2b+3; zero and short unchanged. DIVMOD-ZERO identity classification → width/zero-mark; formed zero uses zero row. SHIFT.md amount digit order open → b−1 down to 0; result bound uses both widths; build overflow incomplete. BITWISE.md 2(m+1) draft γ → candidate R+1 UNDECIDED. MUL.md column schedule and range output from E4-b. ADD/SUB/COMPARE page digit_reads/Stage accesses → digit_ranges and Compare order_witness list; no old tariff change. WRONG-KIND hands on admitted none, no formation. No source pages bound under docs/spec/evaluator; full old text unavailable, so not claim every verbatim sentence from them.
