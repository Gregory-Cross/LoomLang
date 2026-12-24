import pathlib,lzma,json,csv,hashlib,collections,time,sys
from check_shape import check_line
p=pathlib.Path('work/compiler/m2/editions/E4/tests');s=json.load(open(sys.argv[1]));expected={(r['name'],r['observer']):r for r in csv.DictReader((p/'expected.tsv').open(),delimiter='\t')};n=0;bad=0;badrows=0;counts=collections.Counter();start=time.monotonic()
for name,obs,text in map(json.loads,lzma.open(p/'records.jsonl.xz','rt')):
 b=text.encode();r=expected[name,obs];assert len(b)==int(r['bytes']) and hashlib.sha256(b).hexdigest()==r['sha256'];n+=1;good=True
 for i,l in enumerate(b.splitlines(keepends=True),1):
  ok,msg=check_line(s,l);counts[ok]+=1
  if not ok:
   good=False;badrows+=1
   if badrows<50:print(json.dumps(dict(name=name,observer=obs,line=i,reason=msg,sha256=hashlib.sha256(l).hexdigest())),flush=True)
 bad+=not good
print(json.dumps(dict(offers=n,bad_offers=bad,lines_yes=counts[True],lines_no=counts[False],seconds=round(time.monotonic()-start,3))),file=sys.stderr)
