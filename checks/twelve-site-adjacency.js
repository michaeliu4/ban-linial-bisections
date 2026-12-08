"use strict";
// Central triangle, its three spokes, two leaf rows at each spoke.
const E=[[0,1],[1,2],[2,0],[0,3],[1,4],[2,5],[3,6],[3,7],[4,8],[4,9],[5,10],[5,11]];
const P=Array.from({length:12},(_,i)=>6+(i>>1)),S=P.map((_,i)=>i%2===0?1:0);
const caps=new Map();
for(let m=0;m<4096;m++){
 const z=Array.from({length:12},(_,i)=>m>>i&1),q=2*z.reduce((a,b)=>a+b,0)-12,d=Array(12).fill(0);
 for(const[i,j]of E)if(z[i]===z[j]){d[i]++;d[j]++;}
 if(d.every(x=>x<=1)){if(!caps.has(q))caps.set(q,[]);caps.get(q).push({z,d});}
}
function solve(U,G,q){
 for(const {z,d}of caps.get(q)??[]){const D=d.slice();let ok=true;
  for(let j=0;j<12;j++)if(z[P[j]]===U[j]){if(G[j]||++D[P[j]]>1){ok=false;break;}}
  if(ok)return z.join("");
 }
 return null;
}
const B=new Map();
for(let p=0;p<12;p+=2)for(let q=1;q<12;q+=2){
 const U=S.map((s,i)=>s^(p===i||q===i)),bad=new Set();
 for(let h of [-1,1,3,5,7,9,11])for(let k of [-1,0,2,4,6,8,10]){
  if(h===q||k===p)continue;
  const G=S.map((_,i)=>[p,q,h,k].includes(i));
  if(solve(U,G,0)===null){if(P[p]!==P[q]&&(h<0||k<0))throw Error("unguarded failure");bad.add(h+","+k);}
 }
 B.set(p+","+q,bad);
}
function blocked(a,b,c,d){if(P[b]===P[c])return true;return S[b]===1?B.get(b+","+c).has(a+","+d):B.get(c+","+b).has(d+","+a);}
function physicalOK(es){
 const a=Array.from({length:24},()=>[]),add=(u,v)=>{a[u].push(v);a[v].push(u);};
 for(const [u,v]of E)add(u,v);for(let i=0;i<12;i++)add(P[i],i+12);for(const [u,v]of es)add(u+12,v+12);
 let tri=[],cy5=[],cy6=[],square=false;
 for(let u=0;u<24;u++){
  function dfs(path){const v=path.at(-1);for(const w of a[v]){
   if(w===u&&path.length>=3&&path[1]<v){if(path.length===3)tri.push(path);else if(path.length===4)square=true;else if(path.length===5)cy5.push(path);else if(path.length===6)cy6.push(path);}
   else if(w>u&&path.length<6&&!path.includes(w))dfs(path.concat(w));
  }}dfs([u]);if(square)return false;
 }
 for(let i=0;i<tri.length;i++)for(let j=i+1;j<tri.length;j++)if(tri[i].some(x=>tri[j].includes(x)||a[x].some(y=>tri[j].includes(y))))return false;
 for(const c of cy5)if(tri.some(t=>t.some(x=>c.includes(x))))return false;
 for(const c of cy6)if(tri.filter(t=>t.some(x=>c.includes(x))).length>=2)return false;
 return true;
}
function fix(seq,cycle){
 const es=seq.slice(1).map((x,i)=>[seq[i],x]);if(cycle)es.push([seq.at(-1),seq[0]]);
 if(!physicalOK(es))return null;
 const deg=Array(12).fill(0);for(const[i,j]of es){deg[i]++;deg[j]++;}
 const seen=new Set();
 for(let st=0;st<seq.length;st++)for(let len=2;len<=seq.length;len++){
  if(!cycle&&st+len>seq.length)continue;
  const v=Array.from({length:len},(_,j)=>seq[(st+j)%seq.length]),set=new Set(v),mask=v.reduce((a,b)=>a|1<<b,0);
  if(seen.has(mask))continue;seen.add(mask);
  const f=v.filter(i=>deg[i]===1);
  if(f.length===2&&len>=5&&S[f[0]]===S[f[1]])continue;
  const U=S.map((x,j)=>x^set.has(j)),mf=Array(12).fill(0);
  for(const[i,j]of es)if(U[i]===U[j]){mf[i]++;mf[j]++;}for(const i of v)mf[i]+=2-deg[i];
  if(mf.some(x=>x>1))continue;
  const Q=v.reduce((a,b)=>a+4*S[b]-2,0),w=solve(U,mf,Q);
  if(w!==null)return {seq,cycle,v,cap:w};
 }
 throw Error("actual unresolved template "+JSON.stringify({seq,cycle}));
}
let good=[];
for(let v=0;v<12;v++){
 function scan(seq,mask,cy){
  const n=seq.length,a=seq[n-1],p=seq[n-2],cross=seq.some((x,i)=>i&&P[x]!==P[seq[i-1]]);
  if(!cy&&n>=4&&P[a]===P[p]&&seq[0]<a&&cross){const r=fix(seq,false);if(r)good.push(r);}
  if(cy&&n>=6&&S[a]!==S[v]&&seq[1]<a&&blocked(seq[n-3],p,a,v)&&blocked(p,a,v,seq[1])&&blocked(a,v,seq[1],seq[2])&&cross){const r=fix(seq,true);if(r)good.push(r);}
  if(n===12)return;
  for(let b=0;b<12;b++){
   if(mask>>b&1||S[a]===S[b]||(cy&&b<v))continue;
   if(!cy&&n===1&&P[v]!==P[b])continue;
   if(n>=3&&!blocked(seq[n-3],p,a,b))continue;
   scan(seq.concat(b),mask|1<<b,cy);
  }
 }
 scan([v],1<<v,false);scan([v],1<<v,true);
}
console.log(JSON.stringify({profiles:good.length,lengths:good.reduce((a,x)=>(a[x.seq.length]=(a[x.seq.length]??0)+1,a),{}),good},null,2));
