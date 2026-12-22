"""One semantic change at a time; only instrument local desk model source.

Every mutation point is from RULE-BASIS.tsv, sealed before starts/answers.
This finite family is not a classification of arbitrary implementation bugs.
"""
import pathlib
import types

P=pathlib.Path(__file__).parent
V0=(P/'evaluator_v1.py').read_text(encoding='utf-8')
rows=[]

def add(name, family, text, replacement, explanation, standing='fault'):
    assert text in V0,(name,text)
    assert V0.count(text)==1,(name,V0.count(text),text)
    rows.append({'id':name,'family':family,'fault':explanation,'standing':standing,
                 'old':text,'new':replacement})

# At a named rule replace exactly one equation, guard, ordering or origin.
add('IN_SKIP_UNROOTED_CATALOGUE', 'input-document',
    '    for r in source:\n        decode(r)',
    '    requisite=set(adm.values())|{v[1] for f in defs.values() for v in f[\'sites\'].values() if isinstance(v,list) and len(v)==2 and v[0]==\'literal\'}\n    for r in source:\n        try: decode(r)\n        except Invalid:\n            visiting.clear()\n            if r in requisite: raise',
    'Suppress whole-catalogue validation failure for a nonmapped, unreferenced entry.')
add('IN_SKIP_EQUAL_CONTENT', 'input-document',
    '        if x in contents:\n            raise Invalid(\'equal catalogue contents\')',
    '        if False:\n            raise Invalid(\'equal catalogue contents\')',
    'Permit duplicate catalogue contents under two labels.')
add('IN_IGNORE_UNREACHED_SITE', 'input-document',
    '        if seen != set(sites):\n            raise Invalid(\'unused unrooted sites\')',
    '        if False:\n            raise Invalid(\'unused unrooted sites\')',
    'Accept a site with no rooted path.')
add('IN_ALLOW_EXTRA_SITE_PATH', 'input-document',
    "            if s not in sites or s in seen:\n                raise Invalid('tree membership')",
    "            if s in seen:\n                return\n            if s not in sites:\n                raise Invalid('tree membership')",
    'Ignore any revisit in the syntax walk (shared child or cycle), skipping its obligation.')
add('IN_EMPTY_CALL', 'input-document',
    "            if op == 'call' and (not ch or t[1] not in defs or",
    "            if op == 'call' and (t[1] not in defs or",
    'Permit a zero-arity call on a matching nullary target.')
add('GROUND_ZERO_MISSING', 'grounds',
    "    if 'W' not in doc['grant'] or 'C' not in doc['grant']:",
    "    if not doc['grant'].get('W') or not doc['grant'].get('C'):",
    'Treat a supplied zero balance as an absent configuration field.')
add('GROUND_PICK_ONE', 'grounds',
    "            if len(grounds)==1:\n                return {'class':'pre-entry','grounds':grounds}",
    "            if grounds:\n                return {'class':'pre-entry','grounds':grounds[:1]}",
    'Pick one of several distinct grounds instead of classifying multiple.')
add('GROUND_ORDINARY_BUYS_SELECTION', 'grounds',
    "    if observer == 'linked-exact':",
    "    if observer in ('ordinary','linked-exact'):",
    'Validate selected site and numbered visit under ordinary.')
add('GROUND_UNKNOWN_SELECTION_OK', 'grounds',
    "            g.append(('configuration', 'unknown-selected-occurrence'))",
    "            pass",
    'Treat nonexistent selected site as a valid never reached event.')
add('GROUND_STRUCTURAL_SELECTION_OK', 'grounds',
    "            g.append(('admission', 'structural-selection'))",
    "            pass",
    'Allow structural selection as a zero event.')
add('GROUND_VISIT_ZERO_OK', 'grounds',
    "            g.append(('configuration', 'selection-visit-out-of-range'))",
    "            pass",
    'Allow visit zero on a valid event selection.')
add('GROUND_SKIP_UNCALLED_DEFS', 'grounds',
    "    for d,s,op in unsupported:\n        g.append(('profile','missing-operation-row',d,s,op))",
    "    for d,s,op in unsupported:\n        if d==entry:\n            g.append(('profile','missing-operation-row',d,s,op))",
    'Ignore independently unsupported sites in definitions other than entry (including truly dead ones).')
add('GROUND_UNSUPPORTED_ONLY_BY_OPERATOR', 'grounds',
    "    for d,s,op in unsupported:\n        g.append(('profile','missing-operation-row',d,s,op))",
    "    found=set()\n    for d,s,op in unsupported:\n        if op not in found:\n            g.append(('profile','missing-operation-row',d,s,op)); found.add(op)",
    'Count unsupported forms by name, not each written occurrence.')
