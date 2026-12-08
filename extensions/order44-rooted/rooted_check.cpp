// Exact finite checker. Compile: c++ -O3 -std=c++17 rooted_check.cpp -o /tmp/rooted_check
// Input graph6, one connected near-cubic graph per line. Root is unique degree-2 vertex.
// --brute independently enumerates all fixed-root cardinality assignments (small n only).
// --witness emits one certificate line per input. --cubic subdivides every input edge.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
using U=uint64_t;
struct Graph { int n=0, root=-1; vector<vector<int>> adj; vector<pair<int,int>> edges; };
Graph decode(string s) { Graph g; if(s.rfind(">>graph6<<",0)==0)s=s.substr(10); g.n=s[0]-63; assert(g.n>0&&g.n<=62);g.adj.resize(g.n);int p=1,b=5;for(int j=1;j<g.n;j++)for(int i=0;i<j;i++){if((s[p]-63)&(1<<b)){g.adj[i].push_back(j);g.adj[j].push_back(i);g.edges.push_back({i,j});}if(--b<0){b=5;p++;}}for(int v=0;v<g.n;v++)if(g.adj[v].size()==2){assert(g.root==-1);g.root=v;}return g;}
bool verify(const Graph&g,U plus){if(!(plus&(U(1)<<g.root))||__builtin_popcountll(plus)!=(g.n+1)/2)return false;for(int v=0;v<g.n;v++){int same=0;for(int w:g.adj[v])same+=((plus>>v)&1)==((plus>>w)&1);if(same>1)return false;}return true;}
struct Solver{const Graph&g; U full; long long nodes=0; U witness=0; Solver(const Graph&g):g(g),full((U(1)<<g.n)-1){}
 bool search(U p,U m){nodes++;bool changed=true;int target=(g.n+1)/2;while(changed){changed=false;if(__builtin_popcountll(p)>target||__builtin_popcountll(m)>g.n-target)return false;U unknown=full&~(p|m);if(!unknown){if(!verify(g,p))return false;witness=p;return true;}U fp=0,fm=0;if(__builtin_popcountll(p)==target)fm|=unknown;if(__builtin_popcountll(m)==g.n-target)fp|=unknown;
 for(int v=0;v<g.n;v++){int np=0,nm=0;U un=0;for(int w:g.adj[v]){U wb=U(1)<<w;if(p&wb)np++;else if(m&wb)nm++;else un|=wb;}U vb=U(1)<<v;if(p&vb){if(np>1)return false;if(np==1)fm|=un;}else if(m&vb){if(nm>1)return false;if(nm==1)fp|=un;}else{if(np>=2)fm|=vb;if(nm>=2)fp|=vb;}}
 if((fp&fm)||(fp&m)||(fm&p))return false;fp&=unknown;fm&=unknown;if(fp||fm){p|=fp;m|=fm;changed=true;}}
 U un=full&~(p|m);int best=-1,score=-1;for(int v=0;v<g.n;v++)if(un&(U(1)<<v)){int z=0;for(int w:g.adj[v]){if((p|m)&(U(1)<<w))z+=3;for(int x:g.adj[w])z+=bool((p|m)&(U(1)<<x));}if(z>score){best=v;score=z;}}assert(best>=0);U bit=U(1)<<best;return search(p|bit,m)||search(p,m|bit);}
 bool run(){return search(U(1)<<g.root,0);}};
bool matching(const Graph&g,U todo,unordered_set<U>&bad){if(!todo)return true;if(bad.count(todo))return false;int v=-1,best=4;for(int w=0;w<g.n;w++)if(todo&(U(1)<<w)){int c=0;for(int x:g.adj[w])c+=bool(todo&(U(1)<<x));if(c<best){best=c;v=w;}}if(!best){bad.insert(todo);return false;}for(int w:g.adj[v])if(todo&(U(1)<<w))if(matching(g,todo&~((U(1)<<v)|(U(1)<<w)),bad))return true;bad.insert(todo);return false;}
bool brute(const Graph&g){assert(g.n<=25);U full=(U(1)<<g.n)-1;for(U p=0;p<=full;p++)if(verify(g,p))return true;return false;}
Graph subdivide(const Graph&g,int e){Graph h;h.n=g.n+1;h.root=g.n;h.adj.resize(h.n);for(int i=0;i<(int)g.edges.size();i++){auto [a,b]=g.edges[i];if(i==e){h.edges.push_back({a,h.root});h.edges.push_back({b,h.root});}else h.edges.push_back({a,b});}for(auto [a,b]:h.edges){h.adj[a].push_back(b);h.adj[b].push_back(a);}return h;}
int main(int argc,char**argv){bool do_brute=false,witness=false,cubic=false;for(int i=1;i<argc;i++){string a=argv[i];if(a=="--brute")do_brute=true;else if(a=="--witness")witness=true;else if(a=="--cubic")cubic=true;else return 2;}
 long long inputs=0,total=0,match=0,good=0,bad=0,parallel=0,nodes=0,maxnodes=0;int n=0;string s;auto start=chrono::steady_clock::now();while(getline(cin,s)){if(s.empty()||s==">>graph6<<")continue;Graph base=decode(s);inputs++;for(int e=0;e<(cubic?(int)base.edges.size():1);e++){Graph g=cubic?subdivide(base,e):base;n=g.n;assert(g.root>=0);for(int v=0;v<n;v++)assert(g.adj[v].size()==(v==g.root?2:3));total++;auto ns=g.adj[g.root];parallel+=find(g.adj[ns[0]].begin(),g.adj[ns[0]].end(),ns[1])!=g.adj[ns[0]].end();unordered_set<U>failed;bool pm=matching(g,((U(1)<<n)-1)&~(U(1)<<g.root),failed);if(!pm)continue;match++;Solver solver(g);bool ok=solver.run();nodes+=solver.nodes;maxnodes=max(maxnodes,solver.nodes);if(do_brute&&ok!=brute(g)){cerr<<"BRUTE MISMATCH "<<s<<endl;return 3;}if(ok){assert(verify(g,solver.witness));good++;if(witness)cout<<"W "<<s<<" "<<(cubic?e:-1)<<" "<<g.root<<" "<<solver.witness<<"\n";}else{bad++;cout<<"FAIL "<<s<<" edge "<<(cubic?e:-1)<<"\n";}}}
 double secs=chrono::duration<double>(chrono::steady_clock::now()-start).count();cout<<"{\"input_graphs\":"<<inputs<<",\"rooted_instances\":"<<total<<",\"H_order\":"<<n<<",\"root_neighbours_adjacent\":"<<parallel<<",\"matching_hypothesis\":"<<match<<",\"satisfied\":"<<good<<",\"failed\":"<<bad<<",\"solver_nodes\":"<<nodes<<",\"max_solver_nodes\":"<<maxnodes<<",\"seconds\":"<<secs<<",\"brute_crosscheck\":"<<(do_brute?"true":"false")<<",\"cubic_mode\":"<<(cubic?"true":"false")<<"}\n";return bad?1:0;}
