// Autorouter pe grila, 2 straturi, cu renegocierea conflictelor (rip-up).
const fs=require('fs'),I=JSON.parse(fs.readFileSync('rutare_in.json')),G=.25,NX=Math.round(I.W/G)+1,NY=Math.round(I.H/G)+1,NN=NX*NY;
const CL=.24,VR=.35,T0=Date.now();
const wid=n=>/24V|SW$|\+5V|ESTOP_24V/.test(n)?.9:/BOB_N/.test(n)?.6:/\+3V3/.test(n)?.45:.25;
const nets={};I.pads.forEach(p=>{if(p.net&&!p.net.startsWith('unconnected'))(nets[p.net]??=[]).push(p)});
function dpad(p,x,y){let a=p.a*Math.PI/180,dx=x-p.x,dy=y-p.y,u=dx*Math.cos(a)-dy*Math.sin(a),v=dx*Math.sin(a)+dy*Math.cos(a);
 const r=p.o?Math.min(p.w,p.h)/2:0;return Math.max(0,Math.hypot(Math.max(Math.abs(u)-p.w/2+r,0),Math.max(Math.abs(v)-p.h/2+r,0))-r)}
function around(x0,y0,x1,y1,f){for(let j=Math.max(0,Math.floor(y0/G));j<=Math.min(NY-1,Math.ceil(y1/G));j++)for(let i=Math.max(0,Math.floor(x0/G));i<=Math.min(NX-1,Math.ceil(x1/G));i++)f(i,j)}
function hard(net,r){const m=[new Uint8Array(NN),new Uint8Array(NN)],e=r+.45;
 for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const x=i*G,y=j*G;if(x<e||y<e||x>I.W-e||y>I.H-e)m[0][j*NX+i]=m[1][j*NX+i]=1}
 for(const k of I.keep)around(k[0]-r,k[1]-r,k[2]+r,k[3]+r,(i,j)=>{m[0][j*NX+i]=m[1][j*NX+i]=1});
 for(const p of I.pads){if(p.net===net&&p.net)continue;const c=(p.net?CL:.27)+r,R=Math.hypot(p.w,p.h)/2+c;around(p.x-R,p.y-R,p.x+R,p.y+R,(i,j)=>{if(dpad(p,i*G,j*G)<c)for(let l=0;l<2;l++)if(p.L[l])m[l][j*NX+i]=1})}
 return m}
const routed={},hist=[new Float32Array(NN),new Float32Array(NN)];
function segd(s,x,y){const dx=s[2]-s[0],dy=s[3]-s[1],q=dx*dx+dy*dy,t=q?Math.max(0,Math.min(1,((x-s[0])*dx+(y-s[1])*dy)/q)):0;return Math.hypot(x-s[0]-t*dx,y-s[1]-t*dy)}
function soft(net,r){const m=[new Int16Array(NN),new Int16Array(NN)],names=[''];
 for(const n in routed){if(n===net)continue;names.push(n);const id=names.length-1;
  for(const s of routed[n].tr){const c=s[5]/2+CL+r;around(Math.min(s[0],s[2])-c,Math.min(s[1],s[3])-c,Math.max(s[0],s[2])+c,Math.max(s[1],s[3])+c,(i,j)=>{if(segd(s,i*G,j*G)<c)m[s[4]][j*NX+i]=id})}
  for(const v of routed[n].vi){const c=VR+CL+r;around(v[0]-c,v[1]-c,v[0]+c,v[1]+c,(i,j)=>{if(Math.hypot(i*G-v[0],j*G-v[1])<c)m[0][j*NX+i]=m[1][j*NX+i]=id})}}
 return{m,names}}
class Heap{constructor(){this.k=[];this.v=[]}push(k,v){let i=this.k.length;this.k.push(k);this.v.push(v);while(i){const p=(i-1)>>1;if(this.k[p]<=k)break;this.k[i]=this.k[p];this.v[i]=this.v[p];i=p}this.k[i]=k;this.v[i]=v}
 pop(){const r=this.v[0],k=this.k.pop(),v=this.v.pop(),n=this.k.length;if(n){let i=0;for(;;){let c=2*i+1;if(c>=n)break;if(c+1<n&&this.k[c+1]<this.k[c])c++;if(this.k[c]>=k)break;this.k[i]=this.k[c];this.v[i]=this.v[c];i=c}this.k[i]=k;this.v[i]=v}return r}get n(){return this.k.length}}
