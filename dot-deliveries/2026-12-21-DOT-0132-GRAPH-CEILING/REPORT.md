# Verdict: SEALED — bounded desk agreement

**INFERENCE (author evidence).** The four completed-result graph payloads are **60, 225, 225 and 574 UTF-8 bytes**, with discovery lower bounds **1, 11, 11 and 24**. All 24 labelled checks matched the precommitted predictions: 8 discovery refusals, 8 emission refusals, 8 exact returns. Five targeted wrong variants were caught. No check was CAPPED. The pinned source maps either rendering refusal to a post-evaluation tool error, not a fuel stop. This last claim is source analysis; actual Loom execution is **NOT RUN**.

Public LoomLang pin: ``928720a550f0a51cc93b88a417163b16562f5a94``. All four allowed public blobs matched the exact raw SHA-256 bindings in [INPUT_BINDINGS.json](INPUT_BINDINGS.json). No other source contents were used.

## Premise and source behavior

**SOURCE.** ``compiler/src/value.mli:1–20,26–34`` describes immutable values in one store scope, natural/tuple/builtin-none kinds, zero-based field access, content equality with collision checks, and snapshots of ordered tuple fields. We use that milestone-B carrier only: mathematical naturals, builtin none ``N``, and finite tuples ``T(...)``. A stored ``N`` is a real field value, not an absent slot. The source-based model takes the interface’s equality and local fingerprint contract as given; it does not inspect either implementation. Natural decimal strings are canonical here per ``compiler/DRIVER.md:25,43``; the emitter calls ``Natural.to_decimal`` (``compiler/src/run_record.ml:173``).

**SOURCE.** ``compiler/src/run_record.ml:129–159`` uses ``Value.equal`` and ``Value.hash`` in the seen table. On a first visit, count the node, assign the next ID, and enqueue it for ordered emission **before** descending. The stack saves the parent’s next field; each field is counted before visiting its child. Seeing the same child again skips adding or expanding its node, not counting the incoming field. The fields of a shared tuple itself are expanded once. ``run_record.ml:160–184`` iterates the discovery queue and emits every tuple field in its original position. IDs are quoted decimal strings (``run_record.ml:34,167–179``), not numeric JSON literals.

**INFERENCE.** The first visit is the least lexicographic zero-based field path to a content value in the unfolded root, with a proper prefix before its extensions. If an occurrence of a shared tuple is skipped, every one of its descendant paths is later than the same suffix from the tuple’s first occurrence. Thus skipping it cannot change the first path of a descendant. Ranking the first paths gives the same IDs as the stack, without using a seen-during-traversal numbering algorithm. This reasoning assumes finite acyclic constructor values. A weaker promise that the graph decodes to the same value would allow renumbering nodes, or even storing multiple copies of equal nodes; here ``DRIVER.md:43`` expressly proposes preorder, equality deduplication and every field position. The exact split between refusal during traversal and refusal during emission is a property of this implementation, not a separate public distinction in the driver record.

## Predicted exact bytes

**INFERENCE.** Let ``E=T()`` and ``S=T(7,N)``. An entry ``i:v@p`` means ID ``i`` for the content ``v``, first reached at field path ``p``; ``ε`` is the empty path. The four full compact payloads were written literally, with IDs and expected limit rows, in [PREDICTIONS.json](PREDICTIONS.json) before running the checker. The synthetic immutable inputs are in [FIXTURES.json](FIXTURES.json).

| Root | First visits in ID order | Tuple references in position order | Nodes n | Fields f | Early bound M=n+f | Exact bytes L |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| E | 0:E@ε | 0→[] | 1 | 0 | 1 | 60 |
| U=T(S,S,7,E) | 0:U@ε, 1:S@[0], 2:7@[0,0], 3:N@[0,1], 4:E@[3] | 0→[1,1,2,4]; 1→[2,3]; 4→[] | 5 | 6 | 11 | 225 |
| V=T(E,7,S,S) | 0:V@ε, 1:E@[0], 2:7@[1], 3:S@[2], 4:N@[2,1] | 0→[1,2,3,3]; 1→[]; 3→[2,4] | 5 | 6 | 11 | 225 |
| W=T(0,1,2,3,4,5,6,7,8,9,10,0) | 0:W@ε; for j=0,…,10, ID j+1 is natural j @[j] | 0→[1,2,3,4,5,6,7,8,9,10,11,1] | 12 | 12 | 24 | 574 |

