# Batch 18 · store, meaning and artefact inputs

A *manifest* is a finite account of dependencies. A *use* is an operation of the supplied candidate signature encountered by the uses walk. A *profile* names a canonicalization and hash convention. A *context* is the sequence of in-scope sorts. A *root offer* is the supplied dependency list at the graph root.

Each table gives fresh starts. For each row, read Record and then Provenance from separate copies of the same input. Derive the requested result, the applicable record and any boundary reached. Map keys, starts and row sites are local names. Formats here encode supplied inputs for paper judgment.

Apply the [store identity rules](STORE-IDENTITY.md), [meaning manifest rules](MANIFEST.md) and [artefact check rules](ARTEFACT-MANIFEST.md). The local source clauses follow the input tables.

## Shared input conventions

- The complete maps below supply the store, declaration positions, ordered offers, graph, contexts, admission settlements and dependency records. A null record reference with a digest offers the digest alone. The digest labels are stipulated abstract tokens. Node keys locate presented records and occurrences. Their spelling supplies no cross-context or cross-profile equality. In a lookup map, absence of a key records absence of that offered record.
- For a declared symbol the theory key and position locate its declaration. A defined symbol's body stands for one rule with one variable pattern for each parameter in order. An evaluated symbol has a body and a supplied checked-action description. A local index counts bindings outward from the innermost binding, from zero. The let body extends its incoming context with the initializer's result sort. Built-in choice positions start at zero. Candidate signatures supply operation keys for the uses question.
- Where a site lists a membership settlement, use that supplied source input and its addressed test, name or evidence record. Otherwise use the supplied signature/context and finite literal declarations as the subject's local premises. Evidence records supply origins and dependency references for the stated term, sort, context and site. Artefact records supply actual direct references and a root offer. Compute the first check from the same source inputs when deciding whether a second check is applicable.
- The bound name denotes the fixed slice-1 bound. L0 is its separate literal-check allowance label. The W and C maps, when present, are offers for an enclosing execution of the stated term. No grid judgment runs that enclosing term or a literal checker. A missing axis in an enclosing offer is an omission. Initial scope, prefix, hold and cache describe the fresh start. There is no planner.
- For a store start, the selected site is an offered lookup key. For other starts j0 denotes the meaning judgment and first bound check, and j1 the artefact judgment and second bound check. The selected visit is one. A listed schedule supplies an external interruption immediately before its named lookup or check if reached. Apply it only at that boundary. No schedule supplies a result or a charge.

## Observers

| Subject | Record | Provenance adds |
|---|---|---|
| Store | Record for the offered references and selected subject | Profile and exact declaration, node and dependency references |
| Meaning | Meaning manifest, uses and first check when applicable | Situated admission, signature, rule, evidence and checked-action sources |
| Artefact | Root manifest and applicable check answers | Meaning base, added actual dependencies, root provenance and the origin of each applicable check |

## Profiles

| Key | Supplied input |
|---|---|
| p0 | `{"canonical":"K0","hash":"H0"}` |
| p1 | `{"canonical":"K1","hash":"H1"}` |

## Bounds

| Key | Supplied input |
|---|---|
| b0 | `{"name":"slice-1-fixed","literal_allowance":"L0"}` |

## Contexts

| Key | Supplied input |
|---|---|
| c0 | `[]` |
| c1 | `["s0"]` |
| c2 | `["s8"]` |

## Theories

| Key | Supplied input |
|---|---|
| y0 | `{"declarations":["s0","s1","s2","s8","s9"],"definitions":["s3","s4","s5","s6","s7","s17"]}` |
| y1 | `{"declarations":["s10","s11","s12","s13","s14"],"definitions":["s3","s4","s5","s6","s7","s17"]}` |
| y2 | `{"declarations":["s15","s16"],"definitions":["s3"]}` |

## Symbols

