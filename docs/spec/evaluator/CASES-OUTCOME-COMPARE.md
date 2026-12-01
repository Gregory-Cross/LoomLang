# Batch 20 · Fixed inputs

A start fixes a resolved program, its map of offered handles to obtained references, the grant, the initial state, and a schedule. An occurrence is a site in a definition. Its visit is the positive ordinal at that site. An activation is one invocation with its own bindings. A prefix is an ordered list of earlier records. A bundle names input records and optional manifest, meaning and window inputs.

Derive the records selected by the observer, including subject and phase where requested. Use a fresh copy of the start for each observer. An absent grant axis or handle is determined by the written map. W and C denote work and construction. A marker names a scheduled edge. A window names proposed endpoints and an enclosing boundary for a missing leave endpoint.

A supplied record is an input for its named producer, observer and matched start. It can report a run, a runner signal, a check lookup, or the fields a checker addressed. The facts are ordered vectors. A published request names its local request, output port, occurrence and ordered data arguments. A consumption fact names the held name, reference, activation and count. A suspension supplies the saved state and the cumulative request prefix. Rows using a supplied suspension address that request. The offer log and the published request prefix are separate inputs.

A funded preparation premise supplies the pair at Commit. The named request allowance is the number of delivered checks the schedule can fund. The result-check lookup maps range over the nine g references. The meaning record supplies the named action parts, the dependency records, and subject and origin paths for the listed entry.

## Profiles

| ID | Input |
| --- | --- |
| D0 | `{"build":"B0","export":"b","canonical_descriptor":"K0","hash_descriptor":"H0","meter_profile":"E0","account":"root","grant_axes":["W","C"]}` |
| D1 | `{"build":"B0","export":"b","canonical_descriptor":"K0","hash_descriptor":"H0","meter_profile":"b4-pair","account":"root","grant_axes":["W","C"]}` |

## Complete reference pool

| ID | Input |
| --- | --- |
| v0 | `{"sort":"bytes","value":[0],"metadata":{"length":1}}` |
| v1 | `{"sort":"bytes","value":[1],"metadata":{"length":1}}` |
| v2 | `{"sort":"bytes","value":[],"metadata":{"length":0}}` |
| v3 | `{"sort":"nat","value":2,"metadata":{"width":2}}` |
| v4 | `{"sort":"nat","value":5,"metadata":{"width":3}}` |
| v5 | `{"sort":"unit","value":[],"metadata":{"arity":0}}` |
| v6 | `{"sort":"bytes","value":[0,1,0],"metadata":{"length":3}}` |
| v7 | `{"sort":"nat","value":9,"metadata":{"width":4}}` |
| v8 | `{"sort":"tk","value":{"choice":"tk","number":0,"payload":"v3"},"metadata":{"count":1}}` |
| v9 | `{"sort":"option","value":{"choice":"option","number":0,"payload":"v5"},"metadata":{"count":2}}` |
| g0 | `{"sort":"unit","value":[],"metadata":{"arity":0}}` |
| g1 | `{"sort":"nat","value":0,"metadata":{"width":1}}` |
| g2 | `{"sort":"nat","value":1,"metadata":{"width":1}}` |
| g3 | `{"sort":"truth","value":{"choice":"truth","number":0,"payload":"g0"},"metadata":{"count":2}}` |
| g4 | `{"sort":"truth","value":{"choice":"truth","number":1,"payload":"g0"},"metadata":{"count":2}}` |
| g5 | `{"sort":"ch0","value":{"choice":"ch0","number":0,"payload":"g0"},"metadata":{"count":2}}` |
| g6 | `{"sort":"ch0","value":{"choice":"ch0","number":1,"payload":"g0"},"metadata":{"count":2}}` |
| g7 | `{"sort":"ch0","value":{"choice":"ch0","number":1,"payload":"g5"},"metadata":{"count":2}}` |
| g8 | `{"sort":"ch0","value":{"choice":"ch0","number":1,"payload":"g7"},"metadata":{"count":2}}` |

## Declarations

| ID | Input |
| --- | --- |
| T01 | `{"choices":{"tk":{"use_once":true,"cases":["nat"]},"order":{"use_once":false,"cases":["unit","unit","unit"]},"truth":{"use_once":false,"cases":["unit","unit"]},"option":{"use_once":false,"cases":["unit","nat"]}},"sorts":["nat","unit","bytes"]}` |
| T02 | `{"choices":{"tk":{"use_once":true,"cases":["nat"]},"order":{"use_once":false,"cases":["unit","unit","unit"]},"truth":{"use_once":false,"cases":["unit","unit"]},"option":{"use_once":false,"cases":["unit","nat"]},"ch0":{"use_once":false,"cases":["unit",["unit","ch0"]]}},"sorts":["nat","unit","bytes"]}` |

## Complete admission maps

| ID | Input |
| --- | --- |
| A0 | `{"h0":{"reference":"v3","names":{}}}` |
| A1 | `{"h0":{"reference":"v0","names":{}}}` |
| A2 | `{}` |
| A3 | `{"h0":{"reference":"g5","names":{}}}` |

## Resolved programs

