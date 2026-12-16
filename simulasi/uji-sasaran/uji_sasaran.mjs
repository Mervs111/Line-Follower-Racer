// Uji sasaran terukur (laporan Tabel 2.1) dan data dua rute (optimasi trip) di simulator web: logika = firmware asli,
// fisika = model (tanpa slip, kondisi baterai tetap), jadi bukti pendukung, bukan pengganti uji robot.
// Pakai: python bangun.py, lalu node uji_sasaran.mjs (hasil ke layar dan hasil.json)
import fs from 'node:fs';
await import('../simulator-web/dunia.js');
const L=globalThis.LFM, mod=await WebAssembly.compile(fs.readFileSync(new URL('./build/sim.wasm',import.meta.url)));
const T=id=>L.TRACKS.find(t=>t.id===id), out={};
const rata=a=>a.reduce((p,q)=>p+q,0)/a.length, sb=a=>{const m=rata(a);return Math.sqrt(a.reduce((p,q)=>p+(q-m)**2,0)/(a.length-1));};
const pj=r=>r.trail.reduce((s,p,i,a)=>i?s+Math.hypot(p[0]-a[i-1][0],p[1]-a[i-1][1]):0,0);
async function jalan(tr,ras,teks,m={}){const r=await L.SimRun.create(mod,tr,ras,teks,m);if(r.compileError)throw Error(JSON.stringify(r.compileError));while(!r.done)r.step(1000);return r;}
// 1 posisi diam
{const tr=T('uji'),ras=L.rasterize(tr,20),err=[];
 for(let s=1;s<=3;s++)for(let o=-20;o<=20;o+=5){const r=await L.SimRun.create(mod,tr,ras,'berhenti',{seed:s});r.x=600+o;r.y=900;let p=0;for(let k=0;k<20;k++)p=r.x_.sim_pos();err.push({s,o,mm:p*41.39/1000,e:p*41.39/1000+o});}
 out.posisi={maks:Math.max(...err.map(q=>Math.abs(q.e))),rata:rata(err.map(q=>Math.abs(q.e))),data:err};console.log('posisi maks',out.posisi.maks.toFixed(2),'rata',out.posisi.rata.toFixed(2));console.log(err.slice(0,9).map(q=>q.o+':'+q.mm.toFixed(1)).join(' '));}
// 2-3 kecepatan dan keterulangan, oval
{const tr=T('oval'),ras=L.rasterize(tr,20);
 for(const pwm of [120,150,170,200]){const t=[],v=[];for(let s=1;s<=10;s++){const r=await jalan(tr,ras,(pwm>=200?'pid 0.09 4.5\n':'pid 0.07 3.5\n')+`ikuti ${pwm} 6000\nberhenti`,{seed:s});if(r.state!=='finish'){console.log(pwm,s,r.state,r.result);continue;}t.push(r.endTimeS);v.push(pj(r)/1000/r.endTimeS);}
  console.log('oval',pwm,'n',t.length,'t',rata(t).toFixed(3),'sb',sb(t).toFixed(4),(100*sb(t)/rata(t)).toFixed(3)+'%','v',rata(v).toFixed(3));out['oval'+pwm]={t,v};}}
// 4-6 rute terpendek 10 pasang di grid 4x4
{const tr=T('grid'),ras=L.rasterize(tr,20),A=['lurus','kiri','kanan','balik','berhenti'],TR=['simpang','kiri','kanan','dua','ujung','langsung'],dx=[1,0,-1,0],dy=[0,1,0,-1];
 const P=[[0,0,0,3,3],[0,0,1,3,3],[3,0,1,0,3],[0,3,0,3,0],[3,3,2,0,0],[1,0,1,3,2],[0,1,0,3,3],[2,0,2,0,3],[3,1,1,0,2],[0,0,0,2,3]];
 let simpang=0;const E=[],rows=[];
 for(const [i,[sx,sy,h,gx,gy]] of P.entries()){
  const probe=await L.SimRun.create(mod,tr,ras,'berhenti',{});const n=probe.x_.sim_plan(4,4,sx,sy,h,gx,gy);const st=new Int32Array(probe.x_.memory.buffer,probe.x_.sim_async_buf(),2*n);
  const steps=[];for(let k=0;k<n;k++)steps.push([st[2*k],st[2*k+1]]);
  // hitungan pembanding: BFS sendiri (langkah pertama wajib searah heading)
  const q=[[sx+dx[h],sy+dy[h],1,h]],seen=new Set([q[0].slice(0,2).join()]);let best=-1;while(q.length){const [x,y,d]=q.shift();if(x===gx&&y===gy){best=d;break;}for(let k=0;k<4;k++){const u=x+dx[k],w=y+dy[k];if(u<0||w<0||u>3||w>3||(d===1&&k===(h+2)%4))continue;const key=u+','+w;if(!seen.has(key)){seen.add(key);q.push([u,w,d+1,k]);}}}
  const teks='pid 0.07 3.5\n'+steps.map(([a,b])=>`indeks ${TR[a]} ${A[b]} 120 80`).join('\n');
  const tr2={...tr,start:{x:300+300*sx+20*dx[h],y:300+300*sy+20*dy[h],a:h*Math.PI/2},objects:[]};
  const r=await jalan(tr2,ras,teks,{seed:i+1});const e=Math.hypot(r.x-300-300*gx,r.y-300-300*gy);
  const ok=r.state==='selesai'&&n===best&&e<150;if(ok)simpang+=n;E.push(e);
  rows.push({i:i+1,S:`(${sx},${sy})`,T:`(${gx},${gy})`,ruas:n,bfs:best,t:r.endTimeS,e,ok});console.log(i+1,`(${sx},${sy})h${h}->(${gx},${gy})`,'ruas',n,'bfs',best,r.state,r.endTimeS.toFixed(2),'err',e.toFixed(1),ok);}
 out.rute=rows;console.log('simpang benar',simpang,'err rata',rata(E).toFixed(1),'maks',Math.max(...E).toFixed(1));}
// maju lurus dengan encoder (uji yang bisa diulang di robot tanpa sensor garis)
{const tr=T('uji'),ras=L.rasterize(tr,20);for(const [mm,p] of [[1500,200],[1500,230]]){const r=await jalan({...tr,h:6000},ras,`maju ${mm} ${p}`,{});console.log('maju',mm,p,r.state,r.endTimeS.toFixed(2),'s',(pj(r)/1000/r.endTimeS).toFixed(3),'m/s, jarak',pj(r).toFixed(1));}}
// dua rute arena IARC untuk optimasi trip
{const tr=T('iarc'),ras=L.rasterize(tr,20);for(const i of [0,1]){const R=[];for(let s=1;s<=10;s++){const r=await jalan(tr,ras,tr.examples[i].text,{seed:s});const o=r.objectAtNose();R.push({t:r.endTimeS,d:pj(r)/1000,o:o&&o.name});}
 console.log('iarc',i,tr.examples[i].name,'t',rata(R.map(q=>q.t)).toFixed(3),'sb',sb(R.map(q=>q.t)).toFixed(3),'d',rata(R.map(q=>q.d)).toFixed(3),[...new Set(R.map(q=>q.o))]);out['iarc'+i]=R;}}
fs.writeFileSync(new URL('./hasil.json',import.meta.url),JSON.stringify(out));process.exit(0);