add('GROUND_HANDLES_DEFAULT_FIRST', 'grounds',
    "        g.append(('admission', 'unadmitted-handle'))",
    "        doc['admissions'][doc['offered'][0]]=next(iter(doc['pool']))",
    'Replace an unadmitted handle by the first catalogue entry.')
add('GROUND_CASE_CHOICES_SKIP', 'grounds',
    '    g.extend(bad_cases)', '    g.extend(())', 'Ignore independent choice and number grounds.')
for name,op in [('ENTRY_FREE','top'),('LITERAL_FREE','literal'),('LOCAL_FREE','local')]:
    if op=='top':
        add(name,'reads-entry',"            bound=self.charge(e,'top',1,0,",
            "            bound=self.charge(e,'top',0,0,", 'Charge no work at '+op+' commit.')
    else:
        add(name,'reads-entry','            return self.charge(e,op,1,0,lambda row:(v,{}),',
            '            return self.charge(e,op,0 if op=='+repr(op)+' else 1,0,lambda row:(v,{}),',
            'Charge no work at '+op+' commit.')
add('READS_CHARGE_VALUE_WIDTH', 'reads-entry',
    '            return self.charge(e,op,1,0,lambda row:(v,{}),',
    '            return self.charge(e,op,h(v.content),0,lambda row:(v,{}),',
    'Charge reads according to content width instead of constant one.')
add('LOCAL_FIRST_BINDER', 'reads-entry',
    "            v = env[t[1]] if op=='local' else Value(self.pool[t[1]],t[1])",
    "            v = next(iter(env.values())) if op=='local' else Value(self.pool[t[1]],t[1])",
    'Read first available reference rather than the resolved lexical binder.')
add('LITERAL_FIRST_POOL', 'reads-entry',
    "            v = env[t[1]] if op=='local' else Value(self.pool[t[1]],t[1])",
    "            v = env[t[1]] if op=='local' else Value(next(iter(self.pool.values())),next(iter(self.pool)))",
    'Read first catalogue reference instead of the resolved literal.')
add('CALL_ARITY_PRICE','call-let','            paid = self.charge(e,op,1,0,',
    '            paid = self.charge(e,op,len(vs),0,','Charge k work for k arguments.')
add('CALL_BODY_SECOND_ENTRY','call-let',
    "            result = self.run_site(t[1],target['root'],binder,self.act,depth+1)",
    "            ee=self.reach(t[1],TOP,self.act)\n            self.charge(ee,'top',1,0,lambda row:(Value(None,None),{}))\n            result = self.run_site(t[1],target['root'],binder,self.act,depth+1)",
    'Charge another entry at a callee despite the paid transfer.')
add('CALL_ARGUMENT_VISITS_REVERSED','call-let',
    '        vs = tuple(get(k) for k in children(t))',
    '        ks=children(t)\n        vs = tuple(reversed(tuple(get(k) for k in reversed(ks)))) if op=="call" else tuple(get(k) for k in ks)',
    'Evaluate arguments right-to-left, while assigning their written positions.')
add('CALL_BOUND_POSITIONS_REVERSED','call-let',
    "            binder = {t[1]+'.'+k:v for k,v in zip(target['parameters'],vs,strict=True)}",
    "            binder = {t[1]+'.'+k:v for k,v in zip(target['parameters'],reversed(vs),strict=True)}",
    'Stage arguments to the reversed order of parameters.')
add('CALL_RECORD_LAST_SUPPLIER_TWICE','call-let',
    "operands=vs,details={'assigned':refs,'target':t[1]})",
    "operands=vs,details={'assigned':refs[-1:]*len(refs),'target':t[1]})",
    'Report one shared supplying Commit even where positions have distinct origins.')
add('CALL_SUPPLY_BODY_EVENT','call-let',
    '            return Value(result.content,result.name,paid.origin)',
    '            return Value(result.content,result.name,result.origin)',
    'A returned nested call lends its body origin rather than its caller-site Commit.')
add('LET_CHARGE_EXTENSION','call-let',
    '            first = get(t[1])\n            return self.run_site',
    "            first = get(t[1])\n            self.charge(e,'let',1,0,lambda row:(first,{}))\n            return self.run_site",
    'Price free structural binding extension.')
add('LET_ORIGIN_INITIALIZER','call-let',
    "            return self.run_site(d,t[2],{**env,d+'.'+s:first},act,depth+1)",
    "            ans=self.run_site(d,t[2],{**env,d+'.'+s:first},act,depth+1)\n            return Value(ans.content,ans.name,first.origin)",
    'A completed let lends the initializer event instead of the returned body event.')
add('LET_REUSE_INPUT','call-let',
    "            return self.run_site(d,t[2],{**env,d+'.'+s:first},act,depth+1)",
    "            return self.run_site(d,t[2],{**env,d+'.'+s:next(iter(env.values()))},act,depth+1)",
    'Bind an already present outer value rather than the obtained initializer.')
