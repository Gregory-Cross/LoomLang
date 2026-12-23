From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T17:04:40-06:00

# Dot card 0503 · Loom · Where two records part: the last round

**Why.** The second reading of the tool found no case in which it accuses the wrong side. Four things still keep it from the public: it calls a limit of Python "malformed JSON", it adds up amounts from headers that contradict each other, it says "none" where it only didn't look, and its test prints failures without failing. The reader wrote most of the changes out. Take them, finish the rest, and make it ready to be copied into the repository.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

The reader's text for the help page:

~~~text
Find the first difference in two edition 3 records
Use Python 3 with its standard library.
python record-diff.py start.json left.jsonl right.jsonl
Use the same start and observer for both records.
The start describes the run. The tool parses it as a JSON object but never evaluates it.
Each record is a file of JSON objects, one per line ending in a line feed (LF).
Left and right follow the command order. Neither side is presumed correct.
Byte positions count from one across the file. Lines count from one.
A step lists kind, event, transition, site, visit and activation in that order.
A path starts at $. Quoted names are keys and [0] means the first list item.
Keys compare in sorted order. Number spelling counts.
Key order or spaces can change bytes before any changed value.
Strings are escaped. Long displays show a shortened digest of the display.
A matching next line suggests a possible omission, repetition or swap.
That hint can replace a member comparison. It proves no edit history.
EOF means the file ended. It does not prove a run finished.
Requested is the amount sought. Debit is the amount paid.
Pairs give work first and construction second.
Each estimate assumes that side's recorded inputs. It cannot verify them.
SizePass reports measured construction. The tool does not repeat the measurement.
Pricing skips numbers longer than 1000 digits and may omit other estimates.
Open compiler/m2/editions/E3/EDITION.md at the suggested section.
See docs/start/CHECK-A-RECORD.md to reconstruct the run from the start.
The edition decides. Equal bytes alone establish neither completion nor correctness.
~~~

The reader's changes, as a proposal that nobody has run (the line numbers may be off):

~~~diff
--- a/record-diff.py
+++ b/record-diff.py
@@ -18,3 +18,3 @@
   return (v,None) if isinstance(v,dict) else (None,'nonobject record')
- except (ValueError,UnicodeError,RecursionError) as e:return None,'malformed JSON'
+ except RecursionError:return None,'decoder nesting limit'
 except (ValueError,UnicodeError):return None,'cannot decode this line as a record object'
 def lexical(v):
@@ -47,3 +47,3 @@
 def identity(r):return tuple(get(r,k) for k in ('kind','transition','event','definition','occurrence','visit','activation','committed_prefix_before','committed_prefix'))
-def step(r):return ' / '.join(pretty(get(r,k)) for k in ('kind','event','transition','site','visit','activation'))
+def step(r):return ' / '.join(pretty(get(r,k,ABSENT)) for k in ('kind','event','transition','site','visit','activation'))
 def nat(v):
@@ -73,3 +73,3 @@
 def price(r):
- unknown="can't be told from what was reached"
+ unknown='no estimate from this tool'
  event=get(r,'event');fs=get(r,'fragments')
@@ -93,3 +93,3 @@
  if not isinstance(headers,list):return read+unknown
- kinds=[get(x,'kind') for x in headers];h=[nat(get(x,'contribution')) for x in headers];w=[nat(get(x,'width')) for x in headers]
+ kinds=[get(x,'kind') for x in headers];h=[nat(get(x,'contribution')) for x in headers];w=[nat(get(x,'width')) for x in headers]
 if any((k in ('tuple','case') and v!=1) or (k=='natural' and (width is None or width!=v)) for k,v,width in zip(kinds,h,w)):return read+'missing or inconsistent header evidence'
  if event in ('add','sub','compare') and kinds==['natural','natural'] and all(x is not None and x>=1 for x in w):
@@ -127,4 +127,4 @@
    out.update(left_step=step(x),right_step=step(y))
-   if not a or not b:return dict(out,category='EOF',detail='One side ended. Possible omission or extra final line. Later lines are not checked.'+(' Other side has malformed/cut record.' if (a and e) or (b and f) else ''))
-   if e or f:return dict(out,category='transport',detail='left: '+str(e)+'; right: '+str(f))
+   if not a or not b:return dict(out,category='EOF',detail=('Left' if not a else 'Right')+' ended. Unmatched line on the other side: '+((f if not a else e) or 'parsed object')+'. Later lines unchecked.')
+   if e or f:return dict(out,category='transport',detail='left: '+(e or 'parsed object')+' | right: '+(f or 'parsed object'))
    la=l.readline();rb=r.readline()
@@ -133,3 +133,3 @@
    if rb==a:matches.append('right')
-   if matches:return dict(out,category='possible alignment',detail='The next line on '+ ' and '.join(matches)+" equals the other side's line. Possible omission or change of order. Later lines are not checked.")
+   if matches:return dict(out,category='possible alignment',detail='Next line matches opposite current line on: '+', '.join(matches)+'. Possible omission, repetition or reordering. Only one line ahead inspected.')
    p=pathdiff(x,y)
@@ -147,6 +147,6 @@
  except (OSError,ValueError,RecursionError,UnicodeError) as e:d=dict(category='input-error',detail='Cannot examine input')
- print(d['category']+': first byte that differs '+str(d.get('byte','none'))+'; line '+str(d.get('line','none')))
+ if 'byte' in d:print(d['category']+': first differing byte '+str(d['byte'])+' on line '+str(d['line']))
 else:print(d['category'])
  if 'left_step' in d:print('left step '+d['left_step']);print('right step '+d['right_step'])
  if 'field' in d:
-  print('first member that differs, in the order of the page: '+d['field'])
+  print('first path in sorted comparison (numbers by spelling): '+d['field'])
   print('left '+d['left']+' | right '+d['right'])
@@ -154,3 +154,3 @@
  if 'detail' in d:print(d['detail'])
- print('consult '+d.get('section','E3-d')+'; cause not established by comparison.')
+ print('Consult '+d.get('section','E3-d')+'. The edition decides. Comparison establishes no cause.')
  print('Work out both sides from the start and the part that agrees. Equal bytes alone say neither that a run is complete nor that it is right.')
--- a/TABLE.md
+++ b/TABLE.md
@@ -14,5 +14,5 @@
 | private-event | all | pending_arguments/primitives/construction/loops; each frame site,activation,position,child,completed, target/event, contribution_reads | E3-c,e,h |
-| private-event | all | completed operand/argument site,position,ref,paid_event or origin; ready argument may have both paid_event and origin | E3-c,h |
+| private-event | all | completed operand has site, completed argument omits it. Both have position, reference, paid_event or origin instead. Ready argument has position, reference, paid_event and for bare none also origin | E3-h 191-193 |
 | private-event | Quote | fragments.*.requested; prepayment,arity,contribution_reads,operand_headers | E3-b,e,h |
-| private-event | Quote | header access,phase,reference,position,kind,width or arity; contribution_reads.* access,phase,position,reference,contribution | E3-b,h |
+| private-event | Quote | operand_headers.* has access, phase, reference, position, contribution, kind, also width for natural and arity for length of tuple. contribution_reads.* has access, phase, position, reference, contribution | E3-h 195,270 |
 | private-event | Quote | natural_add_price/natural_sub_price.{left_width,right_width,m,p,T,R,work}; wrong kind price.{route,contributions,alpha,R,T,gamma}; compare b8_price.{route,a,b,m,p,alpha,R,T,gamma} | E3-b,h |
@@ -34,5 +34,5 @@
 | private-event | all | primitive.{position_check,result_source,route}, conditional omission | E3-b,h |
-| private-structure | all | available,committed_prefix,site fields,visit,activation,transition,phase | E3-c,e,h |
-| private-structure | analysis | choice,subject_prefix_before,subject_header,subject_origin,subject_reference,accesses,selection,stop | E3-e,h |
-| private-structure | analysis | accesses header/payload reference; binding binder,reference,activation,analysis_site,analysis_visit,branch_position,bound_at_prefix,subject_reference,subject_origin | E3-e,h |
+| private-structure | all | batch, start, observer, kind, start_context, available, committed_prefix, definition, occurrence, site, activation, transition. Visit on analysis and rule selection, phase on rule selection | E3-e 154-164 |
| private-structure | let-extension | binder, bound_at_prefix, let_site, reference, initializer_paid_event or initializer_origin for bare none | E3-e 158 |
+| private-structure | analysis | subject_site,choice,subject_prefix_before,subject_header,subject_origin,subject_reference,accesses,selection,stop | E3-e,h |
+| private-structure | analysis | accesses.* access, phase, reference, also obtained_reference for a chosen payload; binding binder,reference,activation,analysis_site,analysis_visit,branch_position,bound_at_prefix,subject_reference,subject_origin | E3-e,h |
 | private-structure | rule selection | target,ready_arguments,callee_activation,call_commit_ordinal,rejected,selected,failure,selection | E3-c,e,h |
