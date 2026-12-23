"""Frozen static source-only mutations from the supplied blind goods.
No execution of generated C, compilation, checker access or runtime assumptions.
"""
from pathlib import Path
import json,hashlib,collections
HERE=Path(__file__).resolve().parent
G=HERE.parent/'blind-goods'
specs={}
def put(base,cat,reason,*edits):
    specs.setdefault(base,[]).append((cat,reason,edits))
# Each edit is (one-based line, old substring, new substring).
# A newline inside replacement is an insertion; anchors read from original.
p=lambda c,r,*e: put('self',c,r,*e)
p('tail','tail jump precedes clearing old parameter slots',(47,'if(!a1_release(r,&f,1,false)) return M1_INVALID;','if(!a1_jump(r,&f,5)) goto stop;'),(49,'if(!a1_jump(r,&f,5)) goto stop;','if(!a1_release(r,&f,1,false)) return M1_INVALID;'))
p('tail','tail preparation occurs before argument production',(45,'if(!a1_step(r,&f,4)) goto stop;','if(!a1_tail(r,&f,5)) goto stop;'),(46,'if(!a1_tail(r,&f,5)) goto stop;','if(!a1_step(r,&f,4)) goto stop;'))
p('tail','recursive argument is incorrectly the comparison zero occurrence, not k',(10,'{4}','{2}'))
p('tail','recursive formal metadata names unrelated f.n',(8,'"d.p"','"f.n"'))
p('row-order','zero occurrence and local occurrence table rows swapped',(19,'{"x","d.x",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},','{"zero","d.zero","zero",LITERAL,0,0,3,2,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},'),(20,'{"zero","d.zero","zero",LITERAL,0,0,3,2,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},','{"x","d.x",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},'))
p('row-order','comparison operands obtained in reverse order',(37,'&f,1','&f,2'),(38,'&f,2','&f,1'))
p('tail','k literal wrong; recursive call now uses one rather than zero',(22,'"zero"','"one"'))
p('row-order','case arm recognizes tag 1 instead of 2',(12,'{{2,1,','{{1,1,'))
p('digest','digest first digit wrong',(27,'"6a9f','"7a9f'))
p('size-bound','ticket storage declaration differs from specified image bound',(2,'[7]','[8]'))
p('declaration','unexpected declared choice despite empty start declarations',(14,'{{NULL,NULL}}','{{"tag","2"},{NULL,NULL}}'))
p('unused-table','extraneous unused static table not emitted for start',(16,'static const char *const spoiled[]={NULL};','static const char *const spoiled[]={NULL};\nstatic const size_t unused_probe[]={2,0};'))
p=lambda c,r,*e: put('cross',c,r,*e)
p('tail-cross','root argument order reversed in crossing pass vector',(82,'{frame[1],frame[2]}','{frame[2],frame[1]}'))
p('tail-cross','callee receives x and y in reversed order while index mapping remains crossed',(41,'&f,0,pass+0','&f,0,pass+1'),(42,'&f,1,pass+1','&f,1,pass+0'))
p('tail-cross','callee receive evaluation order reversed',(41,'&f,0,pass+0','&f,1,pass+1'),(42,'&f,1,pass+1','&f,0,pass+0'))
p('tail-cross','tail arg index metadata reverses requested (y,x) order',(11,'{7,8}','{8,7}'))
p('tail-cross','m reads x in place of y',(26,'"f",NULL,0,1,3','"f",NULL,0,0,3'))
p('tail-cross','n reads y in place of x',(27,'"f",NULL,0,0,4','"f",NULL,0,1,4'))
p('tail-cross','formal vector order reversed',(8,'{"f.x","f.y"}','{"f.y","f.x"}'))
p('tail-cross','tail open staged after first argument instead of before',(53,'if(!a1_open(r,&f,9)) goto stop;','if(!a1_step(r,&f,7)) goto stop;'),(54,'if(!a1_step(r,&f,7)) goto stop;','if(!a1_open(r,&f,9)) goto stop;'))
p('row-order','compare step operands in reversed order',(46,'&f,4','&f,5'),(47,'&f,5','&f,4'))
p('digest','digest wrong first digit',(32,'"016b','"116b'))
p('size-bound','sets array allocated at wrong declared bound, image unchanged',(5,'[2]','[3]'))
p('unused-table','unrequested unused formal-index metadata',(17,'static const char *const spoiled[]={NULL};','static const char *const spoiled[]={NULL};\nstatic const size_t unused_formal[]={1,0};'))
p=lambda c,r,*e: put('deep',c,r,*e)
p('tail-cross','callee activation bound loses current prefix',(43,'.bound=r->prefix','.bound=0'))
p('tail-cross','callee activation origin visit made constant rather than current call visit',(43,'r->im->visits[call]','1'))
p('tail-cross','child depth recorded as caller depth rather than next level',(43,'caller->level+1','caller->level'))
p('tail-cross','recursion argument refers to literal one instead of subtraction result',(12,'{9}','{8}'))
p('row-order','subtraction operand order reversed',(11,'{7,8}','{8,7}'))
p('row-order','sum replaces add with subtraction',(32,'NULL,ADD,','NULL,SUB,'))
p('row-order','base-case literal returns one instead of zero',(33,'"f.z","zero"','"f.z","one"'))
p('row-order','analysis selects wrong order tag',(15,'{{2,1,','{{1,1,'))
p('digest','digest wrong final digit',(36,'0c1c9"','0c1c8"'))
p('size-bound','actual subject array differs from bound in image',(7,'[63]','[64]'))
p('declaration','unrequested declared local choice entry',(17,'{{NULL,NULL}}','{{"tag","2"},{NULL,NULL}}'))
p('unused-table','extraneous unused written-occurrence list',(19,'static const char *const spoiled[]={NULL};','static const char *const spoiled[]={NULL};\nstatic const size_t unused_written[]={4,8,12,0};'))
p=lambda c,r,*e: put('shared',c,r,*e)
p('row-order','duplicate local occurrence mapped to own index instead of shared first occurrence',(12,'{0,1,2,3,4,4,6,7}','{0,1,2,3,4,5,6,7}'))
p('row-order','first shared occurrence mapped to second occurrence instead of first',(12,'{0,1,2,3,4,4,6,7}','{0,1,2,3,5,4,6,7}'))
p('row-order','shared occurrence name differs for second edge despite same source site',(19,'"s","d.s"','"s2","d.s2"'))
p('row-order','second local read occurrence bound to original parameter instead of let',(19,'"d",NULL,0,1,6','"d",NULL,0,0,6'))
p('row-order','repeated occurrence acquisition order reversed even with equal numeric values',(36,'&f,4','&f,5'),(37,'&f,5','&f,4'))
p('row-order','first add operand position order reversed despite commutative result',(5,'{1,2}','{2,1}'))
p('row-order','second add references first repeated site twice and loses second edge',(6,'{4,5}','{4,4}'))
p('row-order','let body changes second add to subtract',(20,'NULL,ADD,','NULL,SUB,'))
p('digest','digest wrong initial digit',(23,'"3d2b','"4d2b'))
p('size-bound','ticket array declaration increases bound but image remains fixed',(2,'[9]','[10]'))
p('declaration','extraneous declaration contradicts empty declaration list',(9,'{{NULL,NULL}}','{{"tag","2"},{NULL,NULL}}'))
p('unused-table','adds unrelated unused shared-first table',(11,'static const char *const spoiled[]={NULL};','static const char *const spoiled[]={NULL};\nstatic const size_t unused_first[]={0,1,2};'))
p=lambda c,r,*e: put('rules',c,r,*e)
p('declaration','declared tag arity changed from 2 to 3',(14,'{"tag","2"}','{"tag","3"}'))
p('declaration','effective choice table tag arity disagrees with declaration',(15,'{"tag","2"}','{"tag","3"}'))
p('declaration','effective choice table renames declared tag',(15,'{"tag","2"}','{"wrong","2"}'))
p('row-order','wrong constructor case tag for first rule head (0 changed to 1)',(11,'{{3,0},{0,0}}','{{3,1},{0,0}}'))
p('row-order','rule head order swapped; catch-all precedes constructor row',(12,'{tags_6+0,1,1,"f.r0.x"},{tags_6+1,0,1,"f.r1.x"}','{tags_6+1,0,1,"f.r1.x"},{tags_6+0,1,1,"f.r0.x"}'))
p('row-order','rule body mapping reverses rule priority association',(10,'{4,5}','{5,4}'))
p('row-order','generated first and second branch body execution swapped',(40,'&f,4','&f,5'),(43,'&f,5','&f,4'))
p('row-order','first constructor binder has wrong declared identity',(12,'"f.r0.x"','"f.r1.x"'))
p('row-order','constructed argument case changes tag 1 to 0 against input',(21,'NULL,0,3,1,NULL,NULL','NULL,0,3,0,NULL,NULL'))
p('digest','digest wrong first digit',(27,'"caf4','"daf4'))
p('size-bound','ticket bound increased but image count unchanged',(2,'[8]','[9]'))
p('unused-table','extraneous unused ruled table with identical row',(17,'static const size_t ruled[]={6};','static const size_t ruled[]={6};\nstatic const size_t unused_ruled[]={6};'))
def digest(x): return hashlib.sha256(x).hexdigest()
manifest=[]
for base, s in specs.items():
    origin=(G/(base+'.c')).read_bytes()
    start=(G/(base+'.json')).read_bytes()
    lines=origin.decode().splitlines(keepends=True)
    assert len(s)==12
    for i,(cat,reason,edits) in enumerate(s,1):
        out=lines[:]
        for n, old,new in edits:
            assert out[n-1].count(old)==1,(base,i,n,old,out[n-1])
            out[n-1]=out[n-1].replace(old,new,1)
        raw=''.join(out).encode()
        name=f'{base}-{i:02d}'
        assert raw != origin
        (HERE/(name+'.c')).write_bytes(raw)
        manifest.append({'id':name,'base':base,'category':cat,'expected_reason':reason,'baseline_sha256':digest(origin),'start_sha256':digest(start),'mutant_sha256':digest(raw),'mutant':name+'.c','edits':[{'line':n,'old':old,'new':new} for n,old,new in edits]})
assert len(manifest)==60 and len({x['mutant_sha256'] for x in manifest})==60
(HERE/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(len(manifest), collections.Counter(x['category'] for x in manifest))