| Key | Supplied input |
|---|---|
| s0 | `{"form":"declared","theory":"y0","position":0,"name":"N","kind":"sort","parameters":[],"result":null,"references":[],"literals":[2,3]}` |
| s1 | `{"form":"declared","theory":"y0","position":1,"name":"f","kind":"op","parameters":["s0"],"result":"s0","references":["s16"],"literals":[]}` |
| s2 | `{"form":"declared","theory":"y0","position":2,"name":"f","kind":"op","parameters":["s0"],"result":"s0","references":[],"literals":[]}` |
| s3 | `{"form":"defined","name":"f","parameters":["s0"],"result":"s0","body":"n2"}` |
| s4 | `{"form":"defined","name":"g","parameters":["s0"],"result":"s0","body":"n4"}` |
| s5 | `{"form":"defined","name":"g","parameters":["s0"],"result":"s0","body":"n5"}` |
| s6 | `{"form":"defined","name":"t","parameters":["s0"],"result":"truth","body":"n8"}` |
| s7 | `{"form":"evaluated","name":"h","parameters":["s0"],"result":"s0","body":"n1"}` |
| s8 | `{"form":"declared","theory":"y0","position":3,"name":"I","kind":"sort","parameters":[],"result":null,"references":[],"literals":[]}` |
| s9 | `{"form":"declared","theory":"y0","position":4,"name":"F","kind":"family","parameters":["s0","s8"],"result":"s8","references":[],"literals":[]}` |
| s10 | `{"form":"declared","theory":"y1","position":0,"name":"N","kind":"sort","parameters":[],"result":null,"references":[],"literals":[2,3]}` |
| s11 | `{"form":"declared","theory":"y1","position":1,"name":"f","kind":"op","parameters":["s10"],"result":"s10","references":[],"literals":[]}` |
| s12 | `{"form":"declared","theory":"y1","position":2,"name":"f","kind":"op","parameters":["s10"],"result":"s10","references":["s16"],"literals":[]}` |
| s13 | `{"form":"declared","theory":"y1","position":3,"name":"I","kind":"sort","parameters":[],"result":null,"references":[],"literals":[]}` |
| s14 | `{"form":"declared","theory":"y1","position":4,"name":"F","kind":"family","parameters":["s10","s13"],"result":"s13","references":[],"literals":[]}` |
| s15 | `{"form":"declared","theory":"y2","position":0,"name":"T","kind":"sort","parameters":[],"result":null,"references":[],"literals":[]}` |
| s16 | `{"form":"declared","theory":"y2","position":1,"name":"law0","kind":"law","parameters":["s0"],"result":"s0","references":[],"literals":[]}` |
| s17 | `{"form":"defined","name":"q","parameters":["s0"],"result":"s0","body":"n18"}` |

## Nodes

| Key | Supplied input |
|---|---|
| n0 | `{"op":"literal","sort":"s0","value":2,"width":2}` |
| n1 | `{"op":"local","index":0}` |
| n2 | `{"op":"call","symbol":"s1","args":["n1"]}` |
| n3 | `{"op":"call","symbol":"s3","args":["n0"]}` |
| n4 | `{"op":"call","symbol":"s5","args":["n1"]}` |
| n5 | `{"op":"call","symbol":"s4","args":["n1"]}` |
| n6 | `{"op":"call","symbol":"s4","args":["n0"]}` |
| n7 | `{"op":"tuple","fields":[]}` |
| n8 | `{"op":"case","choice":"truth","ordinal":1,"payload":"n7"}` |
| n9 | `{"op":"let","initializer":"n3","body":"n10"}` |
| n10 | `{"op":"call","symbol":"s7","args":["n1"]}` |
| n11 | `{"op":"call","symbol":"s2","args":["n0"]}` |
| n12 | `{"op":"literal","sort":"s0","value":3,"width":2}` |
| n13 | `{"op":"tuple","fields":["n0","n0"]}` |
| n14 | `{"op":"literal","sort":"s0","value":2,"width":2}` |
| n15 | `{"op":"tuple","fields":["n0","n14"]}` |
| n16 | `{"op":"call","symbol":"s17","args":["n0"]}` |
| n17 | `{"op":"call","symbol":"s3","args":["n1"]}` |
| n18 | `{"op":"call","symbol":"s2","args":["n17"]}` |
| n19 | `{"op":"call","symbol":"s3","args":["n1"]}` |
| n20 | `{"op":"tuple","fields":["n3","n3"]}` |

## Choices

| Key | Supplied input |
|---|---|
| truth | `{"count":2,"fields":[0,0]}` |

## Applications

| Key | Supplied input |
|---|---|
| i0 | `{"family":"s9","sorts":["s0","s8"],"indices":["n0","n12"]}` |
| i1 | `{"family":"s9","sorts":["s0","s8"],"indices":["n12","n0"]}` |
| i2 | `{"family":"s14","sorts":["s10","s13"],"indices":["n0","n12"]}` |
| i3 | `{"family":"s9","sorts":["s8","s0"],"indices":["n0","n12"]}` |

## Groups