const D8=[[1,0,1],[-1,0,1],[0,1,1],[0,-1,1],[1,1,1.415],[1,-1,1.415],[-1,1,1.415],[-1,-1,1.415]];
let pen=6;
function route(net){const W=wid(net),gnd=net==='GND',w=gnd?.4:W;const H=hard(net,w/2),V=hard(net,VR),S=soft(net,w/2),SV=soft(net,VR);
 // gauri/vias departe de paduri proprii SMD: permise
 const own=nets[net],res={tr:[],vi:[]},hit=new Set();
 const cells=(p)=>{const c=[],R=Math.hypot(p.w,p.h)/2;around(p.x-R,p.y-R,p.x+R,p.y+R,(i,j)=>{if(dpad(p,i*G,j*G)<=1e-6)for(let l=0;l<2;l++)if(p.L[l])c.push(l*NN+j*NX+i)});
  const f=c.filter(z=>!H[z>=NN?1:0][z%NN]);if(f.length)return f;
  if(!c.length)for(let l=0;l<2;l++)if(p.L[l])c.push(l*NN+Math.round(p.y/G)*NX+Math.round(p.x/G));return c};
 const jobs=gnd?own.filter(p=>!p.th&&p.r!=='U3'||p.th&&0).map(p=>[p]):[own];
 for(const grp of jobs){
  let tree=new Set(cells(grp[0])),left=grp.slice(1);const viaGoal=gnd;
  while(viaGoal||left.length){
   const goal=new Map();left.forEach((p,k)=>cells(p).forEach(c=>goal.set(c,k)));
   const dist=new Float32Array(2*NN).fill(1e9),prev=new Int32Array(2*NN).fill(-1),h=new Heap();for(const c of tree){dist[c]=0;h.push(0,c)}
   let end=-1;
   while(h.n){const c=h.pop(),d=dist[c];if(prev[c]===-2)continue;const l=c>=NN?1:0,q=c-l*NN,i=q%NX,j=(q-i)/NX;
    if(viaGoal){if(!V[0][q]&&!V[1][q]&&!SV.m[0][q]&&!SV.m[1][q]&&!own.some(p=>!p.th&&dpad(p,i*G,j*G)<VR+.05)&&!res.vi.some(v=>Math.hypot(v[0]-i*G,v[1]-j*G)<.95)){end=c;break}}
    else if(goal.has(c)){end=c;break}
    if(done[c]===stamp+1)continue;done[c]=stamp+1;
    for(const[a,b,s]of D8){const x=i+a,y=j+b;if(x<0||y<0||x>=NX||y>=NY)continue;const n=y*NX+x;if(H[l][n])continue;
     const nd=d+s*(l?1.25:1)+(S.m[l][n]?pen+hist[l][n]:0);if(nd<dist[l*NN+n]){dist[l*NN+n]=nd;prev[l*NN+n]=c;h.push(nd,l*NN+n)}}
    if(!viaGoal&&!V[0][q]&&!V[1][q]){const n=(1-l)*NN+q,nd=d+9+((SV.m[0][q]||SV.m[1][q])?pen*3+hist[l][q]:0);if(nd<dist[n]){dist[n]=nd;prev[n]=c;h.push(nd,n)}}}
   stamp++;
   if(end<0)return{fail:grp.map(p=>p.r+'.'+p.n).join(' ')};
   let path=[end];while(!tree.has(path[path.length-1]))path.push(prev[path[path.length-1]]);
   const xy=c=>{const l=c>=NN?1:0,q=c-l*NN;return[(q%NX)*G,Math.floor(q/NX)*G,l,q]};
   for(const c of path){const[,,l,q]=xy(c);if(S.m[l][q]){hit.add(S.names[S.m[l][q]]);hist[l][q]+=4}}
   let s=xy(path[0]);for(let t=1;t<path.length;t++){const a=xy(path[t-1]),b=xy(path[t]);
    if(a[2]!==b[2]){if(s[0]!==a[0]||s[1]!==a[1])res.tr.push([s[0],s[1],a[0],a[1],a[2],w]);res.vi.push([a[0],a[1]]);for(const z of[0,1])if(SV.m[z][a[3]]){hit.add(SV.names[SV.m[z][a[3]]]);hist[z][a[3]]+=4}s=b;continue}
    const c=t+1<path.length?xy(path[t+1]):null;
    if(!c||c[2]!==b[2]||c[0]-b[0]!==b[0]-a[0]||c[1]-b[1]!==b[1]-a[1]){res.tr.push([s[0],s[1],b[0],b[1],b[2],w]);s=b}}
   if(viaGoal){const e=xy(end);res.vi.push([e[0],e[1]]);break}
   for(const c of path)tree.add(c);const k=goal.get(end);cells(left[k]).forEach(c=>tree.add(c));left.splice(k,1)}}
 return{res,hit}}
const done=new Uint32Array(2*NN);let stamp=1;
const len=n=>{const p=nets[n];return Math.max(...p.map(a=>a.x))-Math.min(...p.map(a=>a.x))+Math.max(...p.map(a=>a.y))-Math.min(...p.map(a=>a.y))};
let Q=Object.keys(nets).filter(n=>nets[n].length>1).sort((a,b)=>(b==='GND')-(a==='GND')||wid(b)-wid(a)||len(a)-len(b)),it=0;
while(Q.length&&Date.now()-T0<55000){const n=Q.shift();it++;const r=route(n);if(r.fail){console.log('IMPOSIBIL',n,r.fail);continue}
 for(const h of r.hit){delete routed[h];Q.push(h)}routed[n]=r.res;pen=Math.min(60,6+it*.15)}
console.log('iteratii',it,'ramase',Q,'timp',(Date.now()-T0)/1000);
const tracks=[],vias=[];for(const n in routed){routed[n].tr.forEach(t=>tracks.push([...t,n]));routed[n].vi.forEach(v=>vias.push([...v,n]))}
// vias de legatura intre planurile GND
{const V=hard('GND',VR),S=soft('GND',VR);for(let y=3;y<I.H-2;y+=4)for(let x=3;x<I.W-2;x+=4){const q=Math.round(y/G)*NX+Math.round(x/G);if(!V[0][q]&&!V[1][q]&&!S.m[0][q]&&!S.m[1][q]&&!vias.some(v=>Math.hypot(v[0]-x,v[1]-y)<1.2)&&!nets.GND.some(p=>dpad(p,x,y)<.5))vias.push([x,y,'GND'])}}
fs.writeFileSync('rutare_out.json',JSON.stringify({tracks,vias}));