The exact graph shell is 21 opening bytes plus 2 closing bytes, with ``n−1`` commas between nodes. With ``d(i)`` decimal digits in ID ``i``, a none node is ``23+d(i)`` bytes; a natural of ``p`` decimal digits is ``39+d(i)+p``; a tuple with references ``r₁,…,rₖ`` is ``36+d(i)+Σ(2+d(rⱼ))+max(0,k−1)``, including the quotes and field commas. These are ASCII bytes, hence also UTF-8 byte counts. The per-node sums in ID order are ``37``; ``52+44+41+24+37``; ``52+37+41+44+24``; and ``86+(11×41+3)``. In W, IDs 10 and 11 add a byte each in their declarations and a byte each where referenced. The natural ten adds one **different** byte in its decimal value. W’s final reference to natural zero does not introduce another node or change its ID.

**INFERENCE.** For the source’s weak but safe bound ``M``, pick a distinct opening-brace byte from every node and a distinct opening-quote byte from every field reference, so ``L≥M``. For limit below ``M``, the next count at the ceiling refuses before incrementing. At ``M`` discovery can finish; emission can still refuse. For this finite carrier and in the absence of host failures, every append is whole-chunk: one fails exactly when it would make buffered bytes exceed the ceiling (``run_record.ml:136–163``). Hence the graph returns iff ``L≤ceiling``. No graph is returned after a failed append. All tested decimal limit tokens are small enough to be exact host integers; ``run_record.ml:36`` also has a host-max fallback for limits not representable by ``int_of_string_opt``, outside the cases tested here.

## Actual 24 labelled results

**INFERENCE (bounded model run).** ``D`` is discovery refusal and ``X`` is emission refusal. ``X a→b`` is buffered bytes before the failed chunk and the would-be total after it. ``OK n`` returns exactly ``n`` bytes. Each cell is one check, with its numeric limit shown first; the two zero-limit labels for E remain distinct.

| Root | zero | M−1 | M | L−1 | L | L+1 |
| --- | --- | --- | --- | --- | --- | --- |
| E | 0: D, root node | 0: D, root node | 1: X 0→21, graph open | 59: X 58→60, graph close | 60: OK 60 | 61: OK 60 |
| U | 0: D, root node | 10: D, new E at [3] | 11: X 0→21, graph open | 224: X 223→225, graph close | 225: OK 225 | 226: OK 225 |
| V | 0: D, root node | 10: D, field [3] to existing S | 11: X 0→21, graph open | 224: X 223→225, graph close | 225: OK 225 | 226: OK 225 |
| W | 0: D, root node | 23: D, field [11] to existing zero | 24: X 21→27, node open | 573: X 572→574, graph close | 574: OK 574 | 575: OK 574 |

In particular, U and V reach the same bound and length but refuse at different **kinds of discovery event** at ``M−1``. At ``L−1`` the two-byte suffix ``]}`` is rejected as a unit; only ``L−2`` bytes have been buffered. [GRAPHS.json](GRAPHS.json) records the count split, event, stage, path or failed chunk lengths, and exact success payloads. For every refusal, ``returned_byte_length`` and ``payload_utf8`` are both null. Buffered-byte counts are desk diagnostics, not bytes returned by the model or fields promised by the driver.

## Small separating witnesses

**INFERENCE (bounded model run).** The first three controls use the same U and a roomy ceiling of 4096, so success alone cannot vindicate them. For U the correct root references are ``["1","1","2","4"]``, and the correct length is 225. Offsets below are zero-based payload byte positions.

| One changed rule | Actual counter-observation |
| --- | --- |
| Number by breadth first | U discovers E before N, gives root refs ``["1","1","2","3"]``, and differs at byte 69 despite returning 225 bytes. |
| Give a fresh ID at every child occurrence | U produces ``["1","4","7","8"]`` with a second S node and fresh descendants; first difference byte 61, length 379. |
| Drop repeated references within a tuple | U’s root loses its second S slot, giving ``["1","2","4"]``; first difference byte 61, length 221. |
| Count the transport LF as graph bytes | At E’s limit 60 the graph fits; adding LF would request byte 61 and the mutant refuses at that extra chunk. |
| Reject an append that fits exactly | At E’s limit 60 the two-byte closing chunk would reach exactly 60; the mutant refuses after 58 bytes instead of returning. |

