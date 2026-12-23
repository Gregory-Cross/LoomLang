"""Compact replay artifacts and exact statistics; no native computation."""
import argparse,collections,hashlib,json,shutil
from fractions import Fraction
from pathlib import Path

def read(p):return [json.loads(l) for l in p.read_bytes().splitlines()]
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def j(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def sha(b):return hashlib.sha256(b).hexdigest()
def split(d,name,header,rows,cap=180000):
    n=1;chunk=header+'\n'
    for r in rows:
        line='\t'.join(str(x) for x in r)+'\n'
        if len(chunk.encode())+len(line.encode())>cap:
            (d/f'{name}-{n:02}.tsv').write_text(chunk);n+=1;chunk=header+'\n'
        chunk+=line
    if chunk!=header+'\n':(d/f'{name}-{n:02}.tsv').write_text(chunk)
def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--delivery',type=Path,required=True);a=p.parse_args();w,d=a.work,a.delivery
    model=read(w/'model.jsonl');native=read(w/'native.jsonl');actual={x['id']:x for x in native};assert len(model)==len(native)==len(actual)==3100
    table=[];slack=collections.defaultdict(list);stats={};details=[];proof_sizes=[]
    for r in model:
        n=actual[r['id']];o=n['actual'];B=r['bounds'];L,U=B['prefix'];x=o['paid'];sites=sum(len(z['sites']) for z in json.loads((w/'docs'/(r['id']+'.json')).read_bytes())['program']['definitions'].values());wcond=B['result_width'];rv=o['width'];price_exact=[L[i]==U[i]==x[i] for i in range(3)];exact_input=r['exact_input']
        if not all(price_exact) or (rv is not None and wcond[0]!=wcond[1]):
            reasons=[]
            if not B['funded'] and not B['preentry'] and not all(price_exact):reasons.append('prefix-'+o['status'])
            if exact_input is not None:
                if r['id'].endswith('-add'):reasons.append('width-only-add-carry')
                elif r['id']=='H020-sub':reasons.append('shared-operand-correlation-sub')
                elif r['id'].endswith('-sub'):reasons.append('width-only-sub-truncation')
                elif r['id'].endswith('-get'):reasons.append('uncertain-index-result')
                elif r['id'].endswith('-analysis'):reasons.append('uncertain-branch-price-width')
                else:reasons.append('other-domain-loss')
            if not reasons:reasons=['unclassified']
            for reason in reasons:slack[reason].append((r['bytes'],sites,r['id']))
        row=[r['id'],r['bank'],r['seed'],r['bytes'],sites,r['raw_sha256'],r['intended'],r['admission'],r['model']['status'],j(r['model']['paid']),r['model']['width'],o['status'],o['exit'],j(x),rv,j(L),j(U),j(B['ideal']),j(wcond),B['funded'],r['prediction_ok'],r['certificate_valid'],r['model_in_bounds'],n['in_bounds'],n['model_price_width_match'],r['proof_rows'],r['proof_rank'],r['certificate_sha256'],o['bytes'],o['sha256'],o['stderr_sha256'],o['problem']]
        table.append(row);proof_sizes.append(r['proof_rows'])
    split(d,'RUN-TABLE','id\tbank\tseed\tinput_bytes\twritten_sites\tinput_sha256\tintended\tadmission\tmodel_status\tmodel_paid_WCN\tmodel_width\tnative_status\tnative_exit\tnative_paid_WCN\tnative_width\tprefix_lower\tprefix_upper\tideal_interval\treturn_width_interval\tfunded\thand_model_prediction_ok\tcertificate_valid\tmodel_in_bounds\tnative_in_bounds\tmodel_native_price_width_match\tproof_rows\tproof_rank\tcertificate_sha256\tnative_output_bytes\tnative_stdout_sha256\tnative_stderr_sha256\tnative_problem',table)
    for bank in ('all','random','hand'):
        rr=[r for r in model if bank=='all' or r['bank']==bank];summary={'n':len(rr),'native_unknown':0,'native_in_bounds':0,'certificate_valid':0,'model_cap':0,'model_native_noncap_match':0,'funded':0,'preentry':0,'full_exact':0,'upper_exact_all':0,'return_n':0,'return_width_exact':0,'return_width_upper_exact':0,'metrics':{}}
        metrics={k:{'n':0,'interval_exact':0,'upper_exact':0,'upper_positive_actual_zero':0,'max_ratio':Fraction(0),'max_ratio_id':None} for k in ('W','C','N','width')}
        statuses=collections.Counter()
        for r in rr:
            n=actual[r['id']];o=n['actual'];B=r['bounds'];x=o['paid'];L,U=B['prefix'];statuses[o['status']]+=1;summary['native_unknown']+=o['status']=='unknown';summary['native_in_bounds']+=n['in_bounds'] is True;summary['certificate_valid']+=r['certificate_valid'];summary['model_cap']+=r['model']['status']=='cap';summary['model_native_noncap_match']+=n['model_price_width_match'] is True;summary['funded']+=B['funded'];summary['preentry']+=B['preentry'];summary['full_exact']+=L==U==x;summary['upper_exact_all']+=U==x
            pairs={k:(L[i],U[i],x[i]) for i,k in enumerate(('W','C','N'))}
            if o['width'] is not None:
                lo,hi=B['result_width'];v=o['width'];pairs['width']=(lo,hi,v);summary['return_n']+=1;summary['return_width_exact']+=lo==hi==v;summary['return_width_upper_exact']+=hi==v
            for k,(lo,hi,v) in pairs.items():
                z=metrics[k];z['n']+=1;z['interval_exact']+=lo==hi==v;z['upper_exact']+=hi==v
                if v==0:z['upper_positive_actual_zero']+=hi>0
                elif Fraction(hi,v)>z['max_ratio']:z['max_ratio']=Fraction(hi,v);z['max_ratio_id']=r['id']
        for z in metrics.values():z['max_ratio']=str(z['max_ratio'])
        summary['metrics']=metrics;summary['statuses']=dict(statuses);stats[bank]=summary
    reasons={}
    keep=set(r['id'] for r in model if r['bank']=='hand')
    keep.update(z['max_ratio_id'] for z in stats['all']['metrics'].values() if z['max_ratio_id'] is not None)
    for reason,v in sorted(slack.items()):
        bybytes=min(v);bysites=min(v,key=lambda x:(x[1],x[0],x[2]));keep.update((bybytes[2],bysites[2]));reasons[reason]={'rows':len(v),'smallest_bytes':dict(bytes=bybytes[0],sites=bybytes[1],id=bybytes[2]),'smallest_sites':dict(bytes=bysites[0],sites=bysites[1],id=bysites[2])}
    faultrows=read(w/'faults.jsonl');faultsummary=[];matrix=[]
    for f in faultrows:
        native_bad=[]
        for r in f['rows']:
            if r['mutant'] is None:continue
            x=actual[r['id']]['actual']['paid'];lo,hi=r['mutant']
            if not all(a<=b<=c for a,b,c in zip(lo,x,hi)):native_bad.append(r['id'])
        fsum={k:v for k,v in f.items() if k!='rows'};fsum['native_price_violations']=len(native_bad);fsum['first_native_violation']=native_bad[0] if native_bad else None
        if native_bad:keep.add(native_bad[0])
        if f['first_refusal']:keep.add(f['first_refusal']['id'])
        faultsummary.append(fsum);matrix.append([f['fault'][0],''.join('U' if 'unknown' in r else 'V' if r['coverage_violation'] else 'R' if r['notice'] else '=' for r in f['rows']),''.join('V' if r['id'] in native_bad else '=' for r in f['rows'])])
    columns=[r['id'] for r in faultrows[0]['rows']];dump(d/'FAULT-COLUMNS.json',columns);split(d,'FAULT-MATRIX','fault\tmodel_codes\tnative_price_violation_codes',matrix);dump(d/'FAULT-SUMMARY.json',faultsummary)
    dump(d/'STATS.json',{'banks':stats,'slack':reasons,'max_proof_rows':max(proof_sizes),'max_rank':max(r['proof_rank'] for r in model),'hand_native_prediction_matches':sum(r['bank']=='hand' and actual[r['id']]['actual']['paid']==r['predicted']['paid'] and actual[r['id']]['actual']['width']==r['predicted']['result_width'] for r in model),'faults':len(faultsummary),'faults_checker_refused':sum(f['checker_refused']>0 for f in faultsummary),'faults_native_violation':sum(f['native_price_violations']>0 for f in faultsummary)})
    dump(d/'HAND-PREDICTIONS.json',[{'id':r['id'],'prediction':r['predicted'],'paper_actual':r['model'],'native_actual':actual[r['id']]['actual'],'proof_rows':r['proof_rows'],'proof_rank':r['proof_rank'],'bounds':r['bounds']} for r in model if r['bank']=='hand'])
    dump(d/'EXACT-INPUT-CONTROLS.json',[{'id':r['id'],'width_only':r['bounds'],'exact_input':r['exact_input'],'native_actual':actual[r['id']]['actual']} for r in model if r['exact_input'] is not None])
    for folder in ('selected-docs','selected-certificates'):(d/folder).mkdir(exist_ok=True)
    for r in model:
        if r['id'] not in keep:continue
        for src,dst in [('docs','selected-docs'),('certs','selected-certificates')]:shutil.copyfile(w/src/(r['id']+'.json'),d/dst/(r['id']+'.json'))
        details.append({'id':r['id'],'input_sha256':r['raw_sha256'],'certificate_sha256':r['certificate_sha256'],'native_actual':actual[r['id']]['actual']})
    dump(d/'SELECTED-INDEX.json',details)
    shutil.copyfile(w/'proof-controls.json',d/'PROOF-CONTROLS.json')
    for name in ('PREPARE.log','NATIVE.log'):shutil.copyfile(w/name,d/name)
    print(json.dumps({'stats':stats,'slack':reasons,'max_rows':max(proof_sizes),'fault_counts':[(f['fault'][0],f['checker_refused'],f['observed_coverage_violations'],f['native_price_violations']) for f in faultsummary]},indent=2))
if __name__=='__main__':main()