| Key | Supplied input |
|---|---|
| g0 | `["s4","s5"]` |
| g1 | `["s5","s4"]` |

## Signatures

| Key | Supplied input |
|---|---|
| u0 | `["s3"]` |
| u1 | `["s1"]` |
| u2 | `["s17"]` |
| u3 | `[]` |
| u4 | `["s3","s2"]` |

## Lookups

| Key | Supplied input |
|---|---|
| l0 | `{"q0":{"kind":"symbol","ref":"s1","profile":"p0","digest":null},"q1":{"kind":"symbol","ref":"s2","profile":"p0","digest":null}}` |
| l1 | `{"q0":{"kind":"symbol","ref":"s2","profile":"p0","digest":null},"q1":{"kind":"symbol","ref":"s1","profile":"p0","digest":null}}` |
| l2 | `{"q1":{"kind":"symbol","ref":"s2","profile":"p0","digest":null}}` |
| l3 | `{"q0":{"kind":"node","ref":"n0","profile":"p0","digest":"h0"},"q1":{"kind":"node","ref":"n0","profile":"p0","digest":"h0"}}` |
| l4 | `{"q0":{"kind":"node","ref":"n0","profile":"p0","digest":"h0"},"q1":{"kind":"node","ref":"n12","profile":"p0","digest":"h0"}}` |
| l5 | `{"q0":{"kind":"node","ref":"n0","profile":"p0","digest":"h0"},"q1":{"kind":"node","ref":null,"profile":"p0","digest":"h0"}}` |
| l6 | `{"q0":{"kind":"node","ref":"n0","profile":"p0","digest":"h0"},"q1":{"kind":"node","ref":"n14","profile":"p0","digest":"h0"}}` |
| l7 | `{"q0":{"kind":"node","ref":"n0","profile":"p1","digest":"h0"}}` |
| l8 | `{"q0":{"kind":"application","ref":"i0","profile":"p0","digest":null},"q1":{"kind":"application","ref":"i1","profile":"p0","digest":null}}` |
| l9 | `{"q0":{"kind":"application","ref":"i0","profile":"p0","digest":null},"q1":{"kind":"application","ref":"i2","profile":"p0","digest":null}}` |
| l10 | `{"q0":{"kind":"application","ref":"i0","profile":"p0","digest":null},"q1":{"kind":"application","ref":"i3","profile":"p0","digest":null}}` |
| l11 | `{"q0":{"kind":"group","ref":"g0","profile":"p0","digest":null},"q1":{"kind":"group","ref":"g1","profile":"p0","digest":null}}` |
| l12 | `{"q0":{"kind":"theory","ref":"y0","profile":"p0","digest":null},"q1":{"kind":"theory","ref":"y1","profile":"p0","digest":null}}` |
| l13 | `{"q0":{"kind":"symbol","ref":"s3","profile":"p0","digest":null},"q1":{"kind":"symbol","ref":"s17","profile":"p0","digest":null}}` |
| l14 | `{"q0":{"kind":"node","ref":"n13","profile":"p0","digest":null},"q1":{"kind":"node","ref":"n15","profile":"p0","digest":null}}` |
| l15 | `{"q0":{"kind":"node","ref":"n16","profile":"p0","digest":null},"q1":{"kind":"node","ref":"n20","profile":"p0","digest":null}}` |

## Dependencies

| Key | Supplied input |
|---|---|
| d0 | `{"name":"R0","kind":"reader","role":"trust","time":"build","references":[]}` |
| d1 | `{"name":"E0","kind":"elaborator","role":"trust","time":"build","references":[]}` |
| d2 | `{"name":"V0","kind":"lowering","role":"trust","time":"build","references":[]}` |
| d3 | `{"name":"B0","kind":"backend","role":"trust","time":"build","references":[]}` |
| d4 | `{"name":"M0","kind":"memory","role":"action","time":"run","references":[]}` |
| d5 | `{"name":"S0","kind":"stack","role":"action","time":"run","references":[]}` |
| d6 | `{"name":"T0","kind":"tracking","role":"assumption","time":"build","references":[]}` |
| d7 | `{"name":"C0","kind":"check","role":"action","time":"load","references":["d9"]}` |
| d8 | `{"name":"C1","kind":"check","role":"action","time":"load","references":["d10"]}` |
| d9 | `{"name":"Q0","kind":"tool","role":"trust","time":"load","references":[]}` |
| d10 | `{"name":"pick","kind":"open-choice","role":"action","time":"load","references":[]}` |
| d11 | `{"name":"Q0","kind":"tool","role":"trust","time":"build","references":[]}` |
| d12 | `{"name":"C2","kind":"check","role":"action","time":"each-evaluation","references":["d9"]}` |
| d13 | `{"name":"C3","kind":"check","role":"action","time":"build","references":["d11"]}` |
| d14 | `{"name":"V1","kind":"lowering","role":"trust","time":"build","references":[]}` |
| d15 | `{"name":"C4","kind":"guard","role":"action","time":"each-evaluation","references":["d9"]}` |

