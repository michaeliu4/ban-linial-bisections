// Node.js; no dependencies. Recompute the local exceptional hosts from the Kneser representation.
// Ordered masks count both signs; balance is imposed on each constituent separately.
const V=[];for(let m=1;m<32;m++)if((m.toString(2).match(/1/g)||[]).length===2)V.push(m);
const edges=[];for(let i=0;i<10;i++)for(let j=i+1;j<10;j++)if(!(V[i]&V[j]))edges.push([i,j]);
const pop=m=>{let v=0;while(m){m&=m-1;v++}return v}, bit=(m,i)=>m>>i&1;
const legal=(x,E)=>{let used=0;for(const [i,j]of E)if(bit(x,i)===bit(x,j)){let p=(1<<i)|(1<<j);if(p&used)return false;used|=p}return true;};
const remove=(E,...D)=>E.filter(([i,j])=>!D.some(([p,q])=>(i===p&&j===q)||(i===q&&j===p)));
const perms=A=>!A.length?[[]]:A.flatMap((x,i)=>i!==A.indexOf(x)?[]:perms(A.filter((_,j)=>i!==j)).map(t=>[x,...t]));
const bases=(E,n)=>Array.from({length:1<<n},(_,i)=>i).filter(i=>pop(i)===n/2&&legal(i,E));
const sum=(E,local,k)=>{let n=0;for(const w of bases(E,10))for(const z of bases(local,k))if(legal(w|(z<<10),[...E,...local.map(([i,j])=>[i+10,j+10]),...sum.join]))n++;return n;};
const [u,v]=edges[0], w=edges.find(([i,j])=>i===u&&j!==v)[1];
const E=remove(edges,[u,v],[u,w]),square=[[0,1],[1,2],[2,3],[3,0]],sq=[];
for(const a of perms([u,u,v,w])){sum.join=a.map((x,i)=>[x,10+i]);sq.push(sum(E,square,4));}
const F=remove(edges,[u,v]);
function ext(local,k,joins){sum.join=joins;return sum(F,local,k)}
const dia=ext([...square,[0,2]],4,[[u,11],[v,13]]);
const dig=ext([[0,1],[0,1]],2,[[u,10],[v,11]]);
const nbr=x=>edges.filter(e=>e.includes(x)).map(([i,j])=>i===x?j:i),
A=nbr(u).filter(x=>x!==v),B=nbr(v).filter(x=>x!==u);
const Q=edges.filter(e=>!e.includes(u)&&!e.includes(v)),R=Array.from({length:10},(_,i)=>i).filter(x=>x!==u&&x!==v);
const tw=[];for(let j=0;j<2;j++){const row=[[A[0],B[j]],[A[1],B[1-j]]];tw.push(Array.from({length:1024},(_,i)=>i).filter(m=>!bit(m,u)&&!bit(m,v)&&pop(m)===4&&legal(m,Q)&&row.every(([a,b])=>bit(m,a)!==bit(m,b))).length)}
if(edges.length!==15||sq.length!==12||Math.min(...sq)<6||!dia||!dig||tw.some(x=>!x)||R.length!==8)throw Error('base failure');
console.log(JSON.stringify({squareWirings:sq,diamond:dia,digon:dig,crossedMixedRows:tw}));
