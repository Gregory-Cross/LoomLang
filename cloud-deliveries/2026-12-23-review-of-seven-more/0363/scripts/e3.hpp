// Own reader for the E3 subset used by the 0363 programs (written from EDITION.md E3-b/E3-c, not from the author's Meter).
// Loads the program graph as flattened by flat.py from the real PROGRAM*.json. Naturals < 2^62, else trap.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <fstream>
#include <sstream>
#include <iostream>
#include <map>
typedef uint64_t u64; typedef uint32_t u32;
enum{NAT,TUP,CASE};
struct V{uint8_t k; uint8_t ch; uint16_t j; u32 len; union{u64 n; const V*p;};};
static inline V nat(u64 n){V v;v.k=NAT;v.ch=0;v.j=0;v.len=0;v.n=n;return v;}
static inline V tup(const V*p,u32 l){V v;v.k=TUP;v.ch=0;v.j=0;v.len=l;v.p=p;return v;}
static const V EMPTY=tup(nullptr,0);
static inline V cas(int ch,int j,const V*p=&EMPTY){V v;v.k=CASE;v.ch=ch;v.j=j;v.len=0;v.p=p;return v;}
enum{OPTION,ORDER,TRUTH,CODE};
static const char*CHN[]={"option","order","truth","code"};
enum{LOCAL,LIT,LET,CALL,TUPLE,CASEF,CASEOF,ADD,SUB,CMP,LEN,GET};
struct Site{int op,a,b,c;std::vector<int>x;int arm[8],slot[8];};
struct Def{std::string name;int np,ns,root;std::vector<Site>s;std::vector<std::string>sn;};
static std::vector<std::vector<V>*>ARENA_;
struct Arena{std::vector<V*>blk;size_t b=0,u=0;static const size_t N=1<<16;
 V*get(size_t n){if(n>N){return (V*)malloc(n*sizeof(V));}if(blk.empty())blk.push_back((V*)malloc(N*sizeof(V)));if(u+n>N){b++;u=0;if(b==blk.size())blk.push_back((V*)malloc(N*sizeof(V)));}V*r=blk[b]+u;u+=n;return r;}
 void reset(){b=u=0;}};