add('LET_SKIP_UNUSED_INIT','call-let',
    '            first = get(t[1])',
    "            first = next(iter(env.values())) if d+'.'+s not in [z[1] for z in self.defs[d]['sites'].values() if z[0]=='local'] else get(t[1])",
    'Elide even paid initializer evaluation for a syntactically unused binder.')

add('T_VISITS_REVERSED', 'tuple',
    '        vs = tuple(get(k) for k in children(t))',
    '        ks=children(t)\n        vs=tuple(reversed(tuple(get(k) for k in reversed(ks)))) if op=="tuple" else tuple(get(k) for k in ks)',
    'Visit tuple fields right-to-left but stage them in original order.')
add('T_SLOTS_REVERSED', 'tuple','lambda row:reserve(x),check=\'PairCheck\',operands=vs,',
    "lambda row:reserve(tuple(reversed(x))),check='PairCheck',operands=vs,",
    'Reverse staged slots while keeping evaluation order and price.')
add('T_SLOT_LEFT_DUPLICATED', 'tuple','lambda row:reserve(x),check=\'PairCheck\',operands=vs,',
    "lambda row:reserve(x[:1]*len(x)),check='PairCheck',operands=vs,",
    'Fill every staged slot from the first obtained reference.')
add('T_REPEAT_BILL_ONCE', 'tuple','            terms = tuple(h(k) for k in x)',
    '            terms = tuple(h(k) for k in dict.fromkeys(x))',
    'Charge each distinct child class once rather than every written contribution.')
add('T_REPEAT_CELL_ONCE', 'tuple','sum(terms)+len(x)+1,len(x)+1,',
    'sum(terms)+len(x)+1,len(set(x))+1,','Charge construction once per distinct child class.')
add('T_OMIT_CONTRIBUTION', 'tuple','            terms = tuple(h(k) for k in x)',
    '            terms = ()','Omit field contributions to work.')
add('T_ONE_FOR_NATURAL', 'tuple','            terms = tuple(h(k) for k in x)',
    '            terms = (1,)*len(x)','Treat natural-width contributions as one.')
add('T_DEEP_TUPLE_CONTRIBUTION','tuple','            terms = tuple(h(k) for k in x)',
    '            def deep(k):\n                return h(k) if natural(k) or k==NONE or not k else sum(map(deep,k))\n            terms=tuple(map(deep,x))',
    'Charge a tuple field by recursively summing contained widths.')
add('T_ZERO_WIDTH_ZERO','tuple','            terms = tuple(h(k) for k in x)',
    '            terms = tuple(0 if k==0 else h(k) for k in x)',
    'Use width zero for a zero natural field.')
add('T_FREE_HEADER_WORK','tuple','sum(terms)+len(x)+1,len(x)+1,',
    'sum(terms)+len(x),len(x)+1,','Omit header work.')
add('T_FREE_HEADER_CELLS','tuple','sum(terms)+len(x)+1,len(x)+1,',
    'sum(terms)+len(x)+1,len(x),','Omit the one-cell header.')
add('T_WORK_PLUS_ONE','tuple','sum(terms)+len(x)+1,len(x)+1,',
    'sum(terms)+len(x)+2,len(x)+1,','Overcharge one work per tuple-header formation.')
add('T_OMIT_SLOT_WORK','tuple','sum(terms)+len(x)+1,len(x)+1,',
    'sum(terms)+1,len(x)+1,','Omit the per-slot work term.')
add('T_ZERO_ARITY_FREE','tuple','sum(terms)+len(x)+1,len(x)+1,',
    'sum(terms)+len(x)+int(bool(x)),len(x)+int(bool(x)),','Make empty formation free (both axes of one special path).')
add('T_INTERN_HIT_DISCOUNT','tuple','sum(terms)+len(x)+1,len(x)+1,',
    'sum(terms)+len(x)+1,0 if x in self.canon else len(x)+1,',
    'Suppress construction bill on a tuple interning hit.')
add('T_QUOTE_WRONG_PHASE','tuple',"lambda row:reserve(x),check='PairCheck',operands=vs,",
    "lambda row:reserve(x),check='WorkCheck',operands=vs,",
    'Mislabel the paired check as a work check.')
add('IN_SEED_UNROOTED_TUPLES','tuple',
    '        self.canon = {x:r for r,x in self.pool.items() if natural(x) or r in live}',
    '        self.canon = {x:r for r,x in self.pool.items()}',
    'Seed all unrooted tuple names instead of only roots.')
