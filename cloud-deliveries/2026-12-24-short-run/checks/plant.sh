# one wrong line in the C runtime of a copy of the note tree, or in the command
cd $S; for f in price answer steps missing place ending exit0; do rm -rf p-$f; mkdir -p p-$f/compiler; cp -a note/compiler/m2 p-$f/compiler/ 2>/dev/null; done
R=compiler/m2/runtime
sed -i 's/r->spent.w+=e->request.w; r->spent.c+=e->request.c;/r->spent.w+=e->request.w+(r->prefix==3); r->spent.c+=e->request.c;/' p-price/$R/a1_runtime.c
python3 - <<'P'
import os,re
S=os.environ['S']; R='/compiler/m2/runtime/'
def sub(t,f,a,b):
    p=S+'/p-'+t+R+f; s=open(p).read(); assert s.count(a)==1,(t,a,s.count(a)); open(p,'w').write(s.replace(a,b))
# the lowest digit of each sum is turned
sub('answer','a1_runtime.c','    if (!(add?nat_add(&b->n,&x->n,&y->n):nat_sub_floor(&b->n,&x->n,&y->n)) ||','    bool made_=add?nat_add(&b->n,&x->n,&y->n):nat_sub_floor(&b->n,&x->n,&y->n); if (b->width!=1 && b->n.count) b->n.limbs[0]^=(width>1);\n    if (!made_ ||')
sub('steps','a1_note.h','(unsigned long long)r->prefix)','(unsigned long long)r->prefix+1)')
sub('missing','a1_note.h','e->state==WORK?e->deficit.w:e->deficit.c','(e->state==WORK?e->deficit.w:e->deficit.c)+1')
sub('place','a1_note.h','r->end.visit=r->im->visits[e->i]','r->end.visit=r->im->visits[e->i]+1')
sub('ending','a1_note.h','r->stop==AFTER?"commit":r->end.before','r->stop==AFTER?"hold":r->end.before')
p=S+'/p-exit0/compiler/m2/integration/child.c'; s=open(p).read(); assert s.count('return 5;')==1; open(p,'w').write(s.replace('return 5;','return 0;'))
P
