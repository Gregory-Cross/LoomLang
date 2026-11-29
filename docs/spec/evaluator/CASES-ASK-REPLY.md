# Batch 19 · Fixed inputs

A start is one row with the named lookup maps and initial state. A reference identifies one pool value within that start. An occurrence is one written node in a resolved definition. A visit is its positive index at that occurrence. A frame lists retained bindings and, when present, the let that receives a value and the body that follows. Use a fresh copy of the input for each observer.

Read the tables in order. Derive the phase reached and the records requested by each observer. The grant map supplies W and C when present. The complete handle map is the admission lookup. Definition lists give the resolved definition order. Positions are in written order and start at one.

Treat each reply entry as an ordered offer. The schedule address r0 refers to the first request or to r0 in the supplied suspension. A done offer with an empty fields list supplies no external fields. A supplied scope uses its listed continuation, frames, holdings and prefix. Each synthetic supplied-operand scope gives its positions directly and has no export. An interruption names an offered marker. A paired observation is a supplied record for comparison.

## Profiles

| Profile | Input |
| --- | --- |
| H01 | `{"build":"B0","export":"b","paired_descriptor":"E0","canonical_descriptor":"K0","hash_descriptor":"H0","root_account":"root","grant_axes":["W","C"],"default_grants":{},"serial":true,"optional_reuse":false,"marked_calls":false}` |
| H02 | `{"build":"B0","export":null,"paired_descriptor":"E1","canonical_descriptor":"K0","hash_descriptor":"H0","root_account":"root","grant_axes":["W","C"],"default_grants":{},"serial":true,"optional_reuse":false,"marked_calls":false}` |

## Complete pool

| Reference | Input |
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

## Complete admission maps

| Map | Input |
| --- | --- |
| A01 | `{"h0":{"reference":"v0","names":{}}}` |
| A02 | `{"h0":{"reference":"v1","names":{}}}` |
| A03 | `{"h0":{"reference":"v2","names":{}}}` |
| A04 | `{"h0":{"reference":"v6","names":{}}}` |
| A05 | `{}` |
| A06 | `{"h0":{"reference":"v3","names":{}}}` |

## Declarations

| Set | Input |
| --- | --- |
| T01 | `{"choices":{"tk":{"use_once":true,"cases":["nat"]},"order":{"use_once":false,"cases":["unit","unit","unit"]},"truth":{"use_once":false,"cases":["unit","unit"]},"option":{"use_once":false,"cases":["unit","nat"]}},"sorts":["nat","unit","bytes"]}` |

## Initial states

| State | Input |
| --- | --- |
| I01 | `{"scope":{"kind":"entry","activation":0,"next_activation":1,"next_name":0},"prefix":[],"request_prefix":[],"cache":{},"hold":{"W":0,"C":0},"holdings":[],"counts":{}}` |
| I02 | `{"scope":{"kind":"supplied suspension","activation":2,"next_activation":3,"next_name":1,"history":"Input starts at this boundary. Earlier execution is outside this fixture.","request":"r0","port":"d5","occurrence":{"definition":"d2","site":"n0","visit":1},"arguments":["v0"],"continuation":{"origin":{"definition":"d2","site":"n2","visit":1},"activation":2,"parameters":["y0"],"body":"n3","environment":{}},"frames":[{"activation":0,"definition":"d0","bindings":{"d0.p0":"v0","d0.n0":"v8"},"receive_at":"n3","body":"n6"},{"activation":2,"definition":"d2","bindings":{"d2.r0.x0":"v0"}}]},"prefix":[],"request_prefix":[{"request":"r0","port":"d5","arguments":["v0"]}],"cache":{},"hold":{"W":0,"C":0},"holdings":[{"name":"h1","reference":"v8","holder":0,"maker":{"definition":"d3","site":"n0","visit":1},"making_activation":1}],"counts":{"d2.n0":1,"d2.n2":1}}` |
| I03 | `{"scope":{"kind":"source judgment","activation":0,"next_activation":1,"next_name":0},"prefix":[],"request_prefix":[],"cache":{},"hold":{"W":0,"C":0},"holdings":[],"counts":{}}` |
| I04 | `{"scope":{"kind":"supplied operand comparison","activation":1,"next_activation":2,"next_name":0,"occurrence":{"definition":"d1","site":"n0","visit":1},"function":{"binding":"d1.r0.x0","origin":{"definition":"d0","site":"n1","visit":1},"environment":{}},"positions":[{"reference":"v3","witness":null},{"reference":"v4","witness":null}]},"prefix":[],"request_prefix":[],"cache":{},"hold":{"W":0,"C":0},"holdings":[],"counts":{}}` |
| I05 | `{"scope":{"kind":"supplied operand comparison","activation":1,"next_activation":2,"next_name":0,"occurrence":{"definition":"d1","site":"n0","visit":1},"function":{"binding":"d1.r0.x0","origin":{"definition":"d0","site":"n1","visit":1},"environment":{}},"positions":[{"reference":"v3","witness":null}]},"prefix":[],"request_prefix":[],"cache":{},"hold":{"W":0,"C":0},"holdings":[],"counts":{}}` |