| ID | Input |
| --- | --- |
| P01 | `{"entry":"d0","declarations":"T01","definitions":{"d0":{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","nodes":{"n0":["local","d0.p0"]},"root":"n0"}}}` |
| P02 | `{"entry":"d0","declarations":"T01","definitions":{"d0":{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","nodes":{"n0":["let","n1","n2"],"n1":["local","d0.p0"],"n2":["local","d0.n0"]},"root":"n0"}}}` |
| P03 | `{"entry":"d0","declarations":"T01","definitions":{"d0":{"parameters":[{"id":"p0","sort":"nat"}],"result":"unit","nodes":{"n0":["let","n1","n2"],"n1":["local","d0.p0"],"n2":["tuple",[]]},"root":"n0"}}}` |
| P04 | `{"entry":"d0","declarations":"T01","definitions":{"d0":{"parameters":[{"id":"p0","sort":"nat"}],"result":"nat","nodes":{"n0":["let","n1","n2"],"n1":["local","d0.p0"],"n2":["let","n3","n4"],"n3":["literal","v4"],"n4":["local","d0.n0"]},"root":"n0"}}}` |
| P05 | `{"entry":"d0","declarations":"T01","definitions":{"d0":{"parameters":[{"id":"p0","sort":"nat"}],"result":"unit","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["local","d0.p0"],"n3":["call","d4",["n4","n5"]],"n4":["local","d0.n0"],"n5":["tuple",[]]},"root":"n0"},"d3":{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}},"d4":{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}}}}` |
| P06 | `{"entry":"d0","declarations":"T01","definitions":{"d0":{"parameters":[{"id":"p0","sort":"nat"}],"result":"unit","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["local","d0.p0"],"n3":["let","n4","n7"],"n4":["call","d6",["n5"]],"n5":["case","option",0,"n6"],"n6":["tuple",[]],"n7":["call","d4",["n8","n9"]],"n8":["local","d0.n0"],"n9":["local","d0.n3"]},"root":"n0"},"d3":{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}},"d4":{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}},"d6":{"parameters":[{"id":"p0","sort":"option"}],"result":"unit","nodes":{"n0":["tuple",[]]},"rules":[{"patterns":[["con","option",1,[["var","x0"]]]],"body":"n0"}]}}}` |
| P07 | `{"entry":"d0","declarations":"T01","definitions":{"d0":{"parameters":[{"id":"p0","sort":"nat"}],"result":"option","nodes":{"n0":["case","option",0,"n1"],"n1":["tuple",[]]},"root":"n0"}}}` |
| P08 | `{"entry":"d0","declarations":"T01","definitions":{"d0":{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v3"],"n3":["let","n4","n6"],"n4":["call","d2",["n5"]],"n5":["local","d0.p0"],"n6":["call","d4",["n7","n8"]],"n7":["local","d0.n0"],"n8":["local","d0.n3"]}},"d2":{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}},"d3":{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}},"d4":{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}},"d5":{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}}}` |
| P09 | `{"entry":"d0","declarations":"T01","definitions":{"d0":{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","nodes":{"n0":["let","n1","n3"],"n1":["call","d2",["n2"]],"n2":["local","d0.p0"],"n3":["call","d2",["n4"]],"n4":["literal","v1"]},"root":"n0"},"d2":{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}},"d5":{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}}}` |
| P10 | `{"entry":"d0","declarations":"T02","definitions":{"d0":{"parameters":[{"id":"p0","sort":"ch0"}],"result":"nat","nodes":{"n1":["let","n2","n0"],"n0":["local","d0.n1"],"n2":["call","d1",["n3"]],"n3":["local","d0.p0"]},"root":"n1"},"d1":{"parameters":[{"id":"p0","sort":"ch0"}],"result":"nat","nodes":{"n0":["literal","g2"]},"root":"n0"}}}` |

## Initial and supplied states

| ID | Input |
| --- | --- |
| I0 | `{"scope":{"kind":"entry","activation":0,"next_activation":1,"next_name":0},"prefix":[],"request_prefix":[],"cache":{},"hold":{"W":0,"C":0},"holdings":[],"counts":{}}` |
| I1 | `{"scope":{"kind":"supplied suspension","activation":2,"next_activation":3,"next_name":1,"history":"Input starts at this boundary. Earlier execution is outside this fixture.","request":"r0","port":"d5","occurrence":{"definition":"d2","site":"n0","visit":1},"arguments":["v0"],"continuation":{"origin":{"definition":"d2","site":"n2","visit":1},"activation":2,"parameters":["y0"],"body":"n3","environment":{}},"frames":[{"activation":0,"definition":"d0","bindings":{"d0.p0":"v0","d0.n0":"v8"},"receive_at":"n3","body":"n6"},{"activation":2,"definition":"d2","bindings":{"d2.r0.x0":"v0"}}]},"prefix":[],"request_prefix":[{"request":"r0","port":"d5","arguments":["v0"]}],"cache":{},"hold":{"W":0,"C":0},"holdings":[{"name":"h1","reference":"v8","holder":0,"maker":{"definition":"d3","site":"n0","visit":1},"making_activation":1}],"counts":{"d2.n0":1,"d2.n2":1}}` |
| I2 | `{"scope":{"kind":"supplied suspension","activation":2,"next_activation":3,"next_name":1,"history":"Input starts at this boundary. Earlier execution is outside this fixture.","request":"r0","port":"d5","occurrence":{"definition":"d2","site":"n0","visit":1},"arguments":["v1"],"continuation":{"origin":{"definition":"d2","site":"n2","visit":1},"activation":2,"parameters":["y0"],"body":"n3","environment":{}},"frames":[{"activation":0,"definition":"d0","bindings":{"d0.p0":"v0","d0.n0":"v8"},"receive_at":"n3","body":"n6"},{"activation":2,"definition":"d2","bindings":{"d2.r0.x0":"v0"}}]},"prefix":[],"request_prefix":[{"request":"r0","port":"d5","arguments":["v1"]}],"cache":{},"hold":{"W":0,"C":0},"holdings":[{"name":"h1","reference":"v8","holder":0,"maker":{"definition":"d3","site":"n0","visit":1},"making_activation":1}],"counts":{"d2.n0":1,"d2.n2":1}}` |

## Supplied result-check lookup maps

