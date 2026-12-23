"""Prepare compact tables; source-derived top-level/ground contracts override finite calibration variants."""
import json,sys,pathlib
I=json.load(open(sys.argv[1]));S=json.load(open(sys.argv[2]));D=pathlib.Path(sys.argv[3]);D.mkdir(exist_ok=True)
groups={}
for path,v in I.items():
 root=path.split('|',1)[0]
 groups.setdefault(root,{})[path.split('|',1)[1]]={k:x for k,x in v.items() if k not in ('seen','keys')}
 if 'keys'in v:
  groups[root][path.split('|',1)[1]]['keys']={a:{k:o for k,o in x.items() if k in ('types','fixed')} for a,x in v['keys'].items()}
loc={}
for v in I.values():
 for a,x in v.get('keys',{}).items():loc[a]={'program_ml_lines':x['source'],'other_candidates':x.get('other_source',[]),'page_word_occurrences':x['page']}
# s.context is copied, not generated as fixed list. Exact PI 18 source role.
for a in ('descriptors','canonical','hash','admission','admission_map','build','export','scope','program','schedule','profile'):
 if a in loc:loc[a]['copied_context']='PI 18, program.ml 4527–4561'
# independent explicit source conditions, including unobserved E3-d grounds
ground={
'missing-required-grant':('configuration','export','export',''),
'visit-zero':('configuration','selection','selection',''),
'unknown-occurrence':('configuration','selection','selection',''),
'structural-selection':('admission','selection','selection',''),
'unadmitted-handle':('admission','handle','admission_map offered',''),
'built-in-choice-redeclared':('admission','declaration','declaration_position','choice'),
'duplicate-choice-declaration':('admission','declaration','declaration_position','choice'),
'choice-descriptor-outside-program':('admission','ROOT','ROOT','alternative catalogue_reference choice count path'),
'root-case-number-out-of-range':('admission','ROOT','ROOT','alternative catalogue_reference choice count path'),
'undeclared-choice':('admission','constructor','definition occurrence','choice alternative'),
'case-number-out-of-range':('admission','constructor','definition occurrence','choice alternative count'),
'undeclared-analysis-choice':('admission','occurrence','definition occurrence','choice'),
'duplicate-branch-number':('admission','occurrence','definition occurrence','choice position alternative ?count'),
'branch-number-out-of-range':('admission','occurrence','definition occurrence','choice position alternative count'),
'incomplete-case-coverage':('admission','occurrence','definition occurrence',''),
'empty-rule-definition':('admission','definition','definition',''),
'rule-head-arity':('admission','rule-head','definition rule','expected observed'),
'duplicate-pattern-variable':('admission','rule-head','definition rule parameter_position payload_depth','variable'),
'undeclared-pattern-choice':('admission','rule-head','definition rule parameter_position payload_depth','choice'),
'pattern-alternative-out-of-range':('admission','rule-head','definition rule parameter_position payload_depth','choice alternative count'),
'missing-operation-row':('profile','OP','OP','operation profile')}
common='activation attempted_debit balances_before committed_pair committed_prefix_after committed_prefix_before debit_attempted deficits definition event event_debit fragments held_account holds_consumed holds_reached holds_released initial latest_debit occurrence outstanding pending_arguments phase request_prefix requested settled site source start_context terminal trail_prefix visit batch start observer kind'
rules={'source':'RECORDS.md from program.ml exact lines and E3-d, PI18','grounds':ground,'event_base':common.split(),'structure_base':'batch start observer kind start_context transition available committed_prefix activation definition occurrence site'.split(),'context_base':'admission admission_map build descriptors export program schedule scope offered selection choices entry grant admitted_input'.split(),'event_kinds':'entry literal local call tuple case add sub compare length get'.split(),'phase_words':'Quote WorkCheck PairCheck WorkHold FullHold SizePass ConstructionCheck PositionCheck Stage Commit HostStop Release'.split(),'structures':{'let-extension':'binder bound_at_prefix let_site reference'.split(),'analysis-enter':'visit choice subject_site subject_prefix_before'.split(),'analysis-select':'visit choice subject_site subject_prefix_before accesses selection subject_header subject_origin subject_reference'.split(),'analysis-subject-cut':'visit choice subject_site subject_prefix_before stop'.split(),'rule-selection':'visit target phase ready_arguments selection'.split()}}
(D/'CORE-RULES.json').write_text(json.dumps(rules,indent=1)+'\n')
(D/'FIELD-LOCI.json').write_text(json.dumps(loc,indent=1)+'\n')
for i,(r,x) in enumerate(sorted(groups.items())):
 p=D/f'shapes-{i:02d}.json';p.write_text(json.dumps({'root':r,'shapes':x},ensure_ascii=False,separators=(',',':'))+'\n')
print('groups',len(groups),'field names',len(loc))
