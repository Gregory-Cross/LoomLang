"""Sidecar marker; do not put non-E3 metadata in the candidate document."""
import argparse,hashlib,json
from maker import WEIGHTS,ENDS,make,wire
from model import run
from static_check import validate
p=argparse.ArgumentParser();p.add_argument('seed',type=int);p.add_argument('--feature',action='append',default=[]);p.add_argument('--ending',choices=ENDS);p.add_argument('--weights',nargs=9,type=int,default=WEIGHTS)
a=p.parse_args()
if len(a.feature)>2 or any(w<0 for w in a.weights) or not sum(a.weights):p.error('choose up to 2 motifs, nonnegative weights with positive total')
d,e=make(a.seed,a.feature,a.ending,a.weights);b=wire(d);r=run(d)
print(json.dumps({'seed':a.seed,'document_sha256':hashlib.sha256(b).hexdigest(),'desired_ending':e,'static_disposition':validate(d,b),'paper_ending':r['status'],'installed_acceptance':'NOT RUN'},indent=2))
