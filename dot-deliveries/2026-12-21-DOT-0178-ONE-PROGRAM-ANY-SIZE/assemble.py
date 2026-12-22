"""Assemble the measured panels and generate the report tables."""
from pathlib import Path
import argparse,json

def obj(p): return json.loads(Path(p).read_text())
def fmt(x): return f"{x:,}" if type(x) is int else str(x)
def pair(r): return f"{fmt(r['W'])} / {fmt(r['C'])}"
PHASES=("pairings","clock-setup","matrix-walks","rank","entry-and-outer-work")
LINE_EST={
 "entry":(1700,4200),"literal":(1700,4200),"local":(1700,4200),
 "get":(2500,6000),"tuple":(2800,6500),"case":(2800,6500),
 "compare":(3600,8500),"add":(3600,8500),"call":(2600,6600),
 "analysis-enter":(350,1000),"analysis-select":(350,1000),"let-extension":(350,1000)}
def group(report,headers,rows):
    report += ["| "+" | ".join(headers)+" |","|"+("|".join("---" for _ in headers))+"|"]
    report += ["| "+" | ".join(fmt(a) for a in r)+" |" for r in rows]
    report.append("")

def text_panels(raw):
    rows=sorted(raw["runs"],key=lambda r:(r["t"],r["arm"]))
    primary=[r for r in rows if r["arm"]=="clock"]
    assert [r["t"] for r in primary]==[4,6,8] and all(r["status"]=="returned" for r in primary)
    md=["# Measured tables","",
        "**INFERENCE.** Paid steps are committed charged events, not units of work. A pair shown as W / C is exact logical debit. Formed misses are distinct content-intern misses, not logical construction cells. CAPPED rows are incomplete prefixes, never full-program cost claims.","",
        "## Whole programs by matrix representation",""]
    group(md,["t","Matrix design","Outcome","Rank","Paid steps","W / C","Frames","Formed misses","Reaches"],[
        (r["t"],r["arm"],r["status"],r["answer"] if r["answer"] is not None else "—",r["paid_steps"],
         pair(r["debit"]),r["greatest_open_frames"],r["formed_misses"],r["node_reaches"]) for r in rows])
    md += ["## Phase breakdown for all whole programs","",
           "Each cell is paid events : W / C, excluding the caller's boundary event. Outer contains entry, argument setup and caller-site debits.",""]
    def ph(r,n):
        a=r["stages"].get(n)
        if a is None: return "—"
        return f"{fmt(a['paid_steps'])} : {pair(a['debit'])}"
    group(md,["t","Arm","Pairings","Clock setup","Matrix/walks","Rank","Outer"],[
        (r["t"],r["arm"],*(ph(r,n) for n in PHASES)) for r in rows])
    md += ["## Record volume","",
           "**INFERENCE.** Exact compact bytes stream the packet's own ASCII JSON plus LF using the exact grant; no whole trace is stored. Expanded sizes are hypotheses shown below, not captures, claimed bounds, compression ratios or estimates of future Loom serializers. One paid event can leave many private fragments; these scenarios fold their combined assumed size into its record class. Decimal 1 MB = 1,000,000 bytes.",""]
    r6,r8=primary[1:]
    assert set(r6["records_by_kind"])==set(r8["records_by_kind"])==set(LINE_EST)
    group(md,["Modeled record kind","t=6 count","t=8 count","Expanded bytes each: low","high"],[
      (k,r6["records_by_kind"][k],r8["records_by_kind"][k],*LINE_EST[k]) for k in sorted(LINE_EST)])
    vals=[]
    for r in (r6,r8):
        estimates=[sum(r["records_by_kind"][k]*LINE_EST[k][i] for k in LINE_EST) for i in (0,1)]
        vals.append((r["t"],r["modeled_records"],r["exact_grant_replay"]["compact_model_bytes"],*estimates))
    group(md,["t","Records","Exact compact bytes","Expanded low bytes","Expanded high bytes"],vals)
    return "\n".join(md)+"\n"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parts",type=Path,nargs="+",required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--tables",type=Path,required=True)
    a=p.parse_args()
    ps=[obj(x) for x in a.parts]
    rows=[r for p0 in ps for r in p0["runs"]]
    assert len(rows)==9 and len({(r["t"],r["arm"]) for r in rows})==9
    assert all(p0["limits"]==ps[0]["limits"] for p0 in ps)
    result={"winner":"clock", "width_choice_basis":"least measured work at t=8 among completed main arms",
            "arm_completeness":"See status and recorded stop; a CAPPED row is only a prefix.",
            "limits":ps[0]["limits"],"runs":rows}
    a.out.write_text(json.dumps(result,separators=(",",":"))+"\n")
    a.tables.write_text(text_panels(result))
if __name__=="__main__": main()
