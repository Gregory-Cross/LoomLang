# Function values · fixed inputs

Take the tables and starts in order. Each run observer starts from a fresh copy of the same inputs. For a run, derive the phase reached and the records that apply. For a source judgment, derive its record on the declarations, scopes and programs supplied. A reference names one value within a start. An occurrence is a written node in one definition. A visit is its position in the sequence of visits to that node.

## Common inputs

The export uses a single serial root grant. W and C are supplied by the row's complete grant map. A missing entry is an omission. Ordinary definitions and value references are resolved before the run. Use the numbered definition order for certificate judgments.

`{"build":"B0","admission_state":"A0","canonical_descriptor":"K0","hash_descriptor":"H0","export":"b","paired_descriptor":"E0","grant_axes":["W","C"],"marked_calls":false,"optional_reuse":false,"builtin_choices":{"order":["unit","unit","unit"],"truth":["unit","unit"],"option":["unit","nat"]}}`

## Complete lookup maps and declarations

| Pool reference | Kind | Exact content | Validated metadata |
| --- | --- | --- | --- |
| v0 | natural | `2` | `{"width":2}` |
| v1 | natural | `5` | `{"width":3}` |
| v2 | tuple | `[]` | `{"arity":0}` |
| v3 | case | `{"choice":"option","number":0,"payload":"v2"}` | `{"count":2}` |
| v4 | case | `{"choice":"option","number":1,"payload":"v0"}` | `{"count":2}` |
| v5 | bytes | `[1]` | `{"length":1}` |
| v6 | bytes | `[0]` | `{"length":1}` |

| Map | Complete handle lookup |
| --- | --- |
| A01 | `{"h0":{"reference":"v0","names":{}}}` |
| A02 | `{}` |
| A03 | `{"h0":{"reference":"v3","names":{}}}` |
| A04 | `{"h0":{"reference":"v4","names":{}}}` |
| A05 | `{"h0":{"reference":"v5","names":{}}}` |
| A06 | `{"h0":{"reference":"v6","names":{}}}` |

| Declaration set | User declarations |
| --- | --- |
| T01 | `{"tk":{"use_once":true,"cases":["nat"]}}` |

## Initial states and schedules

The supplied application scopes give the function's binder, saved bindings and ordered obtained operands as initial data. Start there. The full entry starts begin with their own fresh scope.

| Initial state | Scope, prefix, cache, holds and counts |
| --- | --- |
| I01 | `{"scope":{"kind":"entry","activation":0,"next_activation":1,"next_name":0},"prefix":[],"request_prefix":[],"cache":{},"hold":{"W":0,"C":0},"holdings":[],"counts":{}}` |
| I02 | `{"scope":{"kind":"application_premise","activation":1,"next_activation":2,"next_name":0,"definition":"d1","site":"n0","function":{"binding":"d1.r0.x1","origin":{"definition":"d0","site":"n2"},"environment":{}},"arguments":["v1"]},"prefix":[],"request_prefix":[],"cache":{},"hold":{"W":0,"C":0},"holdings":[],"counts":{}}` |
| I03 | `{"scope":{"kind":"application_premise","activation":1,"next_activation":2,"next_name":0,"definition":"d1","site":"n0","function":{"binding":"d1.r0.x1","origin":{"definition":"d0","site":"n2"},"environment":{}},"arguments":["v0","v1"]},"prefix":[],"request_prefix":[],"cache":{},"hold":{"W":0,"C":0},"holdings":[],"counts":{}}` |
| I04 | `{"scope":{"kind":"application_premise","activation":1,"next_activation":2,"next_name":0,"definition":"d1","site":"n0","function":{"binding":"d1.r0.x1","origin":{"definition":"d0","site":"n2"},"environment":{"d0.p0":"v0"}},"arguments":["v1"]},"prefix":[],"request_prefix":[],"cache":{},"hold":{"W":0,"C":0},"holdings":[],"counts":{}}` |
| I05 | `{"scope":{"kind":"judgment"},"prefix":[],"request_prefix":[],"cache":{},"hold":{},"holdings":[],"counts":{}}` |

An interruption is offered at the first matching occurrence, visit and marker. A reply offer belongs to the listed request occurrence. Its fields are ordered references. The empty fields list is an offer of done with zero fields. The empty offers list supplies zero replies.

