import json,pathlib,sys,re,copy
q=pathlib.Path(sys.argv[1]); dst=q/'delivery'/'starts';dst.mkdir(exist_ok=True)
source=next((q/'inputs').rglob('Gap12.json'));template=json.loads(source.read_text())
out=[]
def encode(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
for i in range(10):
    b=copy.deepcopy(template);b['start']=f'newcomer-{i:02d}';b['grant']={'C':200,'W':2000}
    b['pool']['v2']=i+2;b['pool']['v3']=i+13
    b['program']['definitions']['d']['sites']['n0'][1]=['compare','add','sub'][i%3]
    raw=encode(b)
    def edit(name,path,change):
        x=copy.deepcopy(b); parent=x
        for k in path[:-1]:parent=parent[k]
        change(parent,path[-1]);return name,encode(x),'/'+'/'.join(map(str,path))
    tests=[
      edit('typo-grant',['grant'],lambda p,k:p.__setitem__('grnat',p.pop(k))),
      edit('missing-program',['program'],lambda p,k:p.pop(k)),
      edit('number-as-text',['grant','W'],lambda p,k:p.__setitem__(k,'2000')),
      ('negative-work',raw.replace(b'"W":2000',b'"W":-1'),'/grant/W'),
      ('leading-zero',raw.replace(b'"W":2000',b'"W":02000'),'/grant/W'),
      ('missing-comma',raw.replace(b'200,"W"',b'200 "W"'),'/grant/C'),
      ('extra-comma',raw.replace(b'200,"W"',b'200,,"W"'),'/grant'),
      ('duplicate-grant',raw.replace(b'"grant":',b'"grant":{},"grant":'),'/grant'),
      edit('pool-as-text',['pool','v2'],lambda p,k:p.__setitem__(k,'2')),
      edit('unknown-literal',['program','definitions','d','sites','n1',1],lambda p,k:p.__setitem__(k,'v22')),
      edit('entry-typo',['program','entry'],lambda p,k:p.__setitem__(k,'dd')),
      edit('root-typo',['program','definitions','d','root'],lambda p,k:p.__setitem__(k,'n00')),
      edit('site-tag-typo',['program','definitions','d','sites','n0',0],lambda p,k:p.__setitem__(k,'prmi')),
      edit('primitive-typo',['program','definitions','d','sites','n0',1],lambda p,k:p.__setitem__(k,'comprae')),
      edit('missing-parameters',['program','definitions','d','parameters'],lambda p,k:p.pop(k)),
      edit('visit-zero',['selection',2],lambda p,k:p.__setitem__(k,0)),
      edit('selection-typo',['selection',1],lambda p,k:p.__setitem__(k,'n00')),
      edit('visit-two',['selection',2],lambda p,k:p.__setitem__(k,2)),
      edit('offered-typo',['offered',0],lambda p,k:p.__setitem__(k,'h00')),
      edit('zero-work',['grant','W'],lambda p,k:p.__setitem__(k,0)),
    ]
    for kind,data,path in [('healthy',raw,'')]+tests:
        name=f'{i:02d}-{kind}.json'
        assert kind=='healthy' or data!=raw
        (dst/name).write_bytes(data);out.append({'file':name,'group':i,'mutation':kind,'edited_path':path})
(q/'delivery'/'starts.json').write_text(json.dumps(out,indent=2)+'\n')