## Additional input contexts

| Context | Input |
| --- | --- |
| K01 | `{"membership":{},"conditions":{},"evidence":{}}` |
| K02 | `{"membership":{},"conditions":{"d5":[{"test":"d8","parameters":[1]}]},"evidence":{}}` |
| K03 | `{"membership":{},"conditions":{"d5":[{"test":"d9","parameters":[1]}]},"evidence":{}}` |
| K04 | `{"membership":{},"conditions":{},"evidence":{},"paired_observation":{"request_prefix":[{"request":"r0","port":"d5","arguments":["v0"]}]}}` |
| K05 | `{"membership":{},"conditions":{},"evidence":{},"paired_observation":{"request_prefix":[{"request":"r0","port":"d5","arguments":["v1"]}]}}` |
| K06 | `{"membership":{},"conditions":{},"evidence":{},"manifest_query":{"term":{"definition":"d0","site":"n0","visit":1},"signature":["d5"],"permitted_output_symbols":["d5"],"dependencies":{}}}` |

## Schedules

| Schedule | Input |
| --- | --- |
| S01 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[]}]}` |
| S02 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[{"port":"done","fields":[]}]}]}` |
| S03 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[{"port":"done","fields":["v3"]},{"port":"done","fields":[]}]}]}` |
| S04 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[{"port":"done","fields":[]},{"port":"done","fields":[]}]}]}` |
| S05 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[{"port":"done","fields":["v3"]}]}]}` |
| S06 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[{"port":"other","fields":[]},{"port":"done","fields":[]}]}]}` |
| S07 | `{"interruption":{"at":{"definition":"d2","site":"n0","visit":1},"marker":"before_attempt"},"reply_offers":[{"request":"r0","offers":[]}]}` |
| S08 | `{"interruption":{"at":{"definition":"d2","site":"n0","visit":1},"marker":"after_full_hold"},"reply_offers":[{"request":"r0","offers":[]}]}` |
| S09 | `{"interruption":{"at":{"definition":"d2","site":"n0","visit":1},"marker":"after_commit"},"reply_offers":[{"request":"r0","offers":[]}]}` |
| S10 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[{"port":"done","fields":["v3","v4"]}]}]}` |
| S11 | `{"interruption":{"at":{"definition":"d0","site":"n6","visit":1},"marker":"before_attempt"},"reply_offers":[{"request":"r0","offers":[{"port":"done","fields":[]}]}]}` |
| S12 | `{"interruption":{"at":{"definition":"d0","site":"n0","visit":1},"marker":"before_attempt"},"reply_offers":[{"request":"r0","offers":[]}]}` |
| S13 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[{"port":"supplied","fields":["v3"]}]}]}` |
| S14 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[{"port":"supplied","fields":["v3","v4"]}]}]}` |
| S15 | `{"interruption":null,"reply_offers":[{"request":"r0","offers":[{"port":"done","fields":["v4"]},{"port":"done","fields":["v3"]},{"port":"done","fields":[]}]}]}` |

## Observer order

| Observer | Input |
| --- | --- |
| O01 | `["ordinary","linked-exact","account"]` |
| O02 | `["request-prefix","continuation-frames","account"]` |
| O03 | `["reply-attempts","request-prefix","account"]` |
| O04 | `["admission","verdict","record"]` |
| O05 | `["comparison","request-prefix","account"]` |
| O06 | `["meaning-manifest","uses","request-prefix","account"]` |
| O07 | `["operand-provenance","quote-record","account"]` |

## Resolved programs

| Program | Entry | Declarations | Position | Definition | Body or signature |
| --- | --- | --- | --- | --- | --- |
| P01 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d0.p0"],"n2":["bind",["y0"],"n3"],"n3":["local","d0.n2.y0"]}}` |
| P01 | d0 | T01 | 2 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P02 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v3"],"n3":["let","n4","n6"],"n4":["call","d2",["n5"]],"n5":["local","d0.p0"],"n6":["call","d4",["n7","n8"]],"n7":["local","d0.n0"],"n8":["local","d0.n3"]}}` |
| P02 | d0 | T01 | 2 | d2 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}}` |
| P02 | d0 | T01 | 3 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P02 | d0 | T01 | 4 | d4 | `{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}}` |
| P02 | d0 | T01 | 5 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P03 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v3"],"n3":["call","d5",["n4","n5"]],"n4":["local","d0.p0"],"n5":["bind",["y0"],"n6"],"n6":["call","d4",["n7","n8"]],"n7":["local","d0.n0"],"n8":["local","d0.n5.y0"]}}` |
| P03 | d0 | T01 | 2 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P03 | d0 | T01 | 3 | d4 | `{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}}` |
| P03 | d0 | T01 | 4 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P04 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v3"],"n3":["let","n4","n6"],"n4":["call","d2",["n5"]],"n5":["local","d0.p0"],"n6":["call","d4",["n7","n8"]],"n7":["local","d0.n0"],"n8":["local","d0.n3"]}}` |
| P04 | d0 | T01 | 2 | d2 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}}` |
| P04 | d0 | T01 | 3 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P04 | d0 | T01 | 4 | d4 | `{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}}` |
| P04 | d0 | T01 | 5 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P04 | d0 | T01 | 6 | d8 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"truth","root":"n0","nodes":{"n0":["case","truth",1,"n1"],"n1":["tuple",[]]},"test_only":true}` |
| P04 | d0 | T01 | 7 | d9 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"truth","root":"n0","nodes":{"n0":["case","truth",0,"n1"],"n1":["tuple",[]]},"test_only":true}` |
| P05 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v3"],"n3":["let","n4","n6"],"n4":["call","d1",["n5","n9"]],"n5":["local","d0.p0"],"n6":["call","d4",["n7","n8"]],"n7":["local","d0.n0"],"n8":["local","d0.n3"],"n9":["bind",["y0"],"n10"],"n10":["call","d2",["n11"]],"n11":["local","d0.n9.y0"]}}` |
| P05 | d0 | T01 | 2 | d2 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}}` |
| P05 | d0 | T01 | 3 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P05 | d0 | T01 | 4 | d4 | `{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}}` |
| P05 | d0 | T01 | 5 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P05 | d0 | T01 | 6 | d1 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["bytes"],"result":"unit","multiplicity":"1"}}],"result":"unit","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x1",["n1"]],"n1":["local","d1.r0.x0"]}}` |
| P06 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n2"],"n1":["literal","v3"],"n2":["call","d1",["n3","n4"]],"n3":["local","d0.p0"],"n4":["bind",["y0"],"n5"],"n5":["call","d7",["n6"]],"n6":["local","d0.n0"]}}` |
| P06 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["let","n1","n3"],"n1":["call","d2",["n2"]],"n2":["local","d1.r0.x0"],"n3":["apply","d1.r0.x1",["n4"]],"n4":["local","d1.n0"]}}` |
| P06 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}}` |
| P06 | d0 | T01 | 4 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P06 | d0 | T01 | 5 | d7 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"unit","root":"n0","nodes":{"n0":["tuple",[]]}}` |
| P07 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n2"],"n1":["literal","v3"],"n2":["call","d1",["n3","n4"]],"n3":["local","d0.p0"],"n4":["bind",["y0"],"n5"],"n5":["call","d7",["n6"]],"n6":["local","d0.n0"]}}` |
| P07 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","rules":[{"patterns":[["var","x0"],["var","x1"]],"body":"n0"}],"nodes":{"n0":["let","n1","n3"],"n1":["apply","d1.r0.x1",["n2"]],"n2":["tuple",[]],"n3":["call","d2",["n4"]],"n4":["local","d1.r0.x0"]}}` |
| P07 | d0 | T01 | 3 | d2 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}}` |
| P07 | d0 | T01 | 4 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P07 | d0 | T01 | 5 | d7 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"unit","root":"n0","nodes":{"n0":["tuple",[]]}}` |
| P08 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n9"],"n1":["call","d3",["n2"]],"n2":["literal","v3"],"n3":["let","n4","n6"],"n4":["call","d2",["n5"]],"n5":["local","d0.p0"],"n6":["call","d4",["n7","n8"]],"n7":["local","d0.n9"],"n8":["local","d0.n3"],"n9":["let","n10","n3"],"n10":["call","d6",["n11"]],"n11":["local","d0.n0"]}}` |
| P08 | d0 | T01 | 2 | d2 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}}` |
| P08 | d0 | T01 | 3 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P08 | d0 | T01 | 4 | d4 | `{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}}` |
| P08 | d0 | T01 | 5 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P08 | d0 | T01 | 6 | d6 | `{"parameters":[{"id":"p0","sort":"tk"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["local","d6.r0.x0"]}}` |
| P09 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d6",["n9"]],"n2":["literal","v3"],"n3":["let","n4","n6"],"n4":["call","d2",["n5"]],"n5":["local","d0.p0"],"n6":["local","d0.n3"],"n9":["call","d3",["n2"]]}}` |
| P09 | d0 | T01 | 2 | d2 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["tuple",[]]}}` |
| P09 | d0 | T01 | 3 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P09 | d0 | T01 | 4 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |
| P09 | d0 | T01 | 5 | d6 | `{"parameters":[{"id":"p0","sort":"tk"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["tuple",[]]}}` |
| P10 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"unit","root":"n0","nodes":{"n0":["call","d1",["n1"]],"n1":["bind",["y0","y1"],"n2"],"n2":["tuple",[]]}}` |
| P10 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat","nat"],"result":"unit","multiplicity":"1"}}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x0",["n1","n2"]],"n1":["literal","v3"],"n2":["literal","v4"]}}` |
| P11 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"unit","root":"n0","nodes":{"n0":["call","d1",["n1"]],"n1":["bind",["y0"],"n2"],"n2":["tuple",[]]}}` |
| P11 | d0 | T01 | 2 | d1 | `{"parameters":[{"id":"p0","bound":{"arguments":["nat"],"result":"unit","multiplicity":"1"}}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["apply","d1.r0.x0",["n1"]],"n1":["literal","v3"]}}` |
| P12 | d0 | T01 | 1 | d0 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","root":"n0","nodes":{"n0":["let","n1","n3"],"n1":["call","d3",["n2"]],"n2":["literal","v3"],"n3":["let","n4","n6"],"n4":["call","d2",["n5"]],"n5":["local","d0.p0"],"n6":["call","d4",["n7","n8"]],"n7":["local","d0.n0"],"n8":["local","d0.n3"]}}` |
| P12 | d0 | T01 | 2 | d2 | `{"parameters":[{"id":"p0","sort":"bytes"}],"result":"unit","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["call","d5",["n1","n2"]],"n1":["local","d2.r0.x0"],"n2":["bind",["y0"],"n3"],"n3":["local","d2.n2.y0"]}}` |
| P12 | d0 | T01 | 3 | d3 | `{"parameters":[{"id":"p0","sort":"nat"}],"result":"tk","rules":[{"patterns":[["var","x0"]],"body":"n0"}],"nodes":{"n0":["case","tk",0,"n1"],"n1":["local","d3.r0.x0"]}}` |
| P12 | d0 | T01 | 4 | d4 | `{"parameters":[{"id":"p0","sort":"tk"},{"id":"p1","sort":"unit"}],"result":"unit","rules":[{"patterns":[["con","tk",0,[["var","x0"]]],["var","x1"]],"body":"n0"}],"nodes":{"n0":["local","d4.r0.x1"]}}` |
| P12 | d0 | T01 | 5 | d5 | `{"parameters":[{"id":"p0","sort":"bytes"},{"id":"p1","bound":{"arguments":["unit"],"result":"unit","multiplicity":"1"}}],"result":"unit","port":"output"}` |