add('IN_ONLY_ROOTED_NATURALS','tuple',
    '        self.canon = {x:r for r,x in self.pool.items() if natural(x) or r in live}',
    '        self.canon = {x:r for r,x in self.pool.items() if r in live}',
    'Forget the shared preseed of unrooted catalogue naturals.')
add('IN_A2A_INSTALLS_EMPTY','tuple',
    "        if profile == 'a2-pair':\n            self.canon.setdefault((), ('builtin','empty-tuple'))",
    "        if profile in ('a2-tuple-pair','a2-pair'):\n            self.canon.setdefault((), ('builtin','empty-tuple'))",
    'Install reserved empty and none in A2a, where no constants are installed.')
add('IN_A2B_REPLACES_ROOTED_EMPTY','tuple',
    "            self.canon.setdefault((), ('builtin','empty-tuple'))",
    "            self.canon[()]=('builtin','empty-tuple')",
    'Lose the existing rooted empty reference while installing the constant.')
add('F_NO_FORMED_HITS','tuple','        if content in self.canon:\n            return (Value(content, self.canon[content]), True)',
    '        if content in self.canon and not (isinstance(self.canon[content],tuple) and self.canon[content][0]=="formed"):\n            return (Value(content, self.canon[content]), True)',
    'Fail previously formed interning hits, keeping original prices.')
add('F_ADVANCE_ON_HIT','tuple','        if content in self.canon:\n            return (Value(content, self.canon[content]), True)',
    '        if content in self.canon:\n            self.number+=1\n            return (Value(content, self.canon[content]), True)',
    'Consume an ordinal on a hit, shifting the next genuine miss.')
add('F_SEPARATE_KIND_ORDINALS','tuple',
    "        name = ('formed', self.number)\n        self.canon[content] = name",
    "        name=('formed',1+sum(isinstance(a,tuple) and a[0]=='formed' and natural(k)==natural(content) for k,a in self.canon.items()))\n        self.canon[content] = name",
    'Use separate ordinal streams for natural and tuple formations.')
add('T_INTERN_UNORDERED_KEY','tuple',
    '        self.check_formed_shape(content)\n        if content in self.canon:',
    "        self.check_formed_shape(content)\n        if kind(content)=='tuple':\n            for old,ref in self.canon.items():\n                if kind(old)=='tuple' and Counter(old)==Counter(content):\n                    return Value(old,ref),True\n        if content in self.canon:",
    'Intern tuples by unordered bag of children; may reuse a different ordered result.')

add('G_ALWAYS_SLOT_ZERO','get',
    "return self.leaf(x[0][i]), {'route':'inside','accesses':(*accesses,('slot',i))}",
    "return self.leaf(x[0][0]), {'route':'inside','accesses':(*accesses,('slot',0))}",
    'An in-range get reads slot zero irrespective of i.')
add('G_ALWAYS_LAST_SLOT','get',
    "return self.leaf(x[0][i]), {'route':'inside','accesses':(*accesses,('slot',i))}",
    "return self.leaf(x[0][-1]), {'route':'inside','accesses':(*accesses,('slot',j-1))}",
    'An in-range get always reads the last slot.')
add('G_ONE_BASED','get','                if i>=j:',
    '                i=i-1\n                if i<0 or i>=j:',
    'Read using one-origin indices.')
add('G_ACCEPT_AT_BOUNDARY','get','                if i>=j:',
    '                if i==j and j>0: i=j-1\n                if i>=j:',
    'Treat exact upper boundary as the last valid field.')
add('G_REJECT_LAST','get','                if i>=j:',
    '                if i>=j-1:','Reject the legal last field.')
add('G_UNNEEDED_POSITION_DIGITS','get',
    "accesses = () if j==0 or bits(i)>bits(j) else ('position-payload',)",
    "accesses = ('position-payload',)",
    'Read index digits even on the E2 paid width/empty shortcut. Permitted by base GET but not the frozen exact route.',
    standing='E2-exact-route')
add('G_OMIT_REQUIRED_INDEX_DIGITS','get',
    "accesses = () if j==0 or bits(i)>bits(j) else ('position-payload',)",
    "accesses = ()",
    'Lose the required paid index-value access witness.')
add('G_RECORD_SLOT_AFTER_OUTSIDE','get',
    "return self.leaf(NONE), {'route':'outside','accesses':accesses}",
    "return self.leaf(NONE), {'route':'outside','accesses':(*accesses,('slot',0))}",
    'Record a slot access on a paid out-of-range route.')
add('G_RECORD_FIELD_CONTENT_READ','get',
    "return self.leaf(x[0][i]), {'route':'inside','accesses':(*accesses,('slot',i))}",
    "return self.leaf(x[0][i]), {'route':'inside','accesses':(*accesses,('slot',i),'field-payload')}",
    'Read selected field payload instead of merely retaining the field reference.')
