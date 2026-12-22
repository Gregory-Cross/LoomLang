"""Write the rank-only experiment comparison from actual measured cells."""
from pathlib import Path
import json
from assemble import group,pair

def main():
    panel=json.loads(Path("PANEL.json").read_text())
    base={r["t"]:r for r in panel["runs"] if r["arm"]=="clock"}
    alt=json.loads(Path("RANK-ALTERNATIVES.json").read_text())
    out=["# Rank-body alternatives","","**INFERENCE.** The clock pairing generator and matrix are held fixed. All prices include the executed paper rank phase only. A stop is a paid prefix, not a rank answer or a completed comparative price. Full completed whole-run costs are in RANK-ALTERNATIVES.json.",""]
    rows=[]
    for t,r in base.items():
        stage=r["stages"]["rank"]
        rows.append((t,"fold + restore",r["status"],r["answer"],stage["paid_steps"],pair(stage["debit"]),r["greatest_open_frames"],"complete"))
        for a in [v for v in alt if v["t"]==t]:
            s=a["stages"]["rank"]
            rows.append((t,a["rank_scheme"],a["status"],a["answer"] if a["answer"] is not None else "—",
                         s["paid_steps"],pair(s["debit"]),a["greatest_open_frames"],
                         "complete" if a["first_stop"] is None else a["first_stop"]["reason"]))
    group(out,["t","XOR-row implementation","Outcome","Rank","Rank paid","Rank W / C","Whole-run max frames","Scope"],rows)
    out+=["**INFERENCE · Depth shapes.** One-cell direct construction waits for its recursive tail before formation. On the first nontrivial XOR of the 105-column H8 matrix the unsafeguarded stack would need 3+104=107 frames. Two-cell direct construction makes two cons cells per activation; with at most 104 cells it needs at most 3+ceil(104/2)=55 frames. It does not provide any width-independent frame guarantee. The selected reversible-accumulator loop needs only one extra restore helper regardless of row length. The base rank body holds at most four function frames within rank; five remains the whole-program bound.",""]
    t8=[x for x in alt if x["t"]==8 and x["rank_scheme"]=="two-at-a-time"][0]
    if t8["status"]=="returned":
        delta=t8["stages"]["rank"]["debit"]["W"]-base[8]["stages"]["rank"]["debit"]["W"]
        out += [f"**INFERENCE · Decision.** Two-at-a-time changes rank work by {delta:+,} at t=8 relative to fold + restore. It is a measured width-8 option, not the selected width-growing program. Retain fold + restore for its fixed frame bound and the fully cross-checked single document body; revisit a bounded per-width policy only if an owner wants that tradeoff.",""]
    Path("RANK-ALTERNATIVES.md").write_text("\n".join(out)+"\n")
if __name__=="__main__": main()
