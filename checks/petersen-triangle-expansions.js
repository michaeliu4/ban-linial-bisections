"use strict";
// Run with Node. Search parent majority signs, then certificate of a physical
// cubic graph for every one of the 1,023 nonempty marked subsets.
const labels=[];
for(let i=0;i<5;i++)for(let j=i+1;j<5;j++)labels.push([i,j]);
const E=[];
for(let u=0;u<10;u++)for(let v=u+1;v<10;v++)if(labels[u].every(i=>!labels[v].includes(i)))E.push([u,v]);
const N=labels.map((_,u)=>E.filter(e=>e.includes(u)).map(e=>e[0]===u?e[1]:e[0]));
const splits=[];
for(let m=0;m<1024;m++){let s=labels.map((_,i)=>m>>i&1);if(s[0]&&s.reduce((a,b)=>a+b,0)===5)splits.push({m,s});}
function solve(mask){
 const S=labels.map((_,i)=>i).filter(i=>mask>>i&1),marked=new Set(S);
 for(const {m,s}of splits){
  let old=Array(10).fill(0), valid=true;
  for(const[u,v]of E)if(!marked.has(u)&&!marked.has(v)&&s[u]===s[v]){old[u]++;old[v]++;}
  if(old.some(d=>d>1))continue;
  const choices={};
  for(const u of S){choices[u]=N[u].filter(w=>N[u].every(v=>marked.has(v)||((s[u]^(v===w))!==s[v]||v===w&&old[v]===0)));if(!choices[u].length){valid=false;break;}}
  if(!valid)continue;
  const order=S.slice().sort((a,b)=>choices[a].length-choices[b].length), M={};
  function recur(i){
   if(i===order.length)return true;
   let u=order[i];
   for(const w of choices[u]){
    let ok=true;const inc=[];
    for(const v of N[u]){
     const minority=(v===w),c=s[u]^minority;
     if(marked.has(v)){
      if(!(v in M))continue;
      const vMinority=M[v]===u;
      if(c===(s[v]^vMinority)&&(!minority||!vMinority)){ok=false;break;}
     }else if(c===s[v]){
      if(!minority||old[v]){ok=false;break;}
      old[v]++;inc.push(v);
     }
    }
    if(ok){M[u]=w;if(recur(i+1))return true;delete M[u];}
    for(const v of inc)old[v]--;
   }
   return false;
  }
  if(recur(0))return {mask,majority:m,minorityAt:M};
 }
 return null;
}
function verifyPhysical({mask,majority,minorityAt}){
 const nodes=[],cols=[],adj=[],segments=new Map();
 function n(c){const i=nodes.length;nodes.push(i);cols.push(c);adj.push([]);return i;}
 function edge(a,b){if(a===b||adj[a].includes(b))throw Error("non-simple");adj[a].push(b);adj[b].push(a);}
 for(let u=0;u<10;u++){
  const s=majority>>u&1;
  if(mask>>u&1){const t=N[u].map(v=>n(s^(minorityAt[u]===v)));for(let i=0;i<3;i++)edge(t[i],t[(i+1)%3]);segments.set(u,t);}
  else segments.set(u,[n(s)]);
 }
 function tip(u,v){const t=segments.get(u);return t.length===1?t[0]:t[N[u].indexOf(v)];}
 for(const[u,v]of E)edge(tip(u,v),tip(v,u));
 if(cols.reduce((a,b)=>a+b,0)*2!==nodes.length)throw Error("unbalanced");
 for(const [i,vs]of adj.entries())if(vs.length!==3||vs.filter(j=>cols[i]===cols[j]).length>1)throw Error("not cubic or defective");
}
const rows=[], counts={};
for(let mask=1;mask<1024;mask++){
 const r=solve(mask);if(!r)throw Error("missing "+mask);
 verifyPhysical(r);rows.push(r);
 const k=mask.toString(2).split("1").length-1;counts[k]=(counts[k]??0)+1;
}
console.log(JSON.stringify({labels,edges:E,counts,checked:rows.length,rows},null,2));
