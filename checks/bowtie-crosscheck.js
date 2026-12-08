// Independent transfer on the shared-arm-plus-cross-matching ten-site bow tie.
// Vertex order C,A,B,J,D,L,M,q,r,t. Pin order a,j,l,m,mu,s,f,tMate.
const E=[[0,1],[0,2],[0,3],[4,3],[4,5],[4,6],[2,5],[1,7],[2,8],[7,8],[7,9]],V=[1,3,5,6,6,8,9,9],P=[1,-1,1,1,-1,-1,-1,1],B=[];
for(let mask=0;mask<1024;mask++){let s=Array.from({length:10},(_,i)=>mask>>i&1?1:-1),d=s.map(()=>0);for(let[i,j]of E)if(s[i]==s[j]){d[i]++;d[j]++}if(d.every(v=>v<=1))B.push({s,d,ch:s.reduce((a,b)=>a+b),mask})}
const D={E,V,P,B};
function cap(d,flip,guard,ch){let pp=d.P.map((s,i)=>(flip>>i&1)?-s:s);return d.B.filter(({s,d:deg,ch:z})=>{if(ch!=z)return false;let D=deg.slice();for(let i=0;i<8;i++)if(s[d.V[i]]==pp[i]){if(guard>>i&1)return false;D[d.V[i]]++}return D.every(v=>v<=1)}).map(x=>x.mask)}
function mincyc(adj){for(let s=0;s<adj.length;s++){let seen=new Set([s]);function go(u,p,d){if(d==4)return 0;for(let v of adj[u])if(v!=p){if(v==s&&d>=2)return 1;if(v>s&&!seen.has(v)){seen.add(v);if(go(v,u,d+1))return 1;seen.delete(v)}}return 0}if(go(s,-1,0))return 1}return 0}
function pG(d){let adj=Array.from({length:18},()=>[]);for(let [i,j] of [...d.E,...d.V.map((j,i)=>[10+i,j])]){adj[i].push(j);adj[j].push(i)}return adj}
function adjD(d,fn){let cand=[],adj=pG(d),edges=[];for(let i=0;i<8;i++)for(let j=i+1;j<8;j++)if(d.P[i]!=d.P[j])cand.push([i,j]);function rec(k){if(k==cand.length){if(edges.length)fn(edges,adj);return}rec(k+1);let[i,j]=cand[k];if(adj[10+i].length>=3||adj[10+j].length>=3)return;adj[10+i].push(10+j);adj[10+j].push(10+i);if(!mincyc(adj)){edges.push([i,j]);rec(k+1);edges.pop()}adj[10+i].pop();adj[10+j].pop()}rec(0)}
let direct=0,tripods=0,pairs=0,singleShort=0,pairRep=0,ends=[];
function Gadd(es,m){let g=pG(D);for(let i=0;i<m;i++)g.push([]);for(let[u,v]of es){g[u].push(v);g[v].push(u)}return g}
adjD(D,(ed,adj)=>{for(let[i,j]of ed){let X=(1<<i)|(1<<j),guard=X;for(let k of[i,j])for(let l of adj[k+10])if(l>=10)guard|=1<<(l-10);if(cap(D,X,guard,0).length){direct++;return}}throw Error('adjacency')});
for(let X=0;X<256;X++){let I=P.map((s,i)=>i).filter(i=>X>>i&1);if(I.length<2||I.length>3||I.some(i=>P[i]!=P[I[0]]))continue;let good=false;for(let i of I)for(let j of I)if(i<j&&cap(D,(1<<i)|(1<<j),X,2*P[i]).length)good=true;if(!good)throw Error('tripod');tripods++}
for(let i=0;i<8;i++)for(let j=i+1;j<8;j++){let X=1<<i|1<<j;if(!cap(D,X,X,P[i]+P[j]).length){if(V[i]!=V[j])throw Error('long pair')}else pairs++}
let onceFail=[];for(let i=0;i<8;i++){
 let Y=P.map((s,j)=>j).filter(j=>j!=i&&P[j]==P[i]);for(let X=0;X<256;X++){let Z=Y.filter(j=>X>>j&1);if(Z.length>2||Z.reduce((a,b)=>a|1<<b,0)!=X)continue;if(!cap(D,1<<i,X,-2*P[i]).length)throw Error('two active')}
 for(let j=-1;j<8;j++)for(let k=-1;k<8;k++){if(j>=0&&P[j]==P[i]||k>=0&&(k==i||P[i]!=P[k]))continue;let e=[[10+i,18],...(j<0?[]:[[10+i,10+j]]),...(k<0?[]:[[18,10+k]])];if(mincyc(Gadd(e,1)))continue;let g=1<<i|(j<0?0:1<<j)|(k<0?0:1<<k);if(!cap(D,1<<i,g,0).length){if(j<0)throw Error('no pin spare');onceFail.push([i,j,k]);if(k<0)ends.push([i,j])}else singleShort++}
}
for(let[i,j,k]of onceFail)if(k>i)for(let[kk,h,ii]of onceFail)if(kk==k&&ii==i){let e=[[10+i,10+j],[10+k,10+h],[10+i,18],[10+k,18]];if(mincyc(Gadd(e,1)))continue;let X=1<<i|1<<k,guard=X|1<<j|1<<h;if(!cap(D,X,guard,2*P[i]).length)throw Error('paired');pairRep++}
console.log(JSON.stringify({proper:{physical_direct_graphs:direct,second_neighbour_sets:tripods,eligible_pin_pairs:pairs},active:{individually_covered:singleShort,single_move_fails:onceFail.length,reciprocal_legal_repaired:pairRep,four_remaining_active_spare_pairs:ends}},null,2));