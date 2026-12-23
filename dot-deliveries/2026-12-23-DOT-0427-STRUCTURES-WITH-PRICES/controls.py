from structures import *
import json
# Adversarial finite content; no poisoned admission or machine memory.
controls=[
 ('queue_ok',((),(1,())),0,'rear without front'),
 ('queue_ok',((1,),(2,())),0,'malformed list'),
 ('queue_ok',(1,()),0,'nonlist front'),
 ('heap_ok',(1,0,(),()),0,'wrong rank'),
 ('heap_ok',(5,1,(4,1,(),()),()),0,'order'),
 ('heap_ok',(1,1,(),(3,1,(),())),0,'leftist'),
 ('heap_ok',((1,),1,(),()),0,'non-natural key'),
 ('map_ok',(2,9,2,(1,8,1,(),()),(1,7,1,(),())),0,'strict bound'),
 ('map_ok',(2,9,1,(1,8,1,(),()),()),0,'height'),
 ('map_ok',(3,9,3,(2,9,2,(1,9,1,(),()),()),()),0,'balance'),
 ('map_ok',((2,),9,1,(),()),0,'non-natural key'),
 ('set_ok',(2,0,1,(),()),0,'wrong value'),
]
for name,x,_,label in controls:
 v,p=run(name,x)
 assert v!=1,(label,v)
 print(json.dumps({'checker':name,'case':label,'result':v,'price':p}))