| ID | Input |
| --- | --- |
| K0 | `{"result_checks":{}}` |
| K1 | `{"result_checks":{"d1":{"check":"c0","records":{"g0":"accepted","g1":"accepted","g2":"accepted","g3":"accepted","g4":"accepted","g5":"accepted","g6":"accepted","g7":"accepted","g8":"accepted"}}}}` |
| K2 | `{"result_checks":{"d1":{"check":"c0","records":{"g0":"accepted","g1":"accepted","g2":"rejected","g3":"accepted","g4":"accepted","g5":"accepted","g6":"accepted","g7":"accepted","g8":"accepted"}}}}` |
| K3 | `{"result_checks":{"d1":{"check":"c0","records":{"g0":"accepted","g1":"accepted","g2":"exhausted","g3":"accepted","g4":"accepted","g5":"accepted","g6":"accepted","g7":"accepted","g8":"accepted"}}}}` |

## Schedules

| ID | Input |
| --- | --- |
| S00 | `{"interruption":null,"offers":{},"check_allowance":{},"preparation_premise":{},"runner_input":null}` |
| S01 | `{"interruption":{"at":{"definition":"d0","site":"n2","visit":1},"edge":"before_attempt"},"offers":{},"check_allowance":{},"preparation_premise":{},"runner_input":null}` |
| S02 | `{"interruption":{"at":{"definition":"d0","site":"n2","visit":1},"edge":"after_full_hold"},"offers":{},"check_allowance":{},"preparation_premise":{},"runner_input":null}` |
| S03 | `{"interruption":{"at":{"definition":"d2","site":"n0","visit":1},"edge":"after_commit"},"offers":{},"check_allowance":{},"preparation_premise":{},"runner_input":null}` |
| S04 | `{"interruption":null,"offers":{"r0":[{"tag":"done","fields":[]}]},"check_allowance":{"r0":1},"preparation_premise":{"r0":{"case":"F0","pair_at_commit":{"W":32,"C":6}}},"runner_input":null}` |
| S05 | `{"interruption":null,"offers":{"r0":[{"tag":"done","fields":[]}],"r1":[{"tag":"done","fields":[]}]},"check_allowance":{"r0":1,"r1":1},"preparation_premise":{"r0":{"case":"F0","pair_at_commit":{"W":32,"C":6}},"r1":{"case":"F0","pair_at_commit":{"W":16,"C":4}}},"runner_input":null}` |
| S06 | `{"interruption":null,"offers":{"r0":[{"tag":"done","fields":["v3"]}]},"check_allowance":{"r0":1},"preparation_premise":{},"runner_input":null}` |
| S07 | `{"interruption":null,"offers":{},"check_allowance":{},"preparation_premise":{},"runner_input":{"signal":"process-kill","at":{"definition":"d0","site":"n2","visit":1}}}` |
| S08 | `{"interruption":null,"offers":{},"check_allowance":{},"preparation_premise":{},"runner_input":{"signal":"channel-closed","at":{"definition":"d0","site":"n2","visit":1}}}` |
| S09 | `{"interruption":null,"offers":{},"check_allowance":{},"preparation_premise":{},"runner_input":{"signal":"deferred-build-service","definition":"d1","at":{"definition":"d0","site":"n2","visit":1}}}` |

## Observer selections

| ID | Input |
| --- | --- |
| O1 | `["ordinary","account"]` |
| O2 | `["ordinary","linked-exact","account","subject reports"]` |
| O3 | `["request prefix","ordinary","account","reply attempts","subject reports"]` |
| O4 | `["subject reports","enclosing run","ordered phase account"]` |
| O5 | `["participating reports","ordinary","account","comparison"]` |
| O6 | `["ordinary","linked-exact","window query"]` |
| O7 | `["offer log","published request prefix","ordinary"]` |

## Start parameters

| ID | Input |
| --- | --- |
| Z01 | `{"profile":"D0","program":"P01","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":2,"C":0},"initial":"I0","schedule":"S00"}` |
| Z02 | `{"profile":"D0","program":"P07","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":9,"C":3},"initial":"I0","schedule":"S00"}` |
| Z03 | `{"profile":"D0","program":"P06","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":40,"C":8},"initial":"I0","schedule":"S00"}` |
| Z04 | `{"profile":"D0","program":"P08","offered":["h0"],"admission":"A1","context":"K0","grant":{"W":64,"C":8},"initial":"I0","schedule":"S00"}` |
| Z05 | `{"profile":"D0","program":"P08","offered":["h0"],"admission":"A1","context":"K0","grant":{"W":64,"C":8},"initial":"I0","schedule":"S03"}` |
| Z06 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":2,"C":0},"initial":"I0","schedule":"S00"}` |
| Z07 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":2,"C":0},"initial":"I0","schedule":"S01"}` |
| Z08 | `{"profile":"D0","program":"P03","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":3,"C":0},"initial":"I0","schedule":"S00"}` |
| Z09 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":3,"C":0},"initial":"I0","schedule":"S02"}` |
| Z10 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":3},"initial":"I0","schedule":"S00"}` |
| Z11 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A2","context":"K0","grant":{"W":3,"C":0},"initial":"I0","schedule":"S00"}` |
| Z12 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":3,"C":0},"initial":"I0","schedule":"S07"}` |
| Z13 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":3,"C":0},"initial":"I0","schedule":"S08"}` |
| Z14 | `{"profile":"D1","program":"P10","offered":["h0"],"admission":"A3","context":"K1","grant":{"W":20,"C":0},"initial":"I0","schedule":"S09"}` |
| Z15 | `{"profile":"D1","program":"P10","offered":["h0"],"admission":"A3","context":"K1","grant":{"W":20,"C":0},"initial":"I0","schedule":"S00"}` |
| Z16 | `{"profile":"D1","program":"P10","offered":["h0"],"admission":"A3","context":"K2","grant":{"W":20,"C":0},"initial":"I0","schedule":"S00"}` |
| Z17 | `{"profile":"D1","program":"P10","offered":["h0"],"admission":"A3","context":"K3","grant":{"W":20,"C":0},"initial":"I0","schedule":"S00"}` |
| Z18 | `{"profile":"D1","program":"P10","offered":["h0"],"admission":"A3","context":"K2","grant":{"W":3,"C":0},"initial":"I0","schedule":"S00"}` |
| Z19 | `{"profile":"D0","program":"P05","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":64,"C":8},"initial":"I0","schedule":"S00"}` |
| Z20 | `{"profile":"D0","program":"P08","offered":["h0"],"admission":"A1","context":"K0","grant":{"W":64,"C":8},"initial":"I0","schedule":"S04"}` |
| Z22 | `{"profile":"D0","program":"P08","offered":[],"admission":"A2","context":"K0","grant":{"W":64,"C":8},"initial":"I1","schedule":"S06"}` |
| Z23 | `{"profile":"D0","program":"P09","offered":["h0"],"admission":"A1","context":"K0","grant":{"W":64,"C":8},"initial":"I0","schedule":"S05"}` |
| Z24 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":3,"C":0},"initial":"I0","schedule":"S00"}` |
| Z25 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":3,"C":0},"initial":"I0","schedule":"S01"}` |
| Z26 | `{"profile":"D0","program":"P04","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":4,"C":0},"initial":"I0","schedule":"S00"}` |
| Z27 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":2,"C":0},"initial":"I0","schedule":"S00"}` |
| Z28 | `{"profile":"D0","program":"P02","offered":["h0"],"admission":"A0","context":"K0","grant":{"W":1,"C":0},"initial":"I0","schedule":"S00"}` |

