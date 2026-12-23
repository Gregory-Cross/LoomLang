"""python3 -B make_corrections.py SET : corrections.jsonl (rows that replace the row of the same section and words) and new-sentences.jsonl (PROPOSED words for the page's last change).
Every test named here either stands in the old row or noticed a fault in results.jsonl, more-results.jsonl or new-results.txt."""
import json,sys
from pathlib import Path
SET=Path(sys.argv[1]); rows=[json.loads(l) for l in open(SET/"sentences.jsonl",encoding="utf-8")]; here=Path(__file__).resolve().parent
new=sorted(p.stem for p in (here/"new-documents").glob("*.json")); known={p.stem for p in (SET/"documents").iterdir()}|set(new)
stops=[n for n in new if n.startswith("stop-")]; K=("canonical-is-K0","hash-is-H0"); out={}
def row(start,section=None):
    m=[r for r in rows if r["words"].startswith(start) and section in (None,r["section"])]; assert len(m)==1,(len(m),start); return m[0]
def put(start,tests=None,why=None,more=0,section=None):
    r=row(start,section); q=dict(section=r["section"],words=r["words"])
    if tests is None: q["why"]=why
    else:
        q["tests"]=list(dict.fromkeys(tests)); assert set(tests)<=known,set(tests)-known
        if more: q["and_more"]=more
    out[r["section"],r["words"]]=q
def add(start,tests,drop=(),front=True):
    r=row(start); t=[x for x in r["tests"] if x not in drop and x not in tests]; put(start,[*tests,*t],more=r.get("and_more",0))
# the two documents that the decided rule refuses print no record
for r in rows:
    if set(K)&set(r.get("tests",[])): add(r["words"],[],K)
put("K0 and H0 are labels.",K)
# overturned by the decision on names: the documents named assert the opposite
for s in ("With no such seed the first computed zero","One counter from 1 advances","Keep exact natural digits, ordered child names","A hit keeps the name"): put(s,why="PAST")
put("Fresh backing on formation hits too.",why="PAST"); put("ZeroSeed and ZeroNew separate",why="PAST")
# the sample
put("Bind all three hooks for each priced event.",["stop-hold-at-the-entry","stop-hold-at-an-add","stop-hold-at-a-compare","stop-hold-at-a-site-name-in-two-definitions","stop-before-quote-at-an-add","stop-before-quote-at-the-second-visit","a-stop-before-quote-precedes-refusal-and-closes-subjects","stop-commit-at-an-add-with-its-exact-price","stop-commit-at-the-second-visit",*stops])
r=row("For E3 events written by"); put(r["words"],["cut-of-work-and-construction-names-work","prices-of-length","wrong-kinds-in-compare",*[t for t in r["tests"] if t not in K][:3]],more=74)
add("Use ordered declaration pairs for repeats.",["report-a-choice-declared-twice"])
put("A let writes `let-extension` under both names.",["a3a-runs-its-twelve-forms","a-loop-that-ends","one-site-at-both-places-of-a-prim","six-fields-over-analyses-rules-and-compare"])
add("Validate document first, including syntax",["a-wrong-arity-precedes-a-missing-grant","an-unbound-local-precedes-a-missing-grant","a-literal-outside-the-pool-precedes-a-missing-grant"])
add("Resolve every head, body and constructor",["a-dead-rule-body-reads-an-unbound-local"])
add("Only the top entry is priced as entry.",["the-entry-is-written-second"])
put("Count declaration_position, branch position",["report-position-in-declarations-written-as-an-object","report-repeated-branch-number-apart","report-undeclared-choice-in-a-pattern","report-repeated-pattern-variable","report-head-arity","report-pattern-number-out-of-range","report-redeclared-choice-resolves-to-nothing"])
add("Each takes the reference, the contribution",["get-inside-and-outside","a-none-from-a-bare-none-names-its-own-analysis","six-fields-over-analyses-rules-and-compare"],("operand-call-of-an-analysis-is-no-analysis",))
put("Preserve cut axis, interruption cause",[*row("Preserve cut axis, interruption cause")["tests"],"stop-before-quote-at-an-add","a-failure-names-one-value-twice","names-of-formed-values-in-analysis-and-rules","rules-count-down-until-none-fits"])
r=row("Activations are numbered from 1"); put(r["words"],["stop-before-quote-at-the-second-visit","rules-count-down-until-none-fits","a-head-without-child-asks-for-the-empty-tuple",*[t for t in r["tests"] if t not in K][:3]],more=74)
put("| compare.wrong-kind |",["wrong-kinds-in-compare"])
put("Keep the applicable pending stacks.",["stop-before-quote-at-an-add","stop-before-quote-at-literal","stop-before-quote-at-local"])
put("| admission | case-number-out-of-range |",["report-constructor-in-an-unselectable-rule","report-constructor-number-out-of-range","report-shared-operand-is-one-site"])
add("**a3b-pair** adds analysis",["report-an-empty-rule-list","two-grounds-an-analysis-in-a-rule-body"])
add("No Stage or Commit is published.",["stop-hold-at-a-compare","stop-hold-at-an-add"])
# sentences that a document can test after all
seen={}
for f in ("results.jsonl","more-results.jsonl"):
    for l in open(here/f):
        q=json.loads(l); seen[q["id"]]=q
full=json.load(open(here/"more-noticed.json"))
def testable(start,fault):
    t=full[fault]; put(start,t[:6],more=max(0,len(t)-6))
testable("Binary Add, Sub and Compare wait","T01"); testable("Close the child frame when both return.","T02"); testable("Never reconstruct absent reads.","T03")
testable("Under a descriptor specifying [case contribution one]","T05"); testable("PROPOSED · A jump leaves no mark","T07"); testable("What is not named here keeps","T19")
testable("Bind the symbolic max(0","T09"); testable("Intervals are inclusive.","T10"); testable("Keep inverse names for evidence.","T14"); testable("Keep it through projection.","T15"); testable("Preflight grouped retains and install","T17")
put("Stage all arguments, release nested binders",["a-jump-that-swaps-its-arguments"])
put("A compiled program has one (contract 114).",["calls-that-wait-for-each-other-until-the-work-ends"])
(here/"corrections.jsonl").write_text("".join(json.dumps(q,ensure_ascii=False)+"\n" for q in out.values()),encoding="utf-8")
N=[("E3-a","K0 and H0 are the only labels, and a document with another one is refused.",list(K)),
 ("E3-c","The k-th value that a run forms takes [\"formed\",k], also when it equals a value of the document, zero, none, the empty tuple or an earlier formed value.",["a-formed-case-shares-no-name","names-of-formed-values-in-analysis-and-rules","stop-commit-at-an-add-with-its-exact-price","names-of-a-length-the-document-has","a-head-without-child-takes-a-formed-empty-tuple","prices-of-compare","rules-count-down-until-none-fits","wide-numbers-through-branches-and-calls-3"]),
 ("E3-c","k counts from 1 in the order of the Commits.",["names-of-formed-values-in-analysis-and-rules","prices-of-compare"]),
 ("E3-e","No record has a member `interned`.",["a3a-runs-its-twelve-forms","prices-of-compare"])]
(here/"new-sentences.jsonl").write_text("".join(json.dumps(dict(section=s,words=w,tests=t),ensure_ascii=False)+"\n" for s,w,t in N),encoding="utf-8")
print(len(out),"rows,",len(N),"new")
