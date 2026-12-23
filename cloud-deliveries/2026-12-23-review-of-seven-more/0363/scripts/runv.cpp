// runv prog.txt [workcap] [eventcap] < one value per line, text: 5  (a b c)  <ch j payload>  -> "claim W C E result"
#include "e3.hpp"
struct Rd{const char*p;Arena&a;std::vector<char*>*x;
 void ws(){while(*p==' ')p++;}
 V rd(){ws();if(*p=='('){p++;std::vector<V>t;for(;;){ws();if(*p==')'){p++;break;}t.push_back(rd());}V*q=a.get(t.size()+1);for(size_t i=0;i<t.size();i++)q[i]=t[i];return tup(q,t.size());}
  if(*p=='<'){p++;int c=strtol(p,(char**)&p,10),j=strtol(p,(char**)&p,10);V*q=a.get(1);*q=rd();ws();if(*p!='>')abort();p++;return cas(c,j,q);}
  char*e;u64 n=strtoull(p,&e,10);if(e==p)abort();p=e;return nat(n);}};
int main(int c,char**v){Prog P;P.load(v[1]);if(c>2&&atoll(v[2]))P.cap=atoll(v[2]);if(c>3)P.ecap=atoll(v[3]);std::string l;Arena A;bool bank=c>4;u64 nr=0;
 while(std::getline(std::cin,l)){A.reset();Rd r{l.c_str()+(bank?l.find(' ',2)+1:0),A,0};V in=r.rd(),o;int k=P.run(in,o);nr++;
  if(bank){int j=!k&&o.k==CASE&&o.ch==CODE&&o.p->k==TUP&&!o.p->len?o.j:-1;std::string sp=l.substr(0,1);// bank file line: spec truth value ; print only what differs from the specification
   if(k)printf("%llu stop%d\n",(unsigned long long)nr,k);else if((j<0?std::string("-"):std::to_string(j))!=sp)printf("%llu %d %c\n",(unsigned long long)nr,j,j<0?'-':l[2+j]);continue;}
  if(k)printf("stop%d %llu %llu %llu -\n",k,(unsigned long long)P.W,(unsigned long long)P.C,(unsigned long long)P.E);
  else printf("%s %llu %llu %llu %s\n",o.k==CASE&&o.ch==CODE&&o.p->k==TUP&&!o.p->len?("code"+std::to_string(o.j)).c_str():"other",(unsigned long long)P.W,(unsigned long long)P.C,(unsigned long long)P.E,show(o).c_str());fflush(stdout);}}