## Supplied-record producers

| ID | Input |
| --- | --- |
| pR | `{"kind":"reference","build":"ref0","provenance":"paper fixture"}` |
| pC | `{"kind":"compiled","build":"cmp0","provenance":"supplied model record"}` |
| pH | `{"kind":"runner","build":"host0","provenance":"supplied runner record"}` |
| pK | `{"kind":"result-check","build":"check0","provenance":"supplied B15 record"}` |
| pW | `{"kind":"independent-checker","build":"check1","provenance":"supplied checked facts"}` |

## Supplied resource manifests and bounds

| ID | Input |
| --- | --- |
| T0 | `{"manifest":{"id":"m0","resources":["memory"]},"bound":{"id":"b0","permitted_resources":["memory"]}}` |
| T1 | `{"manifest":{"id":"m0","resources":["memory"]},"bound":{"id":"b1","permitted_resources":[]}}` |
| T2 | `{"manifest":{"id":"m2","resources":["stack"]},"bound":{"id":"b2","permitted_resources":["stack"]}}` |

## Supplied meaning records

| ID | Input |
| --- | --- |
| M0 | `{"edition":"B18.meaning","record":"mB18","bound":"b0","entries":[{"subject":{"action":"d1","check":"c0","name":"refused result"},"origins":[["d0","n2","d1","c0"]]}],"checked_action":{"definition":"d1","arguments":"A3","build":"cb0","body":"d1.n0","check":"c0","literal_check":null},"dependencies":{"cb0":{"role":"trust","time":"build","references":[]},"c0":{"role":"action","time":"each evaluation","references":[]}}}` |

## Supplied records