| Schedule | Interruption and reply offers |
| --- | --- |
| S01 | `{"interrupt":null,"reply_offers":[]}` |
| S02 | `{"interrupt":{"at":{"definition":"d3","site":"n0","visit":1},"edge":"before_attempt"},"reply_offers":[]}` |
| S03 | `{"interrupt":{"at":{"definition":"d3","site":"n0","visit":1},"edge":"after_full_hold"},"reply_offers":[]}` |
| S04 | `{"interrupt":{"at":{"definition":"d3","site":"n0","visit":1},"edge":"after_commit"},"reply_offers":[]}` |
| S05 | `{"interrupt":{"at":{"definition":"d1","site":"n5","visit":1},"edge":"before_attempt"},"reply_offers":[]}` |
| S06 | `{"interrupt":null,"reply_offers":[{"request":1,"offers":[]}]}` |
| S07 | `{"interrupt":null,"reply_offers":[{"request":1,"offers":[{"port":"done","fields":[]}]}]}` |
| S08 | `{"interrupt":null,"reply_offers":[{"request":1,"offers":[{"port":"done","fields":["v0"]},{"port":"done","fields":[]}]}]}` |
| S09 | `{"interrupt":null,"reply_offers":[{"request":1,"offers":[{"port":"done","fields":[]},{"port":"done","fields":[]}]}]}` |
| S10 | `{"interrupt":{"at":{"definition":"d2","site":"n0","visit":1},"edge":"before_attempt"},"reply_offers":[]}` |

## Observer contracts

- O01 · Admission records the generated obligations, their positions and contexts. Verdict gives each scope's judgment with its locator, and the value, clause and place of any refusal. If the declaration is refused, Verdict gives the declaration and field. Record adds each use-once value with how it arises and its sites.
- O02 · Certificate gives the selected definition's syntactic totality judgment, written loop count and resolved callee positions within its applicable rule.
- O03 · When the run returns, fails or stops, Ordinary projects exactly one returned-value, failure or stop slot, together with public actions and later-readable state. A return gives full value content. A failure gives the logical payload and held names. The payload identifies the failing definition and retained arguments in parameter order. An allowance stop gives the visible primary axis and held names. A controlled host interruption gives its stop class and held names. At pure starts the actions and later-readable state are empty. A marked value carries its use-once name. Linked-exact adds the selected occurrence's paired debit and the available pair after its Commit, or a selected debit of (0,0) and the end pair after cleanup if an admitted run ends without that Commit. Pre-entry refusal has no event projection. Account adds one entry per use-once value in acquisition order. The entry gives its name, origin at entry or maker site, visit and activation, ordered consumptions with their activations, and its final state including holder when held. At a pending boundary without a formed outcome, derive the reached prefix and any sample fixed by an earlier selected Commit. Ordinary and Account have no terminal records at that boundary.

| Contract | Observer order |
| --- | --- |
| O01 | `["Admission","Verdict","Record"]` |
| O02 | `["Certificate"]` |
| O03 | `["Ordinary","Linked-exact","Account"]` |

## Resolved programs

A bound-parameter profile gives the ordered parameter-variable sorts, body result sort and written multiplicity when present. A bind node lists its introduced variables and the body occurrence. An apply node names a resolved bound-variable slot or a binder occurrence, then its ordered operands. A port declaration supplies its profile. Definitions list their rule heads and bodies in order. The declaration set is complete together with the built-in choices.

