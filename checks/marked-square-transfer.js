"use strict";
// Reads the complete immutable certificate and verifies it on literal caps.
const fs=require("fs"), path=require("path");
const cert=JSON.parse(fs.readFileSync(path.join(__dirname,"../data/marked-square-witnesses.json"),"utf8"));
const T={
 "one mark":{n:6,E:[[0,1],[1,2],[2,0],[1,3],[2,5],[3,4],[4,5]],P:[0,3,4,5]},
 "opposite marks":{n:8,E:[[0,1],[1,2],[2,0],[3,4],[4,5],[5,3],[1,6],[2,7],[4,6],[5,7]],P:[0,6,3,7]}
};
function must(x,why){if(!x)throw Error(why);}
let capRows=0;
for(const {type,merge,pairing,checks,witnesses} of cert.caps){
 const {n,E,P}=T[type],ix=P.map((_,i)=>merge.find(([,j])=>j===i)?.[0]??i),words=new Map(witnesses.map(z=>[z.pins,z]));
 for(let m=0;m<16;m++){
  const s=P.map((_,i)=>m>>i&1);
  if(merge.some(([i,j])=>s[i]!==s[j]))continue;
  const old=Array(4).fill(0);for(const [i,j]of pairing)if(s[i]===s[j]){old[ix[i]]++;old[ix[j]]++;}
  if(old.some(d=>d>1))continue;
  const w=words.get(s.join(""));must(w,"missing cap");must(w.addedMatchesAtSite.join(",")===old.join(","),"wrong source flags");
  const x=[...w.cap].map(Number),d=Array(n).fill(0),F=Array(4).fill(0);
  must(x.length===n&&x.reduce((a,b)=>a+b,0)*2===n,"wrong cap balance");
  for(const[i,j]of E)if(x[i]===x[j]){d[i]++;d[j]++;}
  for(let j=0;j<4;j++)if(x[P[j]]===s[j]){d[P[j]]++;F[ix[j]]++;}
  must(d.every(a=>a<=1)&&F.every((a,i)=>a<=old[i]),"invalid cap");
  words.delete(s.join(""));capRows++;
 }
 must(!words.size&&checks===witnesses.length,"bad table");
}
const labels=cert.labels,orig=[];for(let i=0;i<10;i++)for(let j=i+1;j<10;j++)if(labels[i].every(k=>!labels[j].includes(k)))orig.push([i,j]);
const suites=new Map();let restorations=0;
for(const {type,deleted,ports,mask} of cert.restoration){
 const {n,E,P}=T[type],M=10+n,A=Array.from({length:M},()=>[]),s=A.map((_,i)=>mask>>i&1);
 function edge(i,j){must(i!==j&&!A[i].includes(j),"not simple");A[i].push(j);A[j].push(i);}
 for(const [i,j]of orig)if(!deleted.some(a=>a[0]===i&&a[1]===j))edge(i,j);
 for(const[i,j]of E)edge(10+i,10+j);for(let j=0;j<4;j++)edge(ports[j],10+P[j]);
 must(s.reduce((a,b)=>a+b,0)*2===M,"restoration not balanced");
 must(A.every((a,i)=>a.length===3&&a.filter(j=>s[j]===s[i]).length<=1),"bad physical restoration");
 const k=type+":"+deleted.flat().join(",");if(!suites.has(k))suites.set(k,new Set());suites.get(k).add(ports.join(","));restorations++;
}
must(capRows===120&&restorations===120&&suites.size===6,"missing sheets");
must([...suites].filter(([name,k])=>k.size===12).length===2&&[...suites].filter(([name,k])=>k.size===24).length===4,"missing wirings");
function perms(a){if(!a.length)return [[]];return a.flatMap((x,i)=>perms(a.slice(0,i).concat(a.slice(i+1))).map(y=>[x,...y]));}
function key(a){return a.slice().sort((x,y)=>x-y).join(",");}
const ix=new Map(labels.map((a,i)=>[key(a),i])),ie=new Map(orig.map((a,i)=>[key(a),i]));
const aut=perms([0,1,2,3,4]).map(p=>{const v=labels.map(s=>ix.get(key(s.map(i=>p[i]))));return orig.map(e=>ie.get(key(e.map(i=>v[i]))));});
for(const type of Object.keys(T)){
 const done=new Set(),reps=cert.edgePairOrbits;
 for(const o of reps){
  const name=type+":"+orig[o.i].concat(orig[o.j]).join(",");
  const expect=new Set(perms(orig[o.i].concat(orig[o.j])).map(p=>p.join(",")));
  const got=suites.get(name);must(got&&got.size===expect.size&&[...expect].every(x=>got.has(x)),"missing exact wirings");
  const orb=new Set(aut.map(p=>key([p[o.i],p[o.j]])));
  must(orb.size===o.size,"wrong orbit size");for (const s of orb){must(!done.has(s),"repeated orbit");done.add(s);}
 }
 must(done.size===105,"uncovered two-edge deletion");
}
console.log(JSON.stringify({capRows,restorations}));
