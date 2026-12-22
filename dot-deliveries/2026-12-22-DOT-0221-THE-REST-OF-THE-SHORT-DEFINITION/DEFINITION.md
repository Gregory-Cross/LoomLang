# Unified evaluator (PROPOSED logical trial; not installed semantics)

SOURCE is the separately pinned 0207 DEFINITION-CORRECTED.md, amended in
order by 00–06 in this packet. See the cited clauses there; no later source
edition or native implementation is assumed. These rules compact the frozen
stages; they do not silently change them.

1. Val is the disjoint least carrier of naturals, finite ordered tuples and
   admitted (choice identity, ordinal, payload). A name is not content.
2. A resolved start gives finite definitions of positive arity, ordered
   written occurrences and distinct binders; entry is plain unary, and each
   call has target arity exactly. Definitions have a root expression or
   ordered heads. The catalogue, offered singleton, context, finite grant,
   observer's selected site/visit and optional hook are given.
3. Admission is a separate judgment: all identities, catalogue paths, choice
   count/ordinal, head/scope/arity and schedule must be valid. Count independent
   grounds, including unreachable definitions. No entry on refusal; B14's
   screened direct or let-mediated analysis operand is tool-error, not paid
   refusal. The implemented screen covers the frozen cases, not the reader.
4. State is K initial/remaining pairs, ordered L, content→name and inverse
   maps, run-wide visit counts, next activation and formed-name ordinals,
   pending continuations, used call witnesses, selected sample or absent.
   Initially no activations, visits, debits, holds or actions. Seed from
   admitted rooted closure and naturals, including canonical zero and missing
   empty tuple/option-none. Builtin order/3, truth/2, option/2; no hidden
   formation of all case values. Seed names abstract tagged identities.
5. Evaluation is ordered; obtain each child as (name, origin) under caller
   activation, with completed positions and contributions as applicable.
   Any stop suppresses later children and parent quote. Return preserves
   ordered aliases. Origin is a paid ordinal, or licensed bare structural
   origin with its paid supplying witness. Commit prefix is ordinal count.
6. Q allocates the next visit at the written site (including entry or
   chosen implicit-test site). Record operands, source and pre-pair. Hook
   before Quote stops with no request/debit. For a reached ordinary call
   assign distinct, earlier supplying Commit ordinals injectively across
   all such calls before Quote; tests are exempt.
7. Q for known quote (w,c): record both exact deficits, WorkCheck if c=0,
   PairCheck otherwise. If either deficient, stop work-primary, no hold,
   stage or debit. Otherwise FullHold. Positive w at every Commit.
8. Q for natural add/sub: check w first. When short, record possible size
   interval S and deficit interval max(0,S-C); singleton fixes exact
   request/deficit where applicable. No sizing result. Otherwise WorkHold
   then size result. If C deficient emit ConstructionCheck, release once,
   stop construction with no debit. Success has no separate arithmetic
   ConstructionCheck row; upgrade to FullHold.
9. At FullHold hook stop records outstanding reservation, releases once,
   no stage or debit. Otherwise stage deterministic effect privately,
   Commit once, debit q and publish effect; a formation uses existing name
   on hit or fresh ordinal on miss, paying fully either way. A read selects
   existing name. Record selected Commit debit and post-pair. At Commit
   hook preserve publication/paid prefix, stop before continuation.
10. Entry Q((1,0), bind sole input), activation absent at event. After
    Commit open activation 1. No second body fee; normal terminal returns
    its result. Literal/local Q((1,0), select admitted/name binding).
11. Let evaluates initializer; extend current environment with its name,
    record binding and origin structurally; forward body's result. No fee.
12. Tuple: h(n)=bits(n), bits(0)=1; h(tuple or case)=1. For j fields retain
    h at each child's return, s=sum h counted per position. Q((s+j+1,j+1),
    form tuple). Case: resolved choice and ordinal, after payload return
    Q((h(v)+2,2), form tag/payload). Both formations use shared name rule.
13. Get(t,i): obtain both, Q((h(t)+h(i)+1,0)). Wrong kind selects none.
    Natural index into tuple arity j records funded position decision even
    if j=0 or bits(i)>bits(j) suffices from headers; inside i<j selects
    field, outside returns none. No out-of-range slot read. Length(t):
    tuple j → Q((1+bits(j),bits(j)), form j); wrong kind Q((h(t)+1,0),none).
