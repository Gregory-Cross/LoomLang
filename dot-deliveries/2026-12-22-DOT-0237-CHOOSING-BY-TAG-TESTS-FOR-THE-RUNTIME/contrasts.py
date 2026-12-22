"""Fixed, independently hand-predicted logical contrast facts.
Alternatives describe another logical reading of the source, not an implementation,
mutant code, or a means to induce faults in any deployed compiler.
"""
FULL=[32,8]
NONE=["case","option",2,0,["tuple",[]]]
def con(n,j,p):return ["case",n,2,j,p]
def tup(*xs):return ["tuple",list(xs)]
def fact(family,n,name,key,correct,alternative,claim,view="private",grant=FULL,selection=("main","entry",1)):
    return dict(id=f"{family}{n:02}",case=name,grant=list(grant),selection=list(selection),fact=key,correct=correct,alternative=alternative,contrast=claim,view=view)

def A(n,name,key,a,b,c,**kw):return fact("A",n,name,key,a,b,c,**kw)
def R(n,name,key,a,b,c,**kw):return fact("R",n,name,key,a,b,c,**kw)
def T(n,name,key,a,b,c,**kw):return fact("T",n,name,key,a,b,c,**kw)

CONTRASTS=[
 A(1,"A-map","result",7,9,"Mapped route returns its written arm's payload, not the first written arm",view="ordinary"),
 A(2,"A-map","selection.0.ordinal",0,1,"Selected tag remains zero"),
 A(3,"A-map","selection.0.position",1,0,"Written position one, not ordinal zero"),
 A(4,"A-map","selection.0.binder","main.s0.b1","main.s0.b0","Resolved binder uses written position"),
 A(5,"A-map","selection.0.payload_reads",1,0,"Selected mapped arm entails one abstract payload selection"),
 A(6,"A-map","paid",3,4,"Selection is structural, no extra price"),
 A(7,"A-map","selection.0.prefix",2,1,"Select follows completed subject read"),
 A(8,"A-map","local_binders",["main.p","main.s0.b1"],["main.p","main.p"],"Arm local resolves to arm binding rather than parameter"),
 A(9,"A-map","main_sites",["entry","s1","s3"],["entry","s1","s2","s3"],"No unchosen arm read"),
 A(10,"A-map","selected_debit",[1,0],[0,0],"Read of selected arm pays separately",view="linked",selection=("main","s3",1)),
 A(11,"A-map","available",[29,8],[30,8],"Selected read's availability includes its own payment",view="linked",selection=("main","s3",1)),
 A(12,"A-else","result",9,7,"Same-choice missing arm runs else rather than using payload",view="ordinary"),
 A(13,"A-else","selection.0.route","else","arm","Else is distinct route"),
 A(14,"A-else","selection.0.payload_reads",0,1,"Same-choice else does not read payload"),
 A(15,"A-outside-nat","result",NONE,9,"Outside natural skips even an available else",view="ordinary"),
 A(16,"A-outside-choice","selection.0.route","outside","arm","Full choice identity matters, not matching ordinal alone"),
 A(17,"A-outside-tuple","paid",2,3,"Outside tuple pays only entry and subject read"),
 A(18,"A-nested","result",tup(con("b",0,7),7),tup(7,7),"Nested read of outer arm keeps outer reference",view="ordinary"),
 A(19,"A-subject-built","stop_axis","work","construction","If both formation balances short, work primary",view="ordinary",grant=[2,0]),
 A(20,"A-none-arg","call.0.witnesses",[2],[],"Bare none in written argument supplies subject payment (not free quote)"),
 R(1,"R-first","result",7,9,"First written variable head wins even if later constructor more specific",view="ordinary"),
 R(2,"R-first","matcher.0.selected",0,1,"Least complete written head"),
 R(3,"R-first","matcher.0.attempt_count",1,2,"No testing later head after first complete match"),
 R(4,"R-first","matcher.0.probe_kinds",["variable"],["tag","variable"],"Variable lookup is structural, no tag test"),
 R(5,"R-first","call.0.quote",[1,0],[2,0],"Body entry not separately priced"),
 R(6,"R-first","matcher.0.prefix",3,2,"Call pays before rule selection"),
 R(7,"R-partial","matcher.0.fail_positions",[2,None],[1,None],"Head stops on first failing parameter in written order"),
 R(8,"R-partial","matcher.0.discarded",["x"],[],"Earlier tentative binding is discarded on failed whole head"),
 R(9,"R-partial","matcher.0.selected",1,0,"Partial head is not complete"),
 R(10,"R-partial","result",7,9,"Successful second head obtains its own payload",view="ordinary"),
 R(11,"R-partial","call.0.arguments",[9,con("a",1,7)],[con("a",1,7),9],"Argument order preserved at transfer"),
 R(12,"R-partial","call.0.witnesses",[2,3],[3,2],"Ordered witness assignment"),
 R(13,"R-nested","matcher.0.paths",[[1],[1,0],[1],[1,0],[1,0,0]],[[1],[1,0]],"Nested tags tested by payload depth, later complete head tested anew"),
 R(14,"R-nested","result",7,con("b",1,7),"Bind innermost reached payload, not outer",view="ordinary"),
 R(15,"R-empty","result",7,9,"Zero-child pattern recognizes empty tuple payload",view="ordinary"),
 R(16,"R-nonempty","result",9,7,"Zero-child pattern is not wildcard for nonempty payload",view="ordinary"),
 R(17,"R-failure","failure_args",[con("b",0,7),9],[9,con("b",0,7)],"Nearest unmatched failure preserves ordered arguments",view="ordinary"),
 R(18,"R-failure","paid",4,3,"Unmatched call itself paid before failure"),
 R(19,"R-failure","tuple_count",0,1,"Unmatched first field suppresses enclosing formation"),
 R(20,"R-partial","unreached_matchers",1,0,"Refused ready call has unreached matcher",grant=[3,8]),
 T(1,"T-select-2","transfer_modes",["call","jump","jump"],["call","call","call"],"Whole-result self through selected arms is jump"),
 T(2,"T-select-2","transfer_depths",[1,1,1],[1,2,3],"Replacement preserves logical depth"),
 T(3,"T-select-2","transfer_acts",[1,2,3],[1,1,1],"Each replacement receives fresh activation identity"),
 T(4,"T-select-2","transfer_creators",[3,3,3],[3,6,9],"Original return creator persists across jump"),
 T(5,"T-select-2","transfer_incoming",[3,6,9],[3,3,3],"Latest incoming call changes on each jump"),
 T(6,"T-select-2","f_subject_visits",[1,2,3],[1,1,1],"Subject site visits run-wide, not reset per activation"),
 T(7,"T-select-2","f_subject_acts",[1,2,3],[1,1,1],"Visit site belongs to fresh activation"),
 T(8,"T-select-2","selection_routes",["arm","arm","arm"],["arm","arm"],"Base arm selected after the two successive steps"),
 T(9,"T-select-2","selection_ordinals",[0,0,1],[0,0,0],"Replacement receives next argument, not former argument"),
 T(10,"T-select-2","paid",11,9,"Each reached replacement call charges one"),
 T(11,"T-select-2","result",7,con("a",1,7),"Final selected arm returns payload",view="ordinary"),
 T(12,"T-rule-2","matcher_selected",[0,0,1],[0,1],"Ordered rule selection restarts every activation"),
 T(13,"T-rule-2","paid",10,8,"Each reached let-initializer read pays (let extension is free)"),
 T(14,"T-rule-2","lexical.let_enters",2,0,"Two ordinary lexical extensions carry model obligation labels",view="lexical"),
 T(15,"T-rule-2","lexical.let_exits",2,1,"Every entered abstract let scope leaves once; no physical slot claim",view="lexical"),
 T(16,"T-nontail","transfer_depths",[1,2,3],[1,1,1],"Self underneath residual tuple work uses ordinary call"),
 T(17,"T-nontail","result",tup(tup(7)),7,"Residual tuple formations remain",view="ordinary"),
 T(18,"T-fail","failure_args",[con("b",0,7)],[con("a",0,con("b",0,7))],"Nearest replacement failure reports new incoming argument",view="ordinary"),
 T(19,"T-creator","last_call_witnesses",[3],[7],"Nested returned call supplies original caller-site payment"),
 T(20,"T-two-args","result",tup(7,9),tup(9,7),"Ordered replacement arguments preserve both distinct positions",view="ordinary"),
]
assert len(CONTRASTS)==60