add('G_CLAMP_OUTSIDE','get','                if i>=j:',
    '                if i>=j and j>0: i=j-1\n                if i>=j:',
    'Clamp any out-of-range index to the final field if arity is nonzero.')
add('G_OUTSIDE_RETURNS_EMPTY','get',
    "return self.leaf(NONE), {'route':'outside','accesses':accesses}",
    "return self.leaf(()), {'route':'outside','accesses':accesses}",
    'Return admitted empty tuple rather than option.none outside range.')
add('G_WRONG_KIND_RETURNS_SUBJECT','get',
    "return self.leaf(NONE), {'route':'wrong-kind','accesses':()}",
    "return vs[0], {'route':'wrong-kind','accesses':()}",
    'Return the subject instead of built-in none on wrong kind.')
add('G_WIDTH_NOT_INVOICE','get',
    "return self.charge(e,op,sum(map(h,x))+1,0,pick,operands=vs,",
    "return self.charge(e,op,3,0,pick,operands=vs,",
    'Use fixed work 3 instead of both operand contributions plus one.')
add('G_CONSTRUCTION_ONE','get',
    "return self.charge(e,op,sum(map(h,x))+1,0,pick,operands=vs,",
    "return self.charge(e,op,sum(map(h,x))+1,1,pick,operands=vs,",
    'Charge a constructed cell for retaining an existing value.')
add('G_EVAL_INDEX_FIRST','get','        vs = tuple(get(k) for k in children(t))',
    '        ks=children(t)\n        vs=tuple(reversed(tuple(get(k) for k in reversed(ks)))) if op=="get" else tuple(get(k) for k in ks)',
    'Evaluate the index before the subject without exchanging their meanings.')
add('G_EQUIVALENT_GE','get','                if i>=j:',
    '                if not i<j:','Same comparison by logical negation on natural i and j.',
    standing='equivalent')

add('L_RETURN_ARITY_MINUS_ONE','length',
    "lambda row:reserve(j),\n                                   check='PairCheck'",
    "lambda row:reserve(max(0,j-1)),\n                                   check='PairCheck'",
    'Return last position rather than arity, keeping tested quote.')
add('L_EMPTY_ZERO_BITS','length','return self.charge(e,op,1+bits(j),bits(j),',
    'return self.charge(e,op,1+j.bit_length(),j.bit_length(),','Incorrect width zero for length(⟨⟩).')
add('L_ARITY_AS_WIDTH','length','return self.charge(e,op,1+bits(j),bits(j),',
    'return self.charge(e,op,1+j,j,','Bill arity instead of binary digit count.')
add('L_CELLS_PER_ARITY','length','return self.charge(e,op,1+bits(j),bits(j),',
    'return self.charge(e,op,1+bits(j),j,','Treat each tuple position as one result construction digit.')
add('L_NO_WORK_HEADER','length','return self.charge(e,op,1+bits(j),bits(j),',
    'return self.charge(e,op,bits(j),bits(j),','Omit one work unit on the tuple branch.')
add('L_WRONG_RETURNS_ZERO','length',
    "return self.charge(e,op,h(a)+1,0,lambda row:(self.leaf(NONE),{'route':'wrong-kind'}),",
    "return self.charge(e,op,h(a)+1,0,lambda row:(self.form(0)[0],{'route':'wrong-kind'}),",
    'Turn wrong kind into a computed zero instead of none.')
add('L_LESS_THAN_TWO_CONSTANT','length','return self.charge(e,op,1+bits(j),bits(j),',
    'return self.charge(e,op,2,1,','Use one result digit for every arity.')
add('L_REDUCE_HIT_PRICE','length','return self.charge(e,op,1+bits(j),bits(j),',
    'return self.charge(e,op,1+bits(j),0 if j in self.canon else bits(j),',
    'Discount construction on a pre-existing length result.')
add('L_SIZE_PASS_ON_TUPLE','length',
    "return self.charge(e,op,1+bits(j),bits(j),lambda row:reserve(j),",
    "return self.charge(e,op,1+bits(j),bits(j),lambda row:(row['phases'].append('SizePass') or reserve(j)),",
    'Add an unnecessary funded size-pass fragment on the header-known length route; preserve quote and affordability.')

add('G_WRONG_KIND_INDEX_AS_ZERO','get',
    "if not isinstance(x[0],tuple) or x[0]==NONE or not natural(x[1]):\n                    return self.leaf(NONE), {'route':'wrong-kind','accesses':()}\n                row['phases'].append('PositionCheck')\n                j,i = len(x[0]),x[1]",
    "if not isinstance(x[0],tuple) or x[0]==NONE:\n                    return self.leaf(NONE), {'route':'wrong-kind','accesses':()}\n                row['phases'].append('PositionCheck')\n                j,i = len(x[0]),(x[1] if natural(x[1]) else 0)",
    'Coerce a non-natural index to zero rather than giving wrong-kind none.')
