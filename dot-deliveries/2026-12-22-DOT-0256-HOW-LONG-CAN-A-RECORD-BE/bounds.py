"""Integer length envelope. All arguments are bounds from text/allowance,
not measured dynamic values. No repository imports or compiled execution."""
def key(k):return len(k.encode())+3 # quotes plus colon
def O(**members):return 2+sum(key(k)+v for k,v in members.items())+max(0,len(members)-1)
def A(k,m):return 2+k*m+max(0,k-1)
def L(*items):return 2+sum(items)+max(0,len(items)-1)
def Q(s):return len(s.encode())+2 # fixed simple ASCII/UTF8 literals only here
class Envelope:
    def __init__(self,raw_name,grant_digits,raw_number_digits,choice_count,count_digits,
                 arity,frame_count,ancestors,work,construction,paid,structural,escaped_max=None,scalar_digits=20,context_bytes=None):
        # General mathematical natural assumptions; integer values only.
        self.n=raw_name;self.s=max(6*raw_name+2,64+2) if escaped_max is None else escaped_max;self.d=scalar_digits
        self.g=grant_digits;self.z=max(self.d,raw_number_digits,grant_digits,count_digits)
        self.r=max(self.s,14+self.s,11+self.d)
        self.j=max(arity,2);self.f=frame_count;self.h=ancestors; self.k=choice_count
        self.gcnt=count_digits;self.W=work;self.C=construction;self.P=paid;self.T=structural
        self.cap=4000000;self.walk_accesses=65536 # default next power of two > 4M/87
        self.p=L(self.d,self.d);self.av=L(self.g,self.g)
        self.loc=O(definition=self.s,occurrence=self.s,site=self.s)
        self.paid=O(activation=self.d,commit_ordinal=self.d,definition=self.s,occurrence=self.s,site=self.s,visit=self.d)
        self.origin=max(self.paid,O(activation=self.d,definition=self.s,occurrence=self.s,origin=Q('Q-CaseNone'),site=self.s,visit=self.d))
        self.completed=O(paid_event=self.origin,position=self.d,reference=self.r,site=self.loc)
        self.prepaid=O(origin=self.origin,paid_event=self.paid,position=self.d,reference=self.r)
        self.contribution=O(access=Q('argument-contribution'),contribution=self.d,phase=Q('OperandObtained'),position=self.d,reference=self.r)
        self.header=O(access=Q('operand-header'),arity=self.d,contribution=self.d,kind=Q('natural'),phase=Q('Quote'),position=self.d,reference=self.r,width=self.d)
        self.pending=O(activation=self.d,child=self.s,completed=A(self.j,self.completed),contribution_reads=A(self.j,self.contribution),
                       definition=self.s,event=Q('compare'),occurrence=self.s,position=self.d,site=self.s,target=self.s)
        # Total across all three pending categories (disjoint tags per ancestor).
        self.pending_sum=3*2+self.f*self.h*(self.pending+1)
        self.digit_item=O(digit=1,index=self.d,position=1,reference=self.r,sweep=Q('compare'))
        self.binding=O(activation=self.d,analysis_site=self.loc,analysis_visit=self.d,binder=self.s,bound_at_prefix=self.d,branch_position=self.d,
                       reference=self.r,subject_origin=self.origin,subject_reference=self.r)
        self.tag=O(alternative=self.d,choice=self.s,count=self.gcnt,kind=Q('case'))
        # sum keys/values with comma/colon, not O(**dict) to permit k distinct names
        choice_map=2+choice_count*(self.s+1+self.gcnt)+max(choice_count-1,0)
        self.context=O(admission=self.s,admission_map=self.s,admitted_input=self.r,build=self.s,canonical_zero=self.r,
                       choices=choice_map,descriptors=O(canonical=self.s,hash=self.s,profile=self.s),entry=self.s,export=self.s,
                       grant=O(C=self.g,W=self.g),meaning_manifest=O(head_coverage=2,possible_effects=2),
                       offered=A(1,self.s),program=self.s,
                       schedule=max(self.s,O(after=self.s,cause=self.s,selection=L(self.s,self.s,self.z))),
                       scope=self.s,selection=L(self.s,self.s,self.z))
        if context_bytes is not None: self.context=context_bytes
        self.price=O(R=self.d,T=self.d,left_width=self.d,m=self.d,p=self.d,right_width=self.d,work=self.d)
        self.order_price=O(R=self.d,T=self.d,a=self.d,alpha=self.d,b=self.d,gamma=self.d,m=self.d,p=self.d,route=Q('natural-compare'),contributions=self.p)
        self.wrong_price=O(R=self.d,T=self.d,alpha=self.d,contributions=self.p,gamma=self.d,route=Q('wrong-kind'))
        self.domain=max(O(kind=Q('interval'),lower=self.d,upper=self.d),O(kind=Q('set'),members=A(2,self.d)))
        self.evidence=O(classification=Q('undetermined'),deficit_image=self.domain,exact_deficit=self.d,exact_width=self.d,minimum=self.d,
                        possible_widths=self.domain,symbolic_deficit=O(C=self.g,definition=self.s,expression=Q('max(0,bits(max(left-right,0))-C)'),occurrence=self.s,
                        operands=A(2,self.r),price_row=Q('sub'),profile=self.s,site=self.s,visit=self.d))
        self.quote=O(natural_add_price=self.price,natural_sub_price=self.price,b8_price=self.order_price,wrong_kind_add_price=self.wrong_price,
                     wrong_kind_sub_price=self.wrong_price,operand_headers=A(2,self.header),arity=self.d,contribution_reads=A(self.j,self.contribution),
                     phase=Q('Quote'),prepayment=A(self.j,max(self.completed,self.prepaid)),requested=self.p)
        wh=O(pair=self.p,phase=Q('WorkHold'),unreserved=self.av)
        size=O(construction=self.d,digit_reads=2,phase=Q('SizePass'))
        fh=O(pair=self.p,phase=Q('FullHold'),replaces=self.p,unreserved=self.av)
        wc=O(affordable=5,phase=Q('WorkCheck'),size_pass=Q('unreached'),width_evidence=self.evidence)
        cc=O(affordable=5,deficit=self.d,phase=Q('ConstructionCheck'))
        pc=O(construction_affordable=5,phase=Q('PairCheck'),work_affordable=5)
        rel=O(pair=self.p,phase=Q('Release'))
        host=O(after=Q('hold'),cause=self.s,outstanding=self.p,phase=Q('HostStop'))
        positioncheck=O(accesses=A(1,O(access=Q('index-value'),phase=Q('PositionCheck'),position=1,reference=self.r,value=self.d)),
                        arity=self.d,in_range=5,index=self.r,phase=Q('PositionCheck'),tuple=self.r)
        self.selectionpub=O(accesses=A(1,O(access=Q('field-slot'),index=self.d,obtained_reference=self.r,phase=Q('Stage'),position=1,reference=self.r)),
                            arity=self.d,interned=5,phase=Q('Stage'),reference=self.r,result_source=O(kind=Q('admitted-none'),reference=self.r),route=Q('out-of-range'),width=self.d)
        self.arithpub=O(accesses=A(2,O(access=Q('natural-payload'),phase=Q('Stage'),position=1,reference=self.r)),
                        binary_digits=2,interned=5,natural=1,phase=Q('Stage'),reference=self.r,width=self.d)
        self.orderpub=O(construction=self.d,header=max(self.tag,O(alternative=self.d,choice=Q('order'),count=self.gcnt,kind=Q('case'))),
                        interned=5,order_witness=O(digit_reads=2,first_difference=self.d,method=Q('digits'),widths=self.p),
                        payload_source=O(kind=Q('admitted-empty-tuple'),reference=self.r),phase=Q('Stage'),reference=self.r,slots=A(1,self.r))
        self.tuplepub=O(header=max(self.tag,O(arity=self.d,kind=Q('tuple'))),interned=5,phase=Q('Stage'),reference=self.r,slots=A(self.j,self.r))
        self.callpub=O(activation=self.d,bindings=A(self.j,O(binder=self.s,bound_by_commit=self.d,reference=self.r)),definition=self.s,phase=Q('Stage'))
        self.pub=max(self.selectionpub,self.arithpub,self.orderpub,self.tuplepub,self.callpub,O(construction=1,phase=Q('Stage'),reference=self.r))
        commit=O(debit=self.p,paid_event=self.paid,phase=Q('Commit'),publication=self.pub)
        # Sum of all possible pieces: deliberately includes mutually exclusive branches.
        self.fragments=L(self.quote,wc,pc,wh,size,cc,rel,fh,host,rel,positioncheck,self.pub,commit)
        self.primitive=O(position_check=Q('unreached'),result_source=O(kind=Q('constructed-difference'),reference=self.r),route=Q('natural-compare'))
        self.source=max(O(operands=A(self.j,self.completed),alternative=self.d,choice=self.s,count=self.gcnt),
                        O(child_sites=A(self.j,self.s),formals=A(self.j,self.s),target=self.s),
                        O(activation=self.d,binder=self.s,bound_at_prefix=self.d,initializer_paid_event=self.origin,let_site=self.loc,reference=self.r),
                        self.binding,O(literal=self.s,reference=self.r),O(binder=self.s,handle=self.s,bound_by_commit=self.d,reference=self.r))
        self.stop=O(after=Q('before-quote'),axis=Q('construction'),cause=self.s,committed_pair=self.p,committed_prefix=self.d,definition=self.s,
                    limiting_scope=self.s,occurrence=self.s,outstanding_at_stop=self.p,phase=Q('ConstructionCheck'),scheduled_stage=Q('after_full_hold'),site=self.s,visit=self.d)
        self.event_base=1+O(activation=self.d,attempted_debit=self.p,balances_before=self.av,batch=self.s,committed_pair=self.p,
                            committed_prefix_after=self.d,committed_prefix_before=self.d,debit_attempted=5,deficits=max(4,self.p),
                            definition=self.s,event=Q('literal'),event_debit=self.p,fragments=self.fragments,held_account=2,
                            holds_consumed=A(1,self.p),holds_reached=A(2,self.p),holds_released=A(1,self.p),initial=self.av,kind=Q('private-event'),
                            latest_debit=self.p,observer=self.s,occurrence=self.s,outstanding=self.p,
                            pending_arguments=0,pending_construction=0,pending_primitives=0,pending_loops=2,phase=Q('ConstructionCheck'),
                            primitive=self.primitive,requested=self.p,request_prefix=2,settled=self.av,site=self.s,source=self.source,start=self.s,start_context=self.context,
                            terminal=O(commit=self.paid,stop=self.stop),trail_prefix=2,visit=self.d)+self.pending_sum
        self.let_line=1+O(activation=self.d,available=self.av,batch=self.s,binder=self.s,bound_at_prefix=self.d,committed_prefix=self.d,definition=self.s,
                          initializer_paid_event=self.origin,kind=Q('private-structure'),let_site=self.loc,observer=self.s,occurrence=self.s,reference=self.r,
                          site=self.s,start=self.s,start_context=self.context,transition=Q('let-extension'))
        self.analysis_line=1+O(accesses=A(2,O(access=Q('payload-reference'),phase=Q('AnalysisSelection'),reference=self.r,obtained_reference=self.r)),
                               activation=self.d,available=self.av,batch=self.s,choice=L(self.s,self.gcnt),committed_prefix=self.d,definition=self.s,
                               kind=Q('private-structure'),observer=self.s,occurrence=self.s,
                               selection=O(binding=self.binding,body=self.loc,kind=Q('Q-CaseNone'),position=self.d,reference=self.r),
                               site=self.s,start=self.s,start_context=self.context,stop=self.stop,subject_header=max(self.tag,O(arity=self.d,kind=Q('tuple'))),
                               subject_origin=self.origin,subject_prefix_before=self.d,subject_reference=self.r,subject_site=self.loc,transition=Q('analysis-subject-cut'),visit=self.d)
        self.structural_line=max(self.let_line,self.analysis_line)
    def run_bound(self,projection_bound=None):
        # Two copies of compare read lists (Stage/Commit), creation text twice;
        # arithmetic size pass once. One last funded but unpaid attempt.
        body=min((self.P+1)*self.cap,(self.P+1)*self.event_base+4*self.W*(self.digit_item+1)+4*self.C)
        structs=self.T*min(self.cap,self.structural_line)
        return body+structs+min(self.cap,self.cap if projection_bound is None else projection_bound)  # one optional projection

    def projection_shape_bound(self,accesses,chars,root_natural=False):
        # All access records bound by the larger, construction-slot form.
        a=O(access=Q('construction-header'),observer=self.s,obtained_reference=self.r,
            phase=Q('Projection'),position=self.d,reference=self.r)
        # Raw compound result text gets two surrounding quote bytes. Natural
        # text is unquoted. The source printer appends already formatted text.
        projected=O(available=self.av,later_readable_state=2,public_actions=2,
                    result=chars if root_natural else chars+2,selected_debit=self.p,stop=O(cause=self.s,axis=Q('construction')))
        return 1+O(batch=self.s,kind=Q('public-projection'),observer=self.s,
                   private_projection_accesses=A(accesses,a),projection=projected,start=self.s)

