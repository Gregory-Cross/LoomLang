"""Show only aggregate or final-row data, never a materialized record stream."""
import json
from pathlib import Path

p=Path(__file__).resolve().parent

def get(s):
    return json.loads((p/(s+".json")).read_bytes())

print("# Independent replay results\n")
print("**INFERENCE · Confirmed paper-model scope only.** See METHOD.md for the independent evaluator, historical private serialization and liveness policies. No installed E3 output, wall limit, or machine allocation was verified.\n")
print("| Offer | Paid | W / C | Old private rows | Old private bytes | Longest old row (position) | SHA-256 of old private rows |")
print("|---|---:|---:|---:|---:|---:|---|")
for n in (4,6,8):
    for s in ("","-W","-C"):
        d=get(f"H{n}{s}-prior-wire")
        v=d["prior_0185_paper_encoding"]
        a,b=d["debit"]
        l,j,k=v["longest"]
        print(f"| H{n}{s} | {d['paid']:,} | {a:,} / {b:,} | {v['records']:,} | {v['bytes']:,} | {l} ({j:,}, {k}) | `{v['sha256']}` |")
print("\n**INFERENCE · Formation/storage counts.** Numbers of distinct formation results are independent of transient reuse, and include the existing empty tuple if a committed formation selects it. Catalogue none adds one distinct case to the no-free inventory even if no committed formation selects it.\n")
print("| Offer | Different tuple / case formation results | Hit in durable index tuple / case | No-free unique compounds incl. seeds | Last-touch / scoped live peak compounds | Largest one-value holder count | Maximum tuple arity |")
print("|---|---:|---:|---:|---:|---:|---:|")
for n in (4,6,8):
    v=get(f"H{n}")["values"]
    t,c=(v["distinct_committed_formation_results"][x] for x in ("T","C"))
    ht,hc=(v["formation_hits"][x] for x in ("T","C"))
    nfc=sum(v["distinct_if_no_free_including_seed"][x] for x in ("T","C"))
    print(f"| H{n} | {t:,} / {c:,} | {ht:,} / {hc:,} | {nfc:,} | {v['offline_last_observed_touch_peak_compounds']:,} / {v['live_source_slots_peak_objects']['compound']:,} | {v['maximum_holders_of_one_value'][0]:,} | {v['maximum_arity_of_tuple']} |")
print("\n**INFERENCE · Branch-tail frame check.** Shadow maxima include non-tail nested calls beneath accumulated tail ancestors. They are compared to separate direct open-frame controls on H4/H6, and H8's direct let-only model stops at 1,024 rather than returning.\n")
print("| Offer | Ordinary branch-aware depth | Let-only depth without stop | No direct self-call reuses depth without stop |")
print("|---|---:|---:|---:|")
for n in (4,6,8):
    d=get(f"H{n}")
    s=d["unbounded_counterfactual_frames_at_def_activation"]
    print(f"| H{n} | {d['frames']:,} | {s['let-only'][0]:,} | {s['off'][0]:,} |")
print("\nThe per-offer JSON files give deciles, by-kind byte counts, the exact last model row on each observer and all one-axis refusal facts. The compact array stream in the other files is a separate, not interchangeable byte convention.")
