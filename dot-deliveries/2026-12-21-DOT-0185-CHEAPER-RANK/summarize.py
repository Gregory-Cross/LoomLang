"""Render finite comparison tables from the JSON evidence, never rerun a fixture."""
from pathlib import Path
import json

def data(n): return json.loads(Path(n).read_text())
def f(x): return f"{x:,}"
def pair(x): return f"({x['W']:,}, {x['C']:,})"
def row(x): return "| "+" | ".join(str(y) for y in x)+" |"

def main():
    old=data("GROUPS.json")
    let_only=data("LET-ONLY.json")
    draft=data("ALTERNATIVES.json")
    fixed=data("TRIM-REPLAY.json")
    chosen=data("SELECTED.json")
    val=data("VALUE-CHECKS.json")
    faults=data("FAULTS.json")
    suffix=data("SUFFIX-CHECKS.json")
    calib=data("COMPACT-PANEL.json")
    symc=data("SYM-SPECIAL-PANEL.json")
    pref=data("preferred/RESULTS.json")
    pref_f=data("preferred/FAULTS.json")
    assert (len(old),len(let_only),len(draft),len(fixed))==(21,3,12,6)
    alt=[a for a in draft if a["mode"] in ("skinny","sym")]+fixed+symc+calib
    assert all(a["status"]=="returned" and a["matrix_exact_against_0178"]==
               {4:9,6:225,8:11025}[a["t"]] for a in alt)
    assert len(chosen["stops"])==6 and len(faults)==4 and len(suffix)==5 and len(pref_f)==4
    assert [x["encoded_natural"] for x in faults]==[x["encoded_natural"] for x in pref_f]
    assert sum(a["entries_independently_checked"] for a in val)==11259
    m=["# Measured rows", "",
       "**INFERENCE · Desk model only.** W and C are logical allowance units. "
       "Records are modeled paid, structural and refusal rows. A capped row gives only its prefix.",
       "", "## Exact returned documents", "",
       "| Subject | Verified H entries | Rank | Paid | (W, C) | Frames | Records | Readable B | Minified B | Margin to 16,300 B |",
       "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for a,v in zip(chosen["documents"],val):
        assert a["t"]==v["t"] and a["answer"]==v["rank"]
        m.append(row([a["t"] if a["t"]<8 else "8 (tight C)",
                      f(v["entries_independently_checked"]),a["answer"],f(a["paid_steps"]),
                      pair(a["debit"]),a["greatest_open_frames"],f(a["modeled_records"]),
                      f(a["readable"]),f(a["minified"]),f(16300-a["minified"])]))
    pref_bc=pref["subjects"]
    m.append(row(["8 (recommended)",f(pref["compatibility_entries_matching_0178"]),
                  pref["answer"],f(pref["paid_steps"]),pair(pref["debit"]),
                  pref["greatest_open_frames"],f(pref["modeled_records"]),
                  f(pref_bc["H8.json"]["bytes"]),f(pref_bc["H8.min.json"]["bytes"]),
                  f(16300-pref_bc["H8.min.json"]["bytes"])]))
    m += ["", "## Grouping calibration at the 64-frame cap", "",
          "| t | Group | Rank/status | Paid | (W, C) | Frames | Records |",
          "|---|---|---|---:|---:|---:|---:|"]
    for a in old:
        m.append(row([a["t"],a["k"],a["answer"] if a["status"]=="returned" else a["status"],
                      f(a["paid_steps"]),pair(a["debit"]),a["greatest_open_frames"],f(a["modeled_records"])]))
    m += ["", "## Alternative calibration, excluding the rejected trim draft", "",
          "Rank W and matrix W count work inside that outer callee, not unrelated setup.", "",
          "| t | Arm | k | Paid | Total W | Total C | Rank W | Matrix W | Frames | Records |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    arms=("skinny","trim","sym","trim-sym","sym-special","compact-trim")
    for a in sorted(alt,key=lambda z:(z["t"],arms.index(z["mode"]))):
        m.append(row([a["t"],a["mode"],a["k"],f(a["paid_steps"]),f(a["debit"]["W"]),
                      f(a["debit"]["C"]),f(a["stages"]["rank"]["debit"]["W"]),
                      f(a["stages"]["matrix-walks"]["debit"]["W"]),a["greatest_open_frames"],
                      f(a["modeled_records"])]))
    m += ["", "## First unpaid event on each exact one-short grant", "",
          "| t | Reduced grant | Operation / site / visit | Paid prefix | Request (W,C) | Deficit (W,C) |",
          "|---|---|---|---:|---|---|"]
    for a in chosen["stops"]+[dict(t="8 (recommended)",**x) for x in pref["author_cut_checks"]]:
        s=a["stop"]
        title="8 (tight C)" if a["t"]==8 else a["t"]
        m.append(row([title,a["axis"]+"−1",
                      f"`{s['op']}` / `{'.'.join(s['site'])}` / {s['visit']}",
                      f(a["paid_steps"]),str(tuple(s["quote"])),str(tuple(s["deficit"]))]))
    m += ["", "## Local checks", "",
          "| Exact k=2 local probe | Returned encoded row |", "|---|---:|"]
    for a in faults: m.append(row([a["variant"],a["encoded_natural"]]))
    m += ["", "The prefixed-one binary encoding keeps true leading zero positions.",
          "The missing/repeated final group and wrong truth-table entry all",
          "differ from the checked positive; these are not claims about detecting",
          "them from a final matrix rank.", "",
          "| Residual suffix shape | Model result |", "|---|---|"]
    for a in suffix:
        m.append(row([a["name"],a["actual"] if "actual" in a else a.get("diagnostic",a["status"])]))
    Path("MEASUREMENTS.md").write_text("\n".join(m)+"\n")

if __name__=="__main__": main()
