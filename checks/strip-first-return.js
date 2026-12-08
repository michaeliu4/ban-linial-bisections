'use strict';const transfer=(es,inner=1)=>{const T=[];let dec=(n)=>[0,1,2,3].map(j=>n>>2*j&3),enc=q=>q.reduce((m,v,j)=>m|v<<2*j,0),allowed=(c,q)=>!(c===(q>>1)&&(q&1)===0);for(let b=0;b<256;b++){let [a1,b1,c1,d1]=dec(b),L=[];for(let m=0;m<8;m++){let v=m&1,j=m>>1&1,l=m>>2&1;if(!allowed(l,a1)||!allowed(l,b1)||!allowed(j,d1))continue;let ml=+(l===v)+ +(l==a1>>1) + +(l==b1>>1),jl=+(j===v)+ +(j==d1>>1),vl=+(v===j)+ +(v===l);if(Math.max(ml,jl,vl)>1)continue;let orig=enc([2*v+(1-vl),c1,2*j+(1-jl),inner]),delta=(2*(v+j+l)-3)-(1-2*es);L.push([orig,delta])}T.push(L)}return T};
const T0=transfer(0,1), TM=transfer(0,2);const ED=[[0,1],[0,2],[0,3],[1,4],[2,5],[3,6],[3,7],[4,6],[5,7],[4,8],[5,9]],Ow=[1,2,6,7,8,8,9,9],L=[4,5,2,0],R=[7,6,1,3];
let Q=[];for(let k=0;k<1024;k++){let b=Array.from({length:10},(_,i)=>k>>i&1),d=Array(10).fill(0);for(let[x,y]of ED)if(b[x]==b[y]){d[x]++;d[y]++}if(d.every(x=>x<=1))Q.push([b,d,2*b.reduce((a,v)=>a+v)-10])}
const encode=(q)=>q.reduce((n,c,i)=>n+(c<<(2*i)),0),baseCache=new Map();function base(l,r){let key=l+256*r;if(baseCache.has(key))return baseCache.get(key);let res=0;for(let[b,d,ch]of Q){let dd=d.slice(),ok=true;for(let [v,I]of [[l,L],[r,R]])for(let [j,p]of I.entries()){let c=v>>(2*j)&3;if(b[Ow[p]]==c>>1){if(!(c&1)||++dd[Ow[p]]>1){ok=false;break}}}if(ok)res|=1<<((ch+10)/2)}baseCache.set(key,res);return res}
let cache=new Map;function side(n,marker,word){let key=[n,marker,word].join('/');if(cache.has(key))return cache.get(key);let st=new Map([[word,new Set([0])]]);for(let p=n-1;p>=0;p--){let tab=p==marker?TM:T0,nx=new Map;for(let [i,vs]of st)for(let [j,d]of tab[i]){if(!nx.has(j))nx.set(j,new Set);let g=nx.get(j);for(let v of vs)g.add(v+d)}st=nx}cache.set(key,st);return st}
function feasible(N,unit,end,hs,hm,eg,pg){ // last growth terminal d(end,3) switched; h prior negative pin terminal (hs 0/3,hm=-1) or interior hm. gn guard old pos/nonpin. sat=0 both merge seams forced proper
 let ws=[[1,3,3,1],[1,3,3,1]],mark=[-1,-1];
 ws[end][3]=2;if(hm<0)ws[1-end][hs]=2;else mark[hs]=hm;
 if(eg>=0)ws[eg][pg]=2;let l=side(N[0],mark[0],encode(ws[0])),r=side(N[1],mark[1],encode(ws[1]));for(let [lc,ls]of l)for(let [rc,rs]of r){let B=base(lc,rc);if(!B)continue;for(let a of ls)for(let b of rs){let ch=-2-a-b;if(ch>=-10&&ch<=10&&B&(1<<((ch+10)/2)))return 1}}return 0}
