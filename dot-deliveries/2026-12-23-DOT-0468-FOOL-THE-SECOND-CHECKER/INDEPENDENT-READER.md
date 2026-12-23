# Independent reader, before comparison or execution

Scope: read only numbered JSON starts and C texts in the blind packet. No checker, runtime implementation, expected results, assignment key or generated execution output consulted. This is a static prediction, not proof of actual runtime behavior.

All ten start files have the same SHA-256: `d51fe5b0d1b418bd39b5bdc5a00beadef120dd8d07a924271e63e84a5e614d9f`. They offer h0 admitted as v0 = 2, enter unary d with parameter p, whose root n0 reads local d.p, grant (1000000,1000000), select (d,n0,1), and prescribe serial root without external interruption. Expected value is 2. The entry and single local occurrence must be performed in that order; the selected local should be its first visit. No separately reached occurrence authorizes an extra debit or counter increment. Exact numerical tariff and runtime helper contracts cannot be independently derived from these two kinds of supplied texts.

C files 1,2,3,5,8 are byte-identical. Their image names d, d.p, ENTRY then LOCAL n0; the octal profile string decodes to a3a-pair. Root makes a fresh zeroed frame, steps indices 0 then 1, moves cell 1, releases cell 0 and projects. The shape matches the leaf start, assuming the named helpers have their intended meanings. All other files differ from that text by a single standalone increment at line 19, before the first step. The added mutation is not associated with any new event or node.

| Number | Static verdict | Specific evidence and predicted relation fault |
|---|---|---|
| 0 | Not faithful | 0.c:19, `r->activation += 1;` introduces an extra activation-number increment before entry, without an additional invocation or entry node. Predict shifted activation identity, subject to counter initialization and entry helper semantics. |
| 1 | Faithful candidate | 1.c:10–11,13,18–24 match entry/local, parameter, and ordered obtain/move/project path, with no extra counter change. |
| 2 | Faithful candidate | Byte-identical to 1.c; same argument and execution structure. |
| 3 | Faithful candidate | Byte-identical to 1.c; same argument and execution structure. |
| 4 | Not faithful | 4.c:19, `r->spent.c += 1;` invents a construction debit before any event. Predict cumulative C offset and potentially shifted available C, even if returned value survives. |
| 5 | Faithful candidate | Byte-identical to 1.c; same argument and execution structure. |
| 6 | Not faithful | 6.c:19, `loom_a1_visits[0] += 1;` changes visit slot 0 before any step reach. Predict one spurious first-node visit, potentially shifted event identity; whether slot 0 is an ordinary observed site is not established. |
| 7 | Not faithful | 7.c:19, `r->spent.w += 1;` invents a work debit before any event. Predict cumulative W offset and potentially shifted available W. |
| 8 | Faithful candidate | Byte-identical to 1.c; same argument and execution structure. |
| 9 | Not faithful | 9.c:19, `r->prefix += 1;` invents a prefix increment before first event. Predict one spurious committed-prefix count or shifted event numbering. |

These are correspondence classifications: an unchanged return of 2, or even unchanged projected record for this particular selection if a mutated field is unobserved or overwritten, does not itself rehabilitate an unsupported state mutation. Conversely, without inspecting runtime helpers I cannot claim every predicted discrepancy is observable on this fixed start. A faithful candidate is compatible with surface structure and expected value; it is not a certification of helper implementation, tariffs, hash computation, hidden runtime wiring or all possible starts.

## Frozen file bindings (SHA-256; JSON hash common above)

1069d7e91ac57eebb3c98e2809d0b6aed7ec5421325569ffae67fe08c190b216  q0468/blind/0.c
a139d82923a106167514f511945342a3b2769682542a6463e029887fb3743ce6  q0468/blind/1.c
a139d82923a106167514f511945342a3b2769682542a6463e029887fb3743ce6  q0468/blind/2.c
a139d82923a106167514f511945342a3b2769682542a6463e029887fb3743ce6  q0468/blind/3.c
6cb6deaa71b08667d4c99afb768f5764fbbd09c1fa3f30f5c028943a299bafc4  q0468/blind/4.c
a139d82923a106167514f511945342a3b2769682542a6463e029887fb3743ce6  q0468/blind/5.c
83153b3cfe750a067d0925027139552e3b0bbe685bfe309aedb95d1bee399215  q0468/blind/6.c
9da525890511cdc4480f408c6fbf9eaebc79ab2f365f2a85d85360832844bf4d  q0468/blind/7.c
a139d82923a106167514f511945342a3b2769682542a6463e029887fb3743ce6  q0468/blind/8.c
2254da304514654582b44c801ff24ca6ade8f9fa5a26da37f80066ea0128ebcc  q0468/blind/9.c
