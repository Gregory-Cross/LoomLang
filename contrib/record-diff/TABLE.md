# Contextual rule map (SOURCE: E3 EDITION.md, E3-a/b/c/d/e/h)
The program's section labels are consultation hints, not an automatic proof of cause. A path is relative to a top-level row; * is an array index. Raw bytes are compared first. On a readable differing line, keys and strings compare after JSON decoding. Numbers compare by spelling. Unlisted keys participate. The nested obligations below are grouped by their owning object, rather than by a bare member name.
| Row | Phase | Context / path | Consult |
|---|---|---|---|
| all reached | all | start_context.descriptors.{canonical,hash,profile} | E3-a,e,h |
| all reached | all | start_context other context fields, grant, selection, offered, choices, admitted_input, entry, meaning_manifest.{head_coverage,possible_effects} | E3-a,e,h |
| pre-entry | all | whole report including detail | E3-d |
| private-event | all | batch,start,observer,kind,definition,occurrence,site,visit,activation,event | E3-c,e,h |
| private-event | all | source by event: entry binder,handle,reference; literal literal/ref; local binder/commit or let site/activation/prefix/initializer identity or binding/substitution | E3-c,h |
| private-event | all | source call target,child_sites,formals; case operands,choice,count,alternative; other primitive/tuple operands | E3-c,h |
| private-event | all | source.operands.*.position/reference/site/paid_event or origin | E3-c,h |
| private-event | all | initial,balances_before,requested,deficits,settled,attempted_debit,debit_attempted,event_debit,latest_debit,committed_prefix_before/after,committed_pair | E3-b,e,h |
| private-event | all | holds_reached/released/consumed,outstanding,held_account,request_prefix,trail_prefix | E3-b,e,h |
| private-event | all | pending_arguments/primitives/construction/loops; each frame site,activation,position,child,completed, target/event, contribution_reads | E3-c,e,h |
| private-event | all | completed operand has site; completed argument omits it. Both have position, reference, paid_event or origin instead. Ready argument has position, reference, paid_event and for bare none also origin | E3-c,h |
| private-event | Quote | fragments.*.requested; prepayment,arity,contribution_reads,operand_headers | E3-b,e,h |
| private-event | Quote | operand_headers.* access,phase,reference,position,contribution,kind, width for natural, arity for length of tuple; contribution_reads.* access,phase,position,reference,contribution | E3-b,h |
| private-event | Quote | natural_add_price/natural_sub_price.{left_width,right_width,m,p,T,R,work}; wrong kind price.{route,contributions,alpha,R,T,gamma}; compare b8_price.{route,a,b,m,p,alpha,R,T,gamma} | E3-b,h |
| private-event | PairCheck | work_affordable,construction_affordable | E3-b,e,h |
| private-event | WorkCheck | affordable; conditional size_pass,width_evidence | E3-b,e,h |
| private-event | WorkCheck | width_evidence.{classification,minimum,exact_width,exact_deficit,possible_widths,deficit_image,symbolic_deficit} | E3-b,e,h |
| private-event | WorkCheck | possible_widths/deficit_image.{kind,members or lower/upper}; symbolic_deficit site fields,visit,C,operands,profile,price_row,expression | E3-b,e,h |
| private-event | WorkHold/FullHold | pair,unreserved, conditional replaces | E3-b,e,h |
| private-event | SizePass | construction,digit_reads.*.{position,index,digit,reference} | E3-b,e,h |
| private-event | ConstructionCheck | affordable,deficit | E3-b,e,h |
| private-event | PositionCheck | arity,tuple,index,in_range,accesses.*.{access,phase,position,reference,value} | E3-b,e,h |
| private-event | Stage/Commit.publication | entry/call activation,definition,bindings.*.{binder,bound_by_commit,reference}; literal/local reference | E3-c,h |
| private-event | Stage/Commit.publication | tuple/case header,slots,reference; natural add/sub natural,width,binary_digits,reference,accesses. Natural Add/Sub accesses contain access, phase, position and reference (E3-h 287). | E3-b,c,h |
| private-event | Stage/Commit.publication | compare header,slots,reference,construction,payload_source,order_witness.{method,widths or first_difference,digit_reads} with sweep | E3-b,h |
| private-event | Stage/Commit.publication | wrong kind construction/reference; get/length route,result_source,arity,width,accesses incl obtained_reference and index,reference. Only an inside get has the field-slot access with phase, position, index, reference and obtained_reference (291). | E3-b,h |
| private-event | Commit | debit,paid_event,publication | E3-c,e,h |
| private-event | HostStop/Release | after,cause,outstanding / pair | E3-b,e,h |
| private-event | terminal | commit and/or stop; stop site fields,visit,axis,phase,limiting_scope; HostStop has cause, after, site fields, visit, committed_prefix, committed_pair and outstanding_at_stop, plus scheduled_stage except before Quote (E3-e 142) | E3-c,e,h |
| private-event | all | primitive.{position_check,result_source,route}, conditional omission | E3-b,h |
| private-structure | all | batch,start,observer,kind,start_context,available,committed_prefix,site fields,activation,transition; visit on analysis and rule selection, phase on rule selection | E3-e 154–164 |
| private-structure | let-extension | binder,bound_at_prefix,let_site,reference,initializer_paid_event or initializer_origin for bare none | E3-e 158 |
| private-structure | analysis | subject_site,choice,subject_prefix_before,subject_header,subject_origin,subject_reference,accesses,selection,stop | E3-e,h |
| private-structure | analysis | accesses.* access,phase,reference, obtained_reference for chosen payload; binding binder,reference,activation,analysis_site,analysis_visit,branch_position,bound_at_prefix,subject_reference,subject_origin | E3-e,h |
| private-structure | rule selection | target,ready_arguments,callee_activation,call_commit_ordinal,rejected,selected,failure,selection | E3-c,e,h |
| private-structure | rule selection | rejected.* rule,failing_position,accesses,discarded_bindings,failure.{payload_depth,reason,expected,observed}; selected.{rule,body,accesses,substitution} | E3-e,h |
| private-structure | rule selection | head accesses access,phase,parameter_position,payload_depth,reference,header or obtained_reference; substitution/discarded_bindings binder,reference,rule,parameter_position,payload_depth,activation,bound_at_prefix,argument_reference,argument_paid_event, optional argument_origin | E3-e,h |
| public-projection | projection | batch,start,observer,kind,projection,private_projection_accesses.*.{access,phase,observer,reference,failure_argument conditional,position/obtained_reference conditional} | E3-e,h |
| all | nested | site definition/occurrence/site; paid_event adds visit,activation,commit_ordinal; origin adds visit,activation,origin; header kind,arity or choice/count/alternative; result/payload_source kind,reference | E3-c,h |
| none | none | init | no deciding sentence found |
Audit: E3-h object table, private-event table, source table, fragment table, prices, width evidence, Stage, primitive, structural lines and public projection were each read against these groups. E3-e adds structure/public details; exact path-by-path completeness of the executable classifier is NOT ESTABLISHED. In particular E3-h refers to REF and a contract for some nested duties, unavailable as separately bound inputs. Unknown keys have only a consultation hint, never a claimed clause.