For size intuition, T(T(7),N) already separates left-first DFS from breadth-first discovery: DFS numbers 7 before N and breadth first does the reverse. T(E,E) already separates shared node IDs from fresh-occurrence IDs or duplicate-field omission. These are desk illustrations only; the executed controls above use the four prescribed fixtures.

## Driver trace and exclusions

**SOURCE.** ``compiler/src/driver.ml:7–11,27–32,44–47`` treats a canonical nonnegative limit, including 0, as a valid override. At ``driver.ml:123–143`` the driver uses one store, stores the meter, and calls the evaluator with the entry callback. On ``Error stop`` it reports the meter stop; on ``Ok value`` it switches phase to ``report`` and calls ``Display.render``. Its ``Value_limit`` handler returns ``Tool_error "tool.value_limit"`` with only ``evaluation_status="returned"`` in facts.

**INFERENCE.** If the completed evaluation reached entry and the ensuing record encodes/writes normally, that limit result keeps the existing meter and completed execution fields: ``started=true``, budget and the used/remaining balances from the same meter, with no additional evaluation debit. It reports ``status="tool_error"``, ``code="tool.value_limit"``, ``value=null``, ``invoice=null``, and a null location (all three ``at`` members null), and exits 4. It does not become a refusal before entry or an ``out_of_fuel`` stop. On render success the record is ``returned/value.returned`` with the raw graph inserted, exit 0. See ``run_record.ml:38–39,59–74,97–125`` and ``driver.ml:135–158``, consistent with ``DRIVER.md:39–43``. No particular numerical meter balance is claimed for these unexecuted roots.

**SOURCE.** The ceiling concerns the opening to closing graph brace. The enclosing report and its LF are outside it (``DRIVER.md:25,43``; ``run_record.ml:124,165–184``; ``driver.ml:145–147``). Host allocation/stack faults and record encoding/writing faults are distinct paths (``driver.ml:110–114,149–177``); neither they nor transport checks are modeled as graph size. No allocation, evaluation, driver, native, integration, historical fixture or build run was performed. No claims about release, installation, all values, exact heap use, or independent review follow from these runs.

## Reproduction and standing

**INFERENCE (author evidence).** [PUBLIC_INPUTS.log](PUBLIC_INPUTS.log) gives clocked clone/pin/blob checks. [PREDICTION.log](PREDICTION.log) binds the fixture and exact predictions before the first check. [CHECK.py](CHECK.py) is Python standard library only. Its full-path oracle uses a reversed child enumeration, sorted paths and the standard JSON encoder; the second model uses a seen table, explicit traversal and incremental byte chunks. They share the synthetic input and content-key construction; neither is proof of the repository runtime. [CHECK.log](CHECK.log) records a byte-identical repeat after tightening the mutant assertions. The command from the delivery folder (choose a fresh output filename) is:

```sh
prlimit --as=1073741824:1073741824 -- python3 -B ./CHECK.py --output GRAPHS.replay.json
```

The final invocation had 34 serial render calls: 24 labelled calls and 5 healthy/mutant pairs, plus 4 non-render path checks. It used Python 3.12.16 and util-linux prlimit 2.41.5; the public clone used Git 2.56.1. Executed ceilings were 32 nodes, 64 fields, 4096 buffered payload bytes per case, and 1 GiB soft and hard process address space. The actual maxima across render calls were 12 nodes, 12 fields and 574 bytes. 0 mismatches, 0 CAPPED. No unrun selections are counted as passes.

**PROPOSED.** A reviewer who did not produce these fixtures or models can independently enumerate the left-first first paths and sum the literals and digit widths before interpreting ``GRAPHS.json``, without executing the author checker. Use E at ``L`` and ``L−1`` and U/V at ``M−1`` to distinguish exact acceptance from the internal count frontier. Independent review is **NOT RUN** and no reviewer was contacted. There is no proposed production change or open-item closure.
