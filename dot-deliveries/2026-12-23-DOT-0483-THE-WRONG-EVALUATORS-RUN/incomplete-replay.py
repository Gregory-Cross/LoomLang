import sys,pathlib
q=pathlib.Path(sys.argv[1]);s=(q/'delivery/run.py').read_text().replace('for n in range(71):','for n in [60]:').replace("donepath=d/'TESTS.jsonl'","donepath=d/'INCOMPLETE-REPLAY.jsonl'").replace("bad |= status=='DIFFERENT'","bad |= status!='EQUAL'").replace("different_documents=len(wrongdocs),first_different=next(iter(wrongdocs),None)","nonmatching_documents=len(wrongdocs),first_nonmatching=next(iter(wrongdocs),None)")
exec(compile(s,'incomplete-replay','exec'))