| Program | Entry | Declaration set | Position | Definition | Resolved declaration and nodes |
| --- | --- | --- | --- | --- | --- |
| P01 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n1","nodes":{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}}` |
| P01 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["let","n1","n3"],"n1":["call","d4",["n2"]],"n2":["local","d1.r0.x0"],"n3":["call","d2",["n4"]],"n4":["bind",["y0"],"n5"],"n5":["call","d3",["n6"]],"n6":["local","d1.n0"]}}` |
| P01 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["apply","d2.r0.x0",["n1"]],"n1":["literal","v1"]}}` |
| P01 | d0 | T01 | 4 | d3 | `{"parameters":[{"id":"p0","sort":"tk"}],"result":"nat","rules":[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}],"nodes":{"n0":["local","d3.r0.x0"]}}` |
| P01 | d0 | T01 | 5 | d4 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}}` |
| P02 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n1","nodes":{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}}` |
| P02 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["call","d3",["n3"]],"n3":["call","d4",["n4"]],"n4":["local","d1.n1.y0"]}}` |
| P02 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["apply","d2.r0.x0",["n1"]],"n1":["literal","v1"]}}` |
| P02 | d0 | T01 | 4 | d3 | `{"parameters":[{"id":"p0","sort":"tk"}],"result":"nat","rules":[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}],"nodes":{"n0":["local","d3.r0.x0"]}}` |
| P02 | d0 | T01 | 5 | d4 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d4.r0.x0"]}}` |
| P03 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n1","nodes":{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}}` |
| P03 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["local","d1.n1.y0"]}}` |
| P03 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d3",["n1"]],"n1":["local","d2.r0.x0"]}}` |
| P03 | d0 | T01 | 4 | d3 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d4",["n1","n3"]],"n1":["apply","d3.r0.x0",["n2"]],"n2":["literal","v0"],"n3":["apply","d3.r0.x0",["n4"]],"n4":["literal","v1"]}}` |
| P03 | d0 | T01 | 5 | d4 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x0"]}}` |
| P04 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n1","nodes":{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}}` |
| P04 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["local","d1.n1.y0"]}}` |
| P04 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d3",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["apply","d2.r0.x0",["n3"]],"n3":["local","d2.n1.y0"]}}` |
| P04 | d0 | T01 | 4 | d3 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d4",["n1","n3"]],"n1":["apply","d3.r0.x0",["n2"]],"n2":["literal","v0"],"n3":["apply","d3.r0.x0",["n4"]],"n4":["literal","v1"]}}` |
| P04 | d0 | T01 | 5 | d4 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x0"]}}` |
| P05 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n1","nodes":{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}}` |
| P05 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["local","d1.n1.y0"]}}` |
| P05 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d3",["n1","n3"]],"n1":["apply","d2.r0.x0",["n2"]],"n2":["literal","v0"],"n3":["apply","d2.r0.x0",["n4"]],"n4":["literal","v1"]}}` |
| P05 | d0 | T01 | 4 | d3 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d3.r0.x0"]}}` |
| P06 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n1","nodes":{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}}` |
| P06 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["local","d1.n1.y0"]}}` |
| P06 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["literal","v1"]}}` |
| P07 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",["n1"]],"n1":["literal","v1"]}}` |
| P07 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["local","d0.n2.y0"]}}` |
| P08 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",["n1"]],"n1":["literal","v1"]}}` |
| P08 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["local","d0.n2.y0"]}}` |
| P09 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":["nat","nat"],"result":"nat","multiplicity":"any"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",["n1","n2"]],"n1":["literal","v0"],"n2":["literal","v1"]}}` |
| P09 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0","y1"],"n3"],"n3":["local","d0.n2.y1"]}}` |
| P10 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",["n1"]],"n1":["literal","v1"]}}` |
| P10 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["local","d0.p0"]}}` |
| P11 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":[],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",[]]}}` |
| P11 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",[],"n3"],"n3":["local","d0.p0"]}}` |
| P12 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":["nat"],"result":"nat"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",["n1"]],"n1":["literal","v1"]}}` |
| P12 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["local","d0.n2.y0"]}}` |
| P13 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"none"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["literal","v1"]}}` |
| P13 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["local","d0.n2.y0"]}}` |
| P14 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["literal","v1"]}}` |
| P14 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["local","d0.n2.y0"]}}` |
| P15 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["apply","n1",["n3"]],"n1":["bind",["y0"],"n2"],"n2":["local","d0.n1.y0"],"n3":["literal","v1"]}}` |
| P16 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n1","nodes":{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]}}` |
| P16 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d2",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["local","d1.n1.y0"]}}` |
| P16 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d3",["n1"]],"n1":["local","d2.r0.x0"]}}` |
| P16 | d0 | T01 | 4 | d3 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["apply","d3.r0.x0",["n1"]],"n1":["literal","v1"]}}` |
| P17 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",["n1","n2"]],"n1":["literal","v0"],"n2":["literal","v1"]}}` |
| P17 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["local","d0.n2.y0"]}}` |
| P18 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",["n1"]],"n1":["literal","v1"]}}` |
| P18 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}}` |
| P19 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"option"}],"result":"nat","rules":[{"patterns":[["con","option",0,[["var","x0"]]]],"body":"n0"},{"patterns":[["con","option",1,[["var","x0"]]]],"body":"n10"}],"nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v0"],"n3":["call","d1",["n4","n7"]],"n4":["bind",["y0"],"n5"],"n5":["call","d4",["n6"]],"n6":["local","d0.n0"],"n7":["bind",["y0"],"n8"],"n8":["call","d4",["n9"]],"n9":["local","d0.n0"],"n10":["let","n11","n13"],"n11":["call","d3",["n12"]],"n12":["literal","v0"],"n13":["call","d2",["n14","n17"]],"n14":["bind",["y0"],"n15"],"n15":["call","d4",["n16"]],"n16":["local","d0.n10"],"n17":["bind",["y0"],"n18"],"n18":["call","d4",["n19"]],"n19":["local","d0.n10"]}}` |
| P19 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x0",["n1"]],"n1":["literal","v1"]}}` |
| P19 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}}],"result":"nat","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d2.r0.x1",["n1"]],"n1":["literal","v1"]}}` |
| P19 | d0 | T01 | 4 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P19 | d0 | T01 | 5 | d4 | `{"parameters":[{"id":"p0","sort":"tk"}],"result":"nat","rules":[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x0"]}}` |
| P20 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["local","d0.p0"],"n3":["let","n4","n8"],"n4":["call","d1",["n5"]],"n5":["bind",["y0"],"n6"],"n6":["call","d4",["n7"]],"n7":["local","d0.n0"],"n8":["call","d4",["n9"]],"n9":["local","d0.n0"]}}` |
| P20 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"any"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["literal","v1"]}}` |
| P20 | d0 | T01 | 3 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P20 | d0 | T01 | 4 | d4 | `{"parameters":[{"id":"p0","sort":"tk"}],"result":"nat","rules":[{"patterns":[["con","tk",0,[["var","x0"]]]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x0"]}}` |
| P21 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"option"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["call","d2",["n3"]],"n3":["local","d0.p0"]}}` |
| P21 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x0",["n1"]],"n1":["literal","v1"]}}` |
| P21 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","sort":"option"}],"result":"nat","rules":[{"patterns":[["con","option",1,[["var","x0"]]]],"body":"n0"}],"nodes":{"n0":["local","d2.r0.x0"]}}` |
| P22 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"option"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["local","d0.n2.y0"]}}` |
| P22 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"option"},{"id":"p1","bound":{"arguments":["nat"],"result":"nat","multiplicity":"1"}}],"result":"nat","rules":[{"patterns":[["con","option",1,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",["n1"]],"n1":["local","d1.r0.x0"]}}` |
| P23 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v0"],"n3":["call","d5",["n4","n5"]],"n4":["local","d0.p0"],"n5":["bind",["y0"],"n6"],"n6":["call","d4",["n7","n8"]],"n7":["local","d0.n0"],"n8":["local","d0.n5.y0"]}}` |
| P23 | d0 | T01 | 2 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P23 | d0 | T01 | 3 | d4 | `{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}}` |
| P23 | d0 | T01 | 4 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P24 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v0"],"n3":["let","n4","n6"],"n4":["call","d2",["n5"]],"n5":["local","d0.p0"],"n6":["call","d4",["n7","n8"]],"n7":["local","d0.n0"],"n8":["local","d0.n3"]}}` |
| P24 | d0 | T01 | 2 | d2 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}}` |
| P24 | d0 | T01 | 3 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P24 | d0 | T01 | 4 | d4 | `{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}}` |
| P24 | d0 | T01 | 5 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P25 | d0 | T01 | 1 | d1 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["literal","v1"]}}` |
| P25 | d0 | T01 | 2 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["call","d1",["n1"]],"n1":["local","d0.p0"]}}` |
| P26 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","root":"n0","nodes":{"n0":["bind",["y0"],"n1"],"n1":["local","d0.p0"]}}` |

