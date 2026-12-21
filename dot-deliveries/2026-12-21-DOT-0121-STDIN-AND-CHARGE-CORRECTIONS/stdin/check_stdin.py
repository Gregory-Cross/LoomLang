#!/usr/bin/env python3
"""Finite comparer and writer-annotation controls; no native launcher execution."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
import argparse
import json
from pathlib import Path
import resource

WIRE = b"dot stdin\n"
SUBJECT = sha256(b"synthetic subject identity").hexdigest()
OUT = b"abstract matching output\n"
CHALLENGE = "0123456789abcdef" * 2
STOPPED = ("INCOMPLETE", "CAPPED", "MISMATCH")
ABSENT = "ABSENT"
MAX64 = (1 << 64) - 1
COUNTERS = ("owners_acquired", "owners_released", "held_before_close", "held_by_walk",
            "pool_acquired", "pool_released", "backstop_releases", "pool_released_at_close",
            "final_acquired", "final_released", "blocks_allocated", "blocks_freed", "stdout_bytes")
ENDS = ("edition", "challenge", "phase", "subject", "observer", "status", "evidence",
        "records_published", "stdout_transport")
BINDING = {"bytes": len(WIRE), "sha256": sha256(WIRE).hexdigest()}
BINDINGS = {
    "exact": BINDING,
    "short-count-only": {**BINDING, "bytes": len(WIRE) - 1},
    "wrong-digest-only": {**BINDING, "sha256": sha256(WIRE[:-1]).hexdigest()},
}
assert BINDINGS["wrong-digest-only"]["sha256"] != BINDING["sha256"]
PRIOR_SHA = "32f421bf94624a9c4de201918b0110ad96e3e7b14dafefebc8f87823e6e5791c"
BYTE_CAP = 262144
MEM = 1 << 30
FALSE_MARKER_ROWS = (12, 15, 18, 24, 27, 30, 36, 39, 42)
# Frozen in PREDICTIONS.md, independently of the writer annotation implementation.
PREDICTED_COMPLETION_GUARDS = (
    ("join-stdin", "join-stdin", "join-stdin"),
    ("join-stdin", "join-stdin", "join-stdin"),
    ("exact-stdin-EOF", "exact-stdin-count", "exact-stdin-EOF"),
    (None, "exact-stdin-count", "transferred-input-digest"),
)

# SOURCE references on the pinned public files, not predicates imported from them.
SITE = {
    "attested-clean": ["a1_compare.py:441-443,488-507,515-528,236-260"],
    "offer-final": ["a1_compare.py:443"],
    "offer-EOF": ["a1_compare.py:443"],
    "offer-count": ["a1_compare.py:443,8-9"],
    "offer-digest": ["a1_compare.py:443,8-9"],
    "offer-no-send": ["a1_compare.py:441-443"],
    "offer-final-missing": ["a1_compare.py:443"],
    "offered-wire": ["a1_compare.py:442-443,8-9"],
    "stopped-clean": ["a1_compare.py:464-465,252-260,382-385"],
    "stopped-count": ["a1_compare.py:464,8-9,243-253,382-385"],
    "stopped-digest": ["a1_compare.py:464,8-9,243-253,382-385"],
    "stopped-no-send": ["a1_compare.py:441,464,243-253,382-385"],
    "stopped-process": ["a1_compare.py:465,243-253,382-385"],
    "live-framing": ["a1_compare.py:450-461,506-528,243-253,382-385"],
    "launcher-failure": ["a1_compare.py:379"],
    "before-clean": ["a1_compare.py:209-222,449,456-458,464-467,292-297,243-260,382-385"],
    "unavailable-child": ["a1_compare.py:390-395"],
    "unavailable-plan": ["a1_compare.py:413-424"],
    "capture-stream-final": ["a1_compare.py:361-373"],
}
EXPRESSIONS = {
    "attested-clean": "sent final and EOF and bound(wire,sent); then normal ending and finish",
    "offer-final": "sent['final'] is false; subsequent sent conditions skipped",
    "offer-EOF": "sent['EOF'] is false after true final",
    "offer-count": "len(wire)==sent['bytes'] is false; digest not consulted by bound",
    "offer-digest": "digest(wire)==sent['sha256'] is false after count equality",
    "offer-no-send": "sent = r.get(...) returns None; sent['final'] raises TypeError",
    "offer-final-missing": "sent['final'] raises KeyError on missing member",
    "offered-wire": "all(bound(wire,t) for t in advertised bindings) is false, before send branch",
    "stopped-clean": "stopped decoded valid_live plus exact send binding and same process chain; finish cleans; withheld",
    "stopped-count": "stopped decoded bound(wire,sent) fails at count (no read of final or EOF)",
    "stopped-digest": "stopped decoded bound(wire,sent) fails at digest (no read of final or EOF)",
    "stopped-no-send": "stopped decoded 'before or sent and bound(...)' is false, not a subscript",
    "stopped-process": "stopped spawn/completed/loaded equality is false after exact send",
    "live-framing": "live.endswith(b'\\n') is false; valid_live false independently of send",
    "launcher-failure": "require(stopped status recognized and r.get('failures')) fails",
    "before-clean": "before_decode is true; bypass send binding, still require live and process, then finish before and withhold",
    "unavailable-child": "not capture.launched, before any receipt/offer checks",
    "unavailable-plan": "invalid/missing expectation caught before offer; return unavailable",
    "capture-stream-final": "terminated(): output final && !capped && !error fails",
}

def stamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def result(kind, first_relation, *, err=None, cleanup=None, row=None,
           first=ABSENT, comparison=None, conclusion=None, child_reason=ABSENT,
           reason=ABSENT, launch=ABSENT):
    return {"kind":kind, "first_relation":first_relation, "exception":err,
            "cleanup":cleanup, "row_pass":row, "first":first, "comparison":comparison,
            "conclusion":conclusion, "child_reason":child_reason, "reason":reason, "launch":launch}

def fixed_case(status, final=True, eof=True, binding="exact"):
    stopped = status != "ATTESTED"
    fields = {"status": status, "input_released": True}
    if stopped:
        # Abstract label only; no generated native status/failure is asserted.
        label = {"INCOMPLETE":"model incomplete", "CAPPED":"model cap",
                 "MISMATCH":"model mismatch"}[status]
        fields.update(check=label, phase="capture", failures=[{"status":status,
                                                               "check":label, "phase":"capture"}])
    return {"status_meta": fields, "sent": {**BINDINGS[binding], "final":final, "EOF":eof},
            "binding_kind":binding, "shape":"decoded", "exit_code":0, "diag_hex":"",
            "launched":True, "expectation":True,
            "offer_equal":True, "stdout_final":True, "live_LF":True,
            "process_chain":{"spawn":"same", "loaded":"same", "completed":"same"}}

def matrix_labels():
    for status, final, eof, b in product(("ATTESTED", *STOPPED), (False, True),
                                        (False, True), BINDINGS):
        yield (status, final, eof, b)

def expected_grid(status, final, eof, b):
    """Frozen table in PREDICTIONS.md, indexed independently of the model."""
    fi = 2*int(final) + int(eof)
    bi = ("exact", "short-count-only", "wrong-digest-only").index(b)
    table = (("offer-final",)*3, ("offer-final",)*3, ("offer-EOF",)*3,
             ("attested-clean", "offer-count", "offer-digest"))
    if status=="ATTESTED":
        name = table[fi][bi]
        if name=="attested-clean":
            return result("attested", name, cleanup="PASS", row=True, first=None,
                          comparison="exact agreement", conclusion="agreement")
        return result("exception", name, err="ValueError: offer")
    name=("stopped-clean","stopped-count","stopped-digest")[bi]
    return result("withheld", name, cleanup=("PASS","FAIL","FAIL")[bi], row=False, first=None,
                  comparison="incomplete", conclusion="incomplete", child_reason=None)

def live_fixture(x):
    """Only a scalar synthetic line is constructed; not an offer, executable, or receipt."""
    before = x["shape"]=="before"
    out = b"" if before else OUT
    v = dict.fromkeys(COUNTERS,0)
    if not before:
        v.update(owners_acquired=2, owners_released=2, pool_acquired=1,
                 pool_released_at_close=1, final_acquired=3, final_released=3,
                 blocks_allocated=2, blocks_freed=2, stdout_bytes=len(out))
    v.update(edition="M2-live-2", challenge=CHALLENGE,
             phase=("before-decode" if before else "decoded"),
             subject=(None if before else SUBJECT), observer=(None if before else "ordinary"),
             status=("incomplete" if before else "done"), evidence="ok",
             records_published=out.count(b"\n"), stdout_transport="ok")
    line = json.dumps(v, sort_keys=True, separators=(",",":")).encode() + b"\n"
    if not x["live_LF"]:
        line = line[:-1]
    return line, out

def live_identity(v,out,before,valid_live):
    if not (valid_live and set(v)==set(COUNTERS+ENDS) and v["edition"]=="M2-live-2"):
        return False
    if not all(type(v[k]) is int and 0 <= v[k] <= MAX64
               for k in (*COUNTERS,"records_published")):
        return False
    if v["stdout_transport"] not in ("ok","failed") or v["stdout_bytes"]!=len(out) or v["evidence"]!="ok":
        return False
    if before:
        if not (v["phase"]=="before-decode" and v["subject"] is None and v["observer"] is None
                and v["stdout_transport"]=="ok" and v["records_published"]==0
                and all(v[k]==0 for k in COUNTERS)):
            return False
    elif not (v["phase"]=="decoded" and v["observer"]=="ordinary"):
        return False
    oa,or_,h,w,pa,pz,br,pc,fa,fr,ba,bf,obytes=(v[k] for k in COUNTERS)
    identity = (oa-or_ == h == w and pa >= pz
                and br==h and pc==pa-pz and fa==oa+pa and fr==or_+br+pz+pc
                and fa==fr and ba==bf)
    # Floor and exact account are source-held assumptions. Values chosen to
    # meet the appropriate (decoded vs zero before-decode) minima.
    minima = (0,0,0) if before else (1,2,2)
    return identity and h==0 and all(m>=n for m,n in zip((pa,oa,ba),minima))

def send_binding_issue(sent):
    if len(WIRE)!=sent["bytes"]:
        return "count"
    if sha256(WIRE).hexdigest()!=sent["sha256"]:
        return "digest"
    return None

def withheld(child, meta):
    # Model only the published projection, not the full comparison record.
    launch = {k:meta[k] for k in ("status","check","phase","input_released")}
    return {**child, "kind":"withheld", "first":None, "row_pass":False,
            "comparison":"incomplete", "conclusion":"incomplete",
            "reason":"launcher: " + launch["check"], "launch":launch,
            "child_reason":None if child["reason"]==ABSENT else child["reason"]}

def model(x):
    # Other premises enumerated separately in the report are held true.
    if not x["launched"]:
        return result("unavailable","unavailable-child",cleanup="UNCHECKED",row=False,
                      comparison="harness failure",reason="no child")
    if not x["stdout_final"]:
        return result("exception","capture-stream-final",err="ValueError: capture bytes")
    meta=x["status_meta"]
    status=meta["status"]
    stopped = status!="ATTESTED"
    if stopped and (status not in STOPPED or not meta.get("failures")):
        return result("exception","launcher-failure",err="ValueError: launcher failure")
    if not x["expectation"]:
        return result("unavailable","unavailable-plan",cleanup="UNCHECKED",row=False,
                      comparison="harness failure",reason="missing or invalid expectation")
    if not x["offer_equal"]:
        return result("exception","offered-wire",err="ValueError: offer")
    sent=x.get("sent")
    if not stopped:
        if sent is None:
            return result("exception","offer-no-send",err="TypeError: 'NoneType' object is not subscriptable")
        if "final" not in sent:
            return result("exception","offer-final-missing",err="KeyError: 'final'")
        if not sent["final"]:
            return result("exception","offer-final",err="ValueError: offer")
        if not sent["EOF"]:
            return result("exception","offer-EOF",err="ValueError: offer")
        issue=send_binding_issue(sent)
        if issue:
            return result("exception","offer-"+issue,err="ValueError: offer")
    live,out=live_fixture(x)
    # One eligible diagnostic is needed for the scoped before control.
    # The complete list is SOURCE a1_compare.py:209–219; others are not simulated.
    before=(not out and x["exit_code"]==3 and
            bytes.fromhex(x["diag_hex"])==b"m1 child: readiness pipe unavailable\r\n")
    # Bytes and hash are modeled coherently rebound even in the LF-only control.
    valid_live=(0<len(live)<=4096 and live.endswith(b"\n")
                and live.count(b"\n")==1 and b"\r" not in live)
    decider=None if valid_live else "live-framing"
    try:
        parse=json.loads(live[:-1])
    except ValueError:
        parse={}
        valid_live=False
    valid_live=(valid_live and parse["challenge"]==CHALLENGE
                and (before or parse["subject"]==SUBJECT))
    if stopped and valid_live:
        if not before:
            issue=("no-send" if not sent else send_binding_issue(sent))
            if issue:
                decider="stopped-"+issue
                valid_live=False
        if valid_live:
            p=x["process_chain"]
            if not (p["spawn"]==p.get("completed",p["spawn"])==p.get("loaded",p["spawn"])):
                valid_live=False
                decider="stopped-process"
    clean=live_identity(parse,out,before,valid_live)
    effective=("before-clean" if before else "stopped-clean" if stopped else "attested-clean")
    child_reason="before-decode" if before else "live edition keys" if not parse else None
    child=result("attested",decider or effective,cleanup="PASS" if clean else "FAIL",
                 row=bool(clean and not before),first=None,
                 comparison="incomplete" if before or not parse else "exact agreement",
                 conclusion="incomplete" if before or not parse else "agreement",
                 reason=ABSENT if child_reason is None else child_reason)
    return withheld(child,meta) if stopped else child

COMPLETION_GUARD = {
    "join-stdin": ("launcher.py:110-113,310,353-362",
                  "a worker alive at cleanup cannot have terminated at the earlier required join"),
    "exact-stdin-count": ("launcher.py:311",
                          "the no-error and exact-count conjuncts precede the EOF conjunct"),
    "exact-stdin-EOF": ("launcher.py:311",
                        "even an exact count cannot pass the earlier required stdin EOF check when EOF is false"),
    "transferred-input-digest": ("launcher.py:312",
                                 "the transferred digest check follows join and the no-error/count/EOF gate"),
}


def writer_annotation(x):
    # A completion field is evidence about the ordered source path, not the
    # launcher's primary status. A later failure can overlay a stopped status.
    # "First" means among the distinguishing necessary guards, not a claim
    # about which failure a concrete execution encountered.
    sent = x["sent"]
    completed = "completed" in x["process_chain"]
    origin = []
    issue = send_binding_issue(sent)
    n = sent["bytes"]
    if not (0 <= n <= len(WIRE) and sha256(WIRE[:n]).hexdigest() == sent["sha256"]):
        origin.append("launcher.py:278-289,360-362: size and digest describe the same fixed-wire prefix")
    if sent["EOF"] and n != len(WIRE):
        origin.append("launcher.py:278-291: true EOF requires the full count before closure")
    first = None
    if completed:
        if not sent["final"]:
            first = "join-stdin"
        elif issue == "count":
            first = "exact-stdin-count"
        elif not sent["EOF"]:
            first = "exact-stdin-EOF"
        elif issue == "digest":
            first = "transferred-input-digest"
    if first:
        src, why = COMPLETION_GUARD[first]
        status = "excluded"
    elif origin:
        src, why = "launcher.py:278-291,360-362", "incoherent send snapshot for the fixed wire"
        status = "excluded"
    elif x["status_meta"]["status"] == "ATTESTED":
        src, why = "launcher.py:310-323", "input markers and binding satisfy these necessary guards only"
        status = "not-excluded"
    else:
        src = "launcher.py:120-138,310-323,353-362"
        why = ("no contradiction at these stdin guards; stopped reasons and other conditions are not established"
               if completed else
               "completion assignment is not asserted; these stdin fields alone do not establish a stock trace")
        status = "not-established"
    return {"classification": status, "reason": why, "first_guard": first, "source": src,
            "completed_present": completed, "snapshot_constraints": origin}


def check_completion_annotation(x, annotation):
    """Necessity check distinct from the ordered first-guard classifier."""
    if "completed" not in x["process_chain"]:
        return
    sent = x["sent"]
    necessary = sent["final"] and sent["EOF"] and all(sent[k] == v for k, v in BINDING.items())
    if not necessary and annotation["classification"] != "excluded":
        raise ValueError("launcher_shape.classification")

def contrasts():
    rows=[]
    def change(id_, status, prediction, op):
        x=fixed_case(status)
        op(x)
        rows.append((id_,x,prediction))
    def ret(name,cl,why=None):
        return result("withheld",name,cleanup=cl,row=False,first=None,
                      comparison="incomplete",conclusion="incomplete",child_reason=why)
    def err(name,s):
        return result("exception",name,err=s)
    def un(name):
        why={"unavailable-child":"no child","unavailable-plan":"missing or invalid expectation"}[name]
        return result("unavailable",name,cleanup="UNCHECKED",row=False,comparison="harness failure",reason=why)
    change("stopped missing send","INCOMPLETE",ret("stopped-no-send","FAIL"),lambda x:x.pop("sent"))
    change("attested missing send","ATTESTED",err("offer-no-send","TypeError: 'NoneType' object is not subscriptable"),
           lambda x:x.pop("sent"))
    change("stopped substituted completed process","MISMATCH",ret("stopped-process","FAIL"),
           lambda x:x["process_chain"].update(completed="different"))
    change("stopped incomplete live line","INCOMPLETE",ret("live-framing","FAIL","live edition keys"),
           lambda x:x.update(live_LF=False))
    change("stopped absent failure list","INCOMPLETE",err("launcher-failure","ValueError: launcher failure"),
           lambda x:x["status_meta"].pop("failures"))
    change("stopped mismatched offered wire","INCOMPLETE",err("offered-wire","ValueError: offer"),
           lambda x:x.update(offer_equal=False))
    def before(x):
        x.update(shape="before",exit_code=3,
                 diag_hex=b"m1 child: readiness pipe unavailable\r\n".hex(),
                 process_chain={"spawn":"same"})
        x.pop("sent")
        x["status_meta"]["input_released"]=False
    change("genuine before-decode control","INCOMPLETE",ret("before-clean","PASS","before-decode"),before)
    change("attested exact send missing final","ATTESTED",err("offer-final-missing","KeyError: 'final'"),
           lambda x:x["sent"].pop("final"))
    change("stopped exact send missing final","INCOMPLETE",ret("stopped-clean","PASS"),
           lambda x:x["sent"].pop("final"))
    change("no child","INCOMPLETE",un("unavailable-child"),lambda x:x.update(launched=False))
    change("stopped missing expectation","INCOMPLETE",un("unavailable-plan"),lambda x:x.update(expectation=False))
    change("stopped stdout not final","INCOMPLETE",err("capture-stream-final","ValueError: capture bytes"),
           lambda x:x.update(stdout_final=False))
    return rows

def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def load_prior(path):
    with path.open("rb") as f:
        old = f.read(BYTE_CAP + 1)
    assert len(old) <= BYTE_CAP and sha256(old).hexdigest() == PRIOR_SHA, "exact original 0101 table"
    return json.loads(old)


def run(prior):
    rows=[]; totals=Counter(); separation=Counter()
    for status,f,e,b in matrix_labels():
        x=fixed_case(status,f,e,b)
        exp=expected_grid(status,f,e,b)
        writer = writer_annotation(x)
        expected_guard = PREDICTED_COMPLETION_GUARDS[2*int(f)+int(e)][tuple(BINDINGS).index(b)]
        assert writer["first_guard"] == expected_guard
        check_completion_annotation(x, writer)
        rows.append(("matrix", f"{status}/{int(f)}{int(e)}/{b}", x, exp, writer))
    for n,x,e in contrasts():
        rows.append(("contrast",n,x,e,{"classification":"not-applicable",
                                      "reason":"synthetic predicate contrast, not a launcher trace"}))
    assert len(rows)==60 and len({y[1] for y in rows})==60
    out=[]
    for group,n,x,exp,writer in rows:
        if exp["kind"]=="withheld":
            meta=x["status_meta"]
            exp={**exp,"reason":"launcher: "+meta["check"],
                 "launch":{field:meta[field] for field in ("status","check","phase","input_released")}}
        got=model(x)
        if got!=exp:
            raise AssertionError((n,exp,got))
        if x["status_meta"]["status"] in STOPPED and got["kind"]!="exception":
            assert got["row_pass"] is False and got["first"] in (ABSENT,None)
        totals[(group,got["kind"],got["cleanup"])]+=1
        separation[(group,x["status_meta"]["status"],got["kind"])]+=1
        d=got["first_relation"]
        out.append({"group":group,"id":n,"input":x,"expected":exp,"modeled":got,
                    "earliest_expression":EXPRESSIONS[d],"source":SITE[d],
                    "launcher_shape":writer})
    # Preserve every original input, comparer projection, deciding expression,
    # source annotation and order. Only the distinct writer annotations change.
    assert len(prior["rows"]) == len(out) == 60
    old_annotation_refusals = []
    def comparer(row):
        return compact({k:v for k,v in row.items() if k!="launcher_shape"})

    for i, (old, new) in enumerate(zip(prior["rows"], out)):
        assert comparer(old) == comparer(new), ("original input/comparer changed", i)
        if old["group"] != "matrix":
            assert old["launcher_shape"] == new["launcher_shape"]
            continue
        try:
            check_completion_annotation(old["input"], old["launcher_shape"])
        except ValueError as exc:
            assert old["launcher_shape"]["classification"] == "not-established"
            assert new["launcher_shape"]["classification"] == "excluded"
            old_annotation_refusals.append({
                "original_zero_based_row": i, "id": new["id"], "refused_at": str(exc),
                "original_classification": old["launcher_shape"]["classification"],
                "corrected_classification": new["launcher_shape"]["classification"],
                "first_guard": new["launcher_shape"]["first_guard"]})
    assert tuple(r["original_zero_based_row"] for r in old_annotation_refusals) == FALSE_MARKER_ROWS

    matched_controls = []
    for i in FALSE_MARKER_ROWS:
        base = out[i]
        x = {**base["input"], "process_chain": {**base["input"]["process_chain"]}}
        del x["process_chain"]["completed"]
        assert {**x, "process_chain": {**x["process_chain"], "completed": "same"}} == base["input"]
        got = model(x)
        assert compact(got) == compact(base["modeled"])
        assert got["kind"] == "withheld" and got["cleanup"] == "PASS" and got["row_pass"] is False
        assert got["first"] is None and got["comparison"] == got["conclusion"] == "incomplete"
        writer = writer_annotation(x)
        check_completion_annotation(x, writer)
        assert writer["classification"] == "not-established" and writer["first_guard"] is None
        matched_controls.append({
            "group": "completion-absence-control", "id": base["id"] + "/no-completed",
            "original_zero_based_row": i, "input": x, "expected": base["expected"], "modeled": got,
            "earliest_expression": base["earliest_expression"], "source": base["source"],
            "process_identity": "absent completed defaults to spawn; retained loaded equals spawn",
            "launcher_shape": writer})
    # Direct projection check with abstract sentinel; not a planted comparator path.
    sentinel=result("attested","attested-clean",cleanup="PASS",row=True,first="sentinel",
                    comparison="old",conclusion="old",reason="kept")
    w=withheld(sentinel,fixed_case("INCOMPLETE")["status_meta"])
    assert (w["first"],w["row_pass"],w["cleanup"],w["child_reason"],w["comparison"],w["conclusion"]) == (
        None,False,"PASS","kept","incomplete","incomplete")
    def count_list(c):
        return [{"class":list(k),"count":v} for k,v in sorted(c.items(),key=str)]
    assert count_list(totals) == prior["totals"] and count_list(separation) == prior["status_totals"]
    assert WIRE.hex() == prior["wire_hex"] and BINDING == prior["wire_binding"]
    producer_totals = Counter(x["launcher_shape"]["classification"] for x in out if x["group"]=="matrix")
    assert producer_totals == {"excluded":44,"not-excluded":1,"not-established":3}
    return {"schema":"dot-0121-stdin-predicate-model/v2","wire_hex":WIRE.hex(),"wire_binding":BINDING,
            "rows":out,"totals":count_list(totals),"status_totals":count_list(separation),
            "matrix_writer_totals":dict(producer_totals),
            "old_annotation_refusals":old_annotation_refusals,"matched_controls":matched_controls,
            "projection_unit":{"synthetic_sentinel_removed":True,"cleanup_and_child_reason_kept":True},
            "limits":{"matrix":48,"contrasts":12,"paired_controls":9,"total":69,"stdout_live_bytes_max":4096,
                      "data_file_bytes_max":BYTE_CAP,
                      "CAPPED_in_matrix":"synthetic launcher primary status, never checker truncation"}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("prior_stdin",type=Path,help="exact published 0101 STDIN.json")
    p.add_argument("--generate",action="store_true",help="rewrite this copy's corrected STDIN.json")
    args=p.parse_args()
    cap, _ = resource.getrlimit(resource.RLIMIT_AS)
    assert cap != resource.RLIM_INFINITY and cap <= MEM, "run at or under 1 GiB address space"
    print("address_space_limit_bytes", cap)
    print("test-start",stamp())
    data=run(load_prior(args.prior_stdin))
    raw=(compact(data)+"\n").encode()
    assert len(raw)<=BYTE_CAP
    output=Path(__file__).resolve().with_name("STDIN.json")
    if args.generate:
        output.write_bytes(raw)
    else:
        with output.open("rb") as f:
            assert raw==f.read(BYTE_CAP+1), "corrected STDIN.json sealed bytes"
    print("row groups",json.dumps(data["totals"]))
    print("wire",json.dumps(data["wire_binding"]))
    print("matrix writer classes",compact(data["matrix_writer_totals"]))
    print("old annotations refused at launcher_shape.classification; zero-based rows",
          [item["original_zero_based_row"] for item in data["old_annotation_refusals"]])
    print("9 matched no-completed controls: every comparer result unchanged; completion guard no longer applies")
    print("STALE/NATIVE: NOT RUN")
    print("PASS all 60 original inputs/comparer results unchanged + 9 paired controls; projection unit PASS.")
    print("table bytes",len(raw),"table sha256",sha256(raw).hexdigest())
    print("test-end",stamp())

if __name__=="__main__":
    main()
