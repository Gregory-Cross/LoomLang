import pathlib, csv, collections, json, re, hashlib
d=pathlib.Path(__file__).resolve().parent
load=lambda n:list(csv.DictReader((d/n).open(encoding="utf8"),delimiter="\t"))
ob=load("OBLIGATIONS.tsv");mp=load("OBLIGATION-MAP.tsv");gr=load("CHECK-GROUPS.tsv")
assert len(ob)==len(mp)==72 and [r["id"] for r in ob]==[r["id"] for r in mp]
assert len(gr)==65 and len({x["id"] for x in gr})==65
ids={x["id"] for x in gr}
assert all(set(x["group_ids"].split())<=ids for x in mp)
assert all(x["status"] in "DCLO" for x in mp)
assert dict(collections.Counter(x["status"] for x in mp))==dict(D=24,C=29,L=18,O=1)
manifest=json.loads((d.parent/"public-inputs.json").read_text())
listed=[(d.parent/"inputs"/f["path"]) for f in manifest["files"]]
for p,x in zip(listed,manifest["files"]): assert hashlib.sha256(p.read_bytes()).hexdigest()==x["sha256"]
# Only source line range references. Inventory uses precise line numbers; source-map location may cite
# only a coarse span. Confirm every matched range begins and ends on listed source lines.
byname={p.name:len(p.read_text(encoding="utf-8").splitlines()) for p in listed}
ranges=0
for table,col in [(mp,"source subject (listed files)"),(gr,"file and lines")]:
 for row in table:
  for m in re.finditer(r"([A-Za-z0-9_]+\.(?:py|c|h)):(\d+)-(\d+)",row[col]):
   n,lo,hi=m.group(1),int(m.group(2)),int(m.group(3))
   assert n in byname and 1<=lo<=hi<=byname[n],(row["id"],n,lo,hi)
   ranges+=1
assert len(load("CHECK-SITES.tsv"))==1699
assert len(load("SOURCE-FUNCTIONS.tsv"))==336
assert len(load("LITERAL-COUNTS.tsv"))==99
for line in (d/"FREEZE.sha256").read_text().splitlines()[:2]:
 h,path=line.split(maxsplit=1)
 assert hashlib.sha256((d/pathlib.Path(path).name).read_bytes()).hexdigest()==h
print("24 listed blob hashes; freeze unchanged; 72 mapped rows; 65 groups;",ranges,"source range references within file lengths; status count agrees. Inventory 1699 sites/336 functions/99 containers. This is packet consistency, no project test.")
