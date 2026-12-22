"""Independent small predecode arithmetic; no historical launcher/image run."""
import json
from pathlib import Path
import sys
from blind_panel import REL,PANEL,containers

C=8_000_000

def frame(data, *, cap=C, allow_trailing=False, prioritize_grammar=False):
    """Predict only the named framing judgment, not the later decoder."""
    first=data.find(b'\n',0,min(len(data),cap))
    if prioritize_grammar and data.startswith(b'!'):
        return 2,'prefix-grammar-before-framing'
    if first<0 and len(data)>=cap:
        return 3,'intake-incomplete'
    if first<=0 or (not allow_trailing and first+1!=len(data)):
        return 2,'framing-invalid'
    return 0,'frame-accepted'

def boundary_tests():
    # The character "!" is invalid lexical JSON, but framing judges the whole
    # bounded stream first. Other payloads are padding for a two-byte object.
    smallest=b'{}\n'
    maxok=b'{}'+b' '*(C-3)+b'\n'
    checks=[
        ('frame-smallest-object',smallest,0),
        ('frame-LF-alone',b'\n',2),
        ('frame-empty',b'',2),
        ('frame-unterminated',b'{}',2),
        ('frame-trailing-content',b'{}\nx',2),
        ('frame-double-LF',b'{}\n\n',2),
        ('frame-max-minus-one',maxok[:-2]+b'\n',0),
        ('frame-max-inclusive',maxok,0),
        ('frame-first-non-LF-at-limit',maxok[:-1]+b' \n',3),
        ('frame-malformed-prefix-still-incomplete',b'!'+maxok[1:-1]+b' \n',3),
        ('frame-allowed-payload-but-missing-LF',maxok[:-1],2),
        ('frame-too-long-unterminated',maxok[:-1]+b' ',3),
    ]
    result=[]
    for name,data,expect in checks:
        got=frame(data)
        assert got[0]==expect,(name,got,expect)
        result.append({'id':name,'bytes':len(data),'exit':got[0],'class':got[1]})
    m=[
        ('LIMIT_CAP_MINUS_ONE',lambda x:frame(x,cap=C-1)),
        ('LIMIT_CAP_PLUS_ONE',lambda x:frame(x,cap=C+1)),
        ('LIMIT_ACCEPT_AFTER_LF',lambda x:frame(x,allow_trailing=True)),
        ('LIMIT_PARSE_PREFIX_FIRST',lambda x:frame(x,prioritize_grammar=True)),
    ]
    rows=[]
    for name,f in m:
        differences=[{'start':k,'expected_exit':z,'other_exit':f(x)[0]}
                     for k,x,z in checks if f(x)[0]!=z]
        assert differences
        rows.append({'id':name,'differences':differences})
    depth=[]
    for d in (63,64,65,66):
        raw=b'['*d+b'0'+b']'*d
        found=containers(raw)
        assert found==d
        depth.append({'opener_count':d,'frame':frame(raw+b'\n')[0],
                      'reader_depth_gate':0 if found<=64 else 2})
    # A brace and escaped quote in a string are not openners.
    assert containers(b'{"x":" [ { \\" ]","y":[{}]}')==3
    for bound in (63,65):
        diffs=[z['opener_count'] for z in depth
               if (0 if z['opener_count']<=bound else 2)!=z['reader_depth_gate']]
        assert diffs
        rows.append({'id':'LIMIT_READ_DEPTH_'+str(bound),'opener_counts':diffs})
    return {'frames':result,'reader':depth,'synthetic_mutants':rows}

def inventory(root):
    rows=[]
    public_bytes_max=0
    for suite in PANEL:
        p=root/REL/suite
        controls=json.loads((p/'CONTROLS.json').read_bytes())['rows']
        for x in controls:
            name=x['control']; offer=x.get('emitted_offer')
            size=offer.get('bytes') if isinstance(offer,dict) else None
            if type(size) is int:
                public_bytes_max=max(public_bytes_max,size)
            if x['observer']!='ordinary' or name not in (
                'bytes-last-pass','bytes-first-over','depth-last-pass','depth-first-over',
                'expansion-last-pass','expansion-first-over','TI06','ZTI06','ZDepthReturn'):
                continue
            parsed=[json.loads(v) for v in (p/x['stream']['path']).read_bytes().splitlines()]
            z=parsed[-1].get('projection',{}) if parsed else {}
            result=z.get('result')
            rows.append({'suite':suite,'id':name,'exit':x['exit'],'bytes_claimed':size,
                         'source_bytes':x['source']['bytes'],'stream_bytes':x['stream']['bytes'],
                         'result_rendered_characters':len(str(result)) if result is not None else None,
                         'steps':sum(r.get('phase')=='Commit' for r in parsed)})
    u={(v['suite'],v['id']):v for v in rows}
    return {'named_expected_controls':sorted(u.values(),key=lambda v:(v['suite'],v['id'])),
            'largest_emitted_offer_metadata_bytes':public_bytes_max,
            'image_frames_executed':0,'physical_projection_limits':'NOT RUN; limits and corresponding image receipts unbound in allowed inputs'}

if __name__=='__main__':
    print(json.dumps({'synthetic_only':boundary_tests(),'observed_roster':inventory(Path(sys.argv[1]))},
                     sort_keys=True,ensure_ascii=False,indent=2))
