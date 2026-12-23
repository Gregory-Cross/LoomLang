"""Structural check of tutorial's actual shown replay output lines against recorded logs."""
import pathlib,json,re
p=pathlib.Path(__file__).resolve().parent
s=(p/"FIRST-PROGRAM.md").read_text()
assert len(s.splitlines())<=250
logs=(p/"page-commands.log").read_text().splitlines()+(p/"practice.log").read_text().splitlines()
excerpts=[]
for line in s.splitlines():
 if re.match(r"(hello|cut|list-add|rules|rules-fallback|search|search-odd) (ordinary|linked-exact):",line):
  assert line in logs,line
  excerpts.append(line)
assert len(excerpts)==8,len(excerpts)
assert '{"available":[0,0],"later_readable_state":{},"public_actions":[],"selected_debit":[0,0],"stop":{"axis":"work"}}' in logs
assert (p/"negative.log").read_text().endswith("exit=1\n")
raw=(p/"runs/hello-linked-exact.jsonl").read_text().splitlines()
r=json.loads(raw[1]);assert [r[k] for k in ("event_debit","committed_pair","settled")]==[[1,0],[2,0],[0,0]]
print("Page",len(s.splitlines()),"lines, all",len(excerpts),"shown replay summary lines found exactly, practice and negative pass, actual selected sample excerpt checked")