## Admissions

| Key | Supplied input |
|---|---|
| a0 | `[]` |
| a1 | `[{"site":"n3","context":"c0","sort":"s0","settlement":"test","reference":"s6"}]` |
| a2 | `[{"site":"n3","context":"c0","sort":"s0","settlement":"evidence","reference":"e0"}]` |
| a3 | `[{"site":"n3","context":"c0","sort":"s0","settlement":"evidence","reference":"e1"}]` |
| a4 | `[{"site":"n3","context":"c0","sort":"s0","settlement":"name","reference":"m0"}]` |
| a5 | `[{"site":"n3","context":"c0","sort":"s0","settlement":"evidence","reference":"e2"}]` |
| a6 | `[{"site":"n3","context":"c0","sort":"s0","settlement":"test","reference":"s6"},{"site":"n10","context":"c1","sort":"s0","settlement":"evidence","reference":"e3"}]` |
| a7 | `[{"site":"n3","context":"c0","sort":"s0","settlement":"evidence","reference":"e4"}]` |

## Evidence

| Key | Supplied input |
|---|---|
| e0 | `{"site":"n3","context":"c0","tool":"s7","references":["d13"],"subject":"n0","sort":"s0","profile":"p0","build":"X0"}` |
| e1 | `{"site":"n3","context":"c0","tool":"s7","references":["d8"],"subject":"n0","sort":"s0","profile":"p0","build":"X0"}` |
| e2 | `{"site":"n3","context":"c2","tool":"s7","references":["d13"],"subject":"n0","sort":"s0","profile":"p0","build":"X0"}` |
| e3 | `{"site":"n10","context":"c1","tool":"s7","references":["d13"],"subject":"n1","sort":"s0","profile":"p0","build":"X0"}` |
| e4 | `{"site":"n3","context":"c0","tool":"s7","references":["d7"],"subject":"n0","sort":"s0","profile":"p0","build":"X0"}` |

## Checked actions

| Key | Supplied input |
|---|---|
| s7 | `{"arguments":[],"build":["d11"],"body":"n1","result_check":["d12"],"literal_check":["d13"]}` |

## Artefacts

| Key | Supplied input |
|---|---|
| z0 | `{"actual":["d0","d1","d2","d3","d4","d5","d6"],"root_offer":["d0","d1","d2","d3","d4","d5","d6"]}` |
| z1 | `{"actual":["d0","d1","d2","d3","d4","d5","d6","d15"],"root_offer":["d0","d1","d2","d3","d4","d5","d6","d15"]}` |
| z2 | `{"actual":["d0","d1","d2","d3","d4","d5","d6","d8"],"root_offer":["d0","d1","d2","d3","d4","d5","d6","d8"]}` |
| z3 | `{"actual":["d0","d1","d2","d3","d4","d5","d6"],"root_offer":["d0","d1","d2","d4","d5","d6"]}` |
| z4 | `{"actual":["d0","d1","d2","d3","d4","d5","d6"],"root_offer":["d1","d2","d3","d4","d5","d6"]}` |
| z5 | `{"actual":["d0","d1","d2","d3","d4","d5","d6","d7","d13"],"root_offer":["d0","d1","d2","d3","d4","d5","d6","d7","d13"]}` |
| z6 | `{"actual":["d0","d1","d2","d3","d4","d5","d6"],"root_offer":["d0","d1","d14","d3","d4","d5","d6"]}` |
| z7 | `{"actual":["d0","d1","d2","d3","d4","d5","d6","d7"],"root_offer":["d0","d1","d2","d3","d4","d5","d6"]}` |
| z8 | `{"actual":["d0","d1","d2","d3","d4","d5","d6","d7","d12"],"root_offer":["d0","d1","d2","d3","d4","d5","d6","d7","d12"]}` |

## Schedules

| Key | Supplied input |
|---|---|
| k0 | `{"point":null,"index":null}` |
| k1 | `{"point":"before-selected-read","index":1}` |
| k2 | `{"point":"before-first-check","index":1}` |
| k3 | `{"point":"before-second-check","index":1}` |

