# Independent 0549 reader — original isolated checker RETURN; new patch not reviewed

SOURCE: PAPER.md SHA256 b40265204d6525d6df53cae7450b106e849862f61e281c8a431de167c9d4f80c. Exact bound base check_image.py SHA 0b3b5029ee8d45fd86efd028b5fdf2fdb2ce8fb4fad136ca469eefdeb1301824 and seven edition-four-whole patch SHA records all reverified. Reconstructed only the named path with all seven ordered git apply --include=compiler/m2/machine/check_image.py --check then apply, in own reader-stage. Reconstructed SHA bec0217433111f16574c69a29e669d49716c1a0e43b8d1f0ca2f8ce7323d263f (same bytes as original 0545 local source). No new lead patch/results inspected. Freeze expectations and executable probe SHA before run. Python -B, 1GiB virtual memory, 10s timeout, exit0. No C build, no native program or full image/PE gate; symbolic decoded instructions only. Actual checker functions AST-extracted exact from bound source with local require/agree raising on same bool/equality. The synthetic member has only the checked control fragment (no full ABI entry/argument ownership), with cleanup loop shaped to original gate; a finite cleanup ranking is an independent prerequisite not proved by this panel.

## Every-path obligations

Every reachable driver predecessor to a member dispatch, lost, or normal return must carry initialization bit=true, established once before any of them; branch merge with false and true cannot take true as shared fact. Driver dispatch site and target same approved lane, zero site returns true and cannot call another member. Helper result edge must remain correlated to its own test, not just matching instruction names. On successful member return, driver loop restarts with initialized copy state, not an arbitrary state. On refusal, all exits produce false and no call or infinite silent loop; lost preserves returned helper Boolean. Driver address/room/other parameters require independent dataflow, as paper correctly limits.

Every reached a1_tail helper is a *quote/payment attempt* until its success edge: failure cannot release binder owners as successful transfer or reach a1_hand. A true result creates pending site and release ordinal list, only prescribed releases may advance on success; any release failure cannot then hand. A successful hand at the same site consumes pending fact, followed exclusively by terminating true return, with no helper calls. Pending successful tail must not take unclassified cleanup/ordinary return before transfer. A failed hand exits by appropriate refusal/cleanup, no true return. A normal paid call similarly carries successful step fact, not merely adjacent syntactic step. Open depth, argument source/reference/order/cell identity and origin cannot be established by the original body's r8 numeric site check alone. A fixed synthetic release sequence is evidence for local ordinal structure, not dynamic ownership. All silent paths require termination and path-specific return, not merely seeing ret somewhere and one expected register write on some other path. A successful member call is an allowed loop edge only with maintained dispatch invariant. Any cleanup cycle needs named finite local ranking/external verified premise.

## Frozen original check: 14 offers

| Case | Desired local decision | Actual original | Explanation |
|---|---|---|---|
| D0 healthy | ACCEPT | ACCEPT | carry, dispatch, success reread, refusal 0 |
| D+ inverted helper result | ACCEPT | ACCEPT | equivalent xorl $1,%eax; test; je recognized by Body.answers |
| D+ harmless forward diamond | ACCEPT | ACCEPT | both paths reach same initialized dispatch before compare |
| D1 skip carry | REFUSE | ACCEPT | 221/227 has no per-path carry bit; global 234/266 |
| D2 lost helper forced true | REFUSE | ACCEPT | 249 silent_end no answer requirement |
| D3 refusal may spin | REFUSE | ACCEPT | 208 existential ret, not universal termination |
| D4 wrong site | REFUSE | REFUSE | way of a driver at 241 |
| M0 healthy | ACCEPT | ACCEPT | true tail, ordered [1,0], hand true returns; cleanup local shape |
| M+ equivalent tail branch | ACCEPT | ACCEPT | jne success; jmp cleanup |
| M1 tail refusal transfers | REFUSE | ACCEPT | 332–334 (tail state creation occurs at call, not at successful edge); 343–346 forks both branches without helper-result condition |
| M2 successful paid tail bypasses transfer and returns true | REFUSE | ACCEPT | 302–303 RETURNS ignores pending, global paid and moved sets 349–351 matched by other path |
| M3 refuses release yet transfers | REFUSE | ACCEPT | 340–341 appends ordinal at helper call, not success edge; branching ignores actual result |
| M4 reversed release order | REFUSE | REFUSE | order of the releases before a jump, sequence mismatch |
| M5 hand success may spin | REFUSE | ACCEPT | 320 uses silent_end; only existential return at 208, bypasses main DAG |

All predictions matched. 5 healthy/unusual accepts and 9 required negatives, 2 detected, 7 accept in isolated original body checker. This does not imply full gate acceptance, nor establish safety of an actual mutated native image. Driver loop/data provenance and normal-call payment/cleanup/origin are additional obligations not fully probed. For fixes, require every negative reject and all unusual positives retained (or explicit OUTSIDE unsupported grammar, not false semantic fault). A branch with unchanged state and harmless forward diamond is not a failure merely because multiple paths exist. Inverted Boolean result handling and opposite branch orientation likewise. A separately verified cleanup ranking can be assumed, not proved by a global existence of an exit. Exact digests and verdicts in reader-probes.log; source verification, commands and synthetic cases in reader-probes.py/reader-freeze files.

RETURN original local checker only; no verdict on lead's repair or whole compiled gate.
