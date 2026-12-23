import pathlib,re,subprocess,resource,tempfile,json,hashlib
q=pathlib.Path(__file__).resolve().parents[1]; patch=(q/'delivery/limit.patch').read_text()
# Extract added definitions directly from the delivered patch (source not a reimplementation).
a=patch.index('+typedef enum { A4_LIMIT_NONE');b=patch.index('+#endif',a)
fn='\n'.join(l[1:] for l in patch[a:b].splitlines() if l.startswith('+'))
test=r'''
int main(void) {
 a4_limit_note n={0};
 a4_note(NULL,A4_LIMIT_RECORD,"d.e3",1); assert(n.kind==0);
 /* A failed write / planned stop has no detection call. */
 assert(n.kind==0);
 a4_note(&n,A4_LIMIT_QUOTE,"d.shift",2);
 a4_note(&n,A4_LIMIT_ACCOUNT,"d.later",3);
 assert(n.kind==A4_LIMIT_QUOTE && !strcmp(n.site,"d.shift") && n.visit==2);
 n=(a4_limit_note){0};
 a4_note(&n,A4_LIMIT_RECORD,"d.outer",3);
 assert(n.kind==A4_LIMIT_RECORD && !strcmp(n.site,"d.outer") && n.visit==3);
 return 0;
}'''
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
w=q/'state-work'; w.mkdir(exist_ok=True)
for label,src in [('correct',fn),('last',fn.replace('n && !n->kind','n')),('inner',fn.replace('{k,site,visit}','{k,"d.inner",visit}'))]:
 p=w/(label+'.c');p.write_text('#include <stdint.h>\n#include <assert.h>\n#include <string.h>\n'+src+test)
 cmd=['gcc','-std=c11',str(p),'-o',str(w/label)]
 r=subprocess.run(cmd,capture_output=True,timeout=20)
 if r.returncode==0:
  t=subprocess.run([str(w/label)],capture_output=True,timeout=10)
  print(json.dumps(dict(case=label,compile=r.returncode,exit=t.returncode,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest())))
 else: print(json.dumps(dict(case=label,compile=r.returncode)))