## Observers

| Key | Supplied input |
|---|---|
| o0 | `["Record","Provenance"]` |

## Store and content identity

| id | program | offers | lookup | grants | initial | observer | selected | schedule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S01 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0"]` | `"l0"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q0","visit":1}` | `"k0"` |
| S02 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0"]` | `"l1"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q0","visit":1}` | `"k0"` |
| S03 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0"]` | `"l2"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q0","visit":1}` | `"k0"` |
| S04 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l3"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S05 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l4"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S06 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l5"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S07 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l6"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S08 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0"]` | `"l7"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q0","visit":1}` | `"k0"` |
| S09 | `{"root":null,"context":"c0","profile":"p1","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0"]` | `"l7"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q0","visit":1}` | `"k0"` |
| S10 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l8"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S11 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l9"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S12 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l10"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S13 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l11"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S14 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l12"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S15 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l13"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S16 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l14"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S17 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q1"]` | `"l15"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q1","visit":1}` | `"k0"` |
| S18 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0"]` | `"l0"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q0","visit":1}` | `"k1"` |
| S19 | `{"root":null,"context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a0","artefact":null}` | `["q0","q0"]` | `"l0"` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"q0","visit":1}` | `"k0"` |

## Meaning manifest and uses

| id | program | offers | lookup | grants | initial | observer | selected | schedule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M01 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z0"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M02 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z1"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M03 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a2","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M04 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a3","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M05 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a4","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M06 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a5","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M07 | `{"root":"n9","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a6","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M08 | `{"root":"n6","context":"c0","profile":"p0","bound":"b0","signature":"u3","admission":"a0","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M09 | `{"root":"n16","context":"c0","profile":"p0","bound":"b0","signature":"u2","admission":"a0","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M10 | `{"root":"n16","context":"c0","profile":"p0","bound":"b0","signature":"u1","admission":"a0","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M11 | `{"root":"n20","context":"c0","profile":"p0","bound":"b0","signature":"u1","admission":"a0","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M12 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a7","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M13 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":null}` | `[]` | `null` | `{"W":8,"C":4}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M14 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":null}` | `[]` | `null` | `{"W":0,"C":4}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M15 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":null}` | `[]` | `null` | `{"W":8,"C":0}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M16 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":null}` | `[]` | `null` | `{"C":4}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |
| M17 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k2"` |
| M18 | `{"root":"n19","context":"c1","profile":"p0","bound":"b0","signature":"u4","admission":"a0","artefact":null}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k0"` |

## Artefact manifest and second check

| id | program | offers | lookup | grants | initial | observer | selected | schedule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z0"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A02 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z1"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A03 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z2"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A04 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z3"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A05 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z4"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A06 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z5"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A07 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z6"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A08 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z7"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A09 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z8"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A10 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a3","artefact":"z2"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k0"` |
| A11 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z2"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k3"` |
| A12 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z0"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j1","visit":1}` | `"k3"` |
| A13 | `{"root":"n3","context":"c0","profile":"p0","bound":"b0","signature":"u0","admission":"a1","artefact":"z0"}` | `[]` | `null` | `{}` | `{"scope":"root","prefix":[],"hold":[],"cache":[]}` | `"o0"` | `{"site":"j0","visit":1}` | `"k2"` |

## Local source clauses

**SOURCE.** Each label below names the exact excerpt used by the rules. The tags retain their source standing.

### L01

A term $t$ is an expression over theories, stored in a shared graph with one node per identity: $\mathrm{node}(t) = \mathrm{node}(u) \iff \mathrm{id}(t) = \mathrm{id}(u)$. A declared symbol is identified by its declaration, a defined symbol by its content, a term by its structure with binders made nameless. Programs, proofs, data and machine code are terms. `[decided]` This is about store and identity only: two pieces of code being one node is never by that a reason to reuse a run (§8.3). `[proposed: working rule]` Hash-bearing identities and references are qualified by their exact canonical/hash profile; replacing it needs explicit new evidence or reviewed migration, and claims no agreement of old and new observable bytes, runs or resource outcomes. `[proposed]`

### L02

name each program occurrence within its scope; distinguish its visits in a run and their activations. `[proposed]`

### L03

(i) Declared operations, effects and laws reachable from $t$ through its arguments and the rules of defined symbols, less those a selected interpretation replaces. Declared sorts and constructors of a data sort are no entries: they lean on nothing. `[decided]` A defined or evaluated symbol whose recursion has no evidence that it ends is an entry, as possible non-termination. `[decided]`