def local_fixture_cap(ctx,grant,v,r,batch,start,observer):
    # Exact static schema for a unary entry and one read, one projection;
    # both requests fixed, no pending ancestors/call/structures. Reconstruct
    # from the source length algebra, independent of model's serialization.
    import json
    def scalar(x):
        if isinstance(x,str):return len(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode())
        if isinstance(x,bool):return 4 if x else 5
        if x is None:return 4
        if isinstance(x,int):return len(str(x))
        if isinstance(x,list):return L(*(scalar(y) for y in x))
        if isinstance(x,dict):return O(**{k:scalar(y) for k,y in x.items()})
        raise TypeError
    b,s,o,context=map(scalar,(batch,start,observer,ctx));R=scalar(r);one=1
    avail=lambda w,c: L(len(str(w)),len(str(c)))
    two=avail(1,0);initial=avail(*grant)
    def record(entry,prefix):
        name='entry' if entry else 'root'
        loc=O(definition=Q('main'),occurrence=Q(name),site=Q('main.'+name))
        p=O(activation=1,commit_ordinal=1,definition=Q('main'),occurrence=Q(name),site=Q('main.'+name),visit=1)
        if entry:
            pub=O(activation=1,bindings=A(1,O(binder=Q('main.z'),bound_by_commit=1,reference=R)),definition=Q('main'))
            stage=O(activation=1,bindings=A(1,O(binder=Q('main.z'),bound_by_commit=1,reference=R)),definition=Q('main'),phase=Q('Stage'))
            src=O(binder=Q('main.z'),handle=Q('input'),reference=R)
        else:
            pub=O(reference=R);stage=O(reference=R,phase=Q('Stage'))
            src=O(binder=Q('main.z'),reference=R,bound_by_commit=1)
        after=avail(grant[0]-prefix,grant[1]);before=avail(grant[0]-prefix+1,grant[1])
        frag=L(O(phase=Q('Quote'),requested=two),O(affordable=4,phase=Q('WorkCheck')),
               O(pair=two,phase=Q('FullHold'),unreserved=after),stage,O(debit=two,paid_event=p,phase=Q('Commit'),publication=pub))
        return 1+O(activation=4 if entry else 1,attempted_debit=two,balances_before=before,batch=b,committed_pair=avail(prefix,0),
                   committed_prefix_after=1,committed_prefix_before=1,debit_attempted=4,deficits=two,definition=Q('main'),event=Q('entry' if entry else 'local'),event_debit=two,
                   fragments=frag,held_account=2,holds_consumed=A(1,two),holds_reached=A(1,two),holds_released=2,initial=initial,kind=Q('private-event'),
                   latest_debit=two,observer=o,occurrence=Q(name),outstanding=two,pending_arguments=2,phase=Q('Commit'),
                   requested=two,request_prefix=2,settled=after,site=Q('main.'+name),source=src,start=s,start_context=context,
                   terminal=O(commit=p),trail_prefix=2,visit=1)
    proj=dict(later_readable_state=2,public_actions=2,result=len(str(v)))
    if observer=='linked-exact':proj.update(available=avail(grant[0]-1,grant[1]),selected_debit=two)
    projection=1+O(batch=b,kind=Q('public-projection'),observer=o,
                   private_projection_accesses=A(1,O(access=Q('natural-payload'),observer=o,phase=Q('Projection'),reference=R)),projection=O(**proj),start=s)
    return record(True,1)+record(False,2)+projection

