const e=[];for(let i=0;i<5;i++)e.push([i,(i+1)%5],[i,i+5],[i+5,5+(i+2)%5]);
const exterior=e.filter(([u,v])=>!(u===0&&(v===1||v===5)));
const diamond=e.filter(([u,v])=>!(u===0&&v===1));
const square=[[10,11],[11,12],[12,13],[13,10]];
function perms(a){return a.length===0?[[]]:a.flatMap((v,i)=>perms(a.filter((_,j)=>i!==j)).map(x=>[v,...x]));}
const h=new Set(perms([0,0,1,5]).map(x=>x.join(",")));
const pc=n=>n.toString(2).replace(/0/g,"").length;
function legal(m,L,n){const s=new Array(n).fill(0);for(const [u,v]of L){if((m>>u&1)===(m>>v&1)){if(++s[u]>1||++s[v]>1)return false;}}return true;}
const out=[];for(const w of h){const att=w.split(",").map((v,i)=>[+v,10+i]);const E=[...exterior,...square,...att];let n=0;
for(let a=0;a<1024;a++)if(pc(a)===5)for(let d=0;d<16;d++)if(pc(d)===2&&legal(a|(d<<10),E,14))n++;
out.push([w,n]);}
const m=[1,1,0,1,0,0,1,1,0,0].reduce((s,v,i)=>s+(v<<i),0);
if(out.length!==12||out.some(x=>x[1]<6)||!legal(m,diamond,10)||pc(m)!==5)throw Error("bad");
console.log(JSON.stringify({out,diamondMask:m,diamondLegal:true}));
