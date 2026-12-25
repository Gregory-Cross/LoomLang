from pathlib import Path
p=Path('q0714')
# Source passages verbatim as complete lines; grouped where sentences share a verdict. M=misleading, T=true at stated scope, F=false as unconditional.
rows=[
('README.md','3','M','State and records; “unfinished” suggests future feature delivery; RECORD 18,67–80 limits record checking. Card Why and 0711 final paragraph limit discovery.'),
('README.md','5','M','SHEET 19–46 prices a call; ENDINGS 16,34 distinguishes external interruption. Not a termination theorem for arbitrary Loom design (DESIGN §1.41). Fixed prices are semantic; RECORD 43–55 physical resources not covered.'),
('README.md','7','T/M','Research/not daily tool and absence of qualification retained; DESIGN §14 and COMPILE 3. Edition claim matches EDITION-4 5. Last sentence implies future maintenance; patch.'),
('README.md','11','T/M','RUN 7–17,48–56 reports browser/Linux; EDITION-4 5 shared prices, not universal record identity. Most examples shared retained as stated; no new browser run.'),
('README.md','13,21','T','RECORD 65 and SHEET 19–46: 33+3=36 work, 3 construction; stop distinct from crash ENDINGS 20–34.'),
('README.md','23','T/M','RECORD 43–55 Alive count draft and not bounded; reference records priced steps, not necessarily Alive itself.'),
('README.md','25','M','RUN 68–74 says original program tested, not proved; independence from finder is conditional on correct checker, faithfully supplied instance and correct evaluator (examples 39).'),
('README.md','27,33–39','T','YOUR-OWN 56–76, RUN, WRITE, PATTERNS, LONG-LOOPS, RECORD, MESSAGES, ENDINGS, SHEET, examples 14–47 supply the described instructions.'),
('README.md','40–41','T/M','MODEL 7 cautions model error; PROVE 135–138 restricts theorem to modeled runs. No promise of all-input execution qualification.'),
('README.md','45,47','T (reported)','Author provenance and reuse intentions not experimentally checkable from bound sources; retained. Related tools linked but not in supplied input.'),
('README.md','53','T (reported)','0302 REPORT §2 finite Linux suite; RUN 48–56 test comparison; no current source/build or independent playground evidence.'),
('README.md','54','T/M','COMPILE 3,11,28 corroborates vector 699/66/3/127 and Linux conditional comparison; older 0302 §3 G28 smoke. Exact prime timing is a reported trial, not independently re-run, and small-number speed must not imply general speed.'),
('README.md','55–60','T/M','RUN 17 second evaluator learning; WRITE 5 JSON; PROVED 83–89 model and code caveat; DESIGN §14 two theorem goals. PARTIAL not acceptance. “yet” is unnecessary.'),
('README.md','64–66','M','DESIGN introduction 9, lines 35–37 marks optimization and facets as design, not implementation. Card Why says project being finished; 0711 explicitly no mathematics-only job shown. Replace future tense with historical design.'),
('README.md','68–72','T (reported)','Retain links/document labels, not a continuation commitment; not all targets supplied.'),
('examples/README.md','3,5','M','Universal “any computer algebra system” not supported. 0705 standalone Lean actually did six refutations, four completed comparisons; 0711 explicitly no requiring task found; RECORD 67–80 partial check only.'),
('examples/README.md','14–18','T/M','01 answers.json records result5 W32 C3, stop W3 C0. Construction counts cells not merely one per value (SHEET price table). Matching is comparison not proof.'),
('examples/README.md','20–33','T/M','Corresponding shelf README/answers support bounded tasks; questions identify mathematical tasks, not universal solvability or search. Retain with next certificate scope paragraphs.'),
('examples/README.md','37–41','T','Program pages 08–13 state certificate checker, examples 39 names input/evaluator premises and 11 exception. PROVED 80–87 repeats proof boundary.'),
('examples/README.md','43','M','EDITION-4 110–112 qualifies 16–19; 23 README, 0705 show soundness scope. Avoid one blanket theorem claim; defer to each actual statement.'),
('examples/README.md','45,47','T (reported)','09/13 README allowance sections; false evidence and caps retained.'),
('examples/README.md','51,59,61,67,69','T (reported)','YOUR-OWN tutorial and source run.py support instructions and explicit capture limits; 0705 two incomplete refutation arms corroborate no answer.'),
('examples/README.md','73','M','PROVED 80–87 enumerates remaining assumptions; provenance reported, not independently verified; change trust wording.'),
('docs/start/CHECK-A-RECORD.md','3,5,7,9,11,15,27,29,31,33','T','RECORD 18,67–80 sums only; RUN-SHEET 41,45 differentiates same bytes from correctness; manual E3 guide does not assert a complete implemented checker.'),
('docs/start/COMPILE.md','3,11,13,16–24,28','T/M','README 54 same finite counts; 0302 §3 compiled one E3 G28 exact Linux record. 28 reports particular long trial not universal speed; patch to historical.'),
('docs/start/EDITION-4.md','1,5,7,9,11,13','T/M','SHEET 19–66 shared tariffs. Product claim is rule-derived within explicitly stated digit and single-natural conditions, not general compiler or clock speed. 39–45 proof argument, 99–105 rival/tradeoff. “Every program” can imply all input/record compatibility; restrict.'),
('docs/start/EDITION-4.md','39–45,47,73,99–105,110–112','T (reported)','Explicit lower-bound assumptions and rival encoding, measured modular/sorting comparisons, no proof of general work advantage. E4 shelf page not supplied for proof rerun.'),
('docs/start/ENDINGS.md','5,16,20,30,34,64','T','SHEET 98–104 defines proper endings; 0705 capture stopped externally; no answer not refutation.'),
('docs/start/FRACTIONS.md','5,18,61,66–67,72,74','T (reported)','fractions.json contains definitions and fractions_check.py comparator; proof claim explicitly unchanged nineteen definitions and valid fractions; invalid denominator warning preserved.'),
('docs/start/LONG-LOOPS.md','63,83–84,92,101,103,115,127','T/M','SHEET 19–46 charges calls; ENDINGS 34 distinguishes host stop; loops fixture reports record lengths and rule guidance. 115 timing machine-dependent but beside specific example, retained.'),
('docs/start/MESSAGES.md','5,13,15','T','ENDINGS 16,34 distinguishes logical stop and external cutoff; page scopes Linux messages and does not claim safety.'),
('docs/start/MODEL.md','3,5,7,92','T','WRITE patterns describe forms; “A model can get this wrong” protects against certainty.'),
('docs/start/NEGATIVE.md','47,56,62,64','T (reported)','signed.json definitions, signed_check.py checks; stated proof subject to unchanged definitions and pool; canonical zero warning.'),
('docs/start/PATTERNS.md','5,84,131,141,166','T (reported)','Pattern 10 versus 8 finite example at 51 vs 269 work, not general performance. Source fixtures supplied.'),
('docs/start/PROVE.md','3,36,78,96,107,119–138,159,192,194','T/M','AgainProof.lean establishes explicit Alike witness; not all changes preserve semantics or admission. 135–138 scopes theorem; no machine code proof. Timing reported, not repeated.'),
('docs/start/PROVED.md','5,9,11,41,57,59,76,78,82–89,93','T (reported)','Statement concerns modeled values; caveats 80–87 distinguish proof, encoding comparison, evaluator and reality. Retain actual proof claim, not unqualified runtime correctness.'),
('docs/start/RECORD.md','5,18,43,53,55,65,69–80','T/F/M','Especially false unconditional “That shows that nobody changed the record” since replay byte agreement is not provenance (own bullet says somebody could write record by hand; RUN-SHEET 45). Change. Alive draft and no edition limit retained.'),
('docs/start/RUN-SHEET.md','5,19,21,30,36–47','T/F/M','21 temporal “none...was changed since” proves only final fingerprint equality, not history; 45 already explicitly denies provenance. Scope tool and remove future implication.'),
('docs/start/RUN.md','5,10,13,17,28,48,54,56,58,68,70,72,74','T/M','0302 §2 real Linux tests at older pin 904 runs, page reports current936 not rerun. Browser “one minute” and suite timing variable; proof checking independent of finder not of evaluator. 72 explicit tested/not proved.'),
('docs/start/SHEET.md','3,5,19–46,48–66,98–104','T','Frozen editions, exact rule tariff distinction, proper stop not runtime guarantee.'),
('docs/start/WRITE.md','5,49,110,121,123,127','T/M','JSON and E4 operations, no separate textual parser; remove “yet”. PROVE 135–138 conditional returned result (already expressed in 127).'),
('docs/start/YOUR-OWN.md','3,5,50,70–72,78,85,89','T','Explicit typed file meaning and correctness assumptions, no search, finite limit; last defines desired checker behavior, not a promise of another shipped checker.'),
]
o=['# Sentence ledger','', 'SOURCE: exact numbered passages from base. INFERENCE: T = true at explicitly stated level of claim (including reported tests), M = true core but potentially misleading, F = false if read literally. Mixed rows are annotated; prose quoted in full where it shares context. “Reported” is a source assertion, not an independent rerun. Pure syntax examples and neutral navigational instructions are omitted unless they express a capability, advantage, correctness/safety or future promise.','']
for f,ls,v,e in rows:
 a=(p/'inputs'/f).read_text().splitlines()
 o.append(f'## {f}:{ls} — {v}')
 for x in ls.split(','):
  r=x.replace('–','-').split('-'); lo=int(r[0]); hi=int(r[-1])
  for n in range(lo,hi+1):
   if n<=len(a) and a[n-1].strip(): o.append(f'> L{n}: {a[n-1]}')
 o.extend(['',f'INFERENCE: {e}',''])
(p/'delivery/SENTENCE-LEDGER.md').write_text('\n'.join(o)+'\n')