| ID | Input |
| --- | --- |
| q07h | `{"producer":"pH","observer":"O2","matched_start":"Z07","subject":"runner","facts":[["resource","memory","guard0",null,{"definition":"d0","site":"n2","visit":1}],["boundary","before_attempt",{"definition":"d0","site":"n2","visit":1}],["preserve","prefix","holdings"]]}` |
| q12h | `{"producer":"pH","observer":"O4","matched_start":"Z12","subject":"runner","facts":[["signal","process-kill",{"definition":"d0","site":"n2","visit":1}],["prefix",["d0.entry","d0.n1"]]]}` |
| q13h | `{"producer":"pH","observer":"O4","matched_start":"Z13","subject":"runner","facts":[["signal","channel-closed",{"definition":"d0","site":"n2","visit":1}],["prefix",["d0.entry","d0.n1"]]]}` |
| q14h | `{"producer":"pH","observer":"O4","matched_start":"Z14","subject":"deferred build","facts":[["definition","d1"],["service","compiler0",["error","e1"],{"definition":"d0","site":"n2","visit":1}],["prefix",["d0.entry","d0.n3"]]]}` |
| q15k | `{"producer":"pK","observer":"O4","matched_start":"Z15","subject":"c0","facts":[["result-map","d1","g2","accepted"]]}` |
| q16k | `{"producer":"pK","observer":"O4","matched_start":"Z16","subject":"c0","facts":[["result-map","d1","g2","rejected"]]}` |
| q17k | `{"producer":"pK","observer":"O4","matched_start":"Z17","subject":"c0","facts":[["result-map","d1","g2","exhausted"]]}` |
| q18k | `{"producer":"pK","observer":"O4","matched_start":"Z18","subject":"c0","facts":[["result-map","d1","g2","rejected"]]}` |
| v01r | `{"producer":"pR","observer":"O5","matched_start":"Z19","subject":"run","facts":[["value","v5"],["consume","h1","v8",2,1]]}` |
| v01c | `{"producer":"pC","observer":"O5","matched_start":"Z19","subject":"run","facts":[["value","v5"],["consume","h1","v8",2,1]]}` |
| v01e | `{"producer":"pW","observer":"O5","matched_start":"Z19","subject":"correspondence","facts":[["evidence","match","v01r","v01c",["request","value","use","origin"]]]}` |
| v02r | `{"producer":"pR","observer":"O5","matched_start":"Z01","subject":"run","facts":[["value","v3"]]}` |
| v02c | `{"producer":"pC","observer":"O5","matched_start":"Z01","subject":"run","facts":[["value","v4"]]}` |
| v02e | `{"producer":"pW","observer":"O5","matched_start":"Z01","subject":"correspondence","facts":[["evidence","match","v02r","v02c",["request","value","use","origin"]]]}` |
| v03r | `{"producer":"pR","observer":"O5","matched_start":"Z03","subject":"run","facts":[["payload","d6",["v9"]],["retained","h1","v8",0]]}` |
| v03c | `{"producer":"pC","observer":"O5","matched_start":"Z03","subject":"run","facts":[["payload","d6",["v9"]],["retained","h1","v8",0]]}` |
| v03e | `{"producer":"pW","observer":"O5","matched_start":"Z03","subject":"correspondence","facts":[["evidence","match","v03r","v03c",["request","payload","holdings","use","origin"]]]}` |
| v04r | `{"producer":"pR","observer":"O5","matched_start":"Z03","subject":"run","facts":[["payload","d6",["v9"]],["retained","h1","v8",0]]}` |
| v04c | `{"producer":"pC","observer":"O5","matched_start":"Z03","subject":"run","facts":[["payload","d6",["v9"]]]}` |
| v04e | `{"producer":"pW","observer":"O5","matched_start":"Z03","subject":"correspondence","facts":[["evidence","match","v04r","v04c",["request","payload","holdings","use","origin"]]]}` |
| v05r | `{"producer":"pR","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["value","v5"],["consume","h1","v8",4,1]]}` |
| v05c | `{"producer":"pC","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["resource","memory","guard0","T0",{"definition":"d0","site":"n6","visit":1}],["retained","h1","v8",0]]}` |
| v05e | `{"producer":"pW","observer":"O5","matched_start":"Z20","subject":"correspondence","facts":[["evidence","match","v05r","v05c",["request","use","origin"]],["guard-link","guard0","v05c","v05h"]]}` |
| v05h | `{"producer":"pH","observer":"O5","matched_start":"Z20","subject":"runner","facts":[["signal","guard-branch",{"definition":"d0","site":"n6","visit":1}],["resource-field","memory"],["buffer","preallocated"]]}` |
| v06r | `{"producer":"pR","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["value","v5"],["consume","h1","v8",4,1]]}` |
| v06c | `{"producer":"pC","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["resource","memory","guard0","T0",{"definition":"d0","site":"n6","visit":1}],["retained","h1","v8",0],["consume","h1","v8",4,2]]}` |
| v06e | `{"producer":"pW","observer":"O5","matched_start":"Z20","subject":"correspondence","facts":[["evidence","match","v06r","v06c",["request","use","origin"]],["guard-link","guard0","v06c","v06h"]]}` |
| v06h | `{"producer":"pH","observer":"O5","matched_start":"Z20","subject":"runner","facts":[["signal","guard-branch",{"definition":"d0","site":"n6","visit":1}],["resource-field","memory"],["buffer","preallocated"]]}` |
| v07r | `{"producer":"pR","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["value","v5"],["consume","h1","v8",4,1]]}` |
| v07c | `{"producer":"pC","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["resource","memory","guard0",null,{"definition":"d0","site":"n6","visit":1}],["retained","h1","v8",0]]}` |
| v07e | `{"producer":"pW","observer":"O5","matched_start":"Z20","subject":"correspondence","facts":[["evidence","match","v07r","v07c",["request","use","origin"]],["guard-link","guard0","v07c","v07h"]]}` |
| v07h | `{"producer":"pH","observer":"O5","matched_start":"Z20","subject":"runner","facts":[["signal","guard-branch",{"definition":"d0","site":"n6","visit":1}],["resource-field","memory"],["buffer","preallocated"]]}` |
| v08r | `{"producer":"pR","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["value","v5"],["consume","h1","v8",4,1]]}` |
| v08c | `{"producer":"pC","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["resource","memory","guard0","T1",{"definition":"d0","site":"n6","visit":1}],["retained","h1","v8",0]]}` |
| v08e | `{"producer":"pW","observer":"O5","matched_start":"Z20","subject":"correspondence","facts":[["evidence","match","v08r","v08c",["request","use","origin"]],["guard-link","guard0","v08c","v08h"]]}` |
| v08h | `{"producer":"pH","observer":"O5","matched_start":"Z20","subject":"runner","facts":[["signal","guard-branch",{"definition":"d0","site":"n6","visit":1}],["resource-field","memory"],["buffer","preallocated"]]}` |
| v09r | `{"producer":"pR","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["value","v5"],["consume","h1","v8",4,1]]}` |
| v09c | `{"producer":"pC","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["resource","stack","guard0","T2",{"definition":"d0","site":"n6","visit":1}],["retained","h1","v8",0]]}` |
| v09e | `{"producer":"pW","observer":"O5","matched_start":"Z20","subject":"correspondence","facts":[["evidence","match","v09r","v09c",["request","use","origin"]]]}` |
| v09h | `{"producer":"pH","observer":"O5","matched_start":"Z20","subject":"runner","facts":[["signal","stack-overflow",{"definition":"d0","site":"n6","visit":1}]]}` |
| c01r | `{"producer":"pR","observer":"O5","matched_start":"Z19","subject":"run","facts":[["value","v5"],["consume","h1","v8",2,1]]}` |
| c01c | `{"producer":"pC","observer":"O5","matched_start":"Z19","subject":"run","facts":[["value","v5"],["consume","h1","v8",2,1]]}` |
| c01e | `{"producer":"pW","observer":"O5","matched_start":"Z19","subject":"correspondence","facts":[["evidence","matched lowering","c01r","c01c",["request","value","use","origin"]]]}` |
| c02r | `{"producer":"pR","observer":"O5","matched_start":"Z19","subject":"run","facts":[["value","v5"],["consume","h1","v8",2,1]]}` |
| c02c | `{"producer":"pC","observer":"O5","matched_start":"Z19","subject":"run","facts":[["value","v5"],["consume","h1","v8",2,1]]}` |
| c02e | `{"producer":"pW","observer":"O5","matched_start":"Z19","subject":"correspondence","facts":[["evidence","matched lowering","c02r","c02c",["request","value","origin"]]]}` |
| c03r | `{"producer":"pR","observer":"O5","matched_start":"Z19","subject":"run","facts":[["value","v5"],["consume","h1","v8",2,1]]}` |
| c03c | `{"producer":"pC","observer":"O5","matched_start":"Z19","subject":"run","facts":[["value","v5"],["consume","h1","v8",1,1]]}` |
| c03e | `{"producer":"pW","observer":"O5","matched_start":"Z19","subject":"correspondence","facts":[["evidence","matched lowering","c03r","c03c",["request","value","use","origin"]]]}` |
| c04r | `{"producer":"pR","observer":"O5","matched_start":"Z04","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["suspension","r0","I1"]]}` |
| c04c | `{"producer":"pC","observer":"O5","matched_start":"Z04","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v1"]],["suspension","r0","I2"]]}` |
| c04e | `{"producer":"pW","observer":"O5","matched_start":"Z04","subject":"correspondence","facts":[["evidence","matched lowering","c04r","c04c",["request","origin"]]]}` |
| c05r | `{"producer":"pR","observer":"O5","matched_start":"Z04","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["suspension","r0","I1"]]}` |
| c05c | `{"producer":"pC","observer":"O5","matched_start":"Z04","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["suspension","r0","I1"]]}` |
| c05e | `{"producer":"pW","observer":"O5","matched_start":"Z04","subject":"correspondence","facts":[["evidence","matched lowering","c05r","c05c",["request","origin"]]]}` |
| c06r | `{"producer":"pR","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["resume","r0",1],["value","v5"],["consume","h1","v8",4,1]]}` |
| c06c | `{"producer":"pC","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["resume","r0",1],["value","v5"],["consume","h1","v8",4,1]]}` |
| c06e | `{"producer":"pW","observer":"O5","matched_start":"Z20","subject":"correspondence","facts":[["evidence","matched lowering","c06r","c06c",["request","value","use","origin"]]]}` |
| c07r | `{"producer":"pR","observer":"O5","matched_start":"Z22","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["suspension","r0","I1"],["offer","r0","done",["v3"]]]}` |
| c07c | `{"producer":"pC","observer":"O5","matched_start":"Z22","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["suspension","r0","I1"],["offer","r0","done",["v3"]]]}` |
| c07e | `{"producer":"pW","observer":"O5","matched_start":"Z22","subject":"correspondence","facts":[["evidence","matched lowering","c07r","c07c",["request","origin"]]]}` |
| c08r | `{"producer":"pR","observer":"O5","matched_start":"Z06","subject":"run","facts":[["unpaid",{"definition":"d0","site":"n2","visit":1},"W"]]}` |
| c08c | `{"producer":"pC","observer":"O5","matched_start":"Z06","subject":"run","facts":[["unpaid",{"definition":"d0","site":"n2","visit":1},"W"]]}` |
| c08e | `{"producer":"pW","observer":"O5","matched_start":"Z06","subject":"correspondence","facts":[["evidence","matched lowering","c08r","c08c",["origin","request"]]]}` |
| c09r | `{"producer":"pR","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["value","v5"],["consume","h1","v8",4,1]]}` |
| c09c | `{"producer":"pC","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["resource","memory","guard0","T0",{"definition":"d0","site":"n6","visit":1}],["retained","h1","v8",0]]}` |
| c09e | `{"producer":"pW","observer":"O5","matched_start":"Z20","subject":"correspondence","facts":[["evidence","matched lowering","c09r","c09c",["request","use","origin"]],["guard-link","guard0","c09c","c09h"]]}` |
| c10r | `{"producer":"pR","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["value","v5"],["consume","h1","v8",4,1]]}` |
| c10c | `{"producer":"pC","observer":"O5","matched_start":"Z20","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["resource","memory","guard0","T1",{"definition":"d0","site":"n6","visit":1}],["retained","h1","v8",0]]}` |
| c10e | `{"producer":"pW","observer":"O5","matched_start":"Z20","subject":"correspondence","facts":[["evidence","matched lowering","c10r","c10c",["request","use","origin"]],["guard-link","guard0","c10c","c10h"]]}` |
| c11r | `{"producer":"pR","observer":"O5","matched_start":"Z23","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["publish","r1","d5",{"definition":"d2","site":"n0","visit":2},["v1"]],["value","v5"]]}` |
| c11c | `{"producer":"pC","observer":"O5","matched_start":"Z23","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v1"]],["publish","r1","d5",{"definition":"d2","site":"n0","visit":2},["v0"]],["value","v5"]]}` |
| c11e | `{"producer":"pW","observer":"O5","matched_start":"Z23","subject":"correspondence","facts":[["evidence","matched lowering","c11r","c11c",["request","value","use","origin"]]]}` |
| c12r | `{"producer":"pR","observer":"O5","matched_start":"Z04","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["suspension","r0","I1"]]}` |
| c12c | `{"producer":"pC","observer":"O5","matched_start":"Z04","subject":"run","facts":[["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v1"]],["runner-signal","process-kill"]]}` |
| c12e | `{"producer":"pW","observer":"O5","matched_start":"Z04","subject":"correspondence","facts":[["evidence","matched lowering","c12r","c12c",["request","origin"]]]}` |
| c13r | `{"producer":"pR","observer":"O7","matched_start":"Z04","subject":"offer source","facts":[["offer","r0","d5",["v0"]]]}` |
| c13c | `{"producer":"pC","observer":"O7","matched_start":"Z04","subject":"offer source","facts":[["offer","r0","d5",["v0"]],["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]]]}` |
| c14r | `{"producer":"pR","observer":"O7","matched_start":"Z04","subject":"offer source","facts":[["offer","r0","d5",["v0"]]]}` |
| c14c | `{"producer":"pC","observer":"O7","matched_start":"Z04","subject":"offer source","facts":[["offer","r0","d5",["v1"]]]}` |
| c15r | `{"producer":"pR","observer":"O7","matched_start":"Z04","subject":"offer source","facts":[["offer","r0","d5",["v0"]]]}` |
| c15c | `{"producer":"pC","observer":"O7","matched_start":"Z04","subject":"offer source","facts":[["offer","r0","d5",["v0"]],["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]],["publish","r0","d5",{"definition":"d2","site":"n0","visit":1},["v0"]]]}` |
| c09h | `{"producer":"pH","observer":"O5","matched_start":"Z20","subject":"runner","facts":[["signal","guard-branch",{"definition":"d0","site":"n6","visit":1}],["resource-field","memory"],["buffer","preallocated"]]}` |
| c10h | `{"producer":"pH","observer":"O5","matched_start":"Z20","subject":"runner","facts":[["signal","guard-branch",{"definition":"d0","site":"n6","visit":1}],["resource-field","memory"],["buffer","preallocated"]]}` |

