from examples import *
from plain import *
from structures import *
import pathlib
# Every entry has a complete checked closure of transitive definitions.
# Empty map/queue exemplars and natural inputs only.
examples=dict(queue_push=(((),()),1),queue_pop=(((),()),),queue_ok=(((),()),),heap_push=((),1),heap_pop=((),),heap_min=((),),heap_meld=((),()),heap_ok=((),),map_insert=((),1,2),map_get=((),1),map_ok=((),),set_add=((),1),set_has=((),1),set_ok=((),),count_list=(linked([2,1,2]),()),chain_shortest=(3,),assoc_count=(linked([2,1,2]),()),direct_chain=(3,))
p=pathlib.Path('PROGRAMS');p.mkdir(exist_ok=True)
for name,args in examples.items():
 v,c=run(name,*args)
 (p/(name+'.json')).write_bytes(encode(make_start(name,args,*c[:2],name)))
