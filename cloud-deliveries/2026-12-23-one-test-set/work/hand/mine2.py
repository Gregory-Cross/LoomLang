import json
R=[dict(name="a-variable-inside-an-argument-that-is-a-bare-none",events=[["d.entry",1,1,0],["d.z",1,1,0],["d.x",1,1,0],["f.s",1,1,0]],lines=[["analysis-enter","d.y"],["analysis-select","d.y"],["rule-selection","d.x"]],formed=[],ending="return",result="⟨⟩",result_name=["builtin","empty-tuple"],paid=[4,0],selected_debit=[1,0],available=[98,99]),
dict(name="two-grounds-a-repeated-branch-covers-nothing-more",ending="2 grounds")]
open("mine2.jsonl","w").write("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in R))