if __name__=='__main__':
    # Analytical, not an executed program or workload.
    e=Envelope(raw_name=20,grant_digits=8,raw_number_digits=8,choice_count=3,count_digits=1,
               arity=16,frame_count=1,ancestors=1,work=40_000_000,construction=2_000_000,paid=2_000_000,structural=0)
    print({'hypothetical_bound':e.run_bound(),'event_base':e.event_base,
           'digit_element_bytes':e.digit_item,'structural_line_bound':e.structural_line,
           'one_projection_cap':e.cap})

def route_bound(e,op,j=None):
    """Per-site bound, all ordinary successful/semantic-stop routes.
    Excludes digit-read item bytes and variable arithmetic result digits.
    The event's fixed field overhead is counted once. Use exact syntactic
    arity whenever known. Sum only sequential fragments; max alternatives."""
    d,s,r=e.d,e.s,e.r
    j=e.j if j is None else j
    p,av=e.p,e.av
    wc=O(affordable=5,phase=Q('WorkCheck'))
    pc=O(construction_affordable=5,phase=Q('PairCheck'),work_affordable=5)
    wh=O(pair=p,phase=Q('WorkHold'),unreserved=av)
    size=O(construction=d,digit_reads=2,phase=Q('SizePass'))
    fh=O(pair=p,phase=Q('FullHold'),unreserved=av)
    fhr=O(pair=p,phase=Q('FullHold'),unreserved=av,replaces=p)
    cx=O(affordable=5,deficit=d,phase=Q('ConstructionCheck'))
    rel=O(pair=p,phase=Q('Release'))
    host=O(after=Q('hold'),cause=s,outstanding=p,phase=Q('HostStop'))
    pos=O(accesses=A(1,O(access=Q('index-value'),phase=Q('PositionCheck'),position=1,reference=r,value=d)),
          arity=d,in_range=5,index=r,phase=Q('PositionCheck'),tuple=r)
    wc_cut=O(affordable=5,phase=Q('WorkCheck'),size_pass=Q('unreached'),width_evidence=e.evidence)
    def quote(**k): return O(phase=Q('Quote'),requested=p,**k)
    def tail(pub):return [pub,O(debit=p,paid_event=e.paid,phase=Q('Commit'),publication=pub)]
    def plaincase(q,pub,sel=False,paired=False):
        c=pc if paired else wc
        return max(L(q,c,fh,*([pos] if sel else []),*tail(pub)),L(q,c,fh,host,rel),L(q,c),2)
    base_pub=O(reference=r,phase=Q('Stage'))
    wrong_pub=O(construction=1,phase=Q('Stage'),reference=r)
    if op in ('entry','call'):
        src=(O(binder=s,handle=s,reference=r) if op=='entry' else O(child_sites=A(j,s),formals=A(j,s),target=s))
        pub=O(activation=d,bindings=A(1 if op=='entry' else j,O(binder=s,bound_by_commit=d,reference=r)),definition=s,phase=Q('Stage'))
        q=quote(**({'prepayment':A(j,max(e.prepaid,e.completed))} if op=='call' else {}))
        frag=plaincase(q,pub);prim=0
    elif op in ('literal','local'):
        src=(O(literal=s,reference=r) if op=='literal' else max(e.binding,
              O(activation=d,binder=s,bound_at_prefix=d,initializer_paid_event=e.origin,let_site=e.loc,reference=r),
              O(binder=s,bound_by_commit=d,reference=r)))
        frag=plaincase(quote(),base_pub);prim=0
    elif op in ('add','sub'):
        src=O(operands=A(2,e.completed));h=A(2,e.header)
        q=quote(**{'natural_'+op+'_price':e.price,'operand_headers':h})
        negq=quote(**{'operand_headers':h,'wrong_kind_'+op+'_price':e.wrong_price})
        frag=max(L(q,wc,wh,size,fhr,*tail(e.arithpub)),L(q,wc,wh,size,fhr,host,rel),L(q,wc,wh,size,cx,rel),L(q,wc_cut),
                 plaincase(negq,wrong_pub),2)
        prim=e.primitive
    elif op=='compare':
        src=O(operands=A(2,e.completed));h=A(2,e.header)
        frag=max(plaincase(quote(b8_price=e.order_price,operand_headers=h),e.orderpub,paired=True),
                 plaincase(quote(b8_price=e.wrong_price,operand_headers=h),wrong_pub))
        prim=e.primitive
    elif op in ('case','tuple'):
        src=O(operands=A(j,e.completed),**({'alternative':d,'choice':s,'count':e.gcnt} if op=='case' else {}))
        pub=O(header=e.tag if op=='case' else O(arity=d,kind=Q('tuple')),interned=5,phase=Q('Stage'),reference=r,slots=A(j,r))
        frag=plaincase(quote(arity=d,contribution_reads=A(j,e.contribution)),pub,paired=True);prim=0
    elif op in ('get','length'):
        src=O(operands=A(j,e.completed))
        frag=max(plaincase(quote(operand_headers=A(j,e.header)),e.selectionpub,sel=op=='get',paired=False),
                 plaincase(quote(operand_headers=A(j,e.header)),e.selectionpub,paired=True));prim=0
    else:raise ValueError(op)
    fields=dict(activation=d,attempted_debit=p,balances_before=av,batch=s,committed_pair=p,
                committed_prefix_after=d,committed_prefix_before=d,debit_attempted=5,deficits=p,definition=s,event=Q(op),
                event_debit=p,fragments=frag,held_account=2,holds_consumed=A(1,p),holds_reached=A(2,p),holds_released=A(1,p),
                initial=av,kind=Q('private-event'),latest_debit=p,observer=s,occurrence=s,outstanding=p,
                pending_arguments=0,pending_construction=0,pending_primitives=0,pending_loops=2,phase=Q('ConstructionCheck'),
                requested=p,request_prefix=2,settled=av,site=s,source=src,start=s,start_context=e.context,
                terminal=O(commit=e.paid,stop=e.stop),trail_prefix=2,visit=d)
    if prim:fields['primitive']=prim
    return 1+O(**fields)+e.pending_sum

def selective_bound(e,op_counts,can_read_digits,can_print_arith,projection):
    # If a whole acyclic expanded call tree gives a finite site-count vector,
    # use it. Unknown recursive programs may instead use W*max route bound.
    # op_counts maps (op,arity) to count; count includes top entry.
    caps=[(n,route_bound(e,o,j)) for (o,j),n in op_counts.items()]
    maximum=max(c for n,c in caps)
    # Every attempted written event is represented in the expanded site tree,
    # including any final unpaid event; no extra record beyond its one line.
    fixed=min(sum(n*c for n,c in caps),(e.P+1)*maximum)
    variable=(4*e.W*(e.digit_item+1) if can_read_digits else 0)+(4*e.C if can_print_arith else 0)
    return min(fixed+variable,(e.P+1)*e.cap)+e.T*min(e.cap,e.structural_line)+min(e.cap,projection)
