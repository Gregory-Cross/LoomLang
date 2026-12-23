"""Reads the probe image makes in phase RuleSelection, against the accesses listed in the row. usage: probe_reads.py PROBE_BINARY"""
import json, subprocess, sys
from check_bytes import *
tot=collections.Counter()
for rules,vs,pool in list(large(7,40,3)):
    for a in vs:
        d=document(rules,a,pool); h=json.dumps(d,ensure_ascii=False,separators=(",",":")).encode().hex()
        r=subprocess.run([sys.argv[1],"T/t","ordinary","program",h],capture_output=True)
        reads=[json.loads(l)["read"] for l in r.stderr.splitlines() if b'"read":' in l]
        rs=[x for x in reads if x.get("phase")=="RuleSelection"]
        if tot["runs"]==0: print(rs[:2])
        _,n=scan_row(rules,a,pool,d)
        _,m=Tree(rules).row(a,pool,d)
        tot["runs"]+=1; tot["probe reads in RuleSelection"]+=len(rs); tot["row accesses"]+=n; tot["equal per run"]+=len(rs)==n; tot["tree header reads"]+=m
print(dict(tot))