### L04

(ii) By name, every claim $t$ rests on that is settled never: an assumed membership, a tracking claim with no evidence `[decided]`, a clause assumed within the bound (§3.5) `[decided]`, and the claim that a run ends, where a use relies on it and it is assumed; a program may run without assuming it ends. `[decided]`

### L05

(iii) The manifest of the evidence of every other claim it rests on: the build that ran, a decider or checker with what it assumes, the laws a derivation used. `[decided]`

### L06

The meaning manifest $\mathcal{M}_m$ is (i) to (iii) for the term as stated. `[decided]` The artefact manifest $\mathcal{M}_a$ adds, for each representation chosen, (i) to (iii) for its trackers and tracking claims. In slice 1 the default representation's tracking claim is settled never; hence the root manifest names the lowering and the backend.

### L07

Each membership claim of the term as stated is settled, as its admission says, in one of three ways: by evidence passing through no representation; by a test at each evaluation (a guard, §4.10), whose failure is then an outcome of the meaning; or never, by name. $\mathcal{M}_m$ is computed from these and nothing chosen later.

### L08

Each entry keeps source, role and acting time. Role: what the term does when it runs, what is assumed, or what is trusted. A source (i) entry acts when the term runs, or only when a bound argument is called. A source (iii) entry acts when its claim was settled: at build, at load, once in a run, or at each evaluation; only the last two act in a run. A bound says which it limits. A guard's test is part of the run it guards; what it reaches is in the manifest before the bound is read. A check only the artefact makes is in $\mathcal{M}_a$. `[proposed: working rule]`

The source, role and acting-time rule is in use. `[decided]` It remains provisional pending its test. `[proposed: working rule]`

### L09

Slice 1 has one fixed bound and exports no operation taking a function, so it may count every entry as acting in the run. `[proposed: working rule]`

### L10

