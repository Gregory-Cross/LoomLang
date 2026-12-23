from pathlib import Path
exec((Path(__file__).resolve().parent/'test.py').read_text().split('docs=[]')[0])
d=read('self');c=emit(d).decode();prev=subject(d)
d['context']['descriptors']['profile']='a3a-pair'
c=c.replace(prev,subject(d)).replace(r'\141\063\142\055\160\141\151\162',r'\141\063\141\055\160\141\151\162')
log('PROFILE',dict(old=both(d,c.encode())[0],new=both(d,c.encode())[1],sha256=sha(c.encode())))
