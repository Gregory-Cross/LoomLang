// Independently derived from PAGE.md I-a..I-g; no author patch examined.
export const integerOps=['iadd','isub','imul','idivmod','icompare','ineg','iabs'];
export const abs=x=>x<0n?-x:x, width=x=>abs(BigInt(x)).toString(2).length;
const isint=v=>v.kind==='natural'||v.kind==='negative';
const B=BigInt, min=(a,b)=>a<b?a:b,max=(a,b)=>a>b?a:b;
export function divide(x,y){if(y===0n)throw Error('undefined');let D=abs(y);let r=((x%D)+D)%D;return [(x-r)/y,r]}
export function intPrice(op,vs){
 let a=isint(vs[0])?width(vs[0].v):1,b=vs.length===2?(isint(vs[1])?width(vs[1].v):1):null;
 let alpha=a+(b||0), p=width(2n*B(alpha+2)),R,T,g,c=null,S,mode='sized',K;
 const set=(...x)=>({kind:'set',members:[...new Set(x.map(B))].sort((x,y)=>x<y?-1:x>y?1:0)}),interval=(l,u)=>({kind:'interval',lower:B(l),upper:B(u)});
 let row=op+'.integer';
 if(vs.some(v=>!isint(v))){row=op+'.wrong-kind';return{row,w:B(alpha+1),c:0n,mode:'work',p:{R:0,T:0,alpha,contributions:vs.map(v=>isint(v)?width(v.v):1),gamma:1,route:row}}}
 let x=vs[0].v,y=vs[1]?.v,m=max(a,b||0),same=x<0n=== (y<0n);
 if(op==='iadd'||op==='isub'){
   let sum=op==='iadd'?same:!same;row=op+(sum?'.sum':'.difference');R=sum?m+1:m;T=4*p;g=2*R;
   S=sum?(a===b&&a>=2?set(a+1):set(m,m+1)):(a===b?interval(1,max(1,a-1)):Math.abs(a-b)===1?interval(1,m):set(m-1,m));
 }else if(op==='imul'){R=a+b;T=8*p;g=2*(a*b+a+b);S=min(a,b)===1?set(1,m):set(a+b-1,a+b)}
 else if(op==='idivmod'){
   if(y===0n){row=op+'.undefined';return{row,w:B(alpha+1),c:0n,mode:'work',p:{R:0,T:0,a,alpha,b,gamma:1,route:row}}}
   if(a<b){if(x>=0n){row=op+'.short';R=a+4;T=8*p;g=a+4;c=B(a+4);mode='pair'}
   else{row=op+'.short-negative';R=b+4;T=4*p;g=2*b+4;S=a===b-1?interval(5,b+4):set(b+3,b+4)}}
   else{K=a-b+1;let z=b+1,N=2*z+2*K*(3*z+1)+2*b+3;if(x>=0n){row=op+'.funded';R=a+4;T=z+8*p;g=N;S=b===1?interval(a+4,a+4):interval(max(5,a-b+4),a+4)}
   else{row=op+'.funded-negative';R=a+5;T=z+10*p;g=N+1;S=b===1?interval(a+4,a+4):interval(a===b?5:a===b+1?6:a-b+4,a<=2*b-3?a+5:a+4)}}
 }else if(op==='icompare'){row=op+(!same||a!==b?'.header':'.digits');R=3;T=4*p;g=row.endsWith('header')?1:1+2*m;c=2n;mode='pair'}
 else{R=a;T=2*p;g=a;c=B(a);mode='pair'}
 let fields={R,T,a,alpha,gamma:g,p,route:row,...(b===null?{}:{b}),...(K===undefined?{}:{K})};
 return{row,w:B(alpha+R+T+g),c,mode,S,p:fields};
}
export function intPlan(op,vs,headers,{fresh,nat,tuple,cas,empty,none,undef,Z}){
 let P=intPrice(op,vs),{row}=P;P.quote={integer_price:P.p,operand_headers:headers};
 let x=vs[0].v,y=vs[1]?.v,q,r,val,c,widths;
 const a=isint(vs[0])?width(x):1,b=vs.length===2&&isint(vs[1])?width(y):1;
 function calc(){if(c!==undefined)return;
 switch(op){case'iadd':val=x+y;break;case'isub':val=x-y;break;case'imul':val=x*y;break;case'ineg':val=-x;break;case'iabs':val=abs(x);break;case'idivmod':[q,r]=divide(x,y);widths={quotient:width(q),remainder:width(r)};c=3+widths.quotient+widths.remainder;return}
 c=width(val)}
 function rng(pass){let s=[],put=(i,f,l,t)=>s.push({position:i,first:f,last:l,sweep:t,reference:vs[i-1].ref});
 if(['iadd','isub'].includes(op)){put(1,0,a-1,'column');put(2,0,b-1,'column')}
 else if(op==='imul'){put(1,0,(pass==='size'?a:min(a,c))-1,'column');put(2,0,(pass==='size'?b:min(b,c))-1,'column')}
 else if(['ineg','iabs'].includes(op))put(1,0,a-1,'copy');
 else if(row==='idivmod.short'){if(pass==='stage')put(1,a-1,0,'remainder-emission')}
 else if(row==='idivmod.short-negative'){put(1,0,a-1,'complement');put(2,0,b-1,'complement')}
 else if(row==='idivmod.funded'||row==='idivmod.funded-negative'){put(1,a-1,0,'dividend');put(2,b-1,0,'compare');if(row.endsWith('negative')?abs(x)>=abs(y):q!==0n)put(2,0,b-1,'subtract');if(row.endsWith('negative'))put(2,0,b-1,'complement')}
 return s}
 P.measure=()=>{calc();return{construction:B(c),digit_ranges:rng('size'),...(widths?{widths}:{})}};
 P.stage=()=>{
  if(row.endsWith('wrong-kind'))return[{construction:0,reference:none.ref},none];
  if(row.endsWith('undefined'))return[{construction:0,reference:undef.ref},undef];
  if(op==='icompare'){let v=cas('order',3,x<y?0:x===y?1:2,empty,fresh()),fd=abs(x)===abs(y)?null:width(abs(x)^abs(y))-1;
   let witness=(x<0n)!==(y<0n)?{method:'sign',digit_ranges:[]}:a!==b?{method:'width',widths:[a,b],digit_ranges:[]}:{method:'digits',first_difference:fd,digit_ranges:vs.map((v,j)=>({position:j+1,first:a-1,last:fd??0,sweep:'compare',reference:v.ref}))};
   return[{construction:2,header:{kind:'case',choice:'order',count:3,alternative:v.alt},order_witness:witness,payload_source:{kind:'admitted-empty-tuple',reference:empty.ref},reference:v.ref,slots:[empty.ref]},v]}
  calc();
  if(op==='idivmod'){let qv=nat(q,fresh()),rv=nat(r,fresh()),t=tuple([qv,rv],fresh());let st=(v,role)=>({binary_digits:abs(v.v).toString(2),integer:v.v,reference:v.ref,role,width:width(v.v)});return[{construction:c,digit_ranges:rng('stage'),header:{kind:'tuple',arity:2},integer_stages:[st(qv,'quotient'),st(rv,'remainder')],reference:t.ref,slots:[qv.ref,rv.ref],widths},t]}
  let v=nat(val,fresh());return[{binary_digits:abs(val).toString(2),digit_ranges:rng('stage'),integer:val,reference:v.ref,width:c},v]
 };return P
}
