# Independent 0564 five-text hand reader — 50 predicted ordinary lines (not native results)

SOURCE: read only p0.c–p4.c, p0.offer.json–p4.offer.json, E4 EDITION.md (5440d50502ef9ba8426cb838e4b23d4e1c5d4c32b8209ac34f6b3fe1781f7c04), MEMBERS.md (39e18a14361c4aa9096349ac11d457a47d122ad76e9e2dc8590042eba00accc6), DIVISION-PRICE.md (b037d68cc28232921b4eff1937ea87c1c7099efb8ccab8e71981be33b8570e46), and base E3 EDITION.md (08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc), all page hashes independently matched current manifest. No source AST, compiler/evaluator code, lead implementation, expected output, truth labels or native execution. All record fields are hand-derived from C rows and page schemas; reader-hand-format.py repeats specified fields, accumulates pair subtraction, canonical-serializes and hashes the handwritten values. No actual private records written, only digests of these synthetic expected lines. Scope these 5 funded, unmarked, ordinary runs only.

## Hand derivations

C row 0 is d.entry, binder d.p, offered h→v0, profile a4-pair. Ten a1_step rows: entry,x,y,p0,l1,l2,p1,l3,p2,root. No calls/let/analysis/rules and no structural lines. Releases and move/projection do not add priced records. Visit1 for every row; activation=null on entry line but paid event activation1; every other activation1. Each row commits; the public projection is line11, outside first10. All exact grant (100000,10000); no stop/refusal. Pool no zero; start_context canonical_zero absent. Copy offer context, offered ["h"], selection ["d","p0",1], grant object, admitted_input "v0", choices {"option":2,"order":3,"truth":2}, entry "d", meaning_manifest {"head_coverage":{},"possible_effects":[]}.

All five: entry, local x and each literal read cost (1,0); entry Stage binds d.p to v0 with bound_by_commit1; local Stage reference v0 and source bound_by_commit1. Literal references are the same pool labels as written. All formed names fresh even if result equals pool value or earlier formation.

Primary row d.p0, exact calculated headers and quotes from E4-b:

| run | op operands | a,b | R,p,T,γ | w,c | result | formed result |
|---|---|---|---|---|---|---|
| p0 | mul 3,2 | 2,2 | 4,4,36,12 | 56,3 | 6 =110 | F1 |
| p1 | divmod 13,3 | 4,2 | 8,5,46,25 (B3,K3) | 85,7 | q4(100),r1(1), tuple | F1,F2,F3; result F3 |
| p2 | shl 1,4 | 1,3 | 8,5,20,11 | 43,5 |16=10000 | F1 |
| p3 | shr 40,3 near | 6,2 | 4,5,20,6 | 38,3 |5=101 | F1 |
| p4 | and 13,6 | 4,3 | 3,5,20,4 | 34,3 |4=100 | F1 |

Fj means ["formed",j]. w=a+b+R+T+γ. p1 B=3,K=3,T=3+3+8·5=46, γ=3+3·4+2+8=25, c=3+3+1=7. Divisor classification positive/validated-width divisor v1. p2 b=3,R=a+(2^b−1)=8, actual width1+4=5. p3 b2≤bits(a6)=3, l=2 so R=max(1,6−2)=4, c=6−3=3. p4 R=min(4,3)=3,γ=R+1=4. All sized with WorkHold and SizePass; p3 near, no header_size. No division zero or shift zero. Primary Quote.requested [w,null], line requested [w,c]; no ConstructionCheck because fits.

| primary | SizePass digit_ranges (operand: first→last,sweep) | Stage emission |
|---|---|---|
| p0 | 1:0→1 column; 2:0→1 column | [] |
| p1 | 1:3→0 dividend; 2:0→1 divisor | []; SizePass/Stage widths quotient3,remainder1. Stage natural_stages F1(4,width3),F2(1,width1), tuple F3 slots F1,F2, construction7 |
| p2 | 2:2→0 amount | 1:0→0 copy |
| p3 | 2:1→0 amount | 1:3→5 copy |
| p4 | 1:2→2 column; 2:2→2 column | 1:0→2 column;2:0→2 column |

