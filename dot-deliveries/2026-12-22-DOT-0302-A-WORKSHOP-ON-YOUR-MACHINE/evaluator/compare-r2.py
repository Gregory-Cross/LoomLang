"""After-reveal correction of display encoding; keep the frozen captures."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(b):
    return hashlib.sha256(b).hexdigest()


def render(value, root=True):
    if type(value) is int and value >= 0:
        return value if root else str(value)
    if type(value) is not list:
        raise ValueError("not a mathematical compound prediction")
    if (len(value)==3 and type(value[0]) is str and type(value[1]) is int
            and value[1] >= 0 and not any(c in value[0] for c in ".(),⟨⟩")):
        return f"{value[0]}.{value[1]}({render(value[2],False)})"
    return "⟨" + ",".join(render(x,False) for x in value) + "⟩"


def final_row(raw):
    records=[json.loads(x) for x in raw.splitlines()]
    last=[x for x in records if x["kind"]=="private-event"][-1]
    event=last["event"]
    if event == "compare":
        quote=next(x for x in last["fragments"] if x.get("phase")=="Quote")
        p=quote["b8_price"]
        row="compare.same-width" if p["a"]==p["b"] else "compare.different-width"
    else:
        row={"literal":"literal.read","local":"local.read","call":"call.ordinary"}.get(event,event)
    stop=last.get("terminal",{}).get("stop")
    axis=None if stop is None else {"work":"W","construction":"C"}.get(stop.get("axis"),stop.get("axis"))
    return row,axis


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--prepared",type=Path,required=True)
    ap.add_argument("--capture",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    old=json.loads((args.capture/"result.json").read_bytes())
    checks_raw=(args.prepared/"public/compiler/m2/editions/E3/checks.json").read_bytes()
    assert digest(checks_raw)=="6fa767dcaf502cd8e92aa55693c1c4edd19bb80e6a513e393a945efd2a5620f1"
    checks=json.loads(checks_raw)
    revised, differences, row_axes=[],[],[]
    for run in old["rows"]:
        name, observer, derived=run["name"],run["observer"],run["derived"]
        raw=(args.capture/f"{name}-{observer}.jsonl").read_bytes()
        assert digest(raw)==run["canonical_sha256"] and len(raw)==run["canonical_bytes"]
        expected=checks["derived_predictions" if derived else "examples"][name]
        mismatch=dict(run["mismatches"])
        if "result" in mismatch and type(expected["result"]) is list:
            rendered=render(expected["result"])
            original=mismatch["result"]
            if rendered==original["actual"]:
                del mismatch["result"]
                differences.append(dict(name=name,observer=observer,category="wrapper-schema-error",
                                        expected_original=original["expected"],
                                        actual_wire=original["actual"],rendered_expected=rendered,
                                        input_sha256=run["input_sha256"]))
        if derived:
            got_row,got_axis=final_row(raw)
            wanted=expected["last"]
            ok=(got_row,got_axis)==(wanted["row"],wanted["axis"])
            row_axes.append(dict(name=name,observer=observer,actual_row=got_row,
                                 actual_axis=got_axis,expected_row=wanted["row"],
                                 expected_axis=wanted["axis"],match=ok))
            if not ok:
                mismatch["last.row_axis"]=row_axes[-1]
        revised.append(dict(name=name,observer=observer,raw_sha256=run["canonical_sha256"],
                            old_difference=run["mismatches"],corrected_difference=mismatch))
    result=dict(old_runs=old["runs"],old_mismatch_runs=old["mismatch_runs"],
                corrected_mismatch_runs=sum(bool(r["corrected_difference"]) for r in revised),
                corrected_display_differences=differences,extra_derived_row_axis=row_axes,revised=revised)
    args.out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps({k:v for k,v in result.items() if type(v) is int}))
    return bool(result["corrected_mismatch_runs"])


if __name__=="__main__":
    raise SystemExit(main())
