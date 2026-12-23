"""Independent normalization from fresh record to old naming.
The input is the explicitly documented normalized schema, not E3 wire bytes.
"""
import json
def ref(name):return {'ref':list(name)}
def unref(r):assert set(r)=={'ref'};return tuple(r['ref'])
def initial(doc):
    pool=doc['pool']; install=set()
    def visit(l):
        if l in install:return
        install.add(l);v=pool[l]
        if type(v)==int:return
        for k in (v[1] if v[0]=='tuple' else [v[4]]):visit(k)
    for l,v in pool.items():
        if type(v)==int:visit(l)
    for l in doc['builtin_pool']+[doc['admissions'][doc['offered'][0]]]:visit(l)
    for d in doc['program']['definitions'].values():
        for n in d['sites'].values():
            if n[0]=='literal':visit(n[1])
    # Construct exact content independently of old/new evaluator; then index by old child names.
    def label_name(l):return ('canonical','natural-zero') if pool[l]==0 else ('pool',l)
    names={label_name(l):label_name(l) for l in install}
    durable={}
    for l in install:
        v=pool[l]
        if type(v)==int:key=('n',v)
        elif v[0]=='tuple':key=('t',tuple(label_name(x) for x in v[1]))
        else:key=('c',v[1],v[2],v[3],label_name(v[4]))
        assert key not in durable;durable[key]=label_name(l)
    e=durable.setdefault(('t',()),('builtin','empty-tuple'));n=durable.setdefault(('c','option',2,0,e),('builtin','none'))
    names[e]=e;names[n]=n
    return names,durable
def translate(doc,record,fault=None):
    mapping,durable=initial(doc);counter=1;fresh_next=1
    if fault=='ignore-seed':durable={}
    def walk(value):
        if isinstance(value,dict):
            if set(value)=={'ref'}:
                key=unref(value);assert key in mapping,('unknown reference',key);return ref(mapping[key])
            return {k:walk(v) for k,v in value.items()}
        if isinstance(value,list):return [walk(v) for v in value]
        if isinstance(value,tuple):return tuple(walk(v) for v in value)
        return value
    rows=[]
    for row in record['rows']:
        if 'formation' in row:
            assert row['kind']=='event' and row['terminal']=='commit'
            form=walk(row['formation']);t=form['kind'];q=unref(row['result'])
            assert q==('formed',fresh_next) and q not in mapping;fresh_next+=1
            if t=='natural':key=('n',form['value'])
            elif t=='tuple':key=('t',tuple(map(unref,(row if fault=='fresh-child-key' else {'formation':form})['formation']['fields'])))
            elif t=='case':key=('c',form['choice'],form['count'],form['ordinal'],unref(form['payload']))
            else:raise ValueError(t)
            hit=key in durable
            if not hit:durable[key]=('formed',counter);counter+=1
            elif fault=='advance-hit':counter+=1
            mapping[q]=durable[key];out=walk(row);out['interned']=hit
        else:
            out=walk(row)
            if fault=='advance-nonformation' and row['kind']=='event' and row['terminal']=='commit':counter+=1
        rows.append(out)
    assert fresh_next==record['next_ordinal']
    return {'start':record['start'],'rows':rows,'end':walk(record['end']),'available':record['available'],'selected':record['selected'],'committed':record['committed'],'next_ordinal':counter}
