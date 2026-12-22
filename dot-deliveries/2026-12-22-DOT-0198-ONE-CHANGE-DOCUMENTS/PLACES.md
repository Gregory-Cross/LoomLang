# Places fixed before document generation (SOURCE / INFERENCE)

Citation shorthand: PI = reference/ocaml/PROGRAM-INPUT.md; E3 = compiler/m2/editions/E3/EDITION.md. These are line references in the pinned documents, not source-code line numbers. E3's narrowed domain and later explicit rules govern these two profiles. No inference from implementation source or unlisted descriptor files.

## Object members and map keys

| Place | Permitted form; omission | Source |
|---|---|---|
| Root | object; exactly batch,start,context,pool,admissions,offered,grant,declarations,program,selection,builtin_pool; all required | PI 15,19–31; E3 11 |
| Root.batch, root.start | UTF-8 strings including empty; required | PI 21; E3 15 |
| Root.context | object, exactly admission,admission_map,build,descriptors,export,program,schedule,scope; all required | PI 15,22; E3 11 |
| context.admission, admission_map, build, program | opaque caller label strings; require fixture relation separately, no local nonempty restriction | PI 15,22; E3 11 |
| context.export, scope | string b, serial-root respectively | PI 22; E3 11 |
| descriptors | object exactly canonical/hash/profile, all required strings; K0/H0 example labels, not local digest tests | PI 15,22; E3 11 |
| descriptors.profile | a3a-pair or a3b-pair in tested E3 domain; other routes retain their rules, OPEN here | E3 9–11,100 |
| context.schedule | string no-external-interruption or exact object selection/after/cause; all required in object | E3 120,122 |
| schedule.selection | exactly [definition string,occurrence string,positive natural visit], known priced site (actual top entry allowed); hooks before-quote, hold, commit | E3 120–122 |
| schedule.after,cause | the three exact phase strings, any supplied cause string | E3 120–122 |
| grant | object allowing only W,C; each optional natural, whole object required; omission of one or both yields ONE ground | E3 11,81,102 |
| pool | map unique string labels including empty; all values in one of four forms below; all references resolve, acyclic and unique content even off root | E3 13,15 |
| admissions | complete map handle string to existing pool label string; missing offered mapping is one ground, dangling mapping is malformed; a non-offered mapping need not root a value | PI 26; E3 85,102 |
| declarations | object map choice string to natural count, or ordered array of pairs; repeat only expressible in ordered pairs; empty choice allowed, count zero allowed | PI 29; E3 13,15,104,106 |
| program | object exactly entry and definitions; required entry string naming plain unary definition; definitions map | E3 11,15; PI 30,53 |
| definition | map key string nonempty/no dot; object parameters/sites plus exactly one of root or rules; no conditions or result_check | PI 11,15,53; E3 11,15 |
| parameters | list of ordered unique nonempty no-dot names, excludes entry and names colliding with sites; top entry exactly 1; positive matching arity for calls | PI 11,53; E3 11,15 |
| sites | object map occurrence string to node; key nonempty/no dot/not entry; every site lies in a written tree, exception repeated positions of one prim | E3 15 |
| root | string occurrence in same definition; alternative to rules | E3 15 |
| rules | ordered list; empty gives ground once, assuming sites resolve (no disconnected sites); only non-entry definition | E3 15,93,106 |
| rule object | exactly patterns and body; body local occurrence string; patterns array with one per parameter (mismatch is ground, not shape error) | PI 15; E3 15,94,106 |
| pattern names | variable nonempty/no dot; choice any accepted string; duplicate variable within head = count ground, resolves same binder; constructor children array length 0 or 1 only | E3 15,95–97,106 |
| excluded top-level options | admission_mode/rule_mode/guard_mode/reading/fixture_key/statement/result_maps all forbidden; no legacy mode enables E3 forms | E3 11 |
| fixed object names | extra, missing required, duplicate member = document error, including repeated keys in map | PI 15; E3 11 |

## Array positions / alternatives (numbering zero-based)

All quoted tags are exact strings. Every fixed position is mandatory; the only null allowed here is case_of's fifth position as an omitted else. A list with freely varying length still has a domain/arity relation, not a fixed size from an example. Whether a syntactically valid change causes a scope, reference, row or admission fault depends on its neighbors.

