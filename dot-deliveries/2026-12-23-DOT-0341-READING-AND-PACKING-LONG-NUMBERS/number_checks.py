from run_common import *
sys.set_int_max_str_digits(0)
def test_values():
 i=0
 for base in (2,10):
  for k in range(1,1001):
   for off in (-2,-1,0,1,2):
    yield f'A-{i:05}',base**k+off,dict(base=base,k=k,offset=off)
    i+=1
vals=list(test_values());assert len(vals)==10000
def bits(n):return format(n,'b')[::-1] if n else ''
def cases(group):
 decimal=b''.join((str(n)+'\n').encode() for _,n,_ in group)
 binary=b''.join((bits(n)+'\n').encode() for _,n,_ in group)
 expected_read=[("ok:"+bits(n)).encode() for _,n,_ in group]
 expected_pack=[(str(n)+"|"+bits(n)).encode() for _,n,_ in group]
 measurements={}
 for family,arms,data,expect in [('read',['r0','r1','r2'],decimal,expected_read),('pack',['p0','p1','p2'],binary,expected_pack)]:
  for arm in arms:
   st,b,e=capture([str(BIN),family,arm],data)
   ls=b.splitlines();complete=st['exit']==0 and not st['capped'] and not e and len(ls)==len(group)
   measurements[arm]=(st,b,e,ls,complete,expect)
 for i,(id,n,meta) in enumerate(group):
  row=dict(id=id,metadata=meta,bits=max(1,n.bit_length()),decimal_sha256=sha(str(n).encode()),binary_sha256=sha(bits(n).encode()),arms={})
  for arm,(st,b,e,ls,complete,exp) in measurements.items():
   row['arms'][arm]=dict(**st,complete=complete,exact=complete and ls[i]==exp[i],actual_sha256=sha(ls[i]) if complete else None,expected_sha256=sha(exp[i]),batch_stdout_sha256=sha(b),batch_stdout_bytes=len(b),stderr_sha256=sha(e))
  yield row
def edge_controls():
 # Independent lexical errors by raw bytes; exact old priority.
 strings=['','0','00','01','09','0a','0x','0 1','00x','123','10','1000000000','9'*40,'0000000000000000000000000000001','+1','-1',' 1','1 ','1\t2','1x','x1','１２','١','0é','12é','0\t','01x']
 raw=b''.join(s.encode('utf8')+b'\n' for s in strings)
 def val(s):
  b=s.encode('utf8')
  if not b:return 'empty'
  if len(b)>1 and b[0]==48 and 48<=b[1]<=57:return 'leading_zero'
  for i,x in enumerate(b):
   if not 48<=x<=57:return f'non_digit:{i}'
  return 'ok:'+str(int(s))
 exp=[val(s) for s in strings];reader_exp=['ok:'+bits(int(s)) if v.startswith('ok:') else 'invalid' for s,v in zip(strings,exp)]
 out=[]
 for mode,arms,expected in [('decode',['nat1','nat2'],exp),('read',['r0','r1','r2'],reader_exp)]:
  for arm in arms:
   st,b,e=capture([str(BIN),mode,arm],raw)
   got=b.decode().splitlines();out.append(dict(mode=mode,arm=arm,input=strings,expected=expected,actual=got,status=st,exact=got==expected and st['exit']==0 and not e and not st['capped']))
 binary=['','0','00000','1'+'0'*29,'1'+'0'*30,'1'+'0'*31,'0'*29+'1'+'0'*60,'0'*30+'1'+'0'*90,'101'+'0'*90,'100010000010'+'0'*60,'0'*120,'1'*30+'0'*30+'1'*30+'0'*60]
 expected=[]
 for s in binary:
  n=sum((c=='1')<<i for i,c in enumerate(s));expected.append(str(n)+'|'+bits(n))
 data=b''.join(s.encode()+b'\n' for s in binary)
 for arm in ['p0','p1','p2']:
  st,b,e=capture([str(BIN),'pack',arm],data);got=b.decode().splitlines()
  out.append(dict(mode='pack',arm=arm,input=binary,expected=expected,actual=got,status=st,exact=got==expected and st['exit']==0 and not e and not st['capped']))
 (WORK/'edge-controls.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
 log=WORK/'numbers.jsonl';done={r['id'] for r in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
 pending=[v for v in vals if v[0] not in done]
 with log.open('a',buffering=1) as f:
  for g in groups([pending[i:i+32] for i in range(0,len(pending),32)]):
   for r in cases(g):f.write(json.dumps(r,separators=(',',':'))+'\n')
 if not (WORK/'edge-controls.json').exists():
  with LOCK.open('ab') as l:
   fcntl.flock(l,fcntl.LOCK_EX);edge_controls()