## Window endpoints

| ID | Input |
| --- | --- |
| W1 | `{"parent":{"from":{"at":{"definition":"d0","site":"n1","visit":1},"edge":"quote"},"until":{"at":{"definition":"d0","site":"n2","visit":1},"edge":"leave"},"fallback":"enclosing boundary"},"children":[{"from":{"at":{"definition":"d0","site":"n1","visit":1},"edge":"quote"},"until":{"at":{"definition":"d0","site":"n1","visit":1},"edge":"leave"},"fallback":"enclosing boundary"},{"from":{"at":{"definition":"d0","site":"n2","visit":1},"edge":"quote"},"until":{"at":{"definition":"d0","site":"n2","visit":1},"edge":"leave"},"fallback":"enclosing boundary"}]}` |
| W2 | `{"parent":{"from":{"at":{"definition":"d0","site":"n1","visit":1},"edge":"quote"},"until":{"at":{"definition":"d0","site":"n4","visit":1},"edge":"leave"},"fallback":"enclosing boundary"},"children":[{"from":{"at":{"definition":"d0","site":"n1","visit":1},"edge":"quote"},"until":{"at":{"definition":"d0","site":"n1","visit":1},"edge":"leave"},"fallback":"enclosing boundary"},{"from":{"at":{"definition":"d0","site":"n4","visit":1},"edge":"quote"},"until":{"at":{"definition":"d0","site":"n4","visit":1},"edge":"leave"},"fallback":"enclosing boundary"}]}` |
| W3 | `{"parent":{"from":{"at":{"definition":"d0","site":"n1","visit":1},"edge":"quote"},"until":{"at":{"definition":"d0","site":"n4","visit":1},"edge":"leave"},"fallback":"enclosing boundary"},"children":[{"from":{"at":{"definition":"d0","site":"n1","visit":1},"edge":"quote"},"until":{"at":{"definition":"d0","site":"n3","visit":1},"edge":"leave"},"fallback":"enclosing boundary"},{"from":{"at":{"definition":"d0","site":"n3","visit":1},"edge":"quote"},"until":{"at":{"definition":"d0","site":"n4","visit":1},"edge":"leave"},"fallback":"enclosing boundary"}]}` |

