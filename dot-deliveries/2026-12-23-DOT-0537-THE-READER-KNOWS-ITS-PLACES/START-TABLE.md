# Frozen document and pre-entry checks
SOURCE E4-a Text, White space, Members, Values, Names, Trees; E3-a; E3-d; E4-d and E4-e. Table distinguishes document refusal, grounds and B14. Examples are mutations of valid minimal documents.
| Rule/sentence | Member | Separating example |
|---|---|---|
| strict UTF-8 no BOM, <=8M bytes, JSON single object, only natural decimal, null, text, array, object; no escape; no duplicated key; ASCII allowed whitespace; <=64 nested containers | document bytes | UTF16, -0, backslash escape, duplicate name, 65 opens |
| exact members and shape | top, context, descriptors, program, definition, rule, grant (W/C subset), schedule | extra member, missing required member |
| scalar types and fixed values | batch/start/context identifiers/entry strings, b/serial-root/K0/H0, three profiles | numeric batch, wrong profile |
| map/list and natural types | pool/admissions/offered/builtin_pool/grant/declarations/selection | offered string, extra handle, wrong selection type |
| valid pool variants, positive width, low-first digits/top bit, all references resolve, acyclic, unique content | pool and all labels | duplicate value, dangling tuple child, cycle, width0 |
| valid names: definition/site/parameter/variable nonempty dotless; entry reserved only site/parameter; parameter unique and disjoint from sites; declaration choice excludes punctuation | program/declarations | parameter entry, duplicate parameter, choice a.b |
| node/pattern arities/types and positive matching call arity, allowed prim under profile | sites/rules | unknown op, malformed branch, nullary call, other-profile division, >1 child pattern |
| one unary root entry; all written sites in one tree, one incoming position except repeated child in a prim; no cycles or leftover site; all lexical locals uniquely resolved, ruled params hidden | program | disconnected site, ambiguous branch/rule spelling, invalid local in dead body |
| schedule exact selection triple, positive visit, known priced site, allowed edge and text cause | context.schedule | site let, unknown occurrence, visit0, numeric cause |
| missing W/C, absent offered mapping; linked-exact visit0, unknown occurrence or structural selection are independent grounds; ordinary ignores selection faults after syntax | grant/admissions/selection | one missing grant => report; two grounds => no record |
| declarations repeats, built-in redeclaration, root path descriptor mismatch and stored alternative range independent, count each path; 100k offered/literal visits, reserved fresh labels and reserved grounds bounds | declarations/pool/root paths | repeated faulty case slot, declaration twice, 100001 visits |
| written case/analysis/rule declaration/number/coverage/branch repeat/head arity/variable repeat/pattern choice ground, a3a unavailable analysis/rule grounds | program | uncovered branch, duplicate variable, missing operation row |
| after zero grounds only, B14 screen at reachable written operation, peeling lets, no call result lookthrough, ruled bodies through first distinct all-variable head | program | analysis used in add operand rejected before entry |
| actual process exit/admission diagnostic and limits separate from permitted stdout | transport E4-e/f | empty with crash not proof of document refusal |
