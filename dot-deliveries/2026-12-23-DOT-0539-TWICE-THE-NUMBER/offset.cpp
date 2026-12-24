// Addition-only weighted optimum. Positive ancestry means ascending canonical order.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <vector>
#include <set>
#include <cstdint>
using namespace std;
int bits(int v){int k=1;while(v>1){v>>=1;k++;}return k;}
int T,K,best;vector<int>s,sol;uint64_t nodes;bool cap;
chrono::steady_clock::time_point until;
int price(int v){return bits(v)+K;}
int lower(int m){int c=0,z=T;while(z>m){c+=price(z);z=(z+1)/2;}return c;}
void dfs(int c){
 if((++nodes&2047)==0 && chrono::steady_clock::now()>=until){cap=true;return;}
 int m=s.back();
 if(c+lower(m)>=best)return;
 set<int,greater<int>> next;
 for(int a:s)for(int b:s)if(a+b>m && a+b<=T)next.insert(a+b);
 for(int z:next){
  int cc=c+price(z);
  if(cc>=best)continue;
  s.push_back(z);
  if(z==T){best=cc;sol=s;}
  else dfs(cc);
  s.pop_back();
  if(cap)return;
 }
}
vector<int> binary(int n){vector<int> v{1};int p=1;for(int i=bits(n)-2;i>=0;--i){p*=2;v.push_back(p);if(n&(1<<i)){++p;v.push_back(p);}}return v;}
int main(int argc,char**argv){
 K=atoi(argv[1]);int lim=atoi(argv[2]);until=chrono::steady_clock::now()+chrono::seconds(atoi(argv[3]));
 for(T=1;T<=lim;T++){
  s={1};sol=binary(T);best=0;for(int v:sol)if(v>1)best+=price(v);
  nodes=0;cap=false;
  if(T>1)dfs(0);
  cout<<K<<" "<<T<<" "<<(cap?"UNKNOWN":"EXACT")<<" "<<best<<" "<<nodes;
  for(int v:sol)if(v>1)cout<<" "<<v;cout<<endl;
  if(cap || chrono::steady_clock::now()>=until)return 0;
 }
}