add('L_WRONG_NATURAL_WIDTH_IGNORED','length',
    "return self.charge(e,op,h(a)+1,0,lambda row:(self.leaf(NONE),{'route':'wrong-kind'}),",
    "return self.charge(e,op,2,0,lambda row:(self.leaf(NONE),{'route':'wrong-kind'}),",
    'Treat every wrong-kind subject as contribution one.')
add('L_RECORD_SLOT_ACCESS','length',
    "lambda row:reserve(j),\n                                   check='PairCheck'",
    "lambda row:(lambda v,e:(v,{**e,'accesses':(('slot',0),)}))(*reserve(j)),\n                                   check='PairCheck'",
    'Report a tuple field access on the header-only length route.')

add('A_NATURAL_SUBSTITUTED_SUB','arith',
    '                val=lambda:x[0]+x[1]',
    '                val=lambda:max(0,x[0]-x[1])','Implement natural Add as truncated subtraction.')
add('S_OPERANDS_REVERSED','arith','                val=lambda:max(0,x[0]-x[1])',
    '                val=lambda:max(0,x[1]-x[0])','Exchange order of natural Sub values.')
add('S_ABSOLUTE_DIFFERENCE','arith','                val=lambda:max(0,x[0]-x[1])',
    '                val=lambda:abs(x[0]-x[1])','Use magnitude instead of truncating negative subtraction to zero.')
add('A_WIDTH_MAX_IS_MIN','arith',
    '            m,p = max(a,b),bits(2*(a+b+2))',
    '            m,p = (min(a,b) if op=="add" else max(a,b)),bits(2*(a+b+2))',
    'Use the smaller width to size natural Add work.')
add('A_RESULT_WORK_NO_TOP_DIGIT','arith','                r=m+1\n                en=',
    '                r=m\n                en=','Drop the extra result digit from Add work R.')
add('S_RESULT_WORK_BY_MAX','arith','                r=a\n                en=',
    '                r=m\n                en=','Use max operand width, not left width, in Sub work R.')
add('A_IGNORE_TEMPORARY','arith','return self.charge(e,op,a+b+r+4*p+2*(m+1),lambda:bits(val()),',
    'return self.charge(e,op,a+b+r+(0 if op=="add" else 4*p)+2*(m+1),lambda:bits(val()),',
    'Omit Add temporary term 4p.')
add('S_IGNORE_TEMPORARY','arith','return self.charge(e,op,a+b+r+4*p+2*(m+1),lambda:bits(val()),',
    'return self.charge(e,op,a+b+r+(0 if op=="sub" else 4*p)+2*(m+1),lambda:bits(val()),',
    'Omit Sub temporary term 4p.')
add('ARITH_TEMP_WRONG_WIDTH','arith',
    '            m,p = max(a,b),bits(2*(a+b+2))',
    '            m,p = max(a,b),bits(a+b+2)',
    'Use p without the documented 2 factor.')
add('ARITH_ONE_SCAN_BILL','arith','return self.charge(e,op,a+b+r+4*p+2*(m+1),lambda:bits(val()),',
    'return self.charge(e,op,a+b+r+4*p+(m+1),lambda:bits(val()),',
    'Omit one natural arithmetic scan from the work quote.')
add('ARITH_BOUND_AS_MEASURED_SIZE','arith',
    'return self.charge(e,op,a+b+r+4*p+2*(m+1),lambda:bits(val()),',
    'return self.charge(e,op,a+b+r+4*p+2*(m+1),lambda:en[1],',
    'Charge upper header bound in place of measured normalized width.')
add('ARITH_ZERO_HAS_NO_DIGITS','arith',
    'return self.charge(e,op,a+b+r+4*p+2*(m+1),lambda:bits(val()),',
    'return self.charge(e,op,a+b+r+4*p+2*(m+1),lambda:val().bit_length(),',
    'Charge no constructed digit for a natural zero result.')
add('ARITH_MEASURE_BEFORE_WORK','arith',
    '            lo,hi = widths if widths is not None else (c,c)',
    '            if callable(c): phases.append("SizePass")\n            lo,hi=(c(),c()) if callable(c) else (c,c)',
    'Measure arithmetic result width before funding work on a refusal.')
add('A_WIDTH_EQUAL_NOT_SINGLETON','arith',
    '                en=(r,r) if a==b and a>=2 else (m,r)',
    '                en=(m,r)','Forget exact singleton width on equal Add widths >=2.')
