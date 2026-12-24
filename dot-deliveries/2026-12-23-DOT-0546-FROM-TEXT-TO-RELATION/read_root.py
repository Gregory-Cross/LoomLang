"""Post-reveal root-only parser. Structural result only; no full R+ claim."""
import re,sys
import read_text as g
# Need ternary and the fixed stack helper hex literal. Do not add arbitrary C syntax.
g.LEX=re.compile(g.LEX.pattern.replace('[{}()[\\];,.*&!<>=+:#-]','[{}()[\\];,.*&!<>=+:#?-]'))
def check(v,msg):
    if not v:raise g.Relation(msg)
def parse(text):
    ts,end=g.lex(text); p=g.Parser(ts); tab={}
    while p.peek()=='#':
        p.take('#');kind=p.take()
        if kind=='include':
            p.take('"a1.h"');break
        if kind!='define':p.fail("prefix")
        name=p.take();val=p.take()
        if name not in ('LOOM_A1','LOOM_A2','LOOM_A3','A1_DEPTH','A1_FILL') or val!=('0' if name=='A1_FILL' else '64' if name=='A1_DEPTH' else '1'):p.fail("prefix binding")
    else:p.fail("missing include")
    # Tables only. Exact types and names, explicit initializers.
    while p.peek() not in ('const','A1_GUARD',''):
        h,d=p.declaration()
        name=h[h.index('[')-1] if '[' in h else h[-1]
        if name in tab:p.fail("duplicate table")
        tab[name]=(h,d)
        if h[:3]==['static','const','image']:break
    def val(name):
        if name not in tab:p.fail("missing table "+name)
        return [g.flat(x) for x in g.enclosed(tab[name][1])]
    def dim(name,typ):
        h,d=tab[name]
        if len(h)!=5 or h[:3]!=[typ,name,'['] or h[-1]!=']' or val(name)!=['0']:p.fail("zeroed table "+name)
        return g.integer(h[3])
    cap=dim('loom_a1_tickets','ticket');n=dim('loom_a1_visits','uint64_t')
    check(tab['loom_a1_projection'][0]==['cell','loom_a1_projection'] and val('loom_a1_projection')==['0'],"projection init")
    rows=[g.node(x) for x in g.enclosed(tab['nodes'][1])]
    check(len(rows)==n and n>=2,'row count')
    img=val('program')
    if len(img)!=31:p.fail("image columns")
    if img[10:14]!=['NULL','NULL','0','0'] or img[25:31]!=['NULL','NULL','0','NULL','NULL','0']:p.fail("outside root-only tables")
    check(img[4:10]==['nodes',str(n),str(cap),'loom_a1_tickets','loom_a1_visits','&loom_a1_projection'],'image dimensions')
    check(img[14]=='written' and img[16:19]==['0','3','declared'] and img[20]=='choices' and img[22:25]==['spoiled','0','{NULL,NULL}'],'image fields')
    check(val('spoiled')==['NULL'],'no spoiled')
    check(len(val('declared'))==g.integer(img[19])+1 and len(val('choices'))==g.integer(img[21])+1,'choice counts')
    check(val('declared')[-1]==val('choices')[-1]=='{NULL,NULL}','choice sentinel')
    check(val('choices')[:3]==['{"option","2"}','{"order","3"}','{"truth","2"}'],'builtin choices')
    # Type headers as source grammar names; no extra tables.
    check(tab['nodes'][0]==['static','const','node','nodes','[',']'],'nodes type')
    check(tab['program'][0]==['static','const','image','program'],'image type')
    for name,typ in [('written','size_t'),('declared','m1_choice'),('choices','m1_choice')]:
        check(tab[name][0]==['static','const',typ,name,'[',']'],'table type')
    check(tab['spoiled'][0]==['static','const','char','*','const','spoiled','[',']'],'spoiled type')
    entry=g.string(img[2]);binder=g.string(img[3]);profile=g.string(img[1]);digest=g.string(img[0])
    check(profile in ('a3a-pair','a3b-pair') and re.fullmatch('[0-9a-f]{64}',digest) is not None,'profile/digest shape')
    allowed={'loom_a1_tickets','loom_a1_visits','loom_a1_projection','nodes','program','written','declared','choices','spoiled'}
    children=[]
    for i,r in enumerate(rows):
        if r['definition']!=entry or r['op'] in ('CALL','LET','ANALYSIS'):p.fail("outside single root no-call/let/analysis")
        check(r['site']==entry+'.'+r['occ'] and r['formals'] is None and r['arms'] is None and r['callee'] is None,'node namespace')
        if r['args'] is None:ch=[]
        else:
            name='args_'+str(i);check(r['args']==i and name in tab,'args index')
            check(tab[name][0]==['static','const','size_t',name,'[',']'],'args type')
            allowed.add(name);ch=list(map(g.integer,val(name)))
        check(len(ch)==r['arity'] and all(0<j<i for j in ch) and len(set(ch))==len(ch),'child order/arity')
        for k,j in enumerate(ch,1):check(rows[j]['parent']==i and rows[j]['position']==k,'parent/position')
        children.append(ch)
        if r['op'] in ('ENTRY','LOCAL','LITERAL'):check(not ch,'leaf arity')
        elif r['op'] in ('ADD','SUB','COMPARE','GET'):check(len(ch)==2,'binary arity')
        elif r['op'] in ('CASE','LENGTH'):check(len(ch)==1,'unary arity')
        if r['op']=='LITERAL':check(r['literal'] is not None,'literal label')
        else:check(r['literal'] is None,'nonliteral label')
        if r['op']=='LOCAL':check(r['binding']==0,'sole formal')
    check(set(tab)==allowed,'extra declaration')
    check(rows[0]['op']=='ENTRY' and rows[0]['dest']==0 and rows[0]['occ']=='entry','entry')
    check(all(r['op']!='ENTRY' for r in rows[1:]),'unique entry')
    check(rows[-1]['parent']==rows[-1]['position']==0,'root parent')
    written=list(map(g.integer,val('written')))
    check(written[-1:]==[0] and len(written)==g.integer(img[15])+1 and set(written[:-1])=={i for i,r in enumerate(rows) if r['op']=='LITERAL'} and len(set(written))==len(written),'written table')
    # Fixed helper, root and diagnostics. Parse normalized token forms; exact
    # patterns below are consciously post-reveal spelling choices.
    rest=g.flat([t.value for t in ts[p.i:]])
    pre='constimage*a1_image(void){return&program;}A1_GUARD(stack_helper,static__attribute__((noinline))voidfill(void){volatileunsignedcharp[A1_FILL];for(size_ti=0;i<sizeofp;++i)p[i]=0xa5;})'
    check(rest.startswith(pre),'image accessor and fill')
    rest=rest[len(pre):]
    m=re.match(r'static__attribute__\(\(noinline\)\)m1_statusroot\(run\*r\)\{cellframe\[([0-9]+)\]=\{0\};activationf=\{\.cells=frame\};',rest)
    if not m:p.fail("root header or additional function")
    F=int(m[1]);check(F>0 and all(r['dest']<F for r in rows),'frame capacity');rest=rest[m.end():]
    abstract=[];seen=set()
    def walk(i):
        check(i not in seen,'duplicated/unreachable path');seen.add(i)
        for j in children[i]:walk(j)
        abstract.append(('step',i))
        for j in reversed(children[i]):abstract.append(('release',rows[j]['dest']))
    abstract.append(('step',0));walk(n-1)
    check(seen==set(range(1,n)),'unreachable row')
    abstract.extend([('move',rows[-1]['dest']),('release',0),('project',None),('release-projection',None)])
    def expected(a,i):
        if a=='step':return f'if(!a1_step(r,&f,{i}))gotostop;'
        if a=='release':return f'if(!a1_release(r,&f,{i},false))returnM1_INVALID;'
        if a=='move':return f'if(!a1_move(r,&f,{i}))gotostop;'
        if a=='project':return 'if(!a1_project(r)){if(r->transport_stop||r->resource)gotostop;returnM1_INVALID;}'
        return 'if(!a1_release(r,&f,SIZE_MAX,false))returnM1_INVALID;'
    for a,i in abstract:
        instruction=expected(a,i)
        check(rest.startswith(instruction),'normal instruction '+a+' '+str(i));rest=rest[len(instruction):]
    foot=f'returnM1_DONE;stop:if(r->fault)returnM1_INVALID;for(size_ti={F};i-->0;)if(!a1_release(r,&f,i,true))returnM1_INVALID;a1_abandon(r,&f);if(r->transport_stop||r->resource){{if(!a1_release(r,&f,SIZE_MAX,true))returnM1_INVALID;returnM1_INCOMPLETE;}}returna1_project(r)?M1_DONE:M1_INCOMPLETE;}}m1_statusa1_root(run*r){{A1_GUARD(stack_entry,fill();)returnroot(r);}}'
    check(rest.startswith(foot),'cleanup/root wrapper');rest=rest[len(foot):]
    # Diagnostics exact finite patterns; strings must decode with proper prefixes.
    s=g.S
    em=re.match(r'constchar\*a1_empty\(size_ti,boolread\)\{((?:if\(i==[0-9]+\)returnread\?'+s+':'+s+';)*)returnread\?('+s+'):('+s+');\}',rest)
    check(em is not None,'empty diagnostic')
    for a,b in re.findall(r'returnread\?('+s+'):('+s+');',em[0]):check(g.string(a).startswith('empty read source ') and g.string(b).startswith('empty '),'empty prefix')
    rest=rest[em.end():]
    fm=re.match(r'constchar\*a1_full\(size_ti\)\{((?:if\(i==[0-9]+\)return'+s+';)*)return('+s+');\}',rest)
    check(fm is not None,'full diagnostic')
    for a in re.findall(r'return('+s+');',fm[0]):check(g.string(a).startswith('full destination '),'full prefix')
    rest=rest[fm.end():]
    check(rest=='constchar*a1_cell_name(size_tcall,size_ti,boolread){if(i==SIZE_MAX)returna1_empty(i,read);switch(call){}returna1_empty(i,read);}constchar*a1_cell_full(size_tcall,size_ti){if(i==SIZE_MAX)returna1_full(i);switch(call){}returna1_full(i);}','diagnostics closure')
    # Simple simulated ownership relation at each normal step.
    cells={};live=set();proj=None;observed=[];maxlive=0
    for a,i in abstract:
        if a=='step':
            row=rows[i];dst=row['dest'];check(dst not in cells,'destination occupied')
            check(all(cells.get(rows[j]['dest'])==j for j in children[i]),'operand identity')
            if row['op']=='LOCAL':check(cells.get(0)==0,'formal absent')
            cells[dst]=i;live.add(i);observed.append((row['site'],row['op'].lower()))
        elif a=='release':
            check(i in cells,'release empty');live.remove(cells.pop(i))
        elif a=='move':
            check(i in cells and proj is None,'projection move');proj=cells.pop(i)
        elif a=='project':check(proj==n-1,'root result')
        else:live.remove(proj);proj=None
        check(set(cells.values())|({proj} if proj is not None else set())==live and len(cells)+(proj is not None)==len(live),'bijection')
        maxlive=max(maxlive,len(live));check(maxlive<=cap,'ticket capacity')
    check(not live and not cells and proj is None,'complete release')
    return dict(tokens=ts,end=end,steps=abstract,observed=observed,rows=rows,maxlive=maxlive,subject=digest,profile=profile,binder=binder)
