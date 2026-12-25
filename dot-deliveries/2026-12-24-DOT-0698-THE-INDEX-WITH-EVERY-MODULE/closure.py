import pathlib,sys,re,json
T=pathlib.Path(sys.argv[1]);roots=[T/'code',T/'extension',*[T/'source/reference/lean'/x for x in ['E4-shelf','E4','E3-shelf','E3']]]
seen=set();order=[];missing=set()
def go(n):
 if n in seen:return
 seen.add(n); rel=n.replace('.','/')+'.lean';p=next((r/rel for r in roots if (r/rel).is_file()),None)
 if not p:
  if n not in ('Lean','Init','Std') and not n.startswith(('Lean.','Init.','Std.')):missing.add(n)
  return
 for d in re.findall(r'(?m)^import ([A-Za-z0-9_.]+)',p.read_text()):go(d)
 order.append(n)
for n in sys.argv[2:]:
 seen.clear();order.clear();missing.clear();go(n);print(json.dumps(dict(target=n,modules=order,missing=sorted(missing))))