add('S_UNDERWIDTH_NOT_SINGLETON','arith',
    '                en=(1,1) if a<b else (1,max(1,a-1)) if a==b else (1,a) if a==b+1 else (a-1,a)',
    '                en=(1,b) if a<b else (1,max(1,a-1)) if a==b else (1,a) if a==b+1 else (a-1,a)',
    'Forget the single width-one outcome on narrower dividend operand.')
add('S_WIDTH_EQUAL_NOT_CLIPPED','arith',
    '                en=(1,1) if a<b else (1,max(1,a-1)) if a==b else (1,a) if a==b+1 else (a-1,a)',
    '                en=(1,1) if a<b else (1,a) if a==b else (1,a) if a==b+1 else (a-1,a)',
    'Overstate the equal-width maximum Sub demand by one.')
add('S_ADJACENT_EXCLUDES_ONE','arith',
    '                en=(1,1) if a<b else (1,max(1,a-1)) if a==b else (1,a) if a==b+1 else (a-1,a)',
    '                en=(1,1) if a<b else (1,max(1,a-1)) if a==b else (2,a) if a==b+1 else (a-1,a)',
    'Exclude possible width one from the adjacent-width Sub enclosure.')
add('S_GAP_FORGETS_LOWER_BOUND','arith',
    '                en=(1,1) if a<b else (1,max(1,a-1)) if a==b else (1,a) if a==b+1 else (a-1,a)',
    '                en=(1,1) if a<b else (1,max(1,a-1)) if a==b else (1,a)',
    'Widen the large-width-gap Sub lower endpoint from a−1 to one.')
add('ARITH_WRONG_TUPLE_AS_ZERO','arith',
    "            if not all(map(natural,x)):\n                return self.charge(e,op,sum(map(h,x))+1,0,",
    "            if not all(map(natural,x)):\n                x=tuple(z if natural(z) else 0 for z in x)\n                return self.charge(e,op,sum(map(h,x))+1,0,",
    'Drop compound argument kind before computing the wrong-kind tariff.')
add('ARITH_WRONG_RETURNS_ZERO','arith',
    "lambda row:(self.leaf(NONE),{'route':'wrong-kind'}),\n                                   operands=vs",
    "lambda row:(self.form(0)[0],{'route':'wrong-kind'}),\n                                   operands=vs",
    'Replace existing none with constructed zero on wrong kind.')
add('ARITH_RIGHT_EVAL_FIRST','arith','        vs = tuple(get(k) for k in children(t))',
    '        ks=children(t)\n        vs=tuple(reversed(tuple(get(k) for k in reversed(ks)))) if op in ARITH else tuple(get(k) for k in ks)',
    'Visit right operand before left while preserving their ordered meanings.')
add('ARITH_SKIP_WORK_RELEASE','arith',"                if widths is not None:\n                    phases.extend(['ConstructionCheck','Release'])",
    "                if widths is not None:\n                    phases.append('ConstructionCheck')",
    'Omit release on the measured construction-refusal branch.')
add('ARITH_C_REFUSAL_NO_MEASURE','arith',
    "            if callable(c):\n                phases.extend(['WorkHold','SizePass'])",
    "            if callable(c):\n                phases.extend(['WorkHold'] if self.c==0 else ['WorkHold','SizePass'])",
    'Omit the size-pass evidence if the construction balance is zero.')

add('CHECK_EXACT_WORK_REFUSES','transfers','        if self.w < w:',
    '        if self.w <= w:','Use the wrong side of the exact-work boundary.')
add('CHECK_EXACT_C_REFUSES','transfers','            if self.c < c:',
    '            if c>0 and self.c <= c:','Reject exact positive construction balance.')
add('CHECK_C_BEFORE_W','transfers','        if self.w < w:',
    "        if type(c) is int and self.c<c:\n            axis='construction'\n            row['deficits']=(max(0,w-self.w),(c-self.c,c-self.c))\n        elif self.w < w:",
    'Give construction priority when a known pair falls short on both axes.')
add('CHECK_CHARGE_REFUSED_WORK','transfers',
    '            row.update(axis=axis, debit=(0,0), post=(self.w,self.c))',
    '            row.update(axis=axis, debit=(min(w,self.w),0), post=(max(0,self.w-w),self.c))\n            self.w=max(0,self.w-w)',
    'Spend work on an event that refuses rather than preserving the paid prefix.')
add('STOP_LOSE_PRIMARY_AXIS','transfers',"            obs = {'stop':e.row['axis']}",
    "            obs = {'stop':'work'}",'Flatten construction cut into work cut.')
add('STOP_PARENT_ORIGIN','transfers','            first=e.row[\'e\']',
    "            first=self.reached[1] if len(self.reached)>1 else e.row['e']",
    'Propagate the root expression site instead of original first refusing site.')
