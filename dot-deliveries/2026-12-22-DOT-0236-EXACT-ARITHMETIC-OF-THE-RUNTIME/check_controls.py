"""Ten ordinary arithmetic/representation-rule contrasts."""
import json
from check_healthy import encode,decode,width,measured,add_words,sub_words,cmp_words,dec_digits,bin_digits

def sw(x,y,add):
    X,Y=encode(x),encode(y)
    w,_=measured(add,X,Y,width(x),width(y))
    z,_=(add_words if add else sub_words)(X,Y,(w-1)//32+1)
    return decode(z),w,z

def sign(x,y):
    return (x>y)-(x<y)

q=[]
def record(id,got,want,alt):
    assert got==want and alt!=want
    q.append({'id':id,'healthy':got,'expected':want,'alternative':alt})

record('B1',sw(0,0,True)[1],1,(0+0).bit_length())
record('B2',sw(0,1,False)[0],0,0-1)
record('B3',sw(0,1,False)[0],0,max(1-0,0))
record('B4',sw(0,0,True)[1],1,max(width(0),width(0))+1)
record('B5',sw(1,1,True)[0],2,1^1)
record('B6',cmp_words(encode(0),encode(1)),-1,sign(len(encode(0)),len(encode(1))))
record('B7',cmp_words(encode(0),encode(1)),-1,sign(width(0),width(1)))
record('B8',cmp_words(encode(5),encode(6)),-1,sign(format(5,'b')[::-1],format(6,'b')[::-1]))
record('B9',cmp_words(encode(2),encode(10)),-1,sign(dec_digits(2),dec_digits(10)))
v,w,z=sw(1,1,True)
record('B10',bin_digits(z,w),'10',format(v,'b')[::-1])
print(json.dumps(q,indent=2))
print('10/10 healthy rule contrasts differ from frozen alternatives')
