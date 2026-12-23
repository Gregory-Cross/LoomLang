"""Branch-specific controls; import draw's function definitions without re-running generator via exec prefix? avoid: standalone."""
import pathlib,json,hashlib,sys
q=pathlib.Path(sys.argv[1]);rows=[]
for j in range(60):
 n=2+j%10;sites={'r':['case_of','sub','choice',[[i,f'b{i}']for i in range(n)],None],'sub':['case','choice',n-1,'v'],'v':['local','d.p']}
 sites.update({f'b{i}':['literal','n']for i in range(n)})
 d=dict(batch='DOT0378',start=f'B{j:02}',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K',hash='H',profile='a3b-pair'),export='b',program='branch',schedule='no-external-interruption',scope='serial-root'),pool={'n':2},admissions={'h':'n'},offered=['h'],grant={'W':10000,'C':10000},declarations={'choice':n},program={'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':sites}}},selection=['d','entry',1],builtin_pool=[])
 k=j%6
 if k==1:sites['r'][3][-1][0]=0
 if k==2:sites['r'][3][-1][0]=0;sites['r'][3][-2][0]=0
 if k==3:sites['r'][3][-1][0]=n
 if k==4:sites['r'][2]='unknown';sites['r'][3][-1][0]=0
 if k==5:sites['r'][3][-1][0]=0;sites['r'][4]='otherwise';sites['otherwise']=['literal','n']
 wire=json.dumps(d,ensure_ascii=False,separators=(',',':'))
 rows.append(dict(id=d['start'],tag=['valid','duplicate','double-duplicate','range','unknown+duplicate','duplicate+else'][k],wire=wire,sha256=hashlib.sha256(wire.encode()).hexdigest()))
(q/'draw/branches.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n'for r in rows))
