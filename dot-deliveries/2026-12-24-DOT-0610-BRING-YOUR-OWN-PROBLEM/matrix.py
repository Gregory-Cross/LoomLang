import json
from pathlib import Path
from convert import parse,start
from wayback import back,expected
p=Path('cases')
for mat,answer in [('p binary 2 2\n1 0\n0 1\n',True),('p binary 2 2\n2 0\n0 1\n',False),('p binary 2 2\n1 0\n',False)]:
 path=p/'matrix.txt';path.write_text(mat);cert=p/'match-2-False.json'
 try:d=start('matching',parse('matching',path,cert))
 except ValueError as e:assert not answer;print('refused',e);continue
 assert answer and back('matching',d)==expected('matching',path,cert)
 assert d==start('matching',parse('matching',p/'match-2-False.txt',cert));print('MATCH exact start identity with measured matching')
(p/'matrix.txt').write_text('p binary 2 2\n1 0\n0 1\n')
