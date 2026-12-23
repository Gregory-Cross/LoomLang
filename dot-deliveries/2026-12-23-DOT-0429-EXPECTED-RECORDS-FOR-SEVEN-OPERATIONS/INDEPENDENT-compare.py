"""Crosscompare frozen independent ORACLE to frozen lead records.
No lead implementation imported; never alter oracle to match."""
import json,collections
from pathlib import Path
import ORACLE as O
P=Path('q0429/run/r1')
stats=collections.Counter();errors=[]
policies={'R+1':'review','2(max+1)':'draft'}
qmap={}
def check(ok,where,field,expected,observed):
    stats['checked:'+field]+=1
    if not ok:errors.append(dict(where=where,field=field,expected=expected,observed=observed))
def eq(where,field,expected,observed):check(expected==observed,where,field,expected,observed)
for l in (P/'prices.jsonl').open():
    r=json.loads(l);key=(r['start'],r['policy'])
    assert key not in qmap
    qmap[key]={v['site']:v for v in r['quotes']}
    stats['price-starts']+=1
    if not r['quotes']:stats['no-potential-quote']+=1
    for q in r['quotes']:
        z=O.calc(q['op'],q['x'],q['y'],policies[r['policy']])
        expected=(z['row'],z['work'],z['construction'],z['result'])
        observed=(q['row'],q['w'],q['c'],q['result'])
        eq((*key,q['site']),'potential-quote',expected,observed)
        if r['start'].startswith('grid-'):stats['exhaustive-grid-quotes']+=1
        else:stats['extra-quotes']+=1
