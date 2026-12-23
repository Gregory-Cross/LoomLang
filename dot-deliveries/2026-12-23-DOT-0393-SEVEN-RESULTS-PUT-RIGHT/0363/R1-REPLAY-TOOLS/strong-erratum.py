from common import *
D=P/'0363';sys.path.insert(0,str(D));import checker as ck,fixtures
n=4;G=((1,1,1,1),);ev=fixtures.strong_evidence(n,G,6,4);assert ev[1:3]==(4,1)
args=(G,n,1,6,ev);a=ck.document(args,'strong-alone-erratum',{'W':10**7,'C':10**7});a['program']=copy.deepcopy(a['program']);a['program']['entry']='probe';a['selection']=['probe','entry',1];sites={'root':['call','strong',[]]}
for i,k in enumerate(('zero','one','two','three','four')):
 sites['root'][2].append('g'+str(i));sites['g'+str(i)]=['get','p'+str(i),'i'+str(i)];sites['p'+str(i)]=['local','probe.p'];sites['i'+str(i)]=['literal',k]
a['program']['definitions']['probe']={'parameters':['p'],'root':'root','sites':sites};b=ck.document((n,G,6,2,((1,),G[0]),ev),'strong-root-erratum',{'W':10**7,'C':10**7});R1=[]
for d,wanted in ((a,'code.2(⟨⟩)'),(b,'truth.0(⟨⟩)')):
 m,_=modeled(d);assert m['status']=='RETURN'and m['result']==wanted,(m,wanted);d['grant']={'W':m['W'],'C':m['C']};(D/(d['start']+'.json')).write_bytes(enc(d));z=native(d);z.update(key=d['start'],expected=m,match=z['status']=='RETURN'and all(z[k]==m[k]for k in ('result','W','C','E')));R1.append(z);print(d['start'],z['match'],m,flush=True)
(D/'R1-STRONG-ERRATUM.json').write_bytes(enc(R1))