14. Natural binary widths a,b,m=max(a,b), p=bits(2(a+b+2)).
    Add w=a+b+3(m+1)+4p, result x+y. If work short, S={a+1} if a=b≥2 else
    [m,m+1]. Sub w=a+b+a+4p+2(m+1), result max(0,x-y); S={1} for a<b;
    [1,max(1,a-1)] for a=b; [1,a] for a=b+1; [a-1,a] otherwise.
    Funded natural operations use rule 8, then form. Wrong kind for either
    or Compare Q((h(x)+h(y)+1,0),none), no sizing.
15. Compare naturals Q((a+b+3+4p+1+2m[a=b],2), form order.0/1/2(empty)
    reflecting <,=,>). Under hold widths differ → width witness; otherwise
    descend paired digits until unequal or through zero. Equal name no
    price shortcut.
16. Analysis records entry, obtains subject in incoming activation. Matching
    choice and mapped ordinal binds existing payload at named branch binder
    then selected body; matching choice and unmapped ordinal uses else
    without binder. Outside choice yields none, not else, no charge, bare
    origin tied to subject's paid witness. Body forwards its producer.
    A subject cut/host-stop appends structural subject cuts inner-first;
    failure propagates unchanged.
17. Call obtains all written arguments before Q((1,0), ordered name binding).
    In proposed guard trial only, interpose rule 20 before written Q.
    On success transfer to fresh activation; caller's result origin is its
    call Commit. No second entry or return charge; metadata on a work-
    refused call to ordered rules shows selection unreached.
18. On a rule-target transfer try each complete head in order, positions
    left-right; variable binds existing ref, tag pattern reads tag then
    payload if matching; no subpattern requires empty payload. Discard
    tentative bindings on mismatch. First whole match installs only its
    resolved head bindings, evaluate body. Record ordered attempts/read
    paths. Any all-variable head suffices for coverage; otherwise coverage
    unestablished here. No match yields nearest incoming call failure,
    ordered actual contents including duplicates, held empty; no extra fee.
19. Whole-result direct self-call, through root/let-body/selected continuation,
    pays Q then replaces activation and environment simultaneously; preserve
    caller creator for return, latest incoming locus for failure, all visits
    and paid assignments. No replacement under argument/subject/initializer.
    Tail replacement is logical, not actual storage or stack evidence.
20. Guard trial (not E3): after operands, inspect unknown membership positions
    in increasing order then ordered target conditions. Supplied test function
    of one/two arguments pays (1,0) at derived site, fresh activation, reused
    refs without assignment. Only truth.1(empty) proceeds; truth.0(empty)
    gives guard failure at test's call with target and complete args, no
    written call Quote. Missing/malformed verdict outside selected domain;
    test's own cut/failure unchanged. Result-check map excluded.
21. Structural phases are free: no bought action, use-once holdings or later-
    readable state. A terminal propagates unchanged except licensed
    structural cut records; no new value/charge on failure.
22. Record exact normalized schema in RECORD-CONTRACT.md. All vectors ordered,
    fully recursively normalized. Pending context A-specific extra evidence;
    structural records not actual physical-access probes. Logical names and
    activation ordinals not byte IDs. Normalized arithmetic widths are
    interval evidence; they do not assert the actual symbolic-byte spelling.
23. Ordinary projection contains full value or primary axis/cause or named
    failure and args, empty action/state. Linked-exact adds selected Commit
    local debit/post-pair, or zero/final pair when no selected Commit.
    Selection's availability not final balance if subsequent debits.
24. Admission/tool refusal is not evaluator terminal. Logical publication
    assumed healthy. Actual canonical-byte grammar, capture provenance,
    exact ground completeness, reader correspondence, native access and
    recovery are separate obligations.

Standing: rules 1–24 are a mathematical presentation of the frozen chosen
fragment and only that fragment. The positive-work tariff, failure rule and
finite syntax are premises in PROOFS.md. No actual comparison of runtime
captures made. CHOSEN.md lists the material choices and first open cases.
