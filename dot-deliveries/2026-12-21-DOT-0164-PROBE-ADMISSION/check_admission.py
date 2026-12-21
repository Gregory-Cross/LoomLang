"""Run/replay a synthetic row and batch model, never the compiler."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
VIRTUAL = {b'identity.loom':b'def main[x]=x\n', b'missing.loom':b'def main[x]=missing\n',
           b'syntax.loom':b'def main[x]=\n'}
ENDINGS = {'LF':b'\n','CRLF':b'\r\n'}
KNOBS = ('early-argument','late-fuel','checker-after-syntax','accept-empty',
         'skip-argument-at-zero','continue-after-exception','entry-before-body',
         'charge-return','summary-on-abort')
PUBLIC_ROW = ('fields','line','exception')
GOOD_FIELDS = ['returned','N0','-','-','-','2,0','1','-']


class DecimalRefusal(Exception):
    pass


def as_natural(raw, allow_empty):
    if not raw and not allow_empty:
        raise DecimalRefusal("empty decimal natural")
    value = 0
    for b in raw:
        if b < 0x30 or b > 0x39:
            raise DecimalRefusal("expected only ASCII decimal digits")
        value = 10*value + (b - 0x30)
    return value


class SyntaxRefusal(Exception):
    def __init__(self, offset, line, column):
        self.position = [offset,line,column]


def read_bytes(source):
    # All fixtures are ASCII and contain no malformed lexemes. This
    # independent recognizer is deliberately not a general Loom parser.
    assert len(source)<1048576
    source.decode('ascii')
    assert not re.search(rb'[^\t\n A-Za-z_\[\]=]', source)
    header = re.match(rb'def ([A-Za-z_]+)\[([A-Za-z_]+)\]=', source)
    assert header is not None
    middle = header.end()
    expression = re.fullmatch(rb'[ \t]*([A-Za-z_]+)[ \t\n]*',source[middle:])
    if expression is None:
        assert source[middle:].strip() == b''
        raise SyntaxRefusal(len(source),source.count(b'\n')+1,
                            len(source.rsplit(b'\n',1)[-1])+1)
    return (header[1],header[2],expression[1],middle+expression.start(1))


def parse_request(line, strip_cr=True):
    if strip_cr and line.endswith(b'\r'):
        line = line[:-1]
    fields = line.split(b'\t')
    assert len(fields)==7
    ident,mode,src,entry,argument,fuel,tail=fields
    return ('primitives' if (mode,tail)==(b'primitives',b'-') else 'generic',fields)


def source_order(fields, knob=None):
    ident, mode, source, selected, argument, rawfuel, tail=fields
    assert (mode,tail)==(b'primitives',b'-')
    reached=[]
    meter=None
    used=0
    refusal=None
    read_refusal=None
    kind=None
    error=None
    rowclass=None
    fields_out=None
    origin=None
    arg=None
    allow_empty=knob=='accept-empty'

    def convert(name, operand):
        nonlocal origin
        reached.append(name+'_conversion')
        origin=name
        return as_natural(operand,allow_empty)

    # This formatter only covers the admitted identity pattern and the
    # checked/reader refusal variants reached by the fixed fixture grammar.
    def fields8(status,detail,at,invoice,failed,started):
        assert meter is not None
        return [status,detail,at,invoice,failed,f"{used},{meter-used}",
                str(int(started)),'-']

    try:
        if knob!='late-fuel':
            meter=convert('fuel',rawfuel)
        if knob=='early-argument':
            arg=convert('argument',argument)
        reached.append('source_read')
        content=VIRTUAL[source]
        reached.append('reader')
        name,param,body,at=read_bytes(content)
        if knob=='late-fuel':
            meter=convert('fuel',rawfuel)
        reached.append('checker')
        if knob=='entry-before-body' and selected!=name:
            checker=['invoke.entry_missing','entry',selected]
        elif body!=param:
            checker=['resolve.unbound_variable',f'0:[]@{at}',body]
        elif selected!=name:
            checker=['invoke.entry_missing','entry',selected]
        else:
            checker=None
        if checker is not None:
            error_code,where,word=checker
            w=word.decode('ascii')
            refusal={'code':error_code,'facts':[['name',w]],'location':where}
            fields_out=fields8('refused',error_code+':name='+w,where,'-','-',False)
            rowclass='entry-refused' if where=='entry' else 'body-refused'
        else:
            if arg is None:
                arg=0 if (knob=='skip-argument-at-zero' and meter==0) else convert('argument',argument)
            reached.append('run')
            # Store.natural is reached here with used = 0 and bypasses observe.
            for event,cost,site in [('entry',1,'0:-@-'), ('variable',1,f'0:[]@{at}'),
                                    ('return',int(knob=='charge-return'),f'0:[]@{at}')]:
                reached.append(event)
                if meter-used < cost:
                    fields_out=fields8('fuel.insufficient',event,site,f'0,0,0,{cost},{cost}','0',True)
                    rowclass=event+'-stop'
                    break
                used+=cost
            if fields_out is None:
                fields_out=fields8('returned',f'N{arg}','-','-','-',True)
                rowclass='returned'
    except DecimalRefusal as why:
        rowclass=origin+('-empty' if str(why)=='empty decimal natural' else '-nondigit')
        kind,error='Invalid_argument',str(why)
    except SyntaxRefusal as why:
        if knob=='checker-after-syntax': reached.append('checker')
        kind,error='Failure','read.syntax'
        rowclass='reader-syntax'
        read_refusal={'code':error,'expected':'expression',
                      'actual':'end_of_source','position':why.position}
    assert rowclass is not None and len(reached)<=64
    line=None if fields_out is None else ident.decode('ascii')+'\t'+'|'.join(fields_out)+'\n'
    return {'class':rowclass,'reached':reached,'balance':None if meter is None else [used,meter-used],
            'fields':fields_out,'refusal':refusal,'reader_refusal':read_refusal,'construction_writes':[],
            'line':line,'exception':None if kind is None else [kind,error]}


def joined(lines, ending):
    return b''.join(b'\t'.join(x.encode('ascii') for x in fields)+ending for fields in lines)


def batch_model(body, knob=None, details=None):
    assert body.endswith(b'\n')
    lines=body.split(b'\n')[:-1]
    count=0
    logical=[]
    attempted=[]
    failure=None
    for line in lines:
        lane,fields=parse_request(line)
        assert lane=='primitives'
        row=source_order(fields,knob)
        rid=fields[0].decode('ascii')
        attempted.append(rid)
        if details is not None: details[rid]=row
        if row['exception'] is not None:
            if failure is None:
                failure={'id':rid, 'exception':row['exception']}
            if knob!='continue-after-exception': break
        else:
            # return from the invocation, then one answer write, then count++
            logical.append(row['line'])
            count+=1
    # Healthy path returns through flush and normal close. On failure the
    # helper re-raises after its noerr cleanup and outer handler prints ERROR.
    outward={'attempted':attempted,'answer_lines':logical,'completed_writes':count,
             'processed_count':count,'exception':failure}
    if failure is None:
        outward.update({'answer_wrapper':'flushed-and-closed','stdout':f'PROCESSED {count}\n',
                        'stderr':'','exit':0 if count else 2})
    else:
        outward.update({'answer_wrapper':'cleanup-reraise',
                        'stdout':f'PROCESSED {count}\n' if knob=='summary-on-abort' else '',
                        'stderr':'ERROR '+failure['exception'][1]+'\n','exit':2})
    return outward


def prediction_batch(ordered):
    """Closed-form first-failing prefix, given independent frozen row data."""
    stop=next((i for i,(_,row) in enumerate(ordered) if row['exception']),len(ordered))
    failed=stop!=len(ordered)
    ids=[j for j,_ in ordered]
    preceding=ordered[:stop]
    answers=[row['line'] for _,row in preceding]
    error=ordered[stop][1]['exception'] if failed else None
    counter=len(answers)
    assert all(answers)
    return {'attempted':ids[:stop+int(failed)],'answer_lines':answers,
            'completed_writes':counter,'processed_count':counter,
            'exception':{'id':ids[stop],'exception':error} if failed else None,
            'answer_wrapper':'cleanup-reraise' if failed else 'flushed-and-closed',
            'stdout':'' if failed else f'PROCESSED {counter}\n',
            'stderr':'ERROR '+error[1]+'\n' if failed else '',
            'exit':2 if failed or not counter else 0}


def reid(row, rid):
    line=row['line']
    return dict(row,line=None if line is None else rid+'\t'+line.split('\t',1)[1])


def first_change(expect,result):
    return {k:{'frozen':v,'altered':result[k]} for k,v in expect.items()
            if k in result and v!=result[k]}


def exercise():
    frozen=json.loads((HERE/'PREDICTIONS.json').read_bytes())
    assert len(frozen)==120
    assert len({tuple(rec['fields'][1:]) for rec in frozen})==120
    assert len({rec['fields'][0] for rec in frozen})==120
    rows={}
    cases=[]
    classes=Counter()
    stages=Counter()
    outer=Counter()
    runs={}
    equality={}
    by_ending={k:{} for k in ENDINGS}
    for ending_name, ending in ENDINGS.items():
        for rec in frozen:
            args=rec['fields']
            prediction=rec['prediction']
            rid=args[0]
            for order in ('single','test-first','control-first'):
                key=rid+'/'+order
                tid=rid if order=='single' else rid+('-at' if order=='test-first' else '-bt')
                gid=rid+('-ag' if order=='test-first' else '-bg')
                test_args=[tid,*args[1:]]
                good_args=[gid,'primitives','identity.loom','main','0','2','-']
                test=(tid,reid(prediction,tid))
                good=(gid,{'exception':None,'line':gid+'\t'+'|'.join(GOOD_FIELDS)+'\n'})
                request_rows,ordered=([test_args],[test]) if order=='single' else (([test_args,good_args],[test,good]) if order=='test-first' else ([good_args,test_args],[good,test]))
                assert len({f[0] for f in request_rows})==len(request_rows)
                data=joined(request_rows,ending)
                row_detail={} if ending_name=='LF' and order=='single' else None
                actual=batch_model(data,details=row_detail)
                if row_detail is not None:
                    observed=row_detail[tid]
                    if prediction!=observed:
                        raise AssertionError((args,first_change(prediction,observed)))
                    classes[observed['class']]+=1
                    stages.update(observed['reached'])
                    rows[tid]=observed
                expect=prediction_batch(ordered)
                if expect!=actual:
                    raise AssertionError((key,ending_name,first_change(expect,actual)))
                outer[(ending_name,order,actual['exit'],actual['completed_writes'])]+=1
                by_ending[ending_name][key]=actual
                cases.append((ending_name,key,data,expect))
                if ending_name=='LF':
                    runs[key]={'fields':request_rows,'result':actual}
    for key,rec in runs.items():
        if by_ending['LF'][key]!=by_ending['CRLF'][key]:
            equality[key]=first_change(by_ending['LF'][key],by_ending['CRLF'][key])
    assert not equality
    assert len(cases)==720 and len(by_ending['LF'])==360
    controls={}
    # Minimal representative tests, not additional full-shape censuses.
    # Each named witness is drawn from one already frozen row or batch.
    witnesses={'early-argument':['r001','r031'],'late-fuel':['r001','r084'],
               'checker-after-syntax':['r081'],'accept-empty':['r004','r012'],
               'skip-argument-at-zero':['r001','r011'],'entry-before-body':['r061'],
               'charge-return':['r003']}
    for knob,ids in witnesses.items():
        tests=[]
        for ident in ids:
            rec=next(x for x in frozen if x['fields'][0]==ident)
            fields=rec['fields']
            expect=rec['prediction']
            got=source_order([x.encode('ascii') for x in fields],knob)
            assert expect!=got,(knob,ident)
            tests.append({'fields':fields,'changed':first_change(expect,got),
                          'public_row_difference':any(expect[k]!=got[k] for k in PUBLIC_ROW)})
        controls[knob]={'compared':len(tests),'differences':len(tests),'witnesses':tests}
    for knob,target in (('continue-after-exception','r004/test-first'),
                        ('summary-on-abort','r004/single')):
        tests=[]
        for ending,key,data,expect in cases:
            if key!=target: continue
            got=batch_model(data,knob)
            assert got!=expect,(knob,ending)
            tests.append({'ending':ending,'request':key,'changed':first_change(expect,got)})
        controls[knob]={'compared':len(tests),'differences':len(tests),'witnesses':tests}
    # CR variant: compare lane matching directly, without invoking the
    # other run_case lane or imposing a decimal-error order on its bindings.
    routing=[]
    for ending,key,data,_ in cases:
        if key!='r001/single': continue
        raw=data[:-1]
        baseline,bfields=parse_request(raw)
        changed,cfields=parse_request(raw,strip_cr=False)
        routing.append({'ending':ending,'request':key,'id':bfields[0].decode(),
                        'baseline':baseline,'altered':changed,'last_field_hex':cfields[-1].hex()})
    assert [t['baseline']!=t['altered'] for t in routing]==[False,True]
    controls['delete-cr-strip']={'compared':len(routing),'differences':1,'witnesses':routing,
                                 'scope':'dispatch only when the request reader retains CR'}
    tested=len(cases)+sum(t['compared'] for t in controls.values())
    assert tested<=800
    totals={'row_labels':len(rows),'runs':len(cases),'primary_plus_control':tested,'source_answers':sum(x['line'] is not None for x in rows.values()),
            'phase_partition':dict(classes),'stage_reaches':dict(stages),
            'summary_lines':sum(v for (e,o,x,w),v in outer.items() if x==0),
            'error_exits':sum(v for (e,o,x,w),v in outer.items() if x==2),
            'completed_answer_lines':sum(w*v for (e,o,x,w),v in outer.items()),
            'max_row_phases':max(len(x['reached']) for x in rows.values()),
            'differences_across_endings':len(equality), 'changes_detected':len(controls),
            'outer_partition':[{'ending':e,'order':o,'exit':x,'writes':w,'count':v}
                               for (e,o,x,w),v in sorted(outer.items())]}
    return {'scope':'Desk model; no compiler/host execution; successful file and reporting operations.',
            'source_fixtures':{k.decode():v.decode() for k,v in VIRTUAL.items()},
            'row_field_order':['status','detail','at','invoice','failed','balance','started','construction_log'],
            'totals':totals,'source_order_rows':rows,
            'runs_for_both_endings':runs,
            'ending_note':'Each result was independently replayed with LF and CRLF, then compared exactly; only one common projection is stored.',
            'mutations':controls}


def main():
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--write',type=Path)
    g.add_argument('--check',type=Path)
    args=ap.parse_args()
    evidence=exercise()
    out=json.dumps(evidence,sort_keys=True,separators=(',',':'))+'\n'
    if args.check: assert args.check.read_bytes()==out.encode('utf8')
    else: args.write.write_text(out,encoding='utf8')
    print(json.dumps(evidence['totals'],sort_keys=True))
    print('Control comparisons:',sum(x['compared'] for x in evidence['mutations'].values()))
    print('Changed by control:',json.dumps({k:v['differences'] for k,v in evidence['mutations'].items()},sort_keys=True))


if __name__=='__main__': main()
