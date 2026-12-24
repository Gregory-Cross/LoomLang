from prior_faults import M
F=[
M('divisor zero classified positive','a4_event.h','S(q->row==A4_ZERO_DIVISOR?"zero":"positive");','S("positive");','0'),
M('zero mark reason lost','a4_event.h','S(y==1?"zero-mark":"validated-width");','S("validated-width");','0'),
M('zero division source identities swapped','a4_event.h','S(sources[j]);','S(sources[1-j]);','0'),
M('zero division projection slots reversed','a4_event.h','ref(l,b->slot[0]); P(","); ref(l,b->slot[1]);','ref(l,b->slot[1]); P(","); ref(l,b->slot[0]);','0'),
M('division tuple arity wrong','a4_event.h','P("\\\"header\\\":{\\\"arity\\\":2,\\\"kind\\\":\\\"tuple\\\"}");','P("\\\"header\\\":{\\\"arity\\\":1,\\\"kind\\\":\\\"tuple\\\"}");','0'),
M('sized work refusal claims size pass','a4_event.h','P(",\\\"size_pass\\\":\\\"unreached\\\",\\\"width_evidence\\\":{\\\"classification\\\":");','P(",\\\"size_pass\\\":\\\"reached\\\",\\\"width_evidence\\\":{\\\"classification\\\":");','1'),
M('refusal expression changed','a4_event.h','P(results[A4_OP(p->op)]);','P("bits(left+right)");','1'),
M('refusal operand order reversed','a4_event.h','ref(l,e->x); P(","); ref(l,e->y);','ref(l,e->y); P(","); ref(l,e->x);','1'),
M('handover discards waiting origin','m1_runtime.c','r->waiting=f->origin;','r->waiting=(producer){0};','7'),
M('handover forgets dispatch site','m1_runtime.c','r->handed=i;','r->handed=0;','7'),
]
