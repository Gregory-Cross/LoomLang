"""Recheck the page's eight source-bound rows, one shared slot per offer."""
import pathlib,sys,fcntl
from run import run
from jobs import build,raw
p=pathlib.Path(__file__).resolve().parent
expected={('digits10','A4'):(86081,9913),('digits10','B4'):(706,63),('powmod','A4'):(16898,1236),('powmod','B4'):(1949,132),('testset','A4'):(10381,1325),('testset','B4'):(444,69),('lex','A4'):(3828,263),('lex','B4'):(178,2)}
for job in ('digits10','powmod','testset','lex'):
 for arm in ('A4','B4'):
  d,_=build(job,32,arm)
  assert (p/'page-programs'/f'{job}-32-{arm}.json').read_bytes()==raw(d)
  with open(sys.argv[2],'r') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   v=run(sys.argv[1],job,32,arm,'base')
  assert v['status']=='COMPLETE' and v['answer_match'],v['status']
  assert (v['W'],v['C'])==expected[job,arm], 'stale documentation row'
  print(job,arm,v['W'],v['C'],v['record_bytes'],v['seconds'],v['peak_rss_kib'],flush=True)
