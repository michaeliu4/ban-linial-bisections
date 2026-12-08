"use strict";
// Uses the exact transfer definitions from the existing executable proof;
// its original batch is not rerun by this separate test.
const fs=require("fs"), path=require("path");
const src=fs.readFileSync(path.join(__dirname,"strip-termination.js"),"utf8");
const head=src.slice(0,src.indexOf("const result={}"));
eval(head+`
const cx=eval(DATA.stripFast)(),f=cx.caps,rr=(l,x)=>{let p=-1;for(let a of [...x.sort((a,b)=>a-b),l]){if(a-p>8)return false;p=a}return true};
const pos=[1,2,5,6],S=i=>pos.includes(i)?1:-1;let tested=0,failed=0;
for(let l=0;l<=23;l++)for(let r=0;r<=23;r++){if(l+r>30)continue;const ids=Array.from({length:8+l+r},(_,i)=>i),a='1'.repeat(l),b='1'.repeat(r);
 for(const i of ids)for(const j of ids){if(i===j||S(i)!==S(j))continue;
  const inr=[i,j].filter(v=>v>=8);
  if(!rr(l,inr.filter(v=>v<8+l).map(v=>v-8))||!rr(r,inr.filter(v=>v>=8+l).map(v=>v-8-l)))continue;
  tested++;if(!f([[i,1,1],[j,0,1]],l,r,a,b,0))failed++;
 }
}
if(tested!==34304||failed)throw Error(JSON.stringify({tested,failed}));
console.log(JSON.stringify({tested,failed}));
`);
