import pathlib,json,sys,copy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import gallery
failed=False
import builtins
def print(line,**kwargs):
 global failed
 try: failed=failed or json.loads(line).get('match') is False
 except (ValueError,TypeError,AttributeError):pass
 builtins.print(line,**kwargs)
p=pathlib.Path(sys.argv[1]);out=p/'work/runs';ev=pathlib.Path(sys.argv[2]);lock=pathlib.Path(sys.argv[3])
rows=list(map(json.loads,(p/'delivery/PANEL-RUN.log').read_text().splitlines()))
for r in rows:
 k=r['key'];d=gallery.load((out/(k+'.start.json')).read_bytes());b=(out/(k+'.jsonl')).read_bytes()
 assert gallery.sha(b)==r['record_sha256'] and gallery.sha(gallery.raw(d))==r['input_sha256']
 try:status,price,E,message=gallery.validate_record(b,d,r['expected']);match=status==r['status'] and price==r['price'] and E==r['paid_events']
 except (ValueError,TypeError,KeyError,IndexError,RecursionError) as e:status='REFUSED_RECORD';match=False;message=str(e)
 print(json.dumps(dict(key=k,status=status,match=match,message=message)),flush=True)

sys.exit(1 if failed else 0)
