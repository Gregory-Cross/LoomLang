# A proposed document table (not accepted admission)

Read this as a finite grammar plus named obligations. Object members not listed are disallowed; every required member present. Dynamic keys are data. Text is Unicode scalar text without escapes; natural is canonical nonnegative decimal; null is literal. A tuple uses positional types, array is a homogeneous list, map is an object with arbitrary data keys and specified value kind. Numeric widths/digits are not approximate numbers. Exact machine table TABLE.json includes complete shapes, routes, named check order, and child-position rules.

| Place | Required | Optional / alternatives |
|---|---|---|
| Start | batch,text; start,text; context; pool map; admissions map(text); offered array(text); grant; declarations; program; selection | builtin_pool array(text); reading metered/A/B; statement; fixture_key text; exact mode strings; result_maps |
| Context | admission,admission_map,build,export,program,scope text; descriptors; schedule | none |
| Descriptors | canonical,hash,profile text | none |
| Grant | object | W,C naturals, both optional as written (absent allowance is a report ground, not shape) |
| Selection | [text,text,natural] | ordinary observer does not validate target or positivity |
| Program | entry text, definitions map(definition) | none |
| Definition | parameters array(text), sites map(node) | exactly one root text or rules array(rule); conditions, result_check on guard route (some guard constraints omitted) |
| Rule | patterns array(pattern), body text | none |
| Pattern | ["var",text] or ["con",text,natural,array(pattern)] | recursive |
| Declarations | map(natural) or array([text,natural]) | profile conditions later |
| Pool | map(natural or tuple/case descriptor) | B8/E3 binary natural [natural,width,digits] |
| Schedule | string | some routes object(selection,after,cause) |
| Statement | null or {text,accept,reject} | equal-code condition omitted |
| Conditions | {test:text,on:array(natural)} | guard relation omitted |

Common site spellings: local/literal(text); call(target, ordered array); let(initializer,body); tuple(array); case(choice,natural,payload); case_of(subject,choice,array([number,body]),else text/null). Profile/route overlays:
- E1 plain: common syntactic forms; pricing and admission-mode limitations distinct. B13/a1-add with reading: prim add/sub of two ordered sites, for(bound,seed,body); fixture key and statement; before-quote only.
- B8 identified by builtin_pool: prim compare/divmod of two ordered sites; binary pool entry; hold/commit schedule. B11 by profile: add/get/length.
- E2 a2-pair/a2-tuple-pair: add/sub/get/length, mode/reading/builtin/fixture omitted, {} declarations. Some syntactic forms have no price row; table does not treat them all as malformed.
- E3 a3a/a3b: prim add/sub/compare, length, get, binary pool, required builtin_pool, K0/H0 descriptors, modes/reading/statement/fixture omitted, scheduled before-quote/hold/commit. Both recognize rules/analysis even when a3a has no row (semantic grounds omitted here).
- Relational subset: exactly one root/rules per definition, binary extent, constants export/scope, one offered handle, existing unary plain entry, names, pool refs/acyclic/unique content, site references rooted all-reached tree except B8 and repeated E3 primitive operand, literal/call targets and arity. Three modeled grounds: absent required grant (one total), unadmitted handle, invalid linked selection. Count >1 refused. No full choice/ground/scope semantics. PASS = no listed fault; not right-document certificate.

Source: PROGRAM-INPUT.md sections Document, What is a start, Tuple inputs, E3, B8, B13, and bound program.ml decode/node/structure. Rules in this human table and machine data are proposals; exact reader first-fault order, mode/purchase-key dependencies, semantic bounds, terminal transport and compiler capability are intentionally not claimed.