## Ask

| Start | Profile | Program | Offered handles | Admission | Context | Grant | Initial state | Observer | Selection | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q01 | H01 | P02 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O02 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q02 | H01 | P02 | `["h0"]` | A02 | K01 | `{"W":64,"C":8}` | I01 | O02 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q03 | H01 | P02 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S07 |
| Q04 | H01 | P02 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O02 | `{"definition":"d0","site":"n1","visit":1}` | S08 |
| Q05 | H01 | P02 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O02 | `{"definition":"d0","site":"n1","visit":1}` | S09 |
| Q06 | H01 | P01 | `["h0"]` | A03 | K01 | `{"W":64,"C":8}` | I01 | O02 | `null` | S01 |
| Q07 | H01 | P01 | `["h0"]` | A04 | K01 | `{"W":64,"C":8}` | I01 | O02 | `null` | S01 |
| Q08 | H01 | P01 | `["h0"]` | A04 | K01 | `{"W":0,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q09 | H01 | P02 | `["h0"]` | A01 | K01 | `{"W":64,"C":0}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q10 | H01 | P02 | `["h0"]` | A01 | K01 | `{"W":8,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q11 | H01 | P02 | `["h0"]` | A01 | K01 | `{"W":9,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q12 | H01 | P04 | `["h0"]` | A01 | K02 | `{"W":64,"C":8}` | I01 | O02 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q13 | H01 | P04 | `["h0"]` | A01 | K03 | `{"W":64,"C":8}` | I01 | O02 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q14 | H01 | P03 | `[]` | A05 | K01 | `{}` | I03 | O04 | `null` | S01 |
| Q15 | H01 | P02 | `[]` | A05 | K01 | `{}` | I03 | O04 | `null` | S01 |
| Q16 | H01 | P02 | `["h0"]` | A01 | K06 | `{"W":64,"C":8}` | I01 | O06 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q17 | H01 | P05 | `["h0"]` | A01 | K01 | `{"W":64,"C":4}` | I01 | O01 | `{"definition":"d2","site":"n2","visit":1}` | S07 |
| Q18 | H01 | P05 | `["h0"]` | A01 | K01 | `{"W":64,"C":3}` | I01 | O01 | `{"definition":"d2","site":"n2","visit":1}` | S07 |
| Q19 | H01 | P05 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O02 | `{"definition":"d1","site":"n0","visit":1}` | S01 |
| Q20 | H01 | P02 | `["h0"]` | A01 | K01 | `{"W":64}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q21 | H01 | P02 | `["h0"]` | A05 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q22 | H01 | P02 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
| Q23 | H01 | P01 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O02 | `null` | S01 |

## Reply and wait

| Start | Profile | Program | Offered handles | Admission | Context | Grant | Initial state | Observer | Selection | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | H01 | P02 | `[]` | A05 | K01 | `{"W":48,"C":5}` | I02 | O03 | `null` | S01 |
| R02 | H01 | P02 | `[]` | A05 | K01 | `{"W":48,"C":5}` | I02 | O03 | `null` | S03 |
| R03 | H01 | P02 | `[]` | A05 | K01 | `{"W":48,"C":5}` | I02 | O03 | `null` | S02 |
| R04 | H01 | P02 | `[]` | A05 | K01 | `{"W":48,"C":5}` | I02 | O03 | `null` | S04 |
| R05 | H01 | P02 | `[]` | A05 | K01 | `{"W":48,"C":5}` | I02 | O03 | `null` | S05 |
| R06 | H01 | P02 | `[]` | A05 | K01 | `{"W":48,"C":5}` | I02 | O03 | `null` | S06 |
| R07 | H01 | P02 | `[]` | A05 | K01 | `{"W":48,"C":5}` | I02 | O03 | `null` | S10 |
| R08 | H01 | P02 | `[]` | A05 | K01 | `{"W":48,"C":5}` | I02 | O03 | `null` | S15 |
| R09 | H01 | P02 | `[]` | A05 | K04 | `{"W":48,"C":5}` | I02 | O05 | `null` | S01 |
| R10 | H01 | P02 | `[]` | A05 | K05 | `{"W":48,"C":5}` | I02 | O05 | `null` | S01 |

## Resume

| Start | Profile | Program | Offered handles | Admission | Context | Grant | Initial state | Observer | Selection | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U01 | H01 | P01 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O02 | `null` | S02 |
| U02 | H01 | P12 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S02 |
| U03 | H01 | P12 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S03 |
| U04 | H01 | P12 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S04 |
| U05 | H01 | P12 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S11 |
| U06 | H01 | P06 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d1","site":"n0","visit":1}` | S02 |
| U07 | H01 | P07 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d1","site":"n1","visit":1}` | S02 |
| U08 | H01 | P08 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n10","visit":1}` | S02 |
| U09 | H01 | P08 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O02 | `{"definition":"d0","site":"n10","visit":1}` | S01 |
| U10 | H01 | P09 | `[]` | A05 | K01 | `{}` | I03 | O04 | `null` | S01 |
| U11 | H01 | P09 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O02 | `{"definition":"d0","site":"n1","visit":1}` | S02 |
| U12 | H02 | P10 | `[]` | A05 | K01 | `{"W":2,"C":0}` | I04 | O07 | `{"definition":"d1","site":"n0","visit":1}` | S14 |
| U13 | H02 | P10 | `[]` | A05 | K01 | `{"W":1,"C":0}` | I04 | O07 | `{"definition":"d1","site":"n0","visit":1}` | S14 |
| U14 | H02 | P11 | `[]` | A05 | K01 | `{"W":1,"C":0}` | I05 | O07 | `{"definition":"d1","site":"n0","visit":1}` | S13 |
| U15 | H01 | P02 | `[]` | A05 | K01 | `{"W":48,"C":0}` | I02 | O03 | `null` | S02 |
| U16 | H01 | P12 | `["h0"]` | A01 | K01 | `{"W":64,"C":8}` | I01 | O01 | `{"definition":"d0","site":"n1","visit":1}` | S01 |