| Array | Positions and restrictions | Source |
|---|---|---|
| pool natural numeral | plain canonical decimal (no list) | E3 13 |
| pool binary natural | [natural, positive width, bits string] exactly w low-bit-first digits; high one except single zero | E3 13; PI 113 |
| pool tuple | [tuple, [label,...]] each existing reference | E3 13 |
| pool case | [case, choice, stored count, ordinal, payload label]; range checked against stored count independently of descriptor along roots | E3 13,87,104 |
| offered | [handle], exactly one | E3 11 |
| builtin_pool | list of existing catalogue labels, may be empty, repeated root paths counted | E3 11,13,104 |
| declarations sequence | pairs [choice name,count natural]; order significant in report; repeats each count | PI 29; E3 104 |
| selection | exactly [definition,occurrence,visit]; 2 strings + natural, both observers; semantic checks only linked-exact | E3 11,82–84,102 |
| schedule.selection | same shape, positive visit and known priced occurrence BOTH observers | E3 120 |
| local | [local,binder string] exactly one in scope | PI 35,53; E3 15 |
| literal | [literal,pool label string] existing | PI 36,53; E3 15 |
| let | [let,initializer site,body site] body extends scope only | PI 38; E3 15 |
| call | [call,definition,[arg sites...]] positive and matching parameter arity | PI 37,53; E3 15 |
| tuple | [tuple,[field sites...]], can be empty | PI 39; E3 15,47 |
| case | [case,choice string,ordinal natural,payload site string] | PI 40; E3 15,88–89 |
| case_of | [case_of,subject site,choice,[[number,body]...],else site or null]; branches ordered, branch binder only body; duplicate/range/coverage grounds | E3 15,90–92,106 |
| prim | [prim,add/sub/compare,[left site,right site]], both positions may name same child | E3 15 |
| length | [length,subject site] | E3 15 |
| get | [get,subject site,index site] | E3 15 |
| patterns list | parameter order, arity mismatch counted, all heads checked | E3 15,94,106 |
| var pattern | [var,variable string] | E3 15 |
| con pattern | [con,choice string,ordinal natural,[zero or one pattern]], nullary means empty held tuple | E3 15,96–97; MATCH.md 11 |

## Lexical and dependent restrictions

Every name and string is strict UTF-8 scalar text, no escapes and no controls below 0x20; no normalization. Every number is canonical nonnegative decimal with no leading zeros, fractions, signs, booleans or exponent syntax. Null has no natural or string meaning. Byte positions, pointers and transport error records are specified separately (PI 15,65). The model tests the completed document classification, not exact diagnostic byte positions, frame intake or tool output. E3 11's image framing 8,000,000-byte limit does not create a reference limit; not an experimental axis here.

Pre-entry grounds are collected only after the document check, independently: grants, handle, linked-exact selection, declared choices, rooted descriptors/stored range, written constructors, analyses/branches, heads, missing a3a rows. Duplicate declarations remove unique resolution, not all independent grounds. E3 75,79–108 gives exact count and all-written scope; E3 112 B14 screen applies only after zero grounds. PI 65 details root-walk tool bounds, which are far outside these finite controls. Do not replace E3 104 path counting by CHOICE.md 80's separate purchased defect identity.

## Kinds of change

INFERENCE: applied to concrete occurrences in at most four frozen base shapes, not every possible integer/string or every possible list size. Each concrete occurrence receives a row in the generated table; every object member tests removal, duplicate and replacement, every object tests an unknown member, every map additionally tests changing a data key. Arrays test missing/extra elements at every position and adjacent exchange. Every natural tests text spelling, true, false, fraction, negative, leading-zero, large and null; strings test numeric representation, empty, different text, and null. Every object/array tests a wrong opening bracket. Nested null tests replacement with another kind. All rows preserve the exact changed bytes in the generator's reproducible recipe; collisions of identical documents are counted as separate changed places when applicable.

Ordinary and linked-exact predictions are separate. RIGHT_START here means document + grounds + B14 admit; not actual execution, return, transport receipt or validated external fixture relation. OPEN marks the non-E3 profile boundary or a desk resource cap, with exact case retained. The model never runs the compiler.

INFERENCE: a strict reader distinguishes type, length, key domain and order before any later semantic comparison. The table flags schema-sensitive differences (type substitutions, unknown fixed members, duplicate member, added array element) where strict document checks reject. This is not a claim of observed fingerprint behavior or examination of any deployed parser. The test examples are ordinary local fixture documents.