F=lambda k:['formed',k]
seq=[]
hand=[]
for ln in (P/'records.jsonl').open():
    r=json.loads(ln);key=(r['start'],r['policy']);stats['record-streams']+=1
    qq=qmap[key];new=1
    for e in r['records']:
        if e.get('event') not in O.OPS:continue
        sk=e['occurrence'];wh=(*key,r['observer'],sk)
        if sk not in qq:
            errors.append(dict(where=wh,field='missing-potential-quote'));continue
        q=qq[sk];op=q['op'];x,y=q['x'],q['y'];W,C=e['balances_before']
        z=O.calc(op,x,y,policies[key[1]],remaining_work=W)
        paired=z['row'] in ('divmod.zero','divmod.short')
        wrong=z['row'].endswith('.wrong-kind');sized=not(paired or wrong)
        fr={f['phase']:f for f in e['fragments']}
        if 'Quote' not in fr:
            stats['before-quote-no-fragment']+=1;continue
        Q=fr['Quote'];stats['actual-quote-events']+=1
        if z.get('certified'):
            eq(wh,'certified-request',[None,None],Q['requested'])
            eq(wh,'certified-price',z['e4_price'],Q['e4_price'])
            stats['certified']+=1;continue
        eq(wh,'quote-request',[z['work'],z['construction'] if not sized else None],Q['requested'])
        ep=Q['e4_price']
        eq(wh,'quote-row',z['row'],ep['route'])
        if wrong:
            eq(wh,'wrong-contributions',[O.h(x),O.h(y)],ep['contributions'])
            eq(wh,'wrong-fields',[O.h(x)+O.h(y),0,0,1],[ep.get(k) for k in ('alpha','R','T','gamma')])
        else:
            ez=z['e4_price']
            eq(wh,'quote-fields',[ez[k] for k in ('a','b','alpha','R','T','gamma','p')],[ep[k] for k in ('a','b','alpha','R','T','gamma','p')])
            if op=='divmod':
                ref=e['source']['operands'][1]['reference']
                eq(wh,'divisor-classification',dict(classification=ez['classification'],method=ez['method'],reference=ref),ep['divisor_classification'])
                if y!=0:eq(wh,'div-KL',[ez['K'],ez['L']],[ep['K'],ep['L']])
        refs=tuple(v['reference'] for v in e['source']['operands'])
        if 'SizePass' in fr:
            s=fr['SizePass'];eq(wh,'size-c',z['construction'],s['construction'])
            eq(wh,'size-ranges',O.ranges(op,x,y,'size',refs),s.get('digit_ranges'))
            if op=='divmod':eq(wh,'size-widths',dict(quotient=O.bits(z['result'][0]),remainder=O.bits(z['result'][1])),s.get('widths'))
        else:
            if op=='shr' and not wrong and O.bits(y)>O.bits(O.bits(x)):
                eq(wh,'far-header-size',dict(basis='headers',construction=1,size_pass='unreached'),Q.get('header_size'))
        if 'Commit' in fr:
            p=fr['Commit']['publication'];eq(wh,'commit-debit',[z['work'],z['construction']],e['event_debit'])
            if wrong:
                check(not(isinstance(p['reference'],list) and p['reference'][0]=='formed'),wh,'wrong-no-formation','existing none',p['reference'])
            elif op=='divmod':
                if y==0:
                    eq(wh,'zero-formation-name',F(new),p['reference'])
                    eq(wh,'zero-slots',[['canonical','natural-zero'],refs[0]],p['slots'])
                    check('natural_stages' not in p,wh,'zero-no-natural-stages',False,'natural_stages' in p)
                    check('digit_ranges' not in p,wh,'zero-no-ranges',False,'digit_ranges' in p)
                    new+=1
                else:
                    exp=[dict(binary_digits=bin(v)[2:],natural=v,reference=F(new+i),role=role,width=O.bits(v)) for i,(v,role) in enumerate(zip(z['result'],('quotient','remainder')))]
                    eq(wh,'division-natural-stages',exp,p['natural_stages'])
                    eq(wh,'division-tuple-name',F(new+2),p['reference'])
                    eq(wh,'division-slots',[F(new),F(new+1)],p['slots'])
                    eq(wh,'division-ranges',O.ranges(op,x,y,'emission',refs),p.get('digit_ranges'))
                    new+=3
            else:
                eq(wh,'natural-name',F(new),p['reference'])
                eq(wh,'natural-value',z['result'],p['natural'])
                eq(wh,'natural-width',O.bits(z['result']),p['width'])
                eq(wh,'natural-binary',bin(z['result'])[2:],p['binary_digits'])
                eq(wh,'natural-emission-ranges',O.ranges(op,x,y,'emission',refs),p.get('digit_ranges'))
                new+=1
            if r['start'].startswith('sequence-'):seq.append(dict(where=wh,rows=z['row'],publication=p['reference'],next_name=new))
        else:
            eq(wh,'noncommit-debit',[0,0],e['event_debit'])
            check('Stage' not in fr,wh,'noncommit-no-stage',False,'Stage' in fr)
        if r['start'] in ('grid-divmod-7-2','control-divmod-work','control-divmod-construction','control-divmod-both','control-divmod-hold','control-divmod-commit','control-divmod-before-quote'):
            hand.append(dict(where=wh,W_C=e['balances_before'],initial=e['initial'],requested=e['requested'],deficits=e['deficits'],phase=e['phase'],phases=list(fr),debit=e['event_debit'],settled=e['settled'],cumulative=e['committed_pair'],holds_reached=e['holds_reached'],holds_released=e['holds_released'],terminal=e['terminal'],width_evidence=fr.get('WorkCheck',{}).get('width_evidence'),projection=r['records'][-1]['projection']))
print('counts',json.dumps(stats,sort_keys=True));print('differences',len(errors))
print('sequence committed rows',len(seq))
for name in ('sequence-mul-0','sequence-mul-2','sequence-divmod-0','sequence-divmod-2'):
 print('sequence',name,[v for v in seq if v['where'][:3]==(name,'R+1','ordinary')])
for x in hand:
 if x['where'][1:3]==('R+1','ordinary'):print('hand',json.dumps(x,ensure_ascii=False))
Q=Path('q0429-reader')
(Q/'DIFFERENCES.json').write_text(json.dumps(errors,ensure_ascii=False,indent=2)+'\n')
(Q/'COMPARE-DETAILS.json').write_text(json.dumps(dict(stats=stats,hand=hand,sequence=seq),ensure_ascii=False,indent=2)+'\n')