add('STOP_VISIT_LATER_CHILD','transfers','        vs = tuple(get(k) for k in children(t))',
    "        vals=[]; first=None\n        for k in children(t):\n            try: vals.append(get(k))\n            except Cut as stopped:\n                if first is None: first=stopped\n        if first is not None: raise first\n        vs=tuple(vals)",
    'Continue attempting later siblings after the first child refusal, then propagate that original cut.')
add('STOP_SUPPRESS_INNER_RECORD','transfers',
    '            self.rows.append(row)\n            raise Cut(row)',
    '            raise Cut(row)',
    'Fail to retain the private refusal record while returning the same primary stop.')
add('SAMPLE_ALWAYS_END','sampling',
    "            obs['sample']=self.sample if self.sample is not None else ((0,0),(self.w,self.c))",
    "            obs['sample']=(self.sample[0] if self.sample is not None else (0,0),(self.w,self.c))",
    'Buy final available pair instead of immediately post-selected Commit balance.')
add('SAMPLE_LATEST_PAID_IF_UNREACHED','sampling',
    "            obs['sample']=self.sample if self.sample is not None else ((0,0),(self.w,self.c))",
    "            obs['sample']=self.sample if self.sample is not None else (next((r['debit'] for r in reversed(self.rows) if 'axis' not in r),(0,0)),(self.w,self.c))",
    'Return previous debit instead of zero when no selected event paid.')
add('SAMPLE_IGNORE_VISIT','sampling',
    "        if tuple(self.d['selection']) == e[:3]:",
    "        if tuple(self.d['selection'][:2]) == e[:2] and self.sample is None:",
    'Buy first matching site rather than requested visit.')
add('SAMPLE_MAKE_ATTEMPT_FROM_ZERO','sampling',
    "            obs['sample']=self.sample if self.sample is not None else ((0,0),(self.w,self.c))",
    "            obs['sample']=self.sample if self.sample is not None else ((0,0),(self.w,self.c))\n            if self.sample is None:\n                self.rows.append({'e':tuple(self.d['selection'])+(1,),'op':'invented-attempt','debit':(0,0),'post':(self.w,self.c)})",
    'Invent an event record from an explicit no-Commit public purchase.')
add('PROJ_REVERSE_TUPLES','sampling','    return [public(x, fuel) for x in v]',
    '    return [public(x, fuel) for x in reversed(v)]','Project tuple slots in reverse at every nesting level.')
add('PROJ_DROP_REPEATED_SLOT','sampling','    return [public(x, fuel) for x in v]',
    '    return [public(x, fuel) for x in dict.fromkeys(v)]','Expand only distinct children in ordinary output.')
add('PROJ_NONE_AS_UNIT','sampling',"        return {'none': []}",
    '        return []','Erase the distinction between none and its empty payload.')
add('T_FOLDED_CONTRIB_EQUIVALENT','tuple',
    '            terms = tuple(h(k) for k in x)',
    '            terms = tuple((k.bit_length() or 1) if natural(k) else 1 for k in x)',
    'Expand h inline with exact widths and one at compound positions.',
    standing='equivalent')
add('L_EQUIVALENT_WIDTH','length','return self.charge(e,op,1+bits(j),bits(j),',
    'return self.charge(e,op,1+(j.bit_length() or 1),(j.bit_length() or 1),',
    'For all natural arities, bit_length() or 1 equals max(1, bit_length()).',
    standing='equivalent')

# Two near cancellation hypotheses are supplied on purpose. These are not an
# arbitrary quadratic expansion of the mutation list.
PAIRS=(('T_SLOTS_REVERSED','PROJ_REVERSE_TUPLES','A flat paid tuple can look normal after a second reversal, but private origins and nested use can differ.'),
       ('ENTRY_FREE','T_WORK_PLUS_ONE','One released top work and one excess header work cancel the terminal work total on a single funded tuple; they do not generally cancel the selected sample or a cut.'))

def spec(key):
    return next(x for x in rows if x['id']==key)

def module(keys,source=V0):
    for key in keys:
        x=spec(key)
        if source.count(x['old'])!=1:
            raise ValueError(('mutation target absent/ambiguous',key,source.count(x['old'])))
        source=source.replace(x['old'],x['new'],1)
    k='_desk_mut_'+('_'.join(keys) or 'baseline')
    m=types.ModuleType(k)
    import sys
    sys.modules[k]=m
    try:
        exec(compile(source,'<authored-desk-model>','exec'),m.__dict__)
    finally:
        sys.modules.pop(k,None)
    return m

if __name__=='__main__':
    import json
    for x in rows:
        module([x['id']])
    for a,b,_ in PAIRS:
        module([a,b])
    print(json.dumps({'mutations':rows,'pairs':PAIRS},ensure_ascii=False,indent=2,sort_keys=True))