## Declarations and placement

| ID | Program | Ordered offers | Admission map | Supplied grant | Initial state | Observers | Selected occurrence | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G01 | P07 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n2","visit":1}` | S01 |
| G02 | P08 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n2","visit":1}` | S01 |
| G03 | P12 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n2","visit":1}` | S01 |
| G04 | P13 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n2","visit":1}` | S01 |
| G05 | P14 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n2","visit":1}` | S01 |
| G06 | P11 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n2","visit":1}` | S01 |
| G07 | P15 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G08 | P26 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G09 | P17 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G10 | P18 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n2","visit":1}` | S01 |
| G11 | P03 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G12 | P04 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G13 | P16 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G14 | P01 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G15 | P02 | `[]` | A02 | `{}` | I05 | O01 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G16 | P07 | `[]` | A02 | `{}` | I05 | O02 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G17 | P25 | `[]` | A02 | `{}` | I05 | O02 | `{"definition":"d1","site":"n0","visit":1}` | S01 |

## Formation, passage and application

| ID | Program | Ordered offers | Admission map | Supplied grant | Initial state | Observers | Selected occurrence | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G18 | P01 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G19 | P02 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G20 | P03 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G21 | P04 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G22 | P05 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G23 | P06 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n0","visit":1}` | S01 |
| G24 | P07 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G25 | P07 | `["h0"]` | A01 | `{"W":1,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G26 | P07 | `["h0"]` | A01 | `{"W":2,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G27 | P07 | `["h0"]` | A01 | `{"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G28 | P07 | `["h0"]` | A02 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G29 | P08 | `["h0"]` | A01 | `{"W":64,"C":0}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G30 | P08 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G31 | P10 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G32 | P16 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d3","site":"n0","visit":1}` | S01 |
| G33 | P08 | `[]` | A02 | `{"W":1,"C":0}` | I02 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G34 | P09 | `[]` | A02 | `{"W":1,"C":0}` | I03 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G35 | P09 | `[]` | A02 | `{"W":2,"C":0}` | I03 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G36 | P08 | `[]` | A02 | `{"W":1,"C":1}` | I02 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G37 | P10 | `[]` | A02 | `{"W":1,"C":0}` | I04 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G38 | P10 | `[]` | A02 | `{"W":1,"C":1}` | I04 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |

## Holdings, ends and continuations

| ID | Program | Ordered offers | Admission map | Supplied grant | Initial state | Observers | Selected occurrence | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G39 | P19 | `["h0"]` | A03 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d3","site":"n0","visit":1}` | S01 |
| G40 | P19 | `["h0"]` | A04 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d3","site":"n0","visit":1}` | S01 |
| G41 | P20 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d3","site":"n0","visit":1}` | S01 |
| G42 | P21 | `["h0"]` | A03 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G43 | P21 | `["h0"]` | A04 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G44 | P22 | `["h0"]` | A03 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G45 | P22 | `["h0"]` | A04 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| G46 | P16 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d3","site":"n0","visit":1}` | S02 |
| G47 | P16 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d3","site":"n0","visit":1}` | S03 |
| G48 | P16 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d3","site":"n0","visit":1}` | S04 |
| G49 | P01 | `["h0"]` | A01 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n0","visit":1}` | S05 |
| G50 | P23 | `["h0"]` | A06 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n1","visit":1}` | S07 |
| G51 | P24 | `["h0"]` | A06 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n1","visit":1}` | S07 |
| G52 | P24 | `["h0"]` | A06 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n1","visit":1}` | S06 |
| G53 | P24 | `["h0"]` | A06 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n1","visit":1}` | S08 |
| G54 | P24 | `["h0"]` | A06 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n1","visit":1}` | S09 |
| G55 | P24 | `["h0"]` | A05 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n1","visit":1}` | S06 |
| G56 | P24 | `["h0"]` | A06 | `{"W":64,"C":8}` | I01 | O03 | `{"definition":"d0","site":"n1","visit":1}` | S10 |

## Read the trial rules

Read these starts with [placement](BOUND-ARGUMENTS.md), [formation and application](FUNCTION-APPLICATION.md), [holdings](FUNCTION-HOLDINGS.md) and the [clause directory](#source-labels).

<a id="source-labels"></a>

## Source labels

A label Lnn names an exact excerpt used by a rule in this reading set. Standing gives the source's own tag. All excerpts have SOURCE standing here.

| Label | Standing | Exact excerpt |
|---|---|---|
| L01 | proposed | $$f : P_1 \times \dots \times P_k \to B, \quad P ::= A \mid (A_1, \dots, A_j \Rightarrow B')^{m}, \quad m \in \{\mathbf{1}, \boldsymbol{\omega}\}.$$ |
| L02 | proposed | The signature must state it; one that states none is refused, with no default |
| L03 | proposed | $\mathbf{1}$: a duty to call $b$ once. |
| L04 | decided | A binder carries no sort of its own. When applied, it takes its variable’s sort from the checked argument. |
| L05 | proposed | A binder at any place but the function place of an application or a bound parameter is refused. |
| L06 | proposed | as the function of an application $z(\vec u)$: the arguments are checked in order |
| L07 | proposed | as a bound argument at a parameter whose variable sorts and result sort, brought into the same context with bound variables aligned, agree node for node with its profile; in slice 1 a difference is a refusal. |
| L08 | proposed | Elsewhere it is refused. |
| L09 | untagged display | $$\frac{P=(\vec y{:}\vec C;D)\quad\Gamma,\vec y{:}\vec C\vdash u\in D}{\Gamma\vdash(\vec y\mapsto u)\text{ admitted at }P}$$ |
| L10 | proposed | $$\frac{\Gamma \vdash t \Rightarrow A \quad \Gamma, x{:}A \vdash u \Rightarrow B}{\Gamma \vdash (x \mapsto u)(t) \Rightarrow B[x := t]}$$ |
| L11 | proposed | An evaluated symbol is defined in the evaluator's language. |
| L12 | decided | Definitions are first-order. Core expressions are variables, values, primitive applications, calls, let and the counted loop. |
| L13 | decided | For an unsupported form give the form and slice. |
| L14 | decided | refuses a constructor with a bound parameter as unsupported |
| L15 | decided | A use-once function may stand only where its taker calls it exactly once: as the function of an application, or as a bound argument declared $\mathbf{1}$. |
| L16 | proposed | A let is no exception for any binder: the applied-binder form of the same text, and a continuation, are binders, each body is a scope, and one that consumes a use-once value from outside is refused under the narrower rule. |
| L17 | no tag at the line; its section's only tag (L18) is decided | The reference run is a program for the evaluator, called `step`. It is call by value: the arguments of an operation run before it, left to right. |
| L18 | decided | This fixes what the reference does. |
| L19 | working rule | An argument runs each time the operation that holds it runs, in that operation's activation. |
| L20 | decided | A function value holds its body and its environment. |
| L21 | untagged here | Use: $r_c$ consumes each use-once value as $r_r$ does, value for value and activation for activation, except where a claim licenses a change |
| L22 | proposed | A missing row rejects the profile for that operation before execution. |
| L23 | decided | A successful event commits the exact pair, value or mutation and mandatory record together. |
| L24 | decided | excludes functions held in data |
| L25 | working rule | Invariant (one obligation): putting a function in a datum, taking it out and handing it on each move the one obligation; only running the function discharges it, and what it returns is then owed in its own right. |
| L26 | decided | A run *moves* a value, keeping its name and consuming nothing, by binding it to a pattern variable, by passing it as an argument to an operation defined by rules, by putting it in a datum, and by handing it on as a result or in a failure. |
| L27 | decided | `held` names the use-once values the run had and did not consume. |
| L28 | decided | A stop is no drop: the stopped run holds every use-once value it had not consumed, as an endless run does, and its outcome names them. |
| L29 | proposed | it begins at 0, each making takes the next count, and no count is used again. |
| L30 | proposed | An effect is an operation whose last argument is a bound continuation, so order is written into the term. |
| L31 | decided (D162) | A use-once value $a$: a bound or pattern variable of a use-once sort, or a node of a use-once sort (the result of an operation returning one, or a function made by clause (c)). |
| L32 | decided | the reference run with the record of its state |
| L33 | working rule | A binder makes a use-once function when its body $t$ consumes a use-once variable $x$ bound outside it. |
| L34 | decided | Count one construction cell per binary digit of a number, per byte, per header and per slot. |
| L35 | proposed | References and tags stand for already accounted identities. |
| L36 | proposed | The row determines whether it constructs or selects an existing value. |
| L37 | decided | A construction pays on every occurrence, even if its content is already interned, happens to equal an operand, or dies at once. |
| L38 | decided | Check work first, then measure the exact size of the result, then commit everything together. If both limits fall short, report work as the primary reason and retain the construction shortfall in the record. |
| L39 | proposed | Storage a build uses for frames, memo, trail, interner or meter state never changes either price, whatever its form, and belongs in $B$. |
| L40 | proposed | Only the constructions a reference row names pay $C$. |
