import sys,json,pathlib,copy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import gallery
p=pathlib.Path(sys.argv[1]);ev=pathlib.Path(sys.argv[2]);lock=pathlib.Path(sys.argv[3]);out=p/'work/runs';out.mkdir(exist_ok=True)
panel=json.loads((p/'delivery/SUPPLEMENT.json').read_text())
for r in panel:
 key=r['key'];d=json.loads((p/'delivery/examples'/f'{key}.json').read_text())
 z=gallery.run(r['checker'],d,ev,lock,record=out/(key+'.jsonl'),start=out/(key+'.start.json'))
 print(json.dumps({**r,**z,'match':z['status']==r['expect']},ensure_ascii=False),flush=True)