That bound permits: one output operation reached through Ask; possible non-termination; compiled stops for memory and for the stack (a separately named resource, on memory's terms), under §8.10 and §8.12, recorded as stopped for a resource, never as agreement. It permits no open choice (`pick`). It admits the unmatched-call failure of §1.51

The allowance for literal checks at admission is fixed with the bound, apart from execution fuel (§7.5). Membership by name stays refused (§7.6); no blanket ban on other axiom or trust entries follows. `[decided]`

### L11

Open: the output operation's exact symbol and signature; the manifest/bound scope, role and acting time of resource, target and tool entries; amount and charging protocol of the literal-check allowance. `[open]`

### L12

Input: a node, in the context its admission used where it holds variables. Read from the store: the rules of each defined symbol reached, how admission settled each membership claim of the term as stated, the manifest of the evidence of each claim rested on. Output: the manifest of §1.47, with no sum, since slice 1 chooses among no routes (planner or reader of evidence): $\mathcal{M}(t) = a_1 \cdots a_n$, all entries required, each with source, role and acting time, all countable as acting in the run. No interpretation is selected, so (i) removes nothing.

### L13

$\mathcal{M}_a$ starts from $\mathcal{M}_m$ and adds actual artefact dependencies, operations and checks, each with source, role and acting time: default trackers and tracking claim; named reader and elaborator; boxing memory stops; the stack as its own named resource on memory's terms; the machine-model conditions no test can show, as trusted under the build part each rests on; artefact-only guards and build and load checks. The completed manifest is checked again (§6.4). The root manifest of §19.2 is $\mathcal{M}_a$ of the whole program, at the root of its graph. What identifies an entry, and the record's form, are the record rules' to give (not yet fixed).

### L14

The walk also reads reached signatures and declarations and the whole checked action of each evaluated symbol; it retains the declared operations, effects, laws and possible non-termination of (i), and what each retained guard test reaches before the bound is read. These are inputs of the one manifest text, not extra trusted texts. `[proposed]`

### L15

The only evidence slice 1 can hold that a run ends is the evaluator's test by syntax, for evaluated definitions (§15.1, §7.7): an evaluated symbol is an entry of possible non-termination when its definition is not total by its syntax. For rule-defined symbols slice 1 has no test and no evidence (Eval settles one input; derivations arrive in slice 4), so every defined symbol whose rules reach it again, directly, through other symbols or through the body of a bound argument, is an entry. The bound permits the entry, so this changes what a manifest prints, not which programs are admitted. A syntactic test for rules, such as descent on a constructor's argument, would be a new decider named in the manifest; none is proposed for slice 1. `[proposed]`

### L16

**§2.3 Profile change.** Hash-bearing identities and references are qualified by their exact canonical/hash profile. Replacing it requires explicit new evidence or a reviewed migration, and claims no agreement of old and new observable bytes, runs or resource outcomes. This governs §2.5 and §2.7 too. `[proposed]`

### L17

**§2.5 Identity.** A node is a value of the evaluator: the store's graph is the evaluator's interned values, and node identity is `same`. A sort's declarations are in its signature; a bound argument's multiplicity is in its operation's signature. By default the id of a declared symbol is its theory's id with its position in the theory; names are metadata. `[decided]`

Open: identity across versions of a theory. `[open]`

### L18

Positions are assigned by one supplied order across all kinds of declarations.

Two declarations may share a display name at record level and stay distinct by position; explicit references identify which is meant.

No position is promised stable across versions. `[proposed]`

### L19

Open, for the project owner: what makes a theory the same theory, that is, which of its content its id is made from, and with it whether reordering the same declarations changes the id. `[open]`

Open: the bytes hashed, canonicalization, and the device keeping a theory's id and its declared symbols' ids from resting on each other. `[open]`

### L20

**§2.6 Applied sorts.** The identity of an applied sort is the tuple of: the exact family declaration's identity; the identities of the resolved sort arguments, in order; the ordered term-index nodes after substitution. For a family declaration $F_d$, resolved sort arguments $S_1, \dots, S_j$ and term-index nodes $i_1, \dots, i_m$ after substitution,

$$\mathrm{AppId} = \bigl(\mathrm{id}(F_d),\ \langle \mathrm{id}(S_1), \dots, \mathrm{id}(S_j) \rangle,\ \langle i_1, \dots, i_m \rangle\bigr),$$

so sort arguments enter by identity and index terms as the nodes themselves. Index terms are compared as written; references are used under their exact canonical/hash profile. A concrete declaration generated for a closed application takes that application's identity once a check establishes that it is the complete declaration got by substituting the exact sort arguments and term indices into that family: an exception to the default identity by declaring theory and position. Two modules expanding the same application of the same family must produce the same identity. `[proposed]`

### L21

**§2.7 Recursion.** The content hash of a defined symbol whose rules name itself, or of several that name each other: hash the group together, each member written as its position in the group (not run). `[proposed]` Open: the bytes hashed. `[open]`

### L22

The walk that gives the first source of the manifest gives two results. The manifest $\mathcal{M}(t)$ follows the rules of every defined symbol and leaves out constructors. The uses are taken against a candidate's signature $\Sigma$: the walk does not enter the rules of an operation in $\Sigma$, and reports that operation as a use. It enters the rules of every other defined symbol, whatever sorts its own signature mentions, and reports what it finds. A constructor of the sort is a use, and so is a pattern that matches one, as an operation that inspects a name (§1.56). It is one text with two results, and the second is counted in the trusted base. `[decided]`

### L23

The manifest is checked before representations are chosen and again after. `[decided]` The retained pipeline has five stages, each ending in claims written to the store. $b$: the bound; $\mathcal{M}_m$, $\mathcal{M}_a$: the meaning and artefact manifests; $\pi$: the plan.

### L24

3. Manifest: computes $\mathcal{M}_m$ and checks it against $b$. A failure here is final.

### L25

- Represent has no planner: it is the plain path's fixed step (§10.4), each sort at its default representation, every guard in place (§10.1). Nothing is chosen, so no licence is read; the default's tracking claim is settled never, hence the lowering and the backend stand in the root manifest by name (§1.44). The second check still runs. $\mathcal{M}_a$ is $\mathcal{M}_m$ joined with what only the artefact does: those named entries, the reader of text, the compiled stops for memory and for the separately named stack resource (the C route's clean stack-stop guard is still unqualified), and each check the artefact makes and the meaning does not (§1.45). Represent ends with $\mathcal{M}_a$ made and checked.

### L26

Slice 1: a literal check run for admission has one allowance $k_{\mathrm{lit}}$, fixed with the bound, the same for every host and run, stated apart from execution fuel. `[decided]` So, for the same literal and checker, indices, value, admission context, evaluator state and common meter, the host's chosen execution budget is not this check's fuel limit. That alone does not guarantee identical whole-program or reply admission across hosts: the other admission conditions must also match. Finite enumerated literals and constructor terms keep their own rules above. `[proposed]`

For literal checks using the paired profile, the single admission envelope written $k_{\mathrm{lit}}$ supplies a fixed $(W_{\mathrm{lit}},C_{\mathrm{lit}})$ in that profile, identical across hosts. Neither component comes from the enclosing execution. A cut on either leaves membership unknown and the literal is refused. An ordinary condition test reached in execution draws on that run after argument evaluation (§7.9). These rules supply no numeric admission preset. `[proposed]`

### L28

What it adds to a manifest is read from its whole checked action, not from its body alone. The action has five parts, each with its own outcome: (1) the admission of the arguments; (2) the build that runs the definition; (3) the run of the body; (4) the check of the result; (5) the bounded run of any literal check the result check makes. A body total by its syntax settles only (3). A result its check refuses, and a check that runs out of its allowance, are outcomes of the action.

### L29

Where two hashes agree and both contents are in hand, the contents are compared: a collision is a refusal, never a merge. Where only a hash is in hand (a lock, a cache record, another store) it is trusted, by name, that the named hash function gave no collision among the items cited. No number is attached

### L30

the root manifest gives the backend, the lowering and the reader of text by name

Slice 1 needs no foundation, no derivation, no representation but the default, and no planner. `[decided]`

### L31

The obligation generator emits a membership claim for each argument of an application, in that application’s context: the argument $t$, already checked at $A'$, is a member of the parameter's sort $A$ after substitution of indices. With $\equiv$ identity of nodes, by a run of `same`:

$$\frac{A'\equiv A}{\mathsf{member}(t,A,\Gamma)=\mathsf{yes}}\ \textsf{(F-Same)}\qquad\frac{A'\not\equiv A}{\text{node identity alone leaves membership unknown}}\ \textsf{(F-Other)}$$

From $A' \not\equiv A$ nothing follows: never no by that. An unknown membership

- with a test becomes a guard. A membership guard has no slower branch: where its test fails the run fails, and that failure is an effect in the meaning manifest;

- with no test is a refusal

### L32

Assumption by name is a named opt-in

refused in slice 1

### L33

The five readings below are proposed.

1. A theory's id is made from its content, not assigned: the store is addressed by content (§5.1).

### L34

4. A theory may use a symbol it does not declare: a node holds the symbol itself, by its identity, so a declaration or rule refers directly to a symbol of another theory in the store. Referring makes it no member. The record keeps no table of imports and none of what a theory shows; how the written form names another theory's symbols goes with the notation. The identities of the symbols a theory's declarations mention are part of those declarations' content.

### L35

Open: what a refused result and an exhausted check each are in the reference run, and which manifest entry each has, is not specified and is owed. `[open]`

### L36

That record is the claim's evidence, relative to the build it names until the evaluator replays it. The Eval claim of the checking run has the build that ran in its manifest.

### L37

- A definition total by its syntax, whose result check is total by its syntax and cannot refuse a result the definition can give, adds nothing beyond the build. This is the narrow promise.

- A definition not total by its syntax adds possible non-termination.

- For every other case the entries are owed, with those outcomes. `[decided]`

### F1

A value H(b) of a fixed function H: Bytes → {0,1}^256. That equal digests imply equal bytes is the premise CR(H) (collision resistance), not a theorem.

### F2

two budgets are in play and are kept apart. The grant g is inside the judgment, and the checker runs at its own checking allowance k, written Chk_B^k(⟦t⟧ at g ⊨ π, e), which returns open(out of fuel) when k is spent (§3.8).

### F3

open: an operational rule for interning, identities, and reuse after negative queries

### F4

**D53 Artifact, encoding, spelling, layout, calling convention, runtime, loader.**

- An *artifact* is a byte string.

- An *encoding* is a relation enc ⊆ Bytes × V. A *spelling* or a *layout* is one element of enc⁻¹(v).

- The *calling convention* is the encoding relation between contract moves and machine-level interactions.

- The *runtime* and *loader* are the maps ⟦·⟧_rt: Bytes ⇀ components that give an artifact its behaviour. Their correctness is a premise unless checked.

### L38

The fixed slice-1 bound permits the failure of a build-inserted guard or check

### L39

the fixed slice-1 bound admits the possible failure of a guard or check inserted by a build

### L40

On the paper track the judgment J may use identity of two resolved ground sort nodes as a stated premise.

A stopped run or a receipt for a different pair or scope cannot establish this premise.

### L41

two contexts that differ in any entry are different values, so statements holding them are different statements

### L42

| member, yes | None |
