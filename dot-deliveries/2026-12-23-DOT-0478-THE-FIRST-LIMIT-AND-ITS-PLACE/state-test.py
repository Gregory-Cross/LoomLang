from harness import *
# A standalone metadata model exercising the exact inline first-capture helper,
# without manufacturing allocation failures or executing malformed runtime images.
h=(S/'compiler/m2/runtime/a1.h').read_text()
f=h[h.index('static inline void note_limit'):h.index('static inline void current_limit')]
code='''#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
typedef struct {const char *first_limit,*limit_site; uint64_t limit_visit;} run;
'''+f+'''
static void check(run r,const char *reason,const char *site,uint64_t v) {
 assert((r.first_limit!=0)==(reason!=0));
 if(reason) assert(!strcmp(r.first_limit,reason)&&!strcmp(r.limit_site,site)&&r.limit_visit==v);
}
int main(void) {
 run r={0}; check(r,0,0,0); // healthy or failed write alone (no capture)
 note_limit(&r,"quote capacity","d.shift",2); note_limit(&r,"record bytes","d.outer",1);
 check(r,"quote capacity","d.shift",2);
 r=(run){0}; note_limit(&r,"record bytes","d.outer",1); check(r,"record bytes","d.outer",1);
 puts("3 state scenarios pass"); return 0;
}
'''
p=W/'state';p.mkdir(exist_ok=True)
for label,src in [('fixed',code),('last',code.replace('if (!r->first_limit)','if (1)')),('inner',code.replace('note_limit(&r,"record bytes","d.outer",1); check','note_limit(&r,"record bytes","d.inner",4); check')),('write',code.replace('check(r,0,0,0);','note_limit(&r,"transport","d.add",1); check(r,0,0,0);'))]:
 (p/'test.c').write_text(src)
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  b,_=command(['gcc','-std=c11','-O2','test.c','-o','test'],p,cap=15)
  a,_=command(['./test'],p,cap=5) if b['exit']==0 else ({},b'')
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 print(json.dumps({'case':label,'compile':b['exit'],'exit':a.get('exit'),'stdout_sha256':a.get('sha256'),'expected':0 if label=='fixed' else 'nonzero'}))