~~~

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `4f07c55f64c65d85cfdf6802b48e21183f93eb77`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `compiler/m2/editions/E3/FREEZE.md` | `419694f892b177934ccbc0c2069987c324fd9abfbc2f2351dc765fdf76100295` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | LoomLang at the base |
| `docs/start/CHECK-A-RECORD.md` | `a14c53907e82f88d275b2f823cfbb8505466df12ec9ff6afc8670f4dc27a18c4` | LoomLang at the base |
| `docs/start/RECORD.md` | `22dee9018bf13d1346e57ecd299f57022baee4b81a2929967a15343eefe3e34f` | LoomLang at the base |
| `README.md` | `23fb42b30fc7ff27b37c27937cb2b5f77b844bef79b7b74c6473d7137e98bd86` | LoomLang at the base |
| `contrib/evaluator-rust/REPORT.md` | `4b7ffd8421727e5d5b931cff73ecf27672d2000cbe6b5987c741302c631d121a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/README.md` | `57211a8a9926c76d524ff66448c4c11c7db4ef9da5e73bd5e9ab43b8bd4f6717` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/cases.py` | `6ebeb1830072bb0ac075b4da62bf83d858a67b8ef98b8cf54dfbb792dd12fd7a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/compiled.json` | `1340d4cb878ca0fa1fc454a809127a61293b915df59ca053f153492cb271771e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/G21-of-B11-in-a3a-pair.json` | `184cd11dfe11eef7521f37d88b91d7f0009f74fb81ac29d8f2a2558e9bd942c8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/Gap21-of-the-edition.json` | `90e8b5122d6745caf16e60c890aad0ab1b432c7c5b2233fcb371bee666c48ccc` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-bare-none-argument-names-its-subjects-payment.json` | `d9d7450a8db00403ccaeea5519ba8462254b3796bf4d23e4a642a5dbf40498c6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-branch-variable-keeps-the-visit-of-its-own-analysis.json` | `e39efa10ab7e2b5d607964a4bab9e1bea3d644aaa753532bcb23c5d9746ac55f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-call-has-no-argument-too-few.json` | `86533b3defab3bdf3f604ea68e05be99b0be529e36efc90cc5fb37d8a598bc7a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-call-has-no-argument-too-many.json` | `4d9b0d78ed82983a36f5de91afaf46e0c506995abc97b36f7ded2a1e5886d83a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-call-names-a-definition.json` | `368ac7a1c09ed0d0cb6f9eb7b9a928708d4c386ff43fa659a7efba01ef39df25` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-case-over-the-empty-tuple-of-the-document.json` | `d7a0f526842091c12efad1adf43aa6653df7621e969577f54236da737ec48238` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-choice-name-may-be-empty.json` | `882bb472078ca63a1bf4194c8802c54463fb4bdeb2db9e28368628166dfae3be` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-context-is-no-string.json` | `cc68ccf15e51fb720b4a840ebb0540213a5703a9cf9bb09605667391e0415a48` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-cut-after-an-inner-analysis-has-chosen-closes-the-outer-one.json` | `5d6c02cc9f4db7eaf31fcabf51ac9cfa4eac9c208b76c70393944c8f49f948ae` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-cut-in-a-called-body-names-the-callers-analysis.json` | `e920509b647319dcc45b51c6ce86168c707fe4f2b5296fea37ba6bf903483b15` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-dead-rule-body-reads-an-unbound-local.json` | `63e2f6b4d2eaa183c30fdeff6f6abbf8be7ff2a151db9d907eff32839fafb156` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-definition-called-interned.json` | `6e00d805d3d544caf660dbb281abb2c9b1e5d57827760af9fca2123df14c32aa` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-definition-has-no-root-beside-rules.json` | `a7cd0df0fdf32778b503a0bc399105a97324546132642c4beee7fd42565c1f13` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-failure-after-two-rejected-heads-names-three-arguments.json` | `40017987c9fe05f5532040d1eadf26a0092f33de777cb0a17d1c61fdaead6e82` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-failure-ends-everything-without-a-cut.json` | `a9a82b3c8d189a499ff336537cbf3aeea84c9b7d290876c4f9884a28c2200f9d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-failure-names-one-value-twice.json` | `b030cb6dda7f4237d39e1992f4830b5a6c5e8d4d62ba7b0a37061df071545ed7` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-failure-passes-every-kind-of-place.json` | `c4b4c887e164afa10df3dbe4d44f83a29f8f34730109cdd7a4d32bec1625dd8d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-form-of-three-bytes-that-is-too-long.json` | `83532f3b39e20369b46fc756d73170490239a4da551b84a6488ef9bd5bc5d606` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-formed-case-shares-no-name.json` | `7c3554a7004d876a3a84cb7b3838b13ae1000430a4310d801c9feacfe0fe9d4a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-formed-none-chooses-its-branch.json` | `553ad1d393a23423b952bbef7913a8b2fe914a7e6ed6ca0895f6cd5cda697de6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-grant-is-required.json` | `dedd89f963081df29ba35979ca2e9d364a15e7b5cb1f6bd365a6c09838e49ca7` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-grant-of-2-to-the-128-pays-one.json` | `5fdcbce6a4d42a5ab9437f9119f4a18770c0d5d9819e9f95611f7899bd002ca5` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-head-tests-every-tag-below-the-first.json` | `c1f99ee231195249bbc5af2c7945a38865440b146e8c0deb9229c85fd4cb436c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-head-without-child-asks-for-the-empty-tuple.json` | `8895fabfcdc9c9caf0012cfd0b28c8a8f6c3548bd8a2f7f89300d615ba1ce1d2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-head-without-child-takes-a-formed-empty-tuple.json` | `a3280eb6091d0153e4ec0ca177e6f2b50416cc64ebd4595222c450df3929cc0a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-jump-that-swaps-its-arguments.json` | `66e6f0d9d3d761a069a2ce3e34bbcb6ef29d201b3cd42fd5a4efae329000e203` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-let-of-a-call-counts-all-commits.json` | `40ba517d94407228a07448f573f3f2e145aed72eaaf6901694483ff7f66bea5b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-list-is-no-map-of-definitions.json` | `83a581d842f3a0d8a8acbbd0f6850bca0e1db84d9852c281907489a9bc974a6d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-list-is-no-pool.json` | `6227518490cf66ec7869e1ef4c49365f6a96180a44ce1732e891378883f27ad5` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-literal-in-an-uncalled-definition-roots-the-constants.json` | `8717e41644857ddc10d63edf7d57c5a30c58ef09cd2aa1bcbb7e3243521c76d1` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-literal-names-an-entry.json` | `ec2d07f38136816d1409384c188ecab0ed50ee72ba795c9f27e54060dd9e850a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-literal-outside-the-pool-precedes-a-missing-grant.json` | `552f07e9b6cc6916acac17126e03a14eef4e77ccaeaca2cd3d16ff92b6e80a7f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-local-fits-one-binder-only.json` | `4b0cfd9c60bb7f951707b7bfae9b850ad22a6f7b2c2ac2a98c773e965b5ac090` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-loop-that-ends.json` | `365459456b34a10b485bdce3b9bf0153bd8f380246f4b2a72c05e5ea5efcba76` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-none-from-a-bare-none-names-its-own-analysis.json` | `7b162414d21f9045ad563419e26e3de2ae3e6941c4c226876279122fc1ed9f13` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-none-holds-the-empty-tuple-that-a-field-of-the-input-roots.json` | `c1142b11a400ed0622c0fa9e9cc57dfa65fdc96c004b8cb3b35fa703e4749bcf` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-number-is-no-list-of-declarations.json` | `0151413d694240ed7dadbf89e24c102b04821203e0ad169c27df27f4727a25f6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-number-is-no-string.json` | `41523fa3ffaa54878bf0b408c9c9ae7d1def7f65f15e8884efdf3671e5d04dab` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-numeral-in-quotes-is-no-natural.json` | `b34eeccee30be551e8d74829d19dc65391a7fd53362e663b82124393643cc81c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-pattern-has-at-most-one-child.json` | `a3909086eba6a42499cd0e71b4ee526e797012d3dc3a427e9a6a82967878bd54` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-pattern-is-a-variable-or-a-constructor.json` | `3baff23f2d66df0e2fff54e6ec51508aa9719052bc3d5cfb63a1df000e5592e4` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-pattern-variable-has-no-dot.json` | `7c4e22d9b76d389f0ce2158413ede7d33584ed80c9ba89dc9e5d8b025cb56575` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-plain-definition-names-a-parameter-once.json` | `b3715359c07aeaf75630cf1535af30f8ca516c0e5d4f3955eac19f66e77e7253` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-pool-entry-has-one-of-four-forms.json` | `d65960be6092cd660863eadcecddb0016827a90d9939af5c4973da19a1e7641d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-refused-call-with-rules-inside-two-subjects.json` | `13b6560c7f91a48943d36f52b7b4de2c9ed6136262fee1434948ca2b07960335` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-refused-call-with-rules-tries-none.json` | `d4b7de4013261b1c97f8b7e8ce10e4cbffb7214f0376df47ebb8f535838c74f4` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-rejected-head-leaves-no-binding.json` | `620387e897e30c8dab36f8581a76c26f8047aef4901368862b127ea94ce1d564` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-reserved-label-twice-is-two-roots.json` | `a027e341c0d48d5fe9af90dfeb96f4c53e25984618bb12b55517f5500aad543e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-rule-body-does-not-see-another-rule.json` | `4bbd0daf896150a2ebc87bf93931b25e068ba7d20484be4c545be2a3b0e501b8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-rule-body-does-not-see-the-parameters.json` | `722102dc7bc7ee3016a494cbf549312bc8d92715ee111d3058cee25eae856ec3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-rule-has-no-other-member.json` | `f73c42446b804b76773c7cc27f69a38c0d965ca6ef073a73ebf0044e9e7ad7f0` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-rule-variable-outlives-an-arm-of-its-name.json` | `23267037a218aa1db286ebd9a332961296e4f46ff18970432edfd8ca4acf201e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-ruled-call-stopped-after-its-commit-writes-no-rule-line.json` | `55c41218109a7050da3496b9c424c631fab0589f873e0c9b8622f2ba078dd937` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-schedule-has-no-other-member.json` | `7bce10c976e32e65064d5cd3d92d1de55e26d0b91e1e2504f5f99fbdfe178099` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-schedule-names-its-cause.json` | `2f81418a0bc3c2e26cae3482c30fb7eb42848545b6b9bd872620f425975bd3b8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-selection-has-no-fourth-part.json` | `98492ea238753f24bbb772ddbb102c346a3bbc976d50502a7a791709b5bae9eb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-self-call-as-the-result-until-the-work-ends.json` | `72eeec4681cdb86912d7fed996dfd73206ba916ff39c8cea6e55241831c3d0b6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-self-call-that-is-no-jump.json` | `7c392d1fe1c6b1076fa1d69af8ade15333ba2e77419996c34c76354e3c2e45bd` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-shared-part-is-written-at-each-of-its-places.json` | `798d7215051e4ee1b87248674c331c6a6ee68395b54e215ebdfa020466f26826` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-site-twice-in-one-wrong-kind-add.json` | `6494d61b6881582f813bd18f98042974ca01fd45ea887cea71b51611d21fa625` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-slot-of-the-pool-names-an-entry.json` | `75ee30c9918bc52fa3811fb650be7751dec3889d49e9bc326b4a49918546393d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-stop-at-the-hold-of-a-refused-event-gives-way.json` | `ee6dce7f0f7490692c399482d9651ab89a11f32e2f61214d80272443c542f5e7` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-stop-before-quote-precedes-refusal-and-closes-subjects.json` | `5c37bf276934cd8fedc52598f500804b229d33c2b1844df917b182cb5c5f7312` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-stop-names-a-written-definition.json` | `1049d7a865d37a5f40ff4a40fb3de21024dacecaceb5e7e347f613fd21f2560a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-stop-names-a-written-site.json` | `75ff6ba902b4ae46746a1cbb630671a6b88e89c58e367ff9ac4b8a98a16e690b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-stop-names-no-analysis.json` | `0eb41fa79eca89d44a01b9f5e8d12a442252b0a8b31e6916b9f3b172daf0b6db` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-stop-phase-is-one-of-three.json` | `2b21017abce340208ecd890e7bf7c1db36855987aa9850a8ac577aeb49ba3200` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-stop-target-is-found-in-its-own-definition.json` | `a6c4af91d19f62c4050386ee511b1dcc9641ca3c87f3bc347df14859d30d7af7` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-stop-that-is-never-reached-changes-nothing.json` | `e512246968af55ea5ca0cac15eb862d2d22bd9849c3756aaa747af63176737b3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-stop-visit-is-positive.json` | `fc8282af76f4ed761d76a6173e57db16a59b1dce230c8bea1681b96f2f739cb4` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-string-is-no-list-of-parameters.json` | `604fc42499e7d4dcda19227d422ca8b1012fcaa7a5176aad6de49dc05cdb4cd3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-subject-does-not-see-the-arm-binding.json` | `0b738f96235738774eb25075724e55b2ff3b7335accab5a7a7ceac2dd8bb233b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-tuple-dies-with-the-get-or-length-that-takes-it.json` | `63a99532c7905a7080492b2941a05eba4c5ca33b6030cde49180aedd6923e6f0` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-variable-inside-an-argument-that-is-a-bare-none.json` | `9a37c2ad08cb558ecb792b4fdaba0543bd07311f9c9cc2c70198dfe0fba09d9e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-visit-is-not-cut-to-32-or-64-bits.json` | `3a8ca364868286fc87ef4da987dd111abd6ef04783e46c1fbe7db7300e5c909c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a-wrong-arity-precedes-a-missing-grant.json` | `eb317e1e169d887020bda4e8031815241a79e4feceea7c87f4dbd4e094a42938` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/a3a-runs-its-twelve-forms.json` | `ee5767f83aa01859ba6bc514f8b77a5a508b96a4022b6bc8cd17ef600bef72dc` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/add-has-two-operands.json` | `4ea6673d2f40781e4229693356a970e0a6a1ff975d498d01eb68d62c521d2c20` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/add-is-written-as-prim.json` | `8bb93c3befc19b38d5e3d9a8f63895ed06454f1661af9a944ec95b281f56cc3f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-in-an-operation-in-a-branch.json` | `f2582d3f778fee33882617beb228025abc4670a8ed7b3055bf6130be7ca3d8e3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-in-an-operation-in-a-field.json` | `b5e611abf11cf7d5302a0cb0bfea135e14c5794e58da6a2b82df74fd7c1a3c65` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-in-an-operation-in-a-payload.json` | `6387f6e49ea9bee7543de2259e0652fbdba5c6429ad57dff755e490eaf4b6ffc` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-in-an-operation-in-a-subject.json` | `ea397091ae791b4a3f35205eb77b813c309186035164a0d2b64275fa499144ef` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-in-an-operation-in-an-argument.json` | `bfab55585b1b58fd105ceb76978c4f108dda8eefe4d661b19b0ee2de42117882` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-in-an-operation-in-an-initializer.json` | `cfaf098a7909a59daecdff4a232a64bc86172b1cf7bb01c82c4fa43c42986f24` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-in-an-operation-in-an-operand.json` | `81c3aa2d2972ceb2de65b1398bda38b75e435389cd1cf7903d3c6f7553415344` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-in-an-operation-in-the-body-of-a-let.json` | `04d3463db37c76174304999fce03253b73b6e3738adfd357be42b81eb05b6157` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-in-one-site-at-both-places-of-a-prim.json` | `ed9cf90867f6f496f1fd3985d050235e3f923549a997d74a55a679df961076ff` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-analysis-that-starts-inside-its-own-subject.json` | `027cd1f31563dcc46678de5443d274b9de510e46df8077d3f0246c169c1aeca1` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-argument-paid-in-an-else.json` | `14344bf0583803a84f3cfe282be0eed5899a4225802d6e065b623305409c0292` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-arm-does-not-see-another-arms-binding.json` | `8bfcb26f9c3b66da0e42a0cd71588722314494c42cc0d1a0b91579b55ac6f1d8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-arm-in-rule-one-with-the-name-of-rule-zeros-variable.json` | `e62336387b19a993876c46ee38826e1be87945f215ed2a5381231aff2dff2992` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-arm-in-rule-zero-with-the-name-of-its-variable.json` | `159c9ef4e0812c360cdfcead9ceccd6f8faf1cce303ec25df44ad78956266df2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-else-is-a-site-or-null.json` | `0dcd1c2670e96d11e325081881d4de1a6c68e43f5fb739d9f62dae36d638cc84` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-initializer-does-not-see-its-own-let.json` | `4a9edbfb50bb6d893422edfae4fef9e6ba8ffa1b71a76f2b00373fe84fd1a72f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-order-of-compare-shares-no-name-with-a-literal.json` | `6dcdf7da44994fa2804529e31bb048f6c917a32683af28ab0977142d012d1cbc` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-origin-counts-the-visits-of-the-analysis.json` | `301a3e5e5d5781a7e21b3642f24aada45cec2a7c12431f3d1798f8732bb8e94c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-unbound-local-precedes-a-missing-grant.json` | `cd17e34d3675f1233ac24274ef6edf1621b934046921161bf3237efd38cdf34b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-uncalled-definition-may-have-no-parameter.json` | `5167e47d17bef5c83fb94678014ca33f98f7a710abee7b53645f45a122e60470` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-unmapped-number-runs-else.json` | `ab9a65bccc24f61b74fffd2c1a3c8891afdfa0d14227c0f8a425e27100c60230` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/an-unoffered-handle-maps-into-the-pool-too.json` | `a00c9303594e49f7f8adbaabb490bc5c82424dc10ffa9c018f91549b0020e558` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/analysis-of-an-empty-choice-is-covered.json` | `6c849004d83ad7e0448240cd67855202ecb2fecf6bb5eaae88f29ec9633096aa` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/another-choice-over-the-empty-tuple-is-not-none.json` | `9bb8cd6ea2c9da9301a07c1f5be952ffbd8de6ff1badfa740086bb348933f5e1` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/binary-digits-are-0-and-1.json` | `b383c9446cd82c548d082e0cc353d16c9eb8a525411d430f19036286665bd725` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/binary-has-a-digit.json` | `ae01c73473b6245a5c09be6b08e240ad38cd499587f38cc6cbb66b56446ff310` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/binary-has-w-digits.json` | `c7f6c6147b8a77b144ced6a5911bfef431c070fe5a5672a34a4142c2f9f70410` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/binary-two-digits-high-digit-is-one.json` | `0cb19273031695bdaa5b5e99ba59405de2c18464eae639e446d492fa458ced39` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/binary-zero-is-one-digit.json` | `0cf41ea5ee127dfea73cac512dcb7c4d8aae9abcbe45306eef9a40864e911929` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/branch-variables-outlive-their-subjects.json` | `f71307aee5316a842a866574ecf1c10fe3bded284ad51a226d2831020f4a207b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/builtin-pool-is-required.json` | `70f7b55500e98d0319b4e8aa3320fb89a957b14edc2a0ca31abf5f8feb3fac02` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/calls-that-wait-for-each-other-until-the-work-ends.json` | `520dfed7d0ab89578bea219db37f1608b3fc7f9cf95a8e2b45b3f0964abc7d16` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/canonical-is-K0.json` | `ba945fbb97ab74ec240f400ba2d00c7b6bf101a165a39851fa9b8e70cfefd929` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/case-numbers-above-2-to-the-63-stay-apart.json` | `f9208289828c6983a5ac5161580f9248b09c6b1d7fa4ea25c6283efe1c46885b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/case-numbers-are-compared-as-numbers.json` | `c149b6f95e847aa3644a2278b0cb6450b1c08e8ecbcd43859ae2b8a40ad58b38` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/child-names-a-site.json` | `60c601c7164b3c1ca09f19b2390845cf6cddb206fd3684bc178e5deb8a46ad47` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/choice-name-has-no-closing-bracket.json` | `af06be9edae26e69240581d9ca55d3090004efad2306e7c6d39a4f7db1066a72` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/choice-name-has-no-dot-written-as-an-object.json` | `fedf7db75c8650302866b1ee3bb2886ac99168662487efdb890033e675920553` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/compare-33-digits-that-differ-at-digit-31.json` | `629ec46a1301200a446efd99f4e5cb031b8d9da342ea55762c0f7b8668a2d42c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/compare-34-digits-that-differ-at-digit-32.json` | `ffc2510d81d78af97964ca5b885dcc4a0234254c9e76cf226c8dc08311f9ecf3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/compare-65-digits-that-differ-at-digit-63.json` | `4cc0a7e8f69cda95c4d5ae113c3a84a1c9b6e0169c932a646bbc74f27ba1284f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/compare-66-digits-that-differ-at-digit-64.json` | `0a967d1ea2d4fb2efcc2f3f53f1190cc2b69ce707f385dfe58c90598ea1d74fd` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/constants-of-the-pool-that-no-root-reaches-are-not-reused.json` | `c746097f7a760cd6e7f9bdaf22581e14bf2f758ecc5425f607c37f53cf9c1dd6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/contents-that-differ-in-one-point.json` | `ac96f2de1b9676612ba147ddc19992e5450ef064fb0eace48867313492f4b9bf` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/context-names-choices-in-byte-order.json` | `7bad570ff25c93b2f4f9281b8499c9059835595fc4c07d5d202589ba0bf6100d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/coverage-asks-for-any-head-of-variables.json` | `e80ce4fb98734ec7d828456168a37e892cfc180cdf7d4a8ccb11b705df374d4b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-construction-after-sizing.json` | `092417efefcf141d3c7bb333a6163d4ab79ef81de24213feb31991ff584dcdea` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-construction-gives-the-work-back.json` | `d5950a5f1f8524bc538f52e3082e2fceecddc7e7edb7f20d81476a512aee49c0` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-construction-in-a-case.json` | `297a65da092c01df8c4936f14ed08fa8074ddc398fa10ed70574dd1d36fd8ccb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-construction-in-a-tuple.json` | `0da825455f2d7e4bac2dd81eb0d6e50ec36edd736e078dce81326997aa80af50` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-construction-in-compare.json` | `11e8ad1d4a9358f1a9c3729d4fc424714d39ff0988f0bccd3b9eacb01816de1f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-construction-in-length.json` | `82a90cb16e0893576ceb5a5593dcf2fdf25058fe0eeaa3de175b009fbcc3fbc3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-construction-in-sub.json` | `3f6be77d64c895b3946d7a766f77824528eda87fe9c58b020f6d8e987334450f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-construction-inside-a-subject.json` | `bb7accce060cecc427a86244e4cadcff073f526b269795263113db50ab8d7f70` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-and-construction-in-compare-names-work.json` | `070348f5c6280a5b48aee7f816deb2bbc6f694a08902c7b0dbd2733238267f76` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-and-construction-names-work.json` | `4a798075a3d412de2f8844e5d067a9ae90b8edfbae858b8f118a772eca4d46c1` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-at-a-literal.json` | `c5c4146fcb60154a745149c6d8909f7772b041af5715eb0a14f1f88bc8237772` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-at-a-local.json` | `41854fa2eab90dd1dad2deab6c3a810572818bb524b23930909a0e82431ba202` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-at-the-entry.json` | `0b367a3d54820c4f8d4ab9a85475c191c217eadc91c28c85ee58cb759cc1917f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-a-case.json` | `01fce46efd1df8271325c8af8f19d08ab44d63c3cc562f5c9e29412267e32bd7` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-a-wrong-kind-of-compare.json` | `eb5bbf7131eaf633ef9816138893c0203322a3ab2ef1003edf5d44a5f21e0369` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-a-wrong-kind-of-length.json` | `34453d833f1a502bc083cae7a66a481d73f6eb0d8075559510b107c72803fe8f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-a-wrong-kind.json` | `70cb6d7df27d0123f3d4d711b54aeb4b264c6bd4b2c8ee6c696e64386da244e3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-add-after-construction-was-paid.json` | `ed65bd8c7d1fff02056c631e2168452df63f26b69a42f91b767d452d48f0a925` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-add-of-width-two.json` | `00a7a3a4c4bc4a49c12259c60c06c42027a88a018127e97903750b073da1b67a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-get.json` | `b19d8e52d7ec1620be737869c6b8f69bf4ac500860a1fb4db5bd7fcb7218ab74` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-length.json` | `1896164c22f791cc276c3d4ca238e860c5a411607e58ebf4de643917671d9cfb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-sub-equal-widths-of-one.json` | `4f22a8a8a61e0a0705acc6f873836ee2bd3769ecf5a82b2d347509b6237e14f8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-sub-equal-widths.json` | `e04185c0a7e8a31d2da4080f1462f92674ab92a95320795fe11db05d267127ab` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-sub-much-wider.json` | `5d64bce5cc31d1812c25d8d035fc1a86fd0057d8e4da92b087188bd52895f038` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-sub-one-wider.json` | `6efa1000ce1e2e388d531cbbe968ee340db002528b3239fbca49646f485d6d12` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-sub-smaller-of-width-two.json` | `a1eed277aace28fc0f012ebde0ace9e3538e5c2f49cdd75d82096fce7620e874` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-sub-smaller.json` | `05485a5a464522d4f59f23c9b56fe66c895717b0d257527851a8fb7cf6e5c327` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cut-of-work-in-sub-two-wider.json` | `c156effa8b90a3d3389188689f5505d96b5ffb8fde52e8273377b414d71ff068` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/cuts-close-open-subjects-inside-out.json` | `accd339e031e76e9993a146c5ccf4757e51d133ed9552c0ed0a2d327fd833320` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/declarations-are-required.json` | `15fb5210560a6a735bf3e0f288f5a6b0484cc6d5899640a5e35f138baa07c740` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/definition-key-has-no-dot.json` | `1e0ba64326501d3e5b0cff99beaeb101d6b5cd9600b9d31d64b019d5b8388822` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/equal-cases-in-the-pool-are-refused.json` | `9710cbbf219b1bb02e799c0cfbda5afe323aa05a0c9310cfe518e172784c5adb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/equal-tuples-in-the-pool-are-refused.json` | `87e8ab9868ad24c82e3071bf925512ff87095c8e43967ed975afc2f86ad4cb88` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/every-builtin-pool-label-resolves.json` | `1f97cbc2524be8a368102a97439f5540aa161c86a7f93f814863fe0d4ac43863` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/five-grounds-in-declarations.json` | `c14ccc7477e45a9ba63de4e568f643d474e2a851e563974b4fe396377c37e911` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-batch-is-not-null.json` | `d89aaf01bd583c957d36c6638898db1d54aff7a24c893c24c8f665ebb5c1365b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-binary-natural-has-digits.json` | `95f662e69bfe1e065e8b3d01240ae65e2e580e60bf957a1a3e0965740d7b1837` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-branch-has-two-parts.json` | `437f8d450ad8f6b09122b4b0b51a55141c95369e82effb59abe049cfc594b970` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-cause-is-no-number.json` | `43a4d13861ea0b8961924f0a7a33887daa2a9c57811eb8228a3905209558cec2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-constructor-has-its-list.json` | `8dbca2c3a69e1597711e23fc866b1dad7606f8b4bf80e569ea11c47aa59aa9f1` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-count-in-an-object-is-no-string.json` | `a665f041f5214c05cd3234b535f19cba4cdafe70b168c67a777cd4a4fa9cc511` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-count-is-no-string.json` | `27fa4830035021e392da6bf31ea6ca0612947cd3e87f964d2ac0fcd6825b7378` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-declaration-has-a-count.json` | `e1a17cb63d68a1463c2fc7edd0c9e3fd770c2c369893313396a096d1c8f2be7d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-declaration-has-two-parts.json` | `8728376628cc2f0ab4eb50ef0c9afa719ed96a044839db9ffd1dcc8651e7f8f6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-declaration-is-no-string.json` | `445df47c46305daa9fb70986856a4a92704365d224b639168ac99a2fb657367a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-declared-name-is-no-number.json` | `e8fa63f56428556707c654732940baaaacb8d8ebae853ed9621963f9c1f0d35b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-field-of-a-tuple-is-no-node.json` | `1052a406366c51b35bba9034d84f161bbecbcf24fc85ebbf82f5d91ad05a8f25` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-grant-is-no-list.json` | `bf5d0856375727ce3fbf1f88af6f555e753d776554e602b56700ec88d91411d6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-let-has-a-body.json` | `c510e68bae0959fb6369439fc7df31745300f69088cb67ac78c121904fcafebe` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-literal-has-one-label.json` | `859b60c8d967b7831fa7b723e61627537f5b984d00a2239e5cfc19c66a92e522` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-literal-is-no-list.json` | `e8a550bb544f0d6477e52a5dbda29b267e39b609bf0faade9826f84f2e0e23fd` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-local-is-no-number.json` | `15731fc27d9716b3aa977c434f7081303aa5656e2d46de7cc857f2a5a9ad7124` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-mapped-label-is-no-number.json` | `53a34e3d4a2fd059e926078c8d2b6f81b58521ca132d87be8f286fd91b616581` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-node-begins-with-its-word.json` | `deea1d888e7a365b6ef543c356ff1daecafb11168122b4321db83cb2e0eab6ef` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-node-has-a-known-word.json` | `9f0263e4019d063dba209ae9f1a9729e35ace2a177f71b60b10407a53fc064ae` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-node-is-no-empty-list.json` | `7b2c4fef752d1cf2d122171d7e602b294ca70a60ec961b5dff4199d8ee76f143` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-node-is-no-string.json` | `ac000418f4aa2ce7cc0162b106d852aa21f78f0e1b1c0869f58d8c5a5018316a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-parameter-is-no-number.json` | `4149fb8d781bcddb549aeee32f9f405b698d66345ca216458cd4bfa488fb512d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-pattern-is-no-empty-list.json` | `3e96fd77c47c4d4cfff71e2de13b0d612a0f5310b494907e8177065851c6a381` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-pattern-is-no-string.json` | `6f9f5abaec6ba765478338c28a11997597f05aa6629a194b6f90afce46f14e1d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-pool-case-has-a-payload.json` | `b4d9b095a9e70413a483af33c97b754b5ab10c6ef26b365ea4dd6f9a68cbec04` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-pool-case-has-its-count.json` | `24e9c30c37f9bf55c1c77344c61f147f3ce1f0045b45216dbf52349bc1b1beea` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-pool-entry-is-no-string.json` | `01f1a069f8701223d7b80677e7b3f897ace69dde5c805d60503ffe60d08308f8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-pool-entry-is-not-null.json` | `5fb824734417c4f5994b9f2f18cb7eef1c61ad9780ba0dcf780e674c0c454891` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-pool-tuple-holds-no-string.json` | `e33c07b2ad44ced1c41471b62738124a2d3f367f83c9a85b1d86ee54e5a0311b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-reserved-label-is-no-number.json` | `2b34aa8c108d9483d3ed84a9ce78c43535d5e3a9447d38ae3b1812162b2ac754` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-root-is-no-list.json` | `95905b2aeee59fa6244fc66fecb46482e79cdaa7c44595d0134f1e22c5a3bc3e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-schedule-is-not-null.json` | `359b17ef8a2b000811ed1f773f3b10fb32e2cec5d11a7c20ef955d6926ba1d42` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-selected-visit-is-no-string.json` | `3f8dee2751938b67b758163ff6d297ee476fa3f44f718c4f71d646005596a03f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-selection-is-no-string.json` | `19bbda67ab7b19a0d72293d23a391f64c4391e74ea93077c840b692f972e6777` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-target-has-a-visit.json` | `ca99339683d6a46d2f27ac4e5750c6ed49b0060dc2dc515b9fbe778331cef7c8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-target-has-no-fourth-part.json` | `4b1200efa8ce895a1d650aba84e626779dcbcdc219f1a16716754d4b47c29b82` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-variable-has-a-name.json` | `44f11a2fc4df72ebe73a37172183611d00394e7dd8b3faf5a5d177509a0f99d8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-a-variable-has-one-name.json` | `b6102d1195c80f1e1b74190b2a53452b1fa2b35e93edf0d953d56839eff065c3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-an-analysis-writes-its-else.json` | `59986d4c6f43f4525ef36e4824b47b3407c5358dd59642fd4f8bab65bbe35840` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-an-offered-handle-is-no-number.json` | `f201f2848ff13a20b070cdd51cd3c45c78ff0dcbbb946995d1d8478fddcbfe5a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-binary-digits-are-no-number.json` | `1a81b52620e349b7da7908abafff27f7c58cc1642d8fcbe92512e0b1e87dd9b5` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-descriptors-are-no-string.json` | `f25c100b0c724d318be2f1f8cc2dc418325700bd3b7dae6b72869044036667de` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-patterns-are-no-string.json` | `3e47a2c1dd5f7c9af9585d6a39927965f232b8680a46163914d7dd0806e7234f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-rules-are-no-object.json` | `3f48e710f8ca2460e8dd35c01d1f523eae01507cd1bce55549466945850af5c2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-sites-are-no-list.json` | `385802391e6e059b88a67c9e3a4eb305c5a4fcfb2276827e247a1b7649e84a82` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-arguments-of-a-call-are-no-string.json` | `28a5c6e702094f9771fe879a79a3f7cb35f96350849e606bd255de0ad1325462` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-body-of-a-rule-is-no-node.json` | `fdaaf148b9f25984cca6bc6ea470fbb542874b52a065d66d6b4f76a1e15807a8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-branches-are-a-list.json` | `7d7d78d66d95716d43458c8a70cd42e855b93c2be3916f4bf17feca5f9ae1303` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-child-of-a-constructor-is-in-a-list.json` | `8a91060b8ec82220f0fdb90f73194d6a499e739965bb63e2fc8d98d7eba029bf` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-choice-of-a-case-is-no-number.json` | `d50b761e44573a7d3d62dcb0fc4c3b91f1bc7db342c07b0acd9457cdb6cb14dd` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-choice-of-a-constructor-is-no-number.json` | `c63c14c485ee4927a3a3a78162a833fc18b58cf9c6bfa65cff4f8a7e2e92c85a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-fields-of-a-tuple-are-no-string.json` | `e3ca34db568868d374885956fd3fcad06fe22b7fddd4a097fabda183ee6f8afb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-index-of-get-is-a-site.json` | `582448e5cba514bc562a18c3b9d13af13c76f0d0f6d32446643245bc9de37863` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-number-of-a-branch-is-no-string.json` | `270249e40299a62e4c18e7db70dfccdebdbbd243b1c784482faceb7dea6b1b65` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-number-of-a-case-is-no-string.json` | `771a7539229962605df8b156e965f00306164f38fef2f06b88ae6a6d484d877e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-number-of-a-constructor-is-no-string.json` | `909258b01a4641b3ed09f83b235028d66a28eaa94c7bc412ee1fe67e44f22719` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-number-of-a-pool-case-is-no-string.json` | `767387823ce4cba5ff2c66e8919c42d00dfcab27a56c01f8bfc781c9966fec98` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-offer-is-no-string.json` | `10ea3179e8689be64792746ed96028acd4484f0694b2475285a3bcee459d1b2c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-operands-of-a-prim-are-no-string.json` | `3403614c6dae6ac34c9139a5eb7af808337ca75258cd8e8148c267f8410cbaf0` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/form-the-visit-of-a-target-is-no-string.json` | `e27d75f8fc2bca6cbaddd9fdd8baf31e04debe02a5cb149b8d5b5d948a3452bd` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/four-grounds-below-a-reserved-root.json` | `98cf051675d7f73466a2583028ace2e59b1ae5af0cf7adf0839d97ab9bfcd4a4` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/four-grounds-of-three-kinds.json` | `f97b13a33e493cf9f7cc13b428089ee476a695e91354521b08d15a0a3063ee40` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/four-heads-fail-and-a-self-call-starts-at-the-first-again.json` | `39553e2080edc7b5070a5a3131cff18ec0140bc5b42bcbe47fe632d809fd5a79` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/get-inside-and-outside.json` | `afad68e45c70f23542ed12142d80bbc277e8c5a0e3d22c42285ffce5f942a610` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/grounds-come-before-the-screen.json` | `467eb2ce96ddffae4f5f3144bd9f5d7fc43b5f8f8dc799f9293d9cba4ff85632` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/hash-is-H0.json` | `4e4a5db29096c9c0d84b955b22d32e7efa0fb8d9781f26377adece026dfa0b82` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/length-of-a-number-of-33-digits.json` | `4db6ac759cf481e46601b0b4ddae59da9abe8ad4bd615242c6855636085379c6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/members-are-sorted-by-bytes-not-by-utf-16.json` | `bf7d0fc88aa1e724eb2166bc10f7ec2b34250ee4c43ff9b5312206a4735bfd48` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/names-of-a-length-the-document-has.json` | `bfe780c6811baf0c1937d185aa267b4732412fd57c8dcafe87e539798663ef6c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/names-of-formed-values-in-analysis-and-rules.json` | `a4ba18336b77c121c968ce8733457611f695a3c63a0acafbd6129f13aef2fe4f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/names-of-tuples-with-the-same-parts-in-another-order.json` | `dfd82ed461dd62ed3891ea4ef14cf4ea20a3afec3812bed389a9d78281b6aa56` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/no-call-without-arguments-where-no-run-comes.json` | `6e226a0d7f08bdc83619466c1459f8dadea54d1807a8ef5ab6af078095b56af9` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/no-other-member-in-the-definition.json` | `70cac5ad95af7b06dc5df1c7a6fc7750d5792537b65aeeac5263905c35689a14` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/no-other-member-in-the-program.json` | `5d6664450380158c5f4be66709ce1e1bd3e02ce0ff5b544d32f76bde3af438da` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/no-site-is-called-entry.json` | `e74bb68cd585809b7c05cc7a5655d8c8003f32bbfb6c4a903a0cd1bac81ae4c0` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/no-site-stands-apart.json` | `8b97a267aa73a6923f65f6091afb44e0465f92870f1b74bbdfa50e0969e4871a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/no-unknown-member-at-the-top.json` | `32f5e3338aa801b1b5c2fa78809cb45c994d57af7d35d076d9e89d7d914427a6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/null-is-no-list.json` | `56c520075cc9af5f8a6d41b4b579f97d14449b7b1eb36d0611cbd8e3ac3b41f8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/null-is-no-object.json` | `0ceeae11b52601c8db5617d2d008f3b83024bf792b8c57e2ab542c8cd3ba3569` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/offered-and-literal-walks-share-one-bound.json` | `3a43fa6e4da44cf546cfa2c261ed08c5410a222bc93d541deba85548aecccd5d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/one-formed-value-twice-in-a-tuple-a-case-and-a-call.json` | `8c28a104bba5bd99857b9d402965f3a96db9d7573743cfc9628db18d3d24121e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/one-ground-a-pattern-of-a-choice-declared-twice-adds-none.json` | `e455e6408d2b8c293a87a9d59817343afdd38e7a854df9ebdf3762fbce4a2817` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/one-handle-is-offered.json` | `e743172aa3e3363f876af8b7c57a43b00723d0a459af0c98776c8226f4f87a2a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/one-site-at-both-places-of-a-prim.json` | `291c4d946bc562f9aade913d66e9ba3b7dcd00ecc0578bd8e89879fdae30c9ad` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/only-one-handle-is-offered.json` | `8145fbb57b0fad983c6459919fd2719ea4a26b31aba95bdbc88663a25db28732` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/operand-call-of-an-analysis-is-no-analysis.json` | `13ee1e87a0207c4d8d263ce6e076ec925194af3c0b4c6f3418d691363e6b10eb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/operand-in-a-called-definition-is-an-analysis.json` | `18d2fe91d6ee086aa7735aa39c7d8838a68486aaebba04de1ac8d490795b22f2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/operand-in-the-else-of-an-analysis-in-a-rule-is-an-analysis.json` | `a1ce3c94a541a1b7cbf9d58adbbd9447924a72713e349a5b8bebce80d32b6a08` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/operand-in-the-first-rule-of-variables-is-an-analysis.json` | `942dd8e32de996523b571d38cc04944b1da17d85ad40bbf0c8e4bd0ddc7f5eb0` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/operand-of-add-ends-in-an-analysis-through-lets.json` | `30befc15272d8a2e953ba08ca06689dcbc1e6b5fbf267fad4074825e2ed1c8d3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/operand-of-compare-is-an-analysis.json` | `074368348521cc608f8e733b2f46267b6df5af5fd8aba4a283e069f38ed78b49` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/operand-of-sub-is-an-analysis.json` | `27bcb8917a9503a3296b059503c0e56a77d835288fcdc493948f6269af474920` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/option-0-over-something-else-is-not-the-none.json` | `4310112c725c91584d169c941eb33e0d7ef4eee63a34c0122980c992a1670676` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/ordinary-ignores-what-linked-exact-counts-twice.json` | `c12a4be45026d6a4851c0f2ec447f06eb64c3fec327dea4cd61647f9b2687abe` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/parameter-has-no-dot.json` | `3be57baeb37eaadb0612ee0919b0e3729512ee933f47383c7af19865651c920d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/parameter-has-not-the-name-of-a-site.json` | `f6a75e8c8696e6f4c327ed50fc45132aca37a14aab52ba724aecaf18d8579446` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/parameter-is-not-empty.json` | `8456375a3d3477c548573b3e5c2cd54047588a1afc63a16bc5c6ff1cf090e2a2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/parameter-is-not-entry.json` | `ef3f8e31bb5c97a4e7375f75dea58a05c9661548819ac44000ce0f1faa42efab` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/parameters-are-distinct-with-rules.json` | `b1eafc91d4d26862832c11cc46f5ef1481a80cb7b2d58d2e873bbf8694e13c32` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/pattern-variable-is-not-empty.json` | `d1bd1e9d17883372904a1fe5788953ff5b36c27a16623812ac1868aa33060d87` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/pool-numeral-and-binary-are-one-content.json` | `fcd55656527ea273f2ccf57e152f81aa230ff7bf55cd9e5830945c3c1ed379e6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/prices-of-compare.json` | `eba47c6680674b751397acbaec7cee0392837a4fec28e9e944340b2cad1a0da6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/prices-of-length.json` | `f16c344b34d0ac857c145b454a34228fe7d0a591cefe84ce3fc100011c685735` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-64-open-containers.json` | `2547a3e0703a73f7b12b8aa80c8abc71e612e83506cd9dfc34e94e9f0b6bf758` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-65-open-containers.json` | `6f1114662ab71e233095cd77230d1914232acf24f6b23188235cc7ef0a499cec` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-a-bracket-closes-a-list.json` | `9b12639116cff0d61526fe1d993f98d5693316b8e7114fcdec4ddb1a3e84d9b1` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-a-character-ends-too-soon.json` | `a21a128e0af3ce31c3ac5547536338d2f5aeab338aed00a70635c5f3f3d22415` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-a-character-goes-on-with-its-own-bytes.json` | `1edda4a49315204fef4351ec873bb5e3dbe92d772e47e3271d48f369775f4b9e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-a-colon-follows-a-name.json` | `cffb2560d6c65748aef3d44189134c0187332d910aab49d5c1dbe46a1a4b301e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-a-comma-stands-between-members.json` | `7ecfa6f5828a67cee8896859326c15d6da780d3699e29df164f4a8797b8b8502` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-a-name-ends-before-its-colon.json` | `23b2dab34ad9ff327e4df6b3678651ff81c2c46f8e3aaa63e07ac5267150ef48` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-a-name-is-a-string.json` | `8b2084d260e7439bc22ac2ce272e7a77fff5dfd50db2f5384cbe00fd6d3e57f1` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-a-string-ends-too-soon.json` | `fba1fb70755b262e3e764c50d649de261e5fee001e119e2fe925b4151d65956b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-character-begins-in-its-middle.json` | `37b29571e27481e2aafd85ad15b94d1985313c84c0162be50146ae9ef05047fe` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-comma-before-a-brace.json` | `17780230a26d688ed8da6b5b1e2a00a15e8ac85d781557cf18de29d985434a01` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-comma-before-a-bracket.json` | `1122ebfd0979b8b9eb754e7a6bec8f4782941e8ca2793032c5123b14b478dc6f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-control-byte.json` | `3af36f8db35abc46eb80a49b017ff9cb9a6e29893eb4e441074141db35be444c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-escapes.json` | `3a1207570826b7bab624122d9c76609472201cf2ed278c31ddbdfdc8533d8fef` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-exponent.json` | `fee3cdd1ab267390efbc0035e743fc00d8f93587f26ebea82437be231ebff804` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-fraction.json` | `cc8dc71a5832fb51653f607aa38764d47456a182f617c4417d8f410a97031763` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-leading-zero.json` | `6e657b52354e81ee5507dc841152867293dc1c33f0d50af7e7fb7ccf9b18bc73` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-mark-of-byte-order.json` | `ab5c3584b75010ea61dfa59b0357a37845776af9b812db4a0caafd995d1e02a8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-other-white-space.json` | `e80810c128e8f86310a21db1f2e5289f03e50870f1458c408e7529138c43f886` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-overlong-form.json` | `129ffa15c45935a77f432e92d3a879def4adc35e6122e2a0d707b2d56aaf9783` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-sign.json` | `409586e75a7e72e20d54e72789889f1d20c717b214ceff6a87f5dff5a9fd29c2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-surrogate.json` | `71bec831fde710b6032068056e639c38128170c5fd0f71d8540cc66438a0f458` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-no-true.json` | `14aaf65c7d971693808db7a5ad398256d7ccd03891e0be8fd97196d238b57e4b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-nothing-above-the-last-scalar.json` | `76c5676ba88eba131d13fb4bb1a712f88d0ba489c9c91a379785f81ecfde1f1d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-nothing-after-the-document.json` | `3d7cb415ba41e078d0e3c59cfd5c8e03c802297666cc53a69926c7d201c32c5f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reader-the-document-ends-too-soon.json` | `245af30788822ecbcc1ba2c8887d98883f504d40ab5e698abe2a72c5a3a1734f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/records-write-every-character-but-two-literally.json` | `d803e71777857bd7919a5414ec0e1bff6f80051b7c4fc69d96f38b2efdb5d449` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-branch-number-out-of-range.json` | `b26b132b28e0233abce5f0ac26a97176beeb7beded8f581284298a25173a4d65` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-choice-declared-twice.json` | `03dedd193c04651e11c179edc7f72ed5bfc7dec1f1996b39589fd2aad736df40` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-definition-without-rules.json` | `33f3be23a3be3de911a3986c1272055923156e9b2b0918fd161d8412d49ce41d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-head-that-is-too-short.json` | `91beabba0a3731074124d8aabbcd85b42a0250966ceb1b7a414ad175ef93d7b5` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-literal-in-an-uncalled-definition.json` | `1cb63eb72475cbe9a71eba9209065c3a43fbe71d2da2fa8ce1e5c2ec440417a2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-missing-analysis-row.json` | `88e25eef29a971597ef4255099871b0160d843d33064532dace17ff0d1ae6777` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-missing-construction-grant-alone.json` | `2e17f8bcd3eaac43d620ab0439af69c1201676347dc9050a80587e6118a7f488` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-missing-row-for-rules.json` | `65f1492168a46e8203bc7eba3342dfcea402b61ec555d0a6740ab5427b65a74f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-missing-work-grant-alone.json` | `7f05f4fe5bc35060b318e18331e599cb73416ab8d7b979b5e54c6f84c9657bd9` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-number-out-of-range-below-a-reserved-root.json` | `52d9a3ba5af4a4365d0e468c63e5c926be8ba364b210cedcf6f33111359b439d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-selected-definition-is-unknown.json` | `9d5ddc3eab545eb07e9806345e01d7e7ccb1dc1870c0a89fd85a2bf84cdf2656` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-selected-let-is-structural.json` | `33ecce8966d8ef4260a29af4874940c9b5e02ed2fe464c0719d68fe4d2d046cc` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-a-visit-of-zero.json` | `a42c84e129ddf3b75033bff54329f6d7af9b6b5170313ac17007714ab8f2815a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-an-analysis-of-no-choice.json` | `b85059f771c09ecde698548b2dc3b4cd3054272afc43cc1a77b1b359662247e5` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-choice-of-another-count-in-a-literal.json` | `4a2908bd7dcfb0fa5f7382f611d16515678cd7c600a8b4b8e1e264c9adc71576` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-choice-outside-the-program-in-the-input.json` | `7c4cd3b5e2b17819ef55b86c509b5f755ff976610e806ffd7d5a5c4b0f0928f9` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-constructor-in-an-unselectable-rule.json` | `973e8cc85538da20a8fbe13f10c0e35517c61475bac6d89231e2b5f5d8881e56` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-constructor-number-out-of-range.json` | `b21ac15afb116ddecc4e143be93d2324b0f8c86746b5c9786ca60eb677557657` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-head-arity.json` | `8d62538997934321d67b5625ddd0c2a50c83c722a621afac107048ef28f88dd6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-no-grant-at-all.json` | `ea914b18279d39aa3caaa02ea684a140218bfe10523af0c7ee5dd51aa956e16b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-pattern-number-out-of-range.json` | `7e7c79b21f32cba85137cf2902facf8355b3027b34b15c1d923048af3b5bd81e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-position-in-declarations-written-as-an-object.json` | `db4e287674df9452a04dbd6386b34e6f4f81150082f77953a2e7468006f9e654` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-redeclared-choice-resolves-to-nothing.json` | `2fd4b54f12a569a82f801a45b28e4ecf116b279a4aa436b8bc2e1a55bb8f3846` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-repeated-branch-number-apart.json` | `d974328a89fa5fb0140b2fb180a8774ac7cc5836c79cce57d450be0324a19d69` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-repeated-pattern-variable.json` | `d5e3a990b5a2082b671389c00fe810e4aabf79f0517197de3eadc898c2d48822` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-selected-inner-entry-is-structural.json` | `6df6e74bb98433b1a2939c47e79e48f2b1f76e9e5e3e2b7af7847ee6dd0160c4` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-shared-operand-is-one-site.json` | `0fa952dcfbdbbf2c79705097ef437c4997e26a0638e731ef495d8e62eea5fa40` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-stored-count-smaller-than-declared.json` | `3184b2659bcae3ace53d456b2a40c6b9dccbec9eeee4c45f43a58d247db54a8e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-truth-declared-again.json` | `5acfd7fb3d5e9f4522909b66040f3db7b98a3a6f9eb4b37a848273fa875b7aea` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-uncovered-analysis.json` | `6e68fbdc9226e4cd0ef1f1bbae4972b7a964d7ad9879b8ab1d398d37bdc56175` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-undeclared-choice-in-a-pattern.json` | `02d3e318045d2f27014f4a1c920e94e63d8ac6860940e2980a3f85ed4459f9bf` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-unknown-site.json` | `75c509f10a8fddc23b51fee326883684d44318a9e4d16b0db76f1039c593e6bf` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/report-writes-names-literally.json` | `ddce553fe301a4365882a7b7e7db112e17088ec7340242ef4570250e335eb3e8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reserved-grounds-have-a-bound.json` | `b62c6457c0f26cb26c207a0373297408eb53eb81fdaaaf429b59fe7e1f2e07bb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reserved-grounds-of-100001.json` | `07f0a46ef97de883d0991efe3af9abe9b5e8c758586174b11cc8557cd6571032` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reserved-grounds-of-exactly-100000.json` | `0505e2436d820dec021f982eb352648bf3ee9a4c562e21dcd9fad3be2698ba09` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/reserved-labels-allow-no-shared-site.json` | `a18404b9ae1d225df9d9f7678ec1bead0f015eac473beca3144dfc585b35029a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/root-walk-has-a-bound.json` | `4e9bc38f4c913d418b55d723873ada9c4f74475598385ebe9bf97f238af28b8b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/root-walk-of-100001-entries.json` | `b99df1684433823c0a6d82efc89c9443b5314cdf003932c923890f8b46425378` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/root-walk-of-exactly-100000-entries.json` | `2a5197693cd2b27cd4404cd17c58f5ebbe827ae1953a3350f1392d6ce4f95043` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/rules-count-down-until-none-fits.json` | `f3f10a5749671c38dd4c1ea68d2948e8d56cd2d8084fadd3c1a3ea3b988ac613` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/screen-leaves-out-an-uncalled-definition.json` | `c535cb3a44d546a5ef8ea6d60ca057e3e8abd43bb11dd925e050d466bbae3068` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/selected-site-in-an-unselectable-rule.json` | `ea854fff91491293e00f77ebdca30c57ff47f58ac3054a4adec6ee7e3d01aa26` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/selected-site-name-in-two-definitions.json` | `4a0c432ee72c0a04d616ae4786c4bfe00e7e23c94e522d590f9cf72e57f3634e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/seven-grounds-in-heads.json` | `8524080223725868bfa8503e5294193b52da9a3d155cc8f50ef4558adca37195` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/site-key-has-no-dot.json` | `4dd1e659c3027631f7f850bb3130e15e01a7c65f4a3ebdca3f0a86659fbc16ba` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/site-key-is-not-empty.json` | `ba102d769036be513a248b1bd1a2d44e62120abcb69fd554f4031ffa1a968a00` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/six-fields-over-analyses-rules-and-compare.json` | `0a459923a6b1067dd5909aca4a3c2d21cde3f096cc57bf8fd06b6591c3fe8d99` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/start-label-with-an-at@sign.json` | `bf97c55ddb5a0c3ad52dcd04b35c7fa6b599bad8fad2c065defa208eabea0ea3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-after-commit-in-a-subject.json` | `42395d68cbc64611e15cdf2cd9cd288e62bb1e991e7283a95b7dd45d2354c75a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-a-quote-inside-two-operations.json` | `7317925ba2bcdf99baf8fa3613a1edb1053e9b51f75bdde26ad41b0184fcc68f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-an-add.json` | `d7c97d4b10e62925ff4bc6a480fde9296aace66f4cedb0109c3fc6c93680b7b2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-case.json` | `70d279d1fbc2a829caeb8282ba98cac4b3b31803fde14664bb0dc270c97d6c89` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-compare.json` | `7f782c8be828779a4f2311c28529a39eb1eb3eabc6ed68820d074b5686463754` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-entry.json` | `f76106efc11d3b03ad0407d6fbc16799d491fba86be9504342ca8b6086345b10` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-get.json` | `74a088a1a9e06c0593a1aec6496043dd9e84954ea645d91940c56f1409496ba7` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-length.json` | `ceb858d028f73639b295b7665c2629df78e018ba7164138a0410cf6a1cd7895d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-literal.json` | `a61fd99e8201bbeedfb192a60e84c3e17d3d3edddb3bedd0ea3f1a293dacb881` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-local.json` | `5ba7c55549b0ef18d01dfdd193d71f73dc3530e5ecff1e55342950aaee837adf` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-sub.json` | `f1841de6ee098f05cffafcd153a113653772c9810001b0a8e917236af86d3765` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-before-quote-at-the-second-visit.json` | `91fcd60bdc72038f1a3ffa2355e64f5fb4512a6b1ed3c5f985e08ee4750e1f1f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-an-add-with-its-exact-price.json` | `9901523b3e1fda48a5a5feb20dcddf952f867604c20724860e7251337a68f6af` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-call.json` | `14b89ca1d15c97eb05fd7a142c967a76f07455e490b7c105ab462ac4eee30255` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-case.json` | `408737bf9e901b7a5e0d9821086606f87bcb16628dda88a51b8d1d5d88c68fa9` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-compare.json` | `8098c10fea33c5c54f9565fb61af007605012bf383392109c027a2487050528d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-entry.json` | `d50baa98724c537e58d1f00d6e0decd15093e9a3f82044120b2d063f2b569d3a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-get.json` | `1f6157136397b56e3b9c92eafe5a719663e3c50fa065fad482141b944879ef6d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-length.json` | `bc577a0640332df3ba684087e63c454535e8e3834182e1ce59aad908e65eae68` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-literal.json` | `fde4a8c9a21a77232fbdb7f2c4ea55330d4f3727eb7b78c54daef0ca0c1812f2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-local.json` | `22b4b6950b9d19b461920ef5b0e53f17b7cff43b11d03d82bf1bd86b0fb6357d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-sub.json` | `596eaed511a097e6856d1fad47d6d077e9445f52ddccc88db8f36ac7bef17f69` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-commit-at-the-second-visit.json` | `deb4dcc03fffb8be7d0fd840b5d0149c3e779c99c4f444f0a66df2bee0a505b1` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-a-compare.json` | `88a10b96951fd734504909f1c277a4e62306dcf566c99aaa53dbb62eec9e7525` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-a-site-name-in-two-definitions.json` | `ca723e25edc3e70921e72beec7c13729b2b9c5874df7b7a04770f9d82ce13d0c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-an-add.json` | `7fbf5a6ac5251528da23487455faf7a60e779c58e60965c49dcd173b7681761f` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-case.json` | `a7a6a6f3c9aded7bcf219a39bc873fc70eb2b29fde7d074cd27d400ffb19b5fb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-get.json` | `9591c9954cae6b6966f16f69ce3c4f72f84532d7a12d006f7036f189a2dee9bd` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-length.json` | `cfb8514a792bb84f84697aacf4287a1a6c711af70e1fef99e9a0373459b25da7` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-literal.json` | `0a5758b32c6d570c7538248769cc53f6ff9c65f28eb5f02f35c57b4cb51c69b7` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-local.json` | `56eb32ab464546d057b62bea104272ba463ba42fa4fa34402426bf81a6168de1` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-sub.json` | `07565622f5f785d05898cd81e73060b13ffdec72c54c3063009530e7a62e70d0` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-the-entry.json` | `ac05bf8af0f087575ee5ca8e82745a7a3755c407580de60692529b7228849375` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-at-tuple.json` | `99a0a5e118906f0672c394e9aa99f17d611fa534fc3c8ec735af096b2a17bc6c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-hold-in-a-wrong-kind.json` | `4a817dcc3e3ca57fb26d8ca4a27ef0d1c9fd3dc20a14cf5991a3cacc3b45f12c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/stop-target-is-not-a-let.json` | `0fb80310d73f07487a8012cf49c891af52647f6a933063e7e7f8662533e82f22` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/sub-of-numbers-whose-low-parts-stand-the-other-way.json` | `58231b735a4881093c04bd8efc6fa5b10a6593854674762706c89a851e6f9105` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-context-has-no-other-member.json` | `f235af9cca4e5bd4b85404e62d93b1b9612da366b38d9975a5a3e325fa517d64` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-context-names-a-build.json` | `1bb6eeaad9339dac7caa50d41ee775cdddf7cfdfc755a319ed343cb772aa7789` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-descriptors-have-no-other-member.json` | `5e1f74e2976a96e1287dcea57ebd3bf5ce406f942409d28eebae33e8d499a400` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-else-does-not-see-the-arm-binding.json` | `6b815afc4ff38641efc95d734bef7015240d9764a065def7ad13198c2acd51e3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-entry-has-no-rules.json` | `896e6355055ed15d91a9f3d9b9dde50b946f931e48a3db4e4a3ceeead51e15b2` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-entry-has-one-parameter.json` | `2f0a7b33894ba27e5563bebcd04a3da0b95b7471a608c39cd148c74e6e6e82da` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-entry-is-a-definition.json` | `fc516f8b14728d7ae2d1792fb58d9df1086ee6221b80dd73acf5ab1a44547ec6` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-entry-is-written-second.json` | `5a2009d3a01a0f4f37db49d7053df87523444fe9177f8a201ad7ba41e9b57b92` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-example-of-the-page.json` | `605ae30576f1665d56022c10441972e17b8cd80afaf4452a66dee0d50491e3ce` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-export-is-b.json` | `7a7cb751bc0003e1599b45f9aeaadafc7c1a0efd4065fd667a521be7b8b83257` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-first-operand-of-add-is-an-analysis.json` | `4b1d39c606653e9d1196ccebd48e789cee98e56f44021dddb66779063b11cad9` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-grant-has-no-other-member.json` | `82eec5f3f682f9ec9c975fd91dc13528d24036c6cad4dc5042b87168a01d7ad0` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-index-of-get-is-no-analysis.json` | `a36dddc3b91151ded4402c2d956f3796fb55b720979a316888889c22a26aba9a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-origin-of-a-subject-that-is-a-bare-none.json` | `aa6815c35265f8f5818de49a14ec07fed99d52f895827b80653184706efc1d6e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-payment-of-a-bare-none-below-a-bare-none.json` | `fe75fd8b478cdfeafa92133176b3fd7491d0b7b6ed31d6d5983db87ca87a4249` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-pool-has-no-cycle.json` | `5643fb5c70ada103d3c4ddd13b3716accf5d8348d2ee5f3ca4e339b29ca317ae` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-reader-refuses-a-repeated-member.json` | `c937ebff0f3a7d8a1bf5450a46a3f9c51679525788626ebe49a720ed49d347ae` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-schedule-word-is-exact.json` | `424a1a827583cbf3f45c08f8635612eb2d4046e581bd0d32faffa8396099465a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-scope-is-serial-root.json` | `58d66aa7e6c1d959ebed18d86c678e922eb1f9bc9084c1353364489496997311` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-screen-ends-after-the-first-head-of-variables.json` | `59fe7c5dd7d7d59e5c1949af4aa45212af7d039570aca1f78522016d408ec265` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-screen-passes-a-head-that-is-partly-a-variable.json` | `da0d9858a5c7b19721c386637b5767a71742a6a07b01968dbd6467b271d06b25` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-second-operand-of-compare-is-an-analysis.json` | `8c778e78a579227a1578107d8d7da441b47f9d9d4019ffa3e77b063bd86e8075` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-second-operand-of-sub-is-an-analysis.json` | `2f5c3f9ae86069efc18f37960a27b3c803f5ec19f875821a48bef820a409c167` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/the-selection-names-a-definition-too.json` | `3738d9ade9301b38419c6b73105ccf0f2802e42ce346ce6c34395e6bcdbae054` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-are-no-result-maps.json` | `8e54e6f21bfc705a4baf4e0e32ba34d13812aa8ca3d3e13e414124043cd8c43a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-is-no-admission-mode.json` | `8cc852dd849ccf47fb6cac41b9e666c733dcece1dc48114dabac859bda561eb8` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-is-no-divmod.json` | `1be2b85d95cc9faa1f886c9669053fd839e5758ea27ba92aa7f0abaa885af128` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-is-no-fixture-key.json` | `eb544d112fedfa4b4a88b932d346bdff3217b6e6b5911cef291deb97b56f8fdb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-is-no-format.json` | `526d401b55d5a7171d7b4f899cf990d2c0a387d156f430bf3e4d5ee0910d6656` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-is-no-guard-mode.json` | `e49c72bf3a9d9e4b5e49eae77f5b14bf13f034290a17196e5b7fb531ec35655b` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-is-no-loop.json` | `132b0621414a333615f0fc4b282a9c48bde359a48c469596d5e1f942427d21e3` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-is-no-reading.json` | `fef632f5bfd5e87c742078d042ae58e4bc6c57f56b90f0d39d3436001c08ba45` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-is-no-rule-mode.json` | `89dd9b4c2abb044e0af52ee7228fdc36731861b4620dfb83663f00521a805576` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/there-is-no-statement.json` | `c5654245c52f806568a8295d628998559b9ff1fc8fb2aef5836436d1239b87bb` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/three-grounds-a-repeated-branch-of-no-choice.json` | `364ae5a69ae17b5115ecfe0cf882acdaba5102301963d34b84fb0a6b92684812` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/three-grounds-a-repeated-number-out-of-range.json` | `4887c1777a1ab7ef0295deb4c4ce50232a956954159121858ed685ef43e30330` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/tuple-of-get-is-an-analysis.json` | `e08858c2cd4c9add22e9c6bd7bf55e9ee793834d66365f7b02e75556fa0e974e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/two-fields-share-no-site.json` | `5ccf7c4e131f4e4226d3a0c1df0a0e6deeac7c85805210e761778f36eb1c862a` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/two-grounds-a-choice-declared-twice-and-a-stored-number-out-of-range.json` | `eb94a44673da0189375ba471777c2132bfe15e9a86a3e0ab191cd2b6908dbc30` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/two-grounds-a-number-out-of-range-covers-nothing.json` | `e781c855dc441207ca8a9e55967f9e391edb307fcb662dbbb36a99267541f38d` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/two-grounds-a-repeated-branch-covers-nothing-more.json` | `b1a535cb5f742f53aa5acd717e401927e53ceecb8074b28261ffb9db547e9cfc` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/two-grounds-an-analysis-in-a-rule-body.json` | `0d3cf3e6817ed6d3a2aa7ce7f9c1a0b4d5bb724f7e09b8089c821c4e3fe30445` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/two-grounds-an-empty-rule-list-without-its-row.json` | `49c11e7c4b6fdd2610421731278669bcfc4fa4b80da2cf5f18b5ad77e6dc4c94` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/two-grounds-below-a-number-out-of-range.json` | `7a5c9cb210dc321368b4d091822dce0507955ddc148f1a81b660d7541dc7d4ca` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/two-grounds-two-analyses-in-one-definition.json` | `d945c4cb7f3b2fcc77ec9ce60e478066b5f9910fa06bad9ade22a99436bf27f4` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/two-spellings-of-one-letter-are-two-names.json` | `4ace5a7a8650bfe07c49d2b13a535536997468b5f3b9db7310ef5dd585b97901` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/white-space-after-the-document.json` | `2081a607a918be2a9a59bb85f8ce0323115ab05c8503c47bd5d13730288af077` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/wide-numbers-through-branches-and-calls-1.json` | `11f21ab55bf138440bf0e13d38cdd8b9e2ca54600af02a7dde1e348b5efdd839` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/wide-numbers-through-branches-and-calls-2.json` | `f0d5ef8adf5d85ba9c817064a390875fa46c17f8c4ffa5ec24c1089b29b03f5c` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/wide-numbers-through-branches-and-calls-3.json` | `f57b589c06c7fc8c8b1fef2a6f3cc35eb58c3d36b4b785e4efbf33a8d29da3b9` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/wide-numbers.json` | `2cb4694441e4e5e6aa9ceaca3adffafa0905dfdf0bdf57b940683869ef2dd691` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/wrong-kinds-in-compare.json` | `9ce656e6588fc71e06c3c5766d4470a7490a88d982db4d46e601441b6c99d277` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/wrong-kinds-in-get.json` | `965c52e9355da733665468f77168bfa00e892b9c742213f716fdac167ee387aa` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/documents/wrong-kinds-in-sub.json` | `e9c8fa5ada5086edaa35a979f30f16a4d907243aa00a78d02feaa97fc7e57946` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/expected.jsonl` | `84bcb58b9ac7078dc95243140beedb3aefe296fd04bc25f79d3e87ed981b9655` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/linux/io.h` | `3727bc6bd846b5aa04cff6b96bd265f6666fb8d9884e8841d5b2fc77a8bb8572` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/linux/windows.h` | `b0e288c0f28a6f3b70dfbefe73636a1066800088595e6914783be437062d82d4` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/open.json` | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/records.jsonl.gz` | `f60742efa30347736df4aa70e7cfa41dca0fd3311917302da7627d7a0cf25f14` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/run.py` | `dd8215b46fc66e2491468584ebca4f1b328b8178e80e81e421ec407ac44046ec` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/seal.py` | `ecb3dd98557b65c8477f3321e66435dfa79d8bd2b5379c498a231d6d3190799e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/sentences.jsonl` | `e5e061d4f90ebb6d94b8ba535c1ee228b9dd7f387a7f2efae10712bd48e0133e` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/sentences.py` | `b2165fd71622e356a6d5319dfb259f7dce5f19e516572daa0cede41c4dd597f4` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/set.json` | `ac52687f0596ff4e346a888ec97de81432be35d89b38496a5ad7ef25090803ee` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0498-WHERE-TWO-RECORDS-PART-MENDED/OUTPUT_BINDINGS.json` | `152b80c9aa9332c620d4214c526b80ddcae84be6f7f8bf270f65947301cdcb29` | your tool, its table and its test; your branch `dot/0498-where-two-records-part-mended` at `d3fcf30b85a59295a5e30eb959f5b5e752401802` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Take the changes in, each checked by you: where one is wrong or incomplete, say so and do better.
2. A line that matches the next one of the other side is a hint and no more: when both lines can be read, show the first member that differs as well.
3. A known place is never lost: if a limit (depth, length of a number, size of a line) stops the reading, the line and the byte are still said, and the limit is called by its name. Lines are read with a bound that is stated.
4. The amounts: what was asked for, what was paid, what is missing are three things; name which one is shown. If the headers contradict each other: "the headers on this side don't agree", and no sum.
5. The test fails with an exit code when one case fails. In it: the 48 pairs, and these: empty against {}, a record without its measured size, numbers of 1,001 digits, a get with an impossible contribution, a refused tuple without its contribution, 1 against "1", 2,000 nested brackets, a key twice, a changed line followed by the old one, a changed digest of the start.
6. As a folder for the repository: contrib/record-diff with the program, the table, the help page as README.md and the test; and a patch that adds the folder and names it in README.md, in the sentence that names contrib (the folder contrib has no README of its own).
7. A stranger's hour: somebody who has seen none of this gets the folder and three pairs of real records, and writes down every sentence that misled.

**Give.** Branch `dot/0503-where-two-records-part-last-round` from the base, holding only `dot-deliveries/2026-12-23-DOT-0503-WHERE-TWO-RECORDS-PART-LAST-ROUND/`: REPORT.md with the verdict and its limits first, the folder, the patch, the test, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads only the output of 20 runs and marks each sentence that claims more than two files can show.