static inline int bits(u64 x){return x?64-__builtin_clzll(x):1;}
static inline int h(const V&v){return v.k==NAT?bits(v.n):1;}
struct Stop{int why;};
struct Prog{std::vector<Def>d;std::vector<V>lit;int entry;
 u64 W=0,C=0,E=0,cap=~0ull,ecap=~0ull;Arena ar;std::vector<uint8_t>*trace=nullptr;std::vector<std::vector<uint32_t>>cov;bool docov=false;
 inline void pay(u64 w,u64 c){if(W+w>cap)throw Stop{1};if(++E>ecap)throw Stop{2};W+=w;C+=c;}
 void load(const char*fn){std::ifstream f(fn);std::string t;int n,L;f>>L;std::map<int,V>m;
  for(int i=0;i<L;i++){std::string k;f>>k;if(k=="n"){u64 x;f>>x;lit.push_back(nat(x));}else if(k=="e")lit.push_back(EMPTY);else{int c,j;f>>c>>j;lit.push_back(cas(c,j));}}
  f>>n>>entry;d.resize(n);for(auto&D:d){int k;f>>D.name>>D.np>>D.ns>>D.root>>k;D.s.resize(k);D.sn.resize(k);for(int i=0;i<k;i++){Site&s=D.s[i];int z;f>>D.sn[i]>>s.op>>s.a>>s.b>>s.c>>z;s.x.resize(z);for(auto&y:s.x)f>>y;for(int q=0;q<8;q++)s.arm[q]=-1;if(s.op==CASEOF){for(int q=0;q+2<z;q+=3){s.arm[s.x[q]]=s.x[q+1];s.slot[s.x[q]]=s.x[q+2];}}}}
  if(!f){fprintf(stderr,"bad program file\n");exit(9);} }
 V call(int di,V*args,int depth){if(depth>20000)throw Stop{3};const Def&D=d[di];V*env=(V*)alloca(D.ns*sizeof(V));V nx[16];for(int i=0;i<D.np;i++)env[i]=args[i];
  for(;;){bool j=false;V r=ev(di,D,D.root,env,true,nx,j,depth);if(!j)return r;for(int i=0;i<D.np;i++)env[i]=nx[i];}}
 V ev(int di,const Def&D,int s,V*env,bool tail,V*nx,bool&jump,int depth){
  for(;;){const Site&S=D.s[s];
  switch(S.op){
  case LOCAL:pay(1,0);return env[S.a];
  case LIT:pay(1,0);return lit[S.a];
  case LET:{bool f=false;V x=ev(di,D,S.a,env,false,nullptr,f,depth);env[S.c]=x;s=S.b;continue;}
  case CALL:{V a[16];for(size_t i=0;i<S.x.size();i++){bool f=false;a[i]=ev(di,D,S.x[i],env,false,nullptr,f,depth);}pay(1,0);
   if(tail&&S.a==di){for(size_t i=0;i<S.x.size();i++)nx[i]=a[i];jump=true;return EMPTY;}return call(S.a,a,depth+1);}
  case TUPLE:{V*a=ar.get(S.x.size()+1);u64 q=0;for(size_t i=0;i<S.x.size();i++){bool f=false;a[i]=ev(di,D,S.x[i],env,false,nullptr,f,depth);q+=h(a[i]);}pay(q+S.x.size()+1,S.x.size()+1);return tup(a,S.x.size());}
  case CASEF:{bool f=false;V x=ev(di,D,S.c,env,false,nullptr,f,depth);pay(h(x)+2,2);V*p=ar.get(1);*p=x;return cas(S.a,S.b,p);}
  case CASEOF:{bool f=false;V x=ev(di,D,S.a,env,false,nullptr,f,depth);if(x.k!=CASE||x.ch!=S.b)return cas(OPTION,0);if(docov)cov[di][s]|=1u<<x.j;
   if(x.j<8&&S.arm[x.j]>=0){env[S.slot[x.j]]=*x.p;s=S.arm[x.j];continue;}if(S.c<0)return cas(OPTION,0);s=S.c;continue;}
  case ADD:case SUB:case CMP:{bool f=false;V x=ev(di,D,S.a,env,false,nullptr,f,depth);V y=ev(di,D,S.b,env,false,nullptr,f,depth);
   if(x.k!=NAT||y.k!=NAT){pay(h(x)+h(y)+1,0);return cas(OPTION,0);}
   u64 a=bits(x.n),b=bits(y.n),m=a>b?a:b,p=bits(2*(a+b+2));
   if(S.op==ADD){u64 z=x.n+y.n;if(z>>62)throw Stop{4};pay(a+b+(m+1)+4*p+2*(m+1),bits(z));return nat(z);}
   if(S.op==SUB){u64 z=x.n>y.n?x.n-y.n:0;pay(a+b+a+4*p+2*(m+1),bits(z));return nat(z);}
   pay(a+b+3+4*p+1+(a==b?2*m:0),2);return cas(ORDER,x.n<y.n?0:x.n==y.n?1:2);}
  case LEN:{bool f=false;V x=ev(di,D,S.a,env,false,nullptr,f,depth);if(x.k!=TUP){pay(h(x)+1,0);return cas(OPTION,0);}pay(1+bits(x.len),bits(x.len));return nat(x.len);}
  case GET:{bool f=false;V t=ev(di,D,S.a,env,false,nullptr,f,depth);V i=ev(di,D,S.b,env,false,nullptr,f,depth);
   if(t.k==TUP&&i.k==NAT&&i.n<t.len){pay(2+bits(i.n),0);return t.p[i.n];}pay(h(t)+h(i)+1,0);return cas(OPTION,0);}
  }abort();}}
 // result code: >=0 value kind; stop -> -why
 int run(const V&in,V&out){W=C=E=0;ar.reset();try{pay(1,0);V a=in;out=call(entry,&a,0);return 0;}catch(Stop&e){return e.why;}}
 // claim: code.j(empty) -> j ; else -1 ; stop -> -10-why
 int claim(const V&in){V o;int r=run(in,o);if(r)return -10-r;if(o.k==CASE&&o.ch==CODE&&o.p->k==TUP&&o.p->len==0)return o.j;return -1;}
};
static std::string show(const V&v){if(v.k==NAT)return std::to_string(v.n);std::string s;if(v.k==CASE)return std::string(CHN[v.ch])+"."+std::to_string(v.j)+"("+show(*v.p)+")";s="⟨";for(u32 i=0;i<v.len;i++)s+=(i?",":"")+show(v.p[i]);return s+"⟩";}