function census(){let bad=[],ct=0;for(let end=0;end<2;end++)for(let unit=0;unit<3;unit++){
 // unit=0 opposite end h exposed; unit=1 newly grown side's retired/older slot; unit=2 other side's retired/older slot
 let markedside=unit==1?end:1-end;let max=[7,7];if(unit)max[markedside]=15;
 for(let n=0;n<=max[0];n++)for(let r=0;r<=max[1];r++){let N=[n,r];if(!N[end])continue;let choices=unit?Array.from({length:N[markedside]},(_,i)=>[markedside,i]).filter(([a,b])=>b<=7&&N[a]-1-b<=7):[[0,-1],[3,-1]];
 for(let [hs,hm]of choices)for(let [eg,pg]of [[-1,0],[0,1],[0,2],[1,1],[1,2]]){ct++;if(!feasible(N,unit,end,hs,hm,eg,pg))bad.push([end,unit,n,r,hs,hm,eg,pg])}}}return{ct,bad}}

/* Independent direct colouring of each physical cap at total depths 1 and 2; no
 * use of transfer matrices or their exposed-capacity propagation. Two marked
 * slots are two logical contacts with the same exterior h; demanding both seams
 * be proper ensures exactly the correct native shared-site condition.
 */
function physicalSmall(){
  let count=0,tru=0;
  for(let n=0;n<=2;n++)for(let r=0;r<=2;r++){
   if(!n&&!r||n+r>2)continue;
   let N=[n,r], adj=ED.map(e=>e.slice()),old=10;
   let slot=[L.map(i=>Ow[i]),R.map(i=>Ow[i])],ret=[[],[]];
   for(let e=0;e<2;e++)for(let i=0;i<N[e];i++){
    let [a,b,c,d]=slot[e],v=old++,j=old++,m=old++;
    adj.push([a,v],[c,j],[v,j],[v,m]);ret[e].push(d);slot[e]=[m,m,b,j];
   }
   let states=[];
   for(let mask=0;mask<2**old;mask++){
    let count=0,k=mask;while(k){count++;k&=k-1}
    if(2*count-old!==n+r-2)continue;
    let deg=Array(old).fill(0),s=Array.from({length:old},(_,i)=>mask>>i&1);
    for(let[a,b]of adj)if(s[a]===s[b]){deg[a]++;deg[b]++}
    if(!deg.some(d=>d>1))states.push([s,deg]);
   }
   for(let end=0;end<2;end++)if(N[end])for(let unit=0;unit<3;unit++){
    let e=unit===1?end:1-end,choice=unit?ret[e].map((d,i)=>[e,i]):[[0,-1],[3,-1]];
    for(let [hs,hm]of choice)for(let[eg,pg]of [[-1,0],[0,1],[0,2],[1,1],[1,2]]){
     let ports=[];for(let k=0;k<2;k++)for(let i=0;i<4;i++){
      let flipped=(k===end&&i===3)||(hm<0&&k===1-end&&i===hs);
      ports.push([slot[k][i],flipped?1:[0,1,1,0][i],flipped||k===eg&&pg===i]);
     }
     for(let k=0;k<2;k++)for(let i=0;i<N[k];i++){let f=hm>=0&&hs===k&&hm===i;ports.push([ret[k][i],+f,f])}
     let ans=states.some(([s,deg])=>{let d=deg.slice();for(let [v,t,guard]of ports)if(s[v]===t&&(guard||++d[v]>1))return false;return true;});
     if(ans!==!!feasible(N,unit,end,hs,hm,eg,pg))throw Error('physical mismatch');
     count++;tru+=+ans;
    }
   }
  }
  return{comparisons:count,positive:tru};
}
function main(){let c=census(),p=physicalSmall();if(c.bad.length||c.ct!==10720)throw Error('first-return failure');return{representativeRows:c.ct,failed:c.bad.length,directSmallCap:p};}

console.log(JSON.stringify(main(),null,2));
