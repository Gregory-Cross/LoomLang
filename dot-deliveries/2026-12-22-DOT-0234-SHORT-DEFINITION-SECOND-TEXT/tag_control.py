"""Pure paper-head decision control, independent of the two desk evaluators.
No actual evaluator, parser, runtime, or faulting program is invoked."""
from common import EMPTY
from panel import new_cases
def strict(v,name,number):
    return isinstance(v,tuple) and v[0]=='case' and v[1]==name and v[2]==number and v[3]==EMPTY
def same_choice_only(v,name,number):
    return isinstance(v,tuple) and v[0]=='case' and v[1]==name and v[3]==EMPTY
def same_ordinal_only(v,name,number):
    return isinstance(v,tuple) and v[0]=='case' and v[2]==number and v[3]==EMPTY
def main():
    rows=[r for r in new_cases() if r['name'] in ('empty-constructor','nonempty-constructor','different-ordinal','different-choice')]
    for r in rows:
        v=r['doc']['input'];good=strict(v,'a',0);wrong1=same_choice_only(v,'a',0);wrong2=same_ordinal_only(v,'a',0)
        assert good==(r['match']==0)
        print(r['name'], 'strict',good,'ignore ordinal',wrong1,'ignore choice',wrong2)
    a=next(r for r in rows if r['name']=='different-ordinal')['doc']['input']
    b=next(r for r in rows if r['name']=='different-choice')['doc']['input']
    assert not strict(a,'a',0) and same_choice_only(a,'a',0)
    assert not strict(b,'a',0) and same_ordinal_only(b,'a',0)
if __name__=='__main__':main()
