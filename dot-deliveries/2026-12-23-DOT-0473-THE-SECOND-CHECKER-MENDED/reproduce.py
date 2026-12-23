import pathlib,json,sys,re,hashlib,importlib.util
Q=pathlib.Path(__file__).resolve().parent.parent;I=Q/'inputs';D=Q/'delivery';G=Q/'blind-goods'
P=next((I/'cloud-deliveries').glob('*compiled-certificate'))/'certify/certify.py'
sys.path.insert(0,str(I/'compiler/m2/machine'))
import a1_emit,a2_subject
def load(p):
 s=importlib.util.spec_from_file_location('check',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def read(n):return json.loads((G/(n+'.json')).read_text()),(G/(n+'.c')).read_text()
def rowdest(c,name,new):
 a=c.splitlines(True)
 for i,l in enumerate(a):
  if l.startswith('{"') and l.split(',')[1]=='"'+name+'"':
   t=l.split(',');t[12]=str(new);a[i]=','.join(t);return ''.join(a)
 raise ValueError(name)
def replace(c,a,b):
 assert c.count(a)==1,(a,c.count(a));return c.replace(a,b,1)
def cases():
 d,c=read('self');s=rowdest(c,'d.k',0);s=replace(s,'if(!a1_release(r,&f,0,false)) return M1_INVALID;\nif(!a1_jump(r,&f,5))','if(!a1_jump(r,&f,5))');s=replace(s,'if(!a1_step(r,&f,4)) goto stop;','if(!a1_release(r,&f,0,false)) return M1_INVALID;\nif(!a1_step(r,&f,4)) goto stop;')
 yield 'a-single',d,s
 dc,_=read('cross'); dc['program']['definitions']['f']['sites']['m']=['literal','one'];dc['program']['definitions']['f']['sites']['n']=['literal','five']; cb,_=a1_emit.emit(a1_emit.written(dc),'production');c=cb.decode()
 s=rowdest(rowdest(c,'f.m',1),'f.n',0)
 s=replace(s,'if(!a1_release(r,&f,1,false)) return false;\nif(!a1_release(r,&f,0,false)) return false;\nif(!a1_jump(r,&f,9))','if(!a1_jump(r,&f,9))')
 s=replace(s,'if(!a1_step(r,&f,7)) goto stop;','if(!a1_release(r,&f,1,false)) return false;\nif(!a1_release(r,&f,0,false)) return false;\nif(!a1_step(r,&f,7)) goto stop;')
 yield 'a-cross',dc,s
 d,c=read('self');lines=c.splitlines(True)
 i=next(i for i,l in enumerate(lines) if l.startswith('{"x","d.x"'))
 assert lines[i+1].startswith('{"zero","d.zero"');lines[i],lines[i+1]=lines[i+1],lines[i];s=''.join(lines)
 s=s.replace('args_3[]={1,2}','args_3[]={2,1}').replace('written[]={2,4,0}','written[]={1,4,0}')
 s=s.replace('a1_step(r,&f,1)) goto stop;\nif(!a1_step(r,&f,2))','a1_step(r,&f,2)) goto stop;\nif(!a1_step(r,&f,1))')
 yield 'b-order',d,s
 yield 'c-declaration',d,c.replace('int b;\n','',1)
 yield 'c-case-outside',d,c.replace('const char *a1_empty(size_t i,bool read) {\n','const char *a1_empty(size_t i,bool read) {\ncase 99:\n',1)
 yield 'c-unused-array',d,c.replace('static const node nodes[]={','static const size_t args_999[]={1};\nstatic const node nodes[]={',1)
 yield 'c-unused-prototype',d,c.replace('static __attribute__((noinline)) m1_status root(run *r) {','static bool definition_999(run *,activation *,size_t,cell *);\nstatic __attribute__((noinline)) m1_status root(run *r) {',1)
 yield 'd-unbound',d,c
def digest(d):return hashlib.sha256(a2_subject.record(d)).hexdigest()
if __name__=='__main__':
 m=load(pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else P)
 out=[]
 for n,d,c in cases():
  want=None if n=='d-unbound' else digest(d);x=m.check(d,c.encode(),want);out.append(dict(id=n,subject=want,ok=x[0],reason=x[1],doc_sha256=hashlib.sha256(a1_emit.written(d)).hexdigest(),c_sha256=hashlib.sha256(c.encode()).hexdigest()))
  print(json.dumps(out[-1]))
 for name in ('self','cross','deep','shared','rules'):
  d,c=read(name);print(json.dumps(dict(id='good-'+name,ok=m.check(d,c.encode(),digest(d)))))