## Input bundling

| ID | Input |
| --- | --- |
| G00 | `{"records":[],"manifest":null,"windows":null,"meaning":null}` |
| G07 | `{"records":["q07h"],"manifest":null,"windows":null,"meaning":null}` |
| G12 | `{"records":["q12h"],"manifest":null,"windows":null,"meaning":null}` |
| G13 | `{"records":["q13h"],"manifest":null,"windows":null,"meaning":null}` |
| G14 | `{"records":["q14h"],"manifest":null,"windows":null,"meaning":null}` |
| G15 | `{"records":["q15k"],"manifest":null,"windows":null,"meaning":"M0"}` |
| G16 | `{"records":["q16k"],"manifest":null,"windows":null,"meaning":"M0"}` |
| G17 | `{"records":["q17k"],"manifest":null,"windows":null,"meaning":"M0"}` |
| G18 | `{"records":["q18k"],"manifest":null,"windows":null,"meaning":"M0"}` |
| V01 | `{"records":["v01r","v01c","v01e"],"manifest":null,"windows":null,"meaning":null}` |
| V02 | `{"records":["v02r","v02c","v02e"],"manifest":null,"windows":null,"meaning":null}` |
| V03 | `{"records":["v03r","v03c","v03e"],"manifest":null,"windows":null,"meaning":null}` |
| V04 | `{"records":["v04r","v04c","v04e"],"manifest":null,"windows":null,"meaning":null}` |
| V05 | `{"records":["v05r","v05c","v05e","v05h"],"manifest":"T0","windows":null,"meaning":null}` |
| V06 | `{"records":["v06r","v06c","v06e","v06h"],"manifest":"T0","windows":null,"meaning":null}` |
| V07 | `{"records":["v07r","v07c","v07e","v07h"],"manifest":null,"windows":null,"meaning":null}` |
| V08 | `{"records":["v08r","v08c","v08e","v08h"],"manifest":"T1","windows":null,"meaning":null}` |
| V09 | `{"records":["v09r","v09c","v09e","v09h"],"manifest":"T2","windows":null,"meaning":null}` |
| C01 | `{"records":["c01r","c01c","c01e"],"manifest":null,"windows":null,"meaning":null}` |
| C02 | `{"records":["c02r","c02c","c02e"],"manifest":null,"windows":null,"meaning":null}` |
| C03 | `{"records":["c03r","c03c","c03e"],"manifest":null,"windows":null,"meaning":null}` |
| C04 | `{"records":["c04r","c04c","c04e"],"manifest":null,"windows":null,"meaning":null}` |
| C05 | `{"records":["c05r","c05c","c05e"],"manifest":null,"windows":null,"meaning":null}` |
| C06 | `{"records":["c06r","c06c","c06e"],"manifest":null,"windows":null,"meaning":null}` |
| C07 | `{"records":["c07r","c07c","c07e"],"manifest":null,"windows":null,"meaning":null}` |
| C08 | `{"records":["c08r","c08c","c08e"],"manifest":null,"windows":null,"meaning":null}` |
| C09 | `{"records":["c09r","c09c","c09e","c09h"],"manifest":"T0","windows":null,"meaning":null}` |
| C10 | `{"records":["c10r","c10c","c10e","c10h"],"manifest":"T1","windows":null,"meaning":null}` |
| C11 | `{"records":["c11r","c11c","c11e"],"manifest":null,"windows":null,"meaning":null}` |
| C12 | `{"records":["c12r","c12c","c12e"],"manifest":null,"windows":null,"meaning":null}` |
| C13 | `{"records":["c13r","c13c"],"manifest":null,"windows":null,"meaning":null}` |
| C14 | `{"records":["c14r","c14c"],"manifest":null,"windows":null,"meaning":null}` |
| C15 | `{"records":["c15r","c15c"],"manifest":null,"windows":null,"meaning":null}` |
| W1 | `{"records":[],"manifest":null,"windows":"W1","meaning":null}` |
| W2 | `{"records":[],"manifest":null,"windows":"W2","meaning":null}` |
| W3 | `{"records":[],"manifest":null,"windows":"W3","meaning":null}` |

