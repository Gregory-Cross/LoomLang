#!/usr/bin/env python3
"""Run into caller's fresh directory, verify every archived evidence byte.
Does not rewrite MINIMAL.json, change its member ordering, or write archive."""
from pathlib import Path
import argparse,hashlib,subprocess,sys
p=argparse.ArgumentParser()
p.add_argument('public_sources',type=Path)
p.add_argument('fresh_output',type=Path)
a=p.parse_args()
pack=Path(__file__).resolve().parent
if (a.fresh_output.resolve()==pack or
    pack in a.fresh_output.resolve().parents or a.fresh_output.exists()):
 raise SystemExit('fresh replay output must be outside the published packet and nonexistent')
arc=pack/'evidence'
initial={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in arc.iterdir() if x.is_file()}
subprocess.run([sys.executable,'-B',str(pack/'score_b8.py'),str(a.public_sources),str(a.fresh_output)],check=True)
actual={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in a.fresh_output.iterdir() if x.is_file()}
retained={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in arc.iterdir() if x.is_file()}
assert initial==retained,initial.keys()^retained.keys()
assert initial==actual,{n:[initial.get(n),actual.get(n)] for n in initial.keys()|actual.keys() if initial.get(n)!=actual.get(n)}
print('PASS: byte-identical fresh outputs ({} files); archive unchanged; MINIMAL SHA-256 {}.'.format(len(initial),actual['MINIMAL.json']))
