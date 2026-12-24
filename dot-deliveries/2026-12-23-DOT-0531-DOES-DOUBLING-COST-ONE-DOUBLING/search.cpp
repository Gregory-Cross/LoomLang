#include <array>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <unordered_map>
#include <string>
#include <chrono>
using namespace std;
int bits(int x){int n=1;while(x>1){x>>=1;n++;}return n;}
int target;
vector<int> grow;
unordered_map<string,int> memo;
vector<int> seq{0,1};
vector<array<int,3>> solution;
uint64_t nodes;
int bestUpper(int n){if(n<=1)return 0;return bestUpper(n/2)+bits((n/2)*2)+(n%2?bits(n):0);}
int lower(int m){return m>=target?bits(target):grow[m];}
bool dfs(int budget){
  nodes++;
  int m=*max_element(seq.begin(),seq.end());
  if(lower(m)>budget)return false;
  string key;vector<int> ss=seq;sort(ss.begin(),ss.end());for(int v:ss){key+=char(v&255);key+=char(v>>8);}
  auto it=memo.find(key);if(it!=memo.end()&&it->second>=budget)return false;
  vector<array<int,3>> opts;
  vector<bool> seen(2*m+1,false);for(int v:seq)seen[v]=true;
  for(int a:seq)for(int b:seq){
    for(int op=0;op<2;op++){
      if(op==1&&a<b)continue;
      int v=op?a-b:a+b;
      if(seen[v] || bits(v)>budget)continue;
      seen[v]=true;
      if(v==target){solution.push_back({a,b,op});return true;}
      if(lower(max(m,v))+bits(v)<=budget)opts.push_back({v,a,b+(op?32768:0)});
    }
  }
  sort(opts.begin(),opts.end(),[](auto a,auto b){return abs(target-a[0])<abs(target-b[0]);});
  for(auto e:opts){
    seq.push_back(e[0]);int op=e[2]>=32768,b=e[2]&32767;
    if(dfs(budget-bits(e[0]))){solution.push_back({e[1],b,op});seq.pop_back();return true;}
    seq.pop_back();
  }
  memo[key]=max(memo[key],budget);return false;
}
int main(int argc,char**argv){
 for(target=atoi(argv[1]);target<=atoi(argv[2]);target++){
   if(target==1){cout<<"1 0 0"<<endl;continue;}
   grow.assign(target+1,10000);grow[target]=bits(target);
   for(int m=target-1;m>=1;m--){
      if(2*m>=target)grow[m]=bits(target);
      else for(int z=m+1;z<=2*m;z++)grow[m]=min(grow[m],bits(z)+grow[z]);
   }
   int upper=bestUpper(target);uint64_t all=0;
   for(int b=grow[1];b<=upper;b++){
      memo.clear();solution.clear();nodes=0;bool ok=dfs(b);all+=nodes;
      if(ok){cout<<target<<" "<<b<<" "<<all;reverse(solution.begin(),solution.end());for(auto x:solution)cout<<" "<<x[0]<<(x[2]?'-':'+')<<x[1];cout<<endl;break;}
      if(b==upper)abort();
   }
 }
}