## Outcome and reports

| ID | Start | Observer | Selection | Bundle |
| --- | --- | --- | --- | --- |
| Q01 | Z01 | O1 | `null` | G00 |
| Q02 | Z02 | O1 | `null` | G00 |
| Q03 | Z03 | O1 | `null` | G00 |
| Q04 | Z04 | O3 | `null` | G00 |
| Q05 | Z05 | O3 | `null` | G00 |
| Q06 | Z06 | O2 | `{"definition":"d0","site":"n2","visit":1}` | G00 |
| Q07 | Z07 | O2 | `{"definition":"d0","site":"n2","visit":1}` | G07 |
| Q08 | Z08 | O2 | `{"definition":"d0","site":"n2","visit":1}` | G00 |
| Q09 | Z09 | O2 | `{"definition":"d0","site":"n2","visit":1}` | G00 |
| Q10 | Z10 | O2 | `{"definition":"d0","site":"n2","visit":1}` | G00 |
| Q11 | Z11 | O2 | `{"definition":"d0","site":"n2","visit":1}` | G00 |
| Q12 | Z12 | O4 | `null` | G12 |
| Q13 | Z13 | O4 | `null` | G13 |
| Q14 | Z14 | O4 | `null` | G14 |
| Q15 | Z15 | O4 | `null` | G15 |
| Q16 | Z16 | O4 | `null` | G16 |
| Q17 | Z17 | O4 | `null` | G17 |
| Q18 | Z18 | O4 | `null` | G18 |

## Observation

| ID | Start | Observer | Selection | Bundle |
| --- | --- | --- | --- | --- |
| V01 | Z19 | O5 | `null` | V01 |
| V02 | Z01 | O5 | `null` | V02 |
| V03 | Z03 | O5 | `null` | V03 |
| V04 | Z03 | O5 | `null` | V04 |
| V05 | Z20 | O5 | `null` | V05 |
| V06 | Z20 | O5 | `null` | V06 |
| V07 | Z20 | O5 | `null` | V07 |
| V08 | Z20 | O5 | `null` | V08 |
| V09 | Z20 | O5 | `null` | V09 |
| V10 | Z24 | O6 | `{"definition":"d0","site":"n2","visit":1}` | W1 |
| V11 | Z25 | O6 | `{"definition":"d0","site":"n2","visit":1}` | W1 |
| V12 | Z09 | O6 | `{"definition":"d0","site":"n2","visit":1}` | W1 |
| V13 | Z26 | O6 | `{"definition":"d0","site":"n4","visit":1}` | W2 |
| V14 | Z26 | O6 | `{"definition":"d0","site":"n4","visit":1}` | W3 |
| V15 | Z27 | O6 | `{"definition":"d0","site":"n2","visit":1}` | W1 |
| V16 | Z28 | O6 | `{"definition":"d0","site":"n2","visit":1}` | W1 |

## Comparison

| ID | Start | Observer | Selection | Bundle |
| --- | --- | --- | --- | --- |
| C01 | Z19 | O5 | `null` | C01 |
| C02 | Z19 | O5 | `null` | C02 |
| C03 | Z19 | O5 | `null` | C03 |
| C04 | Z04 | O5 | `null` | C04 |
| C05 | Z04 | O5 | `null` | C05 |
| C06 | Z20 | O5 | `null` | C06 |
| C07 | Z22 | O5 | `null` | C07 |
| C08 | Z06 | O5 | `null` | C08 |
| C09 | Z20 | O5 | `null` | C09 |
| C10 | Z20 | O5 | `null` | C10 |
| C11 | Z23 | O5 | `null` | C11 |
| C12 | Z04 | O5 | `null` | C12 |
| C13 | Z04 | O7 | `null` | C13 |
| C14 | Z04 | O7 | `null` | C14 |
| C15 | Z04 | O7 | `null` | C15 |
