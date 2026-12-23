from pathlib import Path
exec((Path(__file__).resolve().parent/'test.py').read_text().split('docs=[]')[0])
d=read('rules');c=emit(d).decode();prev=subject(d)
d['program']['definitions']['f']['rules'][1]['patterns']=[['con','tag',1,[['var','x']]]]
assert prev in c;c=c.replace(prev,subject(d))
c=c.replace('tags_6[]={{3,0},{0,0}}','tags_6[]={{3,0},{3,1},{0,0}}')
c=c.replace('tags_6+1,0,1,','tags_6+1,1,1,').replace('tags_6+1,0,0,NULL','tags_6+2,0,0,NULL')
log('RESTRICTED',dict(source=sha(c.encode()),old=both(d,c.encode())[0],new=both(d,c.encode())[1]))
(W/'restricted.c').write_text(c); (W/'restricted.json').write_bytes(a1_emit.written(d))
