#include <bits/stdc++.h>
using namespace std;
struct O{string id,name,loc;vector<string> cats,prefs;double cap;bool pickup;};
struct D{string id,cat,loc;double qty;long long expiry;};
struct C{string id;double km,score;bool operator<(C const&x)const{return score<x.score;}};
vector<string> sp(string s,char c){vector<string>v;stringstream ss(s);string x;while(getline(ss,x,c))v.push_back(x);return v;}
int main(){unordered_map<string,O> org;unordered_map<string,vector<pair<string,double>>>g;vector<D>ds;string l;
while(getline(cin,l)){auto p=sp(l,'|');if(p[0]=="D"&&p.size()>=6)ds.push_back({p[1],p[2],p[5],stod(p[3]),stoll(p[4])});else if(p[0]=="O"&&p.size()>=8)org[p[1]]={p[1],p[2],p[3],sp(p[4],','),sp(p[7],','),stod(p[5]),p[6]=="1"};else if(p[0]=="E"&&p.size()>=4){double w=stod(p[3]);g[p[1]].push_back({p[2],w});g[p[2]].push_back({p[1],w});}}
priority_queue<pair<long long,string>,vector<pair<long long,string>>,greater<pair<long long,string>>>mh;for(auto&d:ds)mh.push({d.expiry,d.id});while(!mh.empty()){cout<<"PRIORITY|"<<mh.top().second<<"|"<<mh.top().first<<"\n";mh.pop();}
for(auto&d:ds){unordered_map<string,double>dist;for(auto&n:g)dist[n.first]=1e18;dist[d.loc]=0;using S=pair<double,string>;priority_queue<S,vector<S>,greater<S>>q;q.push({0,d.loc});while(!q.empty()){auto [du,u]=q.top();q.pop();if(du>dist[u])continue;for(auto [v,w]:g[u])if(du+w<dist[v]){dist[v]=du+w;q.push({dist[v],v});}}
priority_queue<C>rank;for(auto&[id,o]:org){if(!o.pickup||o.cap<d.qty||find(o.cats.begin(),o.cats.end(),d.cat)==o.cats.end()||!dist.count(o.loc)||dist[o.loc]>=1e18)continue;double D=100/(1+dist[o.loc]),Cap=min(100.0,o.cap/max(.01,d.qty)*50),P=100,R=find(o.prefs.begin(),o.prefs.end(),d.cat)!=o.prefs.end()?100:50;rank.push({id,dist[o.loc],.4*D+.3*Cap+.2*P+.1*R});}while(!rank.empty()){auto x=rank.top();rank.pop();cout<<"MATCH|"<<d.id<<"|"<<x.id<<"|"<<x.km<<"|"<<x.score<<"\n";}}}