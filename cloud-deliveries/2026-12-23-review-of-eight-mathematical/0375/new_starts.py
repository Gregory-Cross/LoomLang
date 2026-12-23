"""Usage: python3 new_starts.py FOLDER_starts   Writes the five added starts beside the author's, from the author's own ones."""
import json,sys,pathlib
D=pathlib.Path(sys.argv[1])
def make(old,new,pool,inp,grant=None):
    d=json.loads((D/f'{old}.json').read_text()); d['start']=new; d['context']['program']='P-'+new
    d['pool'].pop(d['admissions']['input']); d['pool'].update(pool)
    d['admissions']['input']=inp
    if grant: d['grant']=grant
    (D/f'{new}.json').write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
make('e04-2','e04-5',{'five':5,'tuple3':['tuple',['five']]},'tuple3')
make('e06-0','e06-5',{'five':5,'case2':['case','option',2,1,'five']},'case2')
make('e07-6-3','e07-5-3',{'five':5,'tuple7':['tuple',['five','three']]},'tuple7')
make('e08-6-2','e08-5-2',{'five':5,'tuple7':['tuple',['five','two']]},'tuple7')
make('e09-6-2','e09-64-86',{'n64':64,'n86':86,'tuple7':['tuple',['n64','n86']]},'tuple7',{'W':232,'C':19})
