# Frozen new printed-form inventory (before checker edits)
SOURCE: final last-lines-four series, compiler/m2/machine/{calls.py,arms.py,a1_emit.py},
runtime/a1.h,a1_runtime.c,a4_event.h, edition E4 read pages.
- Build envelope: optional LOOM_A4 1 in the exact complete production prefix
  (other defines LOOM_A1/A2/A3, A1_DEPTH64,A1_FILL0). Profile a4-pair,
  image edition 4; check against supplied source context; no mixed prefix.
- Seven opcode words MUL DIVMOD SHL SHR AND OR XOR in node column op
  (a1.h row enum; a1_runtime step dispatch delegates to a4_event); binary
  ordered children, correct operation/site/definition/literal/arity, source
  P2-3 binding, args pointers and zero-unused fields. Not seven new C helper
  call spellings: standard a1_step; pricing/formation delegated to runtime.
- Node row 20 columns unchanged: occ,site,literal,op,left,right,parent,
  position,definition,callee,arity,binding,dest,args,formals,binder_site,
  choice,alternative,arms,heads. Runtime reads these for visits, access,
  calls, matching, release, price and records. Require exact source and
  derived relationships, zero placeholders, distinct rows, ordered children.
- Rule support (already E3, absent old independent checker): RULES row
  choice=param count, alt=rule count, ordered rule body args, heads pointer;
  tags table two fields choice index/tag; heads table tags offset/depth,
  binder cell/name with exact sentinel and offsets; ruled image root list;
  runtime match and record helpers. Ordered tags and patterns and lexical
  scope identity from source, no repeated binders or conflicting cells.
- Existing E3 table fields retained in E4: image 31 fields, subject/profile/
  definition/binder/nodes/count/capacity/tickets/visits/projection/sets/
  positions/set_count/position_count/written/written_count/choice_faults/
  edition/declared/declared_count/choices/choice_count/spoiled/spoiled_count/
  report/first/subjects/subject_count/screened/ruled/ruled_count. Source
  entry and binder always compared, P2-3 exact digest; table shapes/lengths,
  sentinels, exact first map, ordered literal roots and choices, aliases,
  capacities, no unexpected pointers. Report-only and screened images
  classified outside initial active execution domain, not silently accepted.
- Last-place E4 groups: static group_N driver signature; local pass array
  and a1_carry width, do/while over r->handed, ordered if/else-if call
  selection with matching same call number and definition_N, final lost
  refusal, true return. Runtime a1_carry and a1_hand, a1_close and waiting
  origin; derive groups by connected components of cross-tail handovers;
  exact driver numbering, ways set and order, room=max call arity.
- Non-root bodies in cross-tail positions: tail preparation, release
  exited lexical binders inner-first and formals reverse, a1_hand(...,pass)
  then true return. Self tail still jump to body; root never hands over.
  Ordinary call may route via group only if callee can hand; root/entry
  wrapper and body call identities, ordered pass/clear cells, stack guard,
  close/return/move, unwind/project exact.
- Frame/capacity: body frame cells and slot mapping, group room and
  cross-tail no-new-frame relation. Recompute waiting and handover closure,
  max per-depth chain 64, ticket +1, sets, positions, open subjects.
- Four diagnostic functions remain closed grammar; labels contribute only
  diagnostic reporting, not ordinary paid records. Compare shape and
  index/call labels; any unverified diagnostic wording is explicitly not
  covered by the successful abstract record judgement.
- No C execution of changed text. Trust fixed runtime/helper semantics,
  compiler/toolchain and preprocessor environment, authoritative admission
  with same observer, no hidden support files, no claim native behavior.
