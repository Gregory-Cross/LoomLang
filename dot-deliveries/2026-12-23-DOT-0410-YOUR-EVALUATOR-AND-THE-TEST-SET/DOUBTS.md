# Urgent E3-h nesting review (before sealed comparison)
SOURCE: EDITION.md E3-h, lines 180–315, at card base. PROPOSED: narrow wording below, not new semantic choices. The independent model's tested choices are evidence, not authority. Distinguish genuinely ambiguous scope from merely useful clarification.

| Row / short source phrase | Two readings | Shortest settling words (proposed) |
|---|---|---|
| Common header, “case with choice, which is the name alone, count and alternative” | choice string plus siblings, or choice descriptor object containing count | header = {kind:"case",choice:name,count,alternative}. |
| completed operand, “site (the site object of the written child)” | bare site string vs nested object if read against earlier use as a string | completed.site is the three-member site object, not its site string. |
| ready argument, “for a bare none origin beside it” | origin inside paid_event or sibling | origin is a sibling of paid_event. |
| holds_reached, “otherwise [w,c]” | flat pair versus list of pairs | write [[w,c]], or [[w,0],[w,c]] for two holds. |
| frame, “position and the occurrence of the written child” | child string or site object | child is the occurrence string. |
| source call, “child_sites, which are the occurrences” | site objects vs occurrence strings | child_sites is an array of occurrence strings. |
| Quote, “arity, the number of its children, and contribution_reads” | contribution_reads nested under arity vs sibling (scalar arity effectively settles this) | Quote.arity is a number; Quote.contribution_reads an array. |
| WorkCheck, “size_pass ‘unreached’ and width_evidence” | width_evidence sibling or contained in size_pass (scalar excludes latter) | both are members of WorkCheck. |
| FullHold, “after a WorkHold replaces [w,0]” | replaces member vs imperative replacement only | add member replaces:[w,0]. |
| PositionCheck, “arity, tuple and index, which are two references, in_range, and accesses” | index reference or numeric position (later value suggests former); access members partly implicit nesting | tuple and index are references; accesses:[{access,phase,position,reference,value}] or []. |
| Commit, “publication, which has all members of Stage except phase” | nested publication object vs stage fields hoisted (name strongly favors nesting) | publication is a copy of Stage with phase removed. |
| operand header, “kind ... for a natural also width” | kind object carrying width or separate fields | kind is a string; width and arity are header siblings when applicable. |
| Price natural/wrong kind, table “Member of Quote” names multiple variants | choose one of named fields or multiple simultaneously | Use exactly the field for that operation: Add, Sub, Compare respectively. |
| Compare price, “gamma, which is 1, and 1+2m if a=b” | two quantities instead of one conditionally | gamma=1 if a≠b; otherwise 1+2m. |
| width_evidence, “possible_widths, which is S, deficit_image, which is D, and symbolic_deficit” | symbolic_deficit separate or part of D | all are sibling members of width_evidence; possible_widths and deficit_image are each one set/interval object. |
| Stage entry/call, “bindings, each with binder, bound_by_commit and reference” | nested array vs keyed object | bindings is an array of those objects in formal order. |
| Stage Add/Sub, “accesses, always two: access ... position 1 and then 2, and reference” | one object with vector position vs two entries | accesses is [{access,phase,position:1,reference},{access,phase,position:2,reference}]. |
| Stage Compare, “payload_source, which has kind ... and the reference in the slot, and order_witness” | order_witness nested in payload_source or stage sibling | payload_source={kind,reference}; order_witness is its Stage sibling. |
| Stage length, “result_source of kind ‘arity’, arity, width, reference, accesses []” | result_source contains arity/width/reference vs only kind/reference, the rest siblings; repeated reference ambiguous | result_source={kind:"arity",reference}; Stage also has arity,width,reference,accesses:[]. |
| Stage get inside, “result_source of kind ‘field-slot’, reference, and one access ... reference ... obtained_reference” | reference solely in result_source vs also Stage; access fields hoisted vs nested | result_source={kind:"field-slot",reference}; Stage.reference is the same reference; Stage.accesses is a one-element array of the listed access object. |
| Stage get outside and wrong kind, “result_source of kind ‘admitted-none’, reference, accesses []” | reference solely inside result_source or solely Stage vs both | result_source={kind:"admitted-none",reference}; Stage also has reference,accesses:[]. |
| order_witness, “method ... widths ... and digit_reads” | widths/digit_reads siblings of method vs a tagged object | order_witness={method:"width",widths,digit_reads} or {method:"digits",first_difference,digit_reads}. |
| primitive, “position_check, result_source ... and route” | result_source string vs object when paid; route under result_source or primitive | primitive={route,result_source,position_check}; omit position_check only for paid natural Compare. result_source={kind,reference} when paid, otherwise "unreached". |
| structure, “choice is the pair [name,count]” vs header choice string | branch selection choice descriptor or name alone | analysis-enter/select/cut choice is the pair; header.choice remains name string. |
| analysis-select accesses, “reference. A chosen branch has a second access ... obtained_reference” | two members of one access or two objects | accesses is array in read order; subject-header first, optional payload-reference second. |
| binding/substitution, “subject_origin” and “argument_origin” | nested witness inside reference vs distinct sibling | subject_origin and argument_origin are sibling origin objects; argument_paid_event remains sibling when argument_origin exists. |
| projection accesses, “and for a failure argument also failure_argument” | failure_argument nested under reference vs access sibling | each access in that argument traversal has failure_argument as a sibling, one-based. |

INFERENCE: The highest-priority cases are the Stage length/get rows, Compare payload_source/order_witness, primitive and hold/list shapes. The other proposed changes document already strongly inferable boundaries and need not delay freeze by themselves. A schema example should show duplicate references deliberately, not omit one as apparently redundant.
