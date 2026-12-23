import json
R=[dict(name="a-failure-names-one-value-twice",events=[["d.entry",1,1,0],["d.y",1,1,0],["d.z",1,1,0],["d.x",1,1,0]],lines=[["rule-selection","d.x"]],formed=[],ending="failure",result=["f",[1,1]],result_name=None,paid=[4,0],selected_debit=[1,0],available=[98,99]),
# case.form: h(empty)=1, so 3 work and 2 construction
dict(name="a-case-over-the-empty-tuple-of-the-document",events=[["d.entry",1,1,0],["d.y",1,1,0],["d.x",1,3,2]],lines=[],formed=["option.1(⟨⟩)"],ending="return",result="option.1(⟨⟩)",result_name=["formed",1],paid=[5,2],selected_debit=[1,0],available=[98,99])]
open("mine4.jsonl","w").write("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in R))
