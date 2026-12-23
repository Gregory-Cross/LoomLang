# set_endings.py SET : from the stored records of the decided names, which row each cut, stop and failure of the set ends at
import gzip,json,sys,collections,os
S=sys.argv[1]
recs=[json.loads(l) for l in gzip.open(os.path.join(S,'records-decided.jsonl.gz'),'rt',encoding='utf-8')]
seen=collections.defaultdict(set); rows=collections.Counter(); rowdoc=collections.defaultdict(set)
for name,obs,text in recs:
    L=[json.loads(x) for x in text.split('\n') if x]
    if L[-1]['kind']=='pre-entry':
        r=L[-1]['report']; loc=r['locus']['kind']; seen['report %s | %s | extras %s'%(r['cause'],loc,','.join(sorted(k for k in r if k not in('category','cause','detail','phase','subject','locus'))))].add(name); continue
    P=L[-1]['projection']; ev=[x for x in L if x['kind']=='private-event']
    doc=json.load(open(os.path.join(S,'documents',name+'.json')))
    def row(e):
        q=e.get('quote_rule') or ''
        w=e['event']; 
        d=doc['program']['definitions'][e['definition']]; 
        n=d['sites'].get(e['occurrence'],['entry'])
        k=n[1] if n[0]=='prim' else n[0]
        if k=='call': k+=' ruled' if 'rules' in doc['program']['definitions'][n[1]] else ' plain'
        return k+' '+json.dumps(e.get('requested'))
    if 'result' in P: v=P['result']; seen['return '+('natural' if isinstance(v,int) else 'tuple' if v[0]=='⟨' else 'none' if v=='option.0(⟨⟩)' else 'case')].add(name)
    elif 'failure' in P: seen['failure'].add(name)
    else:
        e=ev[-1]; st=e['terminal']['stop']
        cuts=sum(x.get('transition')=='analysis-subject-cut' for x in L)
        if 'axis' in P['stop']: seen['cut %s | %s | deficits %s | open %d'%(P['stop']['axis'],row(e),json.dumps(st.get('deficits',e.get('deficits'))),cuts)].add(name)
        else: seen['stop %s | %s | open %d'%(st['after'],row(e),cuts)].add(name)
    if 'intervention' or 1:
        s=doc['context']['schedule']
        if isinstance(s,dict) and 'cause' not in P.get('stop',{}): seen['schedule never reached, ends '+list(P)[0]].add(name)
    if obs=='linked-exact': seen['linked sample %s'%('zero' if P['selected_debit']==[0,0] or P['selected_debit']=={'W':0,'C':0} else 'taken')].add(name)
for k in sorted(seen): print(k,'|',len(seen[k]),*sorted(seen[k])[:4])
