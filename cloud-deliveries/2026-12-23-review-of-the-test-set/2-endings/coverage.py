# coverage.py SET : joins my list with the set's documents. The pairs were decided by reading the document and the stored answer. Writes coverage.jsonl
import json,sys,os,collections
m='''doc.missing.context.build the-context-names-a-build
doc.missing.top.builtin_pool builtin-pool-is-required
doc.removed.admission_mode there-is-no-admission-mode
doc.removed.fixture_key there-is-no-fixture-key
doc.extra.top no-unknown-member-at-the-top
doc.extra.program no-other-member-in-the-program
doc.extra.definition-plain no-other-member-in-the-definition
doc.form.root-and-rules a-definition-has-no-root-beside-rules
doc.offered.two only-one-handle-is-offered
doc.admissions.dangling-unoffered an-unoffered-handle-maps-into-the-pool-too
doc.builtin.unresolved every-builtin-pool-label-resolves
doc.pool.natural.width-long binary-has-w-digits
doc.pool.natural.high-zero binary-two-digits-high-digit-is-one
doc.pool.repeat.binary pool-numeral-and-binary-are-one-content
doc.pool.repeat.tuple equal-tuples-in-the-pool-are-refused
doc.choice-name.right.pair choice-name-has-no-closing-bracket
doc.name.site.entry no-site-is-called-entry
doc.name.site.empty site-key-is-not-empty
doc.name.parameter.entry parameter-is-not-entry
doc.name.parameter.repeat.ruled parameters-are-distinct-with-rules
doc.name.variable.dot a-pattern-variable-has-no-dot
doc.site.child-missing.tuple child-names-a-site
doc.site.disconnected no-site-stands-apart
doc.site.shared.get reserved-labels-allow-no-shared-site
doc.scope.rule.parameter a-rule-body-does-not-see-the-parameters
doc.scope.branch.else the-else-does-not-see-the-arm-binding
doc.scope.ambiguous a-local-fits-one-binder-only
doc.call.nullary no-call-without-arguments-where-no-run-comes
doc.call.many a-call-has-no-argument-too-many
doc.form.site.divmod there-is-no-divmod
doc.form.pattern.two-children a-pattern-has-at-most-one-child
doc.selection.four a-selection-has-no-fourth-part
doc.schedule.phase a-stop-phase-is-one-of-three
doc.schedule.visit-zero a-stop-visit-is-positive
doc.schedule.entry-of-other a-stop-target-is-found-in-its-own-definition
doc.schedule.let stop-target-is-not-a-let
doc.value.schedule the-schedule-word-is-exact
doc.reader.escape reader-no-escapes
doc.reader.utf8-surrogate reader-no-surrogate
doc.reader.depth reader-65-open-containers
doc.reader.repeat.top the-reader-refuses-a-repeated-member
bounds.shared-visits root-walk-has-a-bound
bounds.shared-visits-below root-walk-of-exactly-100000-entries
return.natural wide-numbers
return.tuple prices-of-compare
return.case a-case-over-the-empty-tuple-of-the-document
return.bare-none analysis-of-an-empty-choice-is-covered
cut.work.call.ordinary.plain a-self-call-as-the-result-until-the-work-ends
cut.work.call.ordinary.ruled a-refused-call-with-rules-tries-none
cut.work.add.natural cuts-close-open-subjects-inside-out
cut.work.sub.natural cut-of-work-in-sub-much-wider
cut.both.sub.natural cut-of-work-in-sub-smaller
cut.both.tuple.form cut-of-work-and-construction-names-work
cut.both.compare.same-width cut-of-work-and-construction-in-compare-names-work
cut.construction.add.natural cut-of-construction-after-sizing
cut.construction.case.form cut-of-construction-in-a-case
stop.before-quote.add.natural stop-before-quote-at-an-add
stop.before-quote.tuple.form stop-before-quote-at-the-second-visit
stop.before-quote.call.ordinary.ruled a-stop-before-quote-precedes-refusal-and-closes-subjects
stop.before-quote.of-refused a-stop-before-quote-precedes-refusal-and-closes-subjects
stop.open-subjects a-stop-before-quote-precedes-refusal-and-closes-subjects
stop.hold.top.entry stop-hold-at-the-entry
stop.hold.call.ordinary.ruled stop-hold-at-a-site-name-in-two-definitions
stop.hold.compare.different-width stop-hold-at-a-compare
stop.hold.add.natural stop-hold-at-an-add
stop.commit.add.natural stop-commit-at-an-add-with-its-exact-price
stop.commit.tuple.form stop-commit-at-the-second-visit
failure.non-case a-failure-names-one-value-twice
failure.different-tag rules-count-down-until-none-fits
failure.non-empty-payload a-head-without-child-asks-for-the-empty-tuple
failure.through.add a-failure-ends-everything-without-a-cut
failure.through.tuple a-failure-ends-everything-without-a-cut
failure.through.subject a-failure-ends-everything-without-a-cut
preentry.missing-required-grant.both report-no-grant-at-all
preentry.visit-zero report-a-visit-of-zero
preentry.unknown-occurrence.site report-unknown-site
preentry.structural-selection.entry-plain report-selected-inner-entry-is-structural
preentry.unadmitted-handle grounds-come-before-the-screen
preentry.built-in-choice-redeclared.order report-redeclared-choice-resolves-to-nothing
preentry.built-in-choice-redeclared.object report-position-in-declarations-written-as-an-object
preentry.choice-descriptor-outside-program.missing.input.deep report-choice-outside-the-program-in-the-input
preentry.choice-descriptor-outside-program.count.input report-stored-count-smaller-than-declared
preentry.choice-descriptor-outside-program.count.literal report-choice-of-another-count-in-a-literal
preentry.undeclared-choice report-writes-names-literally
preentry.case-number-out-of-range report-constructor-number-out-of-range
preentry.duplicate-branch-number report-repeated-branch-number-apart
preentry.incomplete-case-coverage report-uncovered-analysis
preentry.rule-head-arity.many report-head-arity
preentry.duplicate-pattern-variable report-repeated-pattern-variable
preentry.undeclared-pattern-choice.deep report-undeclared-choice-in-a-pattern
preentry.pattern-alternative-out-of-range report-pattern-number-out-of-range
preentry.missing-operation-row.analysis report-a-missing-analysis-row
several.two-kinds four-grounds-of-three-kinds
several.same-kind two-grounds-two-analyses-in-one-definition
several.option-twice five-grounds-in-declarations
several.visit-zero-and-unknown ordinary-ignores-what-linked-exact-counts-twice
several.paths four-grounds-below-a-reserved-root
several.builtin-twice a-reserved-label-twice-is-two-roots
several.descriptor-and-range four-grounds-below-a-reserved-root
live-analysis.add.2.let operand-of-add-ends-in-an-analysis-through-lets
live-analysis.sub.1 operand-of-sub-is-an-analysis
live-analysis.compare.1 operand-of-compare-is-an-analysis
live-analysis.get.1 tuple-of-get-is-an-analysis
live-analysis.get.2 the-index-of-get-is-no-analysis
live-analysis.length.1 operand-in-a-called-definition-is-an-analysis
live-analysis.rule-body operand-in-the-first-rule-of-variables-is-an-analysis
live-analysis.dead-rule the-screen-ends-after-the-first-head-of-variables
live-analysis.unreached-definition screen-leaves-out-an-uncalled-definition
accept.prim-shared one-site-at-both-places-of-a-prim
accept.nullary-unused an-uncalled-definition-may-have-no-parameter
accept.empty-labels a-choice-name-may-be-empty
order.ground-before-live grounds-come-before-the-screen'''
T=collections.defaultdict(list)
for l in m.split('\n'):
    a,b=l.rsplit(' ',1)
    for x in a.split('|'): T[x].append(b)
E={r['name'] for r in map(json.loads,open(sys.argv[1]+'/expected.jsonl'))}
R=[json.loads(l) for l in open('reasons.jsonl')]; ids={r['id'] for r in R}
assert set(T)<=ids,set(T)-ids; assert all(b in E for v in T.values() for b in v),[b for v in T.values() for b in v if b not in E]
new={r['name'] for r in map(json.loads,open('proposed.jsonl'))}
c=collections.Counter(); n=collections.Counter()
with open('coverage.jsonl','w') as f:
    for r in R:
        n[r['group']]+=1; c[r['group']]+=r['id'] in T
        f.write(json.dumps(dict(id=r['id'],group=r['group'],tests=T.get(r['id'],[])))+'\n')
for g in n: print(g,c[g],'of',n[g])
