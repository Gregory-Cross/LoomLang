# Independent wrong-record attack: RETURN for strict-record claim
SOURCE: I checked the third frozen checker files against third/FREEZE.sha256 (reader.py SHA256 0d38eb2636cf65d77afdfcc3dd6677b3338282dbe427e34db7b0f912bf040d7d). Copied exactly reader, arithmetic, admission to independent/; no author mutation/proof report read. Input archive and all 8 SHA256SUMS verified; all552 start lines match SET.tsv with terminal LF, exact archived record byte length and digest per expected.tsv checked before selection. Attack read itself does not consult expected digests. Used Python checker directly, 4 GiB virtual address cap under shared lock and 120s timeout, completed exit0. One initial harness invocation failed because malformed starts are deliberately present; corrected to LF-only splitting with SET order. No unbound sources, no raw mutated records stored or published.

**Observed 447 independently changed records across 16 attack families: 297 YES (wrong witnesses accepted), 150 NO.** Every healthy base used was accepted, every mutation differs in exact bytes. Selected smallest complete archive records first by original byte count, maximum30 eligible cases per family; both observers may appear. This is not a random sample, not a global minimality claim, not a rate over all imaginable faults. The independent campaign finds no false arithmetic *public result* in attempted same-width arithmetic replacement. It finds many definite false internal witnesses that a strict reader must not accept.

| Mutation, mirrored duplicate fields where necessary | YES/attempted |
|---|---:|
| JSON Boolean in a numeric debit field | 30/30 |
| Wrong refused stop limiting scope (also update repeated stop witness) | 30/30 |
| Extra envelope member on projection | 30/30 |
| Erase rejected-rule history | 14/14 |
| Erase analysis access history | 13/13 |
| Extra arithmetic Stage member, duplicate in Commit publication | 30/30 |
| Erase Get PositionCheck access list | 30/30 |
| Increment reported index read, leave genuine selected result intact | 30/30 |
| Erase Get slot access from Stage and Commit publication | 30/30 |
| Increment reported Get slot index in Stage and Commit publication | 30/30 |
| Wrong Get route in Stage and Commit publication | 30/30 |
| Swap Stage and Commit phases | 0/30 |
| Omit a later record line | 0/30 |
| Duplicate later record line | 0/30 |
| Reorder consecutive record lines | 0/30 |
| Flip low bit of final same-width arithmetic output; change binary spelling, Stage/Commit and public result to agree | 0/30 |

## Exact smallest observed controls and source
SOURCE: control-or-left-cut, ordinary, three lines (3429 bytes of healthy source record). First line replace a numeric pair with two JSON Boolean values of equivalent Python truthiness; checker accepts. Same case line2 wrong limiting_scope, line3 extra outer member: accepted separately. Numeric form is fixed by MEMBERS.md event_debit line34, and type distinction is a schema obligation. Refused stop limiting_scope is literal serial-root at MEMBERS.md 997; final projection exact member table around 1225. These are one-field failures, not alternate acceptable encodings. 
SOURCE: sole-slot, ordinary, five lines (8831 healthy bytes). Line4: all three independently accepted internal Get access and route contradictions, including one wrong slot index repeated consistently in Stage and Commit, while real public result remains correct. MEMBERS.md 566–605 explicitly requires the PositionCheck index access value i and its conditional cardinality. Lines 791–800 and 942–952 explicitly require exact single in-range field access with index i/reference/obtained reference, proper result source and correct route. An omitted access or incorrect one is not a limitation of the page. This semantic witness fault survives even when Stage→publication equality is maintained. 
SOURCE: unmatched-or-l, ordinary, five lines (7382 bytes), line4 deleting rule-rejection history accepted. MEMBERS.md 1078 and 1161–1192 require ordered rejected heads and their evidence. two-arms, ordinary, six lines (7704 bytes), line4 deleting analysis access history accepted, MEMBERS.md 1038 and 1092ff. Arithmetic unknown Stage member on grid-shr-10-11 accepted with publication duplicate, despite exact Stage member table 804ff. 
INFERENCE: The exact top-level event member check is not sufficient to enforce nested phase/access schema. Python bool is a subtype of int and equality equates bool/integer; type-sensitive recursive equality is needed. Get PositionCheck currently checks arity/index reference/tuple reference/in_range but not access fields. Publication checks the actual returned reference, not necessarily declared Stage route/access. For declaration/analysis, choosing the same valid branch is not enough to certify histories. Exact checks for nested objects and all fields, not only producer-side repeated hashes or Stage/Commit equality, would close these observed gaps. No proof of sufficiency for all possible records.
PROPOSED: Keep all these as refusal regressions, preserve this third-snapshot finding even if later checker changes. Add type-aware equality, literal scope, phase exact schema and semantic checks for read accesses, and rule-selection/analysis evidence, then rerun. Prefer checking actual reference identity and source from program, rather than requiring bytes against archived oracle. 
Reproduction: from q0530, copy exact third checker files into independent/, run under shared flock and ulimit -v 4194304: timeout 120 python -B independent/attack-full.py. The script processes bound archive records in memory, sorts by size, hashes each mutated record but writes only aggregate counts and name/observer/line/digest metadata. This is an independent attack report; no private event record or raw values supplied.
