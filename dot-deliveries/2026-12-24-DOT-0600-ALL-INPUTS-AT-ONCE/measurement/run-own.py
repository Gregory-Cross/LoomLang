"""Read a typed [wire_count, comparator_list] JSON and run the exact E4 source."""
import argparse,json
from pathlib import Path
from measure import run
def bits(x):return max(1,x.bit_length())
def bound(n,s):
 N=1<<n;D=N+n+bits(s)+8
 E=34500*(n+1)**2*(s+1)+1
 return E*(20*D+32*bits(8*D+8)+64), E*(2*D+4)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('input',type=Path);p.add_argument('evaluator',type=Path);p.add_argument('lock',type=Path)
 p.add_argument('--grant',nargs=2,type=int,default=[10**12,10**10])
 a=p.parse_args();x=json.loads(a.input.read_bytes())
 # JSON representation is natural/list only; reject booleans/negative host objects.
 def valid_data(v):return type(v) is int and v>=0 or type(v) is list and all(map(valid_data,v))
 if not valid_data(x):p.error('input consists only of nonnegative integers and lists')
 try:r=run(x,'own',None,a.evaluator.resolve(),a.lock.resolve(),a.grant)
 except TimeoutError:p.exit(3,'shared lock timed out before launch\n')
 print(json.dumps(r,ensure_ascii=False))
 return 0 if r['complete'] else 3
if __name__=='__main__':raise SystemExit(main())
