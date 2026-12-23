"""Author the declarative table; no evaluator imports."""
import json,pathlib
p=pathlib.Path(__file__).parent
L=lambda t:{'list':t}
M=lambda t:{'map':t}
T=lambda *t:{'tuple':list(t)}
U=lambda *t:{'union':list(t)}
E=lambda *v:{'enum':list(v)}
O=lambda req,opt={}:{'record':{'required':req,'optional':opt}}
s='text';n='natural';strings=L(s)
decl=U(M(n),L(T(s,n)))
nodes={'local':[s],'literal':[s],'call':[s,strings],'let':[s,s],'tuple':[strings],'case':[s,n,s],'case_of':[s,s,L(T(n,s)),U(s,'null')]}
defn=O({'parameters':strings,'sites':M('@node')},{'root':s,'rules':L('@rule'),'conditions':L(O({'test':s,'on':L(n)})),'result_check':s})
schemas={
 'document':O({'context':'@context','program':'@program','declarations':decl,'pool':M('@pool'),'admissions':M(s),'offered':strings,'batch':s,'start':s,'grant':O({}, {'W':n,'C':n}),'selection':'@selection'},
   {'builtin_pool':strings,'reading':E('metered','A','B'),'statement':U('null',O({'text':s,'accept':n,'reject':n})),'fixture_key':s,'admission_mode':E('program-choice-roots'),'rule_mode':E('guard-free-first-match'),'guard_mode':E('supplied-membership'),'result_maps':M(M(E('accepted','rejected','exhausted')))}),
 'context':O({'descriptors':O({'canonical':s,'hash':s,'profile':s}), 'admission':s,'admission_map':s,'build':s,'export':s,'program':s,'schedule':'@schedule','scope':s}),
 'schedule':U(s,'@schedule-object'),
 'schedule-object':O({'selection':'@selection','after':s,'cause':s}),
 'selection':T(s,s,n),
 'program':O({'definitions':M('@definition'),'entry':s}),
 'definition':defn,
 'rule':O({'patterns':L('@pattern'),'body':s}),
 'pattern':{'tagged':{'var':[s],'con':[s,n,L('@pattern')]}},
 'node':{'route-tagged':'nodes'},
 'pool':U(n,{'route-tagged':'pool'}),
}
pool={'tuple':[strings],'case':[s,n,n,s]}
common={'nodes':nodes,'pool':pool,'forbid':[],'required':[]}
def route(extra={},pool_extra={},forbid=[],required=[],values={},forms={}):
 return {'nodes':{**nodes,**extra},'pool':{**pool,**pool_extra},'forbid':forbid,'required':required,'values':values,'forms':forms}
modes=['admission_mode','rule_mode','guard_mode','result_maps'];fueled=['reading','statement','fixture_key'];strict2=modes+fueled+['builtin_pool']
table={
 'title':'Program start shape table: proposal (not full admission)',
 'source':{'lexical':'PROGRAM-INPUT lines16–19,67; json_in.ml scan','schema':'PROGRAM-INPUT 16–53,89–138,177–213; program.ml decode 687–1099,node590–683','relations':'PROGRAM-INPUT 54–76,89–138,177–213; program.ml structure1280+,check_call_scope2331+'},
 'lexical':{'spaces':' \t\n\r','max_open':64,'escapes':False,'numbers':'canonical decimal natural','duplicates':False},
 'schemas':schemas,
 'profiles':{'a2-pair':'E2','a2-tuple-pair':'E2','a3a-pair':'E3','a3b-pair':'E3','b11-pair':'B11'},
 'routes':{
   'E1':route(),
   'E2':route({'add':[s,s],'sub':[s,s],'get':[s,s],'length':[s]},forbid=strict2,values={'/declarations':{}},forms={'schedule':'text'}),
   'E3':route({'prim':[E('add','sub','compare'),T(s,s)],'get':[s,s],'length':[s]}, {'natural':[n,s]},forbid=modes+fueled,required=['builtin_pool'],values={'/context/descriptors/canonical':'K0','/context/descriptors/hash':'H0'},forms={'schedule-after':E('before-quote','hold','commit')}),
   'B11':route({'add':[s,s],'get':[s,s],'length':[s]}),
   'B8':route({'prim':[E('compare','divmod'),T(s,s)]},{'natural':[n,s]},forms={'schedule-after':E('hold','commit')}),
   'FUELED':route({'prim':[E('add','sub'),T(s,s)],'for':[s,s,s]},required=['fixture_key','statement'],forms={'schedule-after':E('before-quote')}),
 },
 'route_order':['known E2/E3 profile','builtin_pool -> B8','reading -> FUELED','known B11 profile','default E1'],
 'relation_rules':[
   ['S22','xor-root-rules','every definition has exactly one of root/rules'],
   ['S29','binary','binary extent and digits canonical'],
   ['G04','constant','/context/export','b'],['G05','constant','/context/scope','serial-root'],
   ['G06','schedule','string is no-external-interruption'],
   ['G18','one-offered','exactly one offered handle'],
   ['G22','entry','entry refers to definition'],
   ['G23','entry-unary','entry has root and one parameter'],
   ['G24-G26','names','nonempty no dot; site and formal not entry; formals unique and not site names'],
   ['G17/G19','pool-refs','admission and reserved references exist'],
   ['G13','pool-children','catalogue tuple slots and case payload exist'],
   ['G14-G15','pool-graph','acyclic and unique content'],
   ['G27-G29','site-graph','children exist; single parent and all reached except B8 shared walk; E3 same-prim repetition allowed'],
   ['G32','literal','literal references exist'],
   ['G33-G34','call','call target and arity, no zero-argument when priced'],
   ['F01','grant-ground','missing W or C one configuration ground each (see limits)'],
   ['F02','offered-ground','unadmitted handle ground'],
   ['F04-F06','selection-ground','linked exact selection positive, known, paid occurrence'],
 ],
 'child_slots':{'local':[],'literal':[],'call':['2*'],'let':['1','2'],'tuple':['1*'],'case':['3'],'case_of':['1','3*1','4?'],'prim':['2*'],'add':['1','2'],'sub':['1','2'],'get':['1','2'],'length':['1'],'for':['1','2','3']},
 'policy': 'shape first, then ordered named relations; record grounds only when no shape/relational fault; no full ground collection or semantic priorities. On B8 graph walk omitted. Local binder scope and choice/rule grounds omitted.',
}
(p/'TABLE.json').write_text(json.dumps(table,ensure_ascii=False,indent=2)+'\n')