Secondary d.p1 multiply 2*1 (all five) a2,b1,R3,p4,T35,γ8,w49,c2, result 2 binary10. SizePass operand1 0→1 column, operand2 0→0 column; Stage []. Third d.p2 OR 2|3=3 all five, a2,b2,R2,p4,T16,γ3,w25,c2. SizePass each 1→1 column; Stage each 0→1 column. Tuple root contributions h(first),2, where h(first)=3,1,5,3,3 respectively; pair (h(first)+5,3). p1 div result **tuple contributes 1**, not aggregate7. Formed IDs primary/secondary/OR/root = F1/F2/F3/F4 except p1=F3/F4/F5/F6. Result tuples respectively ⟨6,3⟩, ⟨⟨4,1⟩,3⟩, ⟨16,3⟩, ⟨5,3⟩, ⟨4,3⟩.

## First ten lines (compact hand ledger)

Each entry is cumulative committed_pair after that line; before balance is grant minus preceding cumulative pair, settled grant minus current. All debit_attempted true, attempted_debit=event_debit=requested=latest_debit cost, deficits [0,0], phase Commit, outstanding [0,0]. Commit ordinal=line index, prefix before=index−1, after=index. Pending arguments, holds_released, held_account, request_prefix, trail_prefix empty. holds_reached is [[w,c]] or for arithmetic [[w,0],[w,c]]; holds_consumed [[w,c]]. Exact common fields, Stage publication, terminal and fragments reconstructed using MEMBERS tables; see serialization script, no author's output used.

| line | site | p0 | p1 | p2 | p3 | p4 |
|---:|---|---|---|---|---|---|
|1|entry|1,0|1,0|1,0|1,0|1,0|
|2|x|2,0|2,0|2,0|2,0|2,0|
|3|y|3,0|3,0|3,0|3,0|3,0|
|4|p0|59,3|88,7|46,5|41,3|37,3|
|5|l1|60,3|89,7|47,5|42,3|38,3|
|6|l2|61,3|90,7|48,5|43,3|39,3|
|7|p1|110,5|139,9|97,7|92,5|88,5|
|8|l3|111,5|140,9|98,7|93,5|89,5|
|9|p2|136,7|165,11|123,9|118,7|114,7|
|10|root|144,10|171,14|133,12|126,10|122,10|

Pending construction frames: line1 none; lines2–4 root tuple child p0 position1 completed[] contribution_reads[]; lines5–9 root child p2 position2 with completed operand p0 (paid_event ordinal4, fresh primary ref) and its contribution above; line10 none. Pending primitives: lines2–3 d.p0 child x/y positions1/2 (line3 completed x paid ordinal2), line4 none; lines5–6 d.p2 OR child p1 pos1 plus inner d.p1 MUL child l1/l2 positions1/2 (line6 completed l1 ordinal5); line7 d.p2 pending first child p1 only; line8 d.p2 second child l3 with completed p1 ordinal7; lines9–10 none. All written child-site objects have definition d, occurrence and d.occurrence; supplier paid ordinals are actual line indices. Each root frame stays while nested operation completes, but event never lists its own open frame.

## Canonical line digests (predicted bytes)

50 individual lines with length, SHA256, debit and committed pair in reader-hand-digests.log; reader-hand-format.py SHA256 f0ba31c402666f36fa6e281ef920f919e7a30e26fc66aadf12d3d3b2f14ab487. Combined first ten LF-terminated lines:

| Run | Bytes | SHA256 |
|---|---:|---|
| p0 | 25752 | e785d932aa78d9d9ce4047fd2fafc0c7ea5d71cee32592e48b6ba789ab305a45 |
| p1 | 26463 | 623fab871782e6dd5554dccd6a84d9a531b036a61b4593a57783cf15ff5a7bde |
| p2 | 25825 | 0f8bb47e1b21b936f5d6d7fa8db50e5d750877ce703de874a24c662a675ad0a2 |
| p3 | 25809 | 41925f4d78cdce8745c6a73a11173a7638de1a5059665b97bf145d20dbb2d9e1 |
| p4 | 26016 | 28ec852b424f04b21818bf1b33f82402715af34f870fcfc1568f11ff802b0228 |

SOURCE interpretation nits: MEMBERS common table marks holds_released with blank When but text says “the pair of the Release phase, if there is one”; I interpret this as the list always present, empty if no release, consistent with stated exact members convention. A reader treating “if there is one” as omission would differ beginning line1. E4 size near/far classification uses bits(a), not a; here p3 near in both readings so panel doesn't separate. Entry activation wording “entry has 1 … null in entry's own line” resolves via paid_event table, not genuine ambiguity. E4-c explicitly fresh zero and value names, not equal-value content interning. No claim predicted bytes matched actual writer; lead can compare digests. No whole record (line11)/linked observer or failure/cut/far/zero cases inferred. No actual capture or author's code read; NOT RUN independent native full comparison.
