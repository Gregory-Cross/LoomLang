import sys,json,pathlib,copy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import gallery
failed=False
import builtins
def print(line,**kwargs):
 global failed
 try: failed=failed or json.loads(line).get('match') is False
 except (ValueError,TypeError,AttributeError):pass
 builtins.print(line,**kwargs)
p=pathlib.Path(sys.argv[1]);ev=pathlib.Path(sys.argv[2]);lock=pathlib.Path(sys.argv[3]);out=p/'work/runs';out.mkdir(exist_ok=True)
panel=json.loads((p/'delivery/SUPPLEMENT.json').read_text())
for r in panel:
 key=r['key'];d=json.loads((p/'delivery/examples'/f'{key}.json').read_text())
 z=gallery.run(r['checker'],d,ev,lock,record=out/(key+'.jsonl'),start=out/(key+'.start.json'))
 print(json.dumps({**r,**z,'match':z['status']==r['expect']},ensure_ascii=False),flush=True)

sys.exit(1 if failed else 0)
