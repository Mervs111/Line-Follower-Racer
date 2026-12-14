// WebPage.h — halaman kontrol robot (HTML + CSS + JS dalam satu file, tanpa internet/CDN), dikirim WebUi.cpp di
// alamat "/". Dibuat untuk layar laptop, tetap bisa di HP. Alamat JSON yang dipakai: lihat kepala WebUi.cpp.
// Ubah di sini, lalu build + upload ulang. Pratinjau tanpa robot: python firmware/tools/web_pratinjau.py.
#pragma once

#include <Arduino.h>

static const char WEB_PAGE[] PROGMEM = R"lfm(<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LFM X1</title>
<style>
:root{--bg:#eef0f3;--card:#fff;--fg:#17191c;--mut:#646d76;--line:#dde1e6;--acc:#1f6feb;--ok:#1a7f37;--warn:#b35900;
--bad:#d1242f;--bar:#1f2328;--mono:ui-monospace,SFMono-Regular,Consolas,monospace}
@media(prefers-color-scheme:dark){:root{--bg:#0e1013;--card:#171a1f;--fg:#e6e8eb;--mut:#8b939c;--line:#2a2f36;
--acc:#4c8dff;--ok:#3fb950;--warn:#e3a33b;--bad:#f85149;--bar:#e6e8eb}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;align-items:center;gap:10px 22px;padding:10px 16px;
background:var(--card);border-bottom:1px solid var(--line)}
h1{margin:0;font-size:17px;letter-spacing:.02em}
.st{display:flex;flex-direction:column;line-height:1.2}
.st b{font-size:15px;font-variant-numeric:tabular-nums}
.st>span{font-size:11px;color:var(--mut);text-transform:uppercase;letter-spacing:.05em}
.dot{width:9px;height:9px;border-radius:50%;background:var(--bad);display:inline-block;margin-right:6px}
.on .dot{background:var(--ok)}
#stop{margin-left:auto;background:var(--bad);color:#fff;border:0;border-radius:10px;padding:12px 38px;font-size:18px;
font-weight:800;letter-spacing:.08em;cursor:pointer;box-shadow:0 2px 0 rgba(0,0,0,.25)}
#stop:active{transform:translateY(1px)}
main{display:grid;grid-template-columns:repeat(12,1fr);gap:12px;padding:12px 16px;max-width:1440px;margin:0 auto}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;min-width:0}
.c4{grid-column:span 4}.c5{grid-column:span 5}.c7{grid-column:span 7}.c12{grid-column:span 12}
@media(max-width:1100px){.c4,.c5,.c7{grid-column:span 6}}
@media(max-width:760px){main{grid-template-columns:1fr;padding:12px}.c4,.c5,.c7,.c12{grid-column:auto}
#form{grid-template-columns:1fr 1fr!important}#stop{padding:10px 22px}}
h2{margin:0 0 10px;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);
display:flex;justify-content:space-between;align-items:center;gap:8px}
h2 label{text-transform:none;letter-spacing:0;font-weight:400}
button,select,input{font:inherit;color:var(--fg)}
button{padding:7px 12px;border-radius:8px;border:1px solid var(--line);background:var(--bg);cursor:pointer}
button:hover:not(:disabled){border-color:var(--mut)}
button.pri{background:var(--acc);border-color:var(--acc);color:#fff}
button:disabled{opacity:.45;cursor:not-allowed}
h2 button{padding:3px 10px;font-size:12px;text-transform:none;letter-spacing:0;font-weight:400}
select,input[type=number],input[type=text]{padding:6px 8px;border-radius:8px;border:1px solid var(--line);background:var(--bg)}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px}
.mut{color:var(--mut)}
.num{font-variant-numeric:tabular-nums}
#bars,#vals,#lbl{display:grid;grid-template-columns:repeat(12,1fr);gap:5px;text-align:center}
#bars{height:120px}
.b{position:relative;background:var(--bg);border-radius:4px;overflow:hidden}
.b i{position:absolute;left:0;right:0;bottom:0;height:0;background:var(--mut)}
.b.hit i{background:var(--bar)}
#vals{font:10.5px var(--mono);margin-top:3px}
#lbl{font-size:11px;color:var(--mut)}
#track{position:relative;height:26px;margin-top:10px;background:var(--bg);border-radius:6px}
#track:before{content:"";position:absolute;left:50%;top:4px;bottom:4px;border-left:1px dashed var(--mut)}
#mark{position:absolute;top:3px;left:50%;width:14px;height:20px;margin-left:-7px;border-radius:4px;background:var(--acc)}
#track.lost #mark{background:var(--mut);opacity:.45}
.flag{font-size:12px;padding:2px 9px;border-radius:99px;background:var(--bg);color:var(--mut)}
.flag.lit{background:var(--warn);color:#fff}
#pos{flex:1;text-align:center}
.prog{height:6px;background:var(--bg);border-radius:3px;overflow:hidden;margin-top:10px}
.prog i{display:block;height:100%;width:0;background:var(--acc)}
.kv{display:grid;grid-template-columns:auto 1fr;gap:4px 14px}
.kv>span{color:var(--mut)}
#pad{display:grid;grid-template-columns:repeat(3,64px);grid-template-rows:repeat(2,54px);gap:6px;justify-content:center}
#pad button{font-size:20px;user-select:none;touch-action:none}
#pad button.act{background:var(--acc);color:#fff;border-color:var(--acc)}
.kbd{font:11px var(--mono);border:1px solid var(--line);border-bottom-width:2px;border-radius:4px;padding:0 5px}
#form{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}
#form label{display:flex;flex-direction:column;font-size:12px;color:var(--mut);gap:3px}
#form input,#form select{width:100%}
#log{height:300px;overflow:auto;margin:0;padding:10px;border-radius:8px;background:#0d1014;color:#d5dae0;
font:12.5px/1.4 var(--mono);white-space:pre-wrap;word-break:break-word}
#cin{flex:1;min-width:220px;font-family:var(--mono)}
#ptxt{width:100%;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--fg);
font:12.5px/1.45 var(--mono);resize:vertical}
#cd{position:fixed;inset:0;display:none;align-items:center;justify-content:center;flex-direction:column;
background:rgba(0,0,0,.6);z-index:9;color:#fff;cursor:pointer}
#cd b{font-size:160px;line-height:1}
#cd.show{display:flex}
.big{font-size:22px;font-weight:700}
.warn{color:var(--warn)}.bad{color:var(--bad)}.ok{color:var(--ok)}
</style>
</head>
<body>
<header id="hdr">
<h1>LFM X1</h1>
<div class="st"><span>Koneksi</span><b><i class="dot"></i><span id="conn">menyambung…</span></b></div>
<div class="st"><span>Baterai</span><b id="bat">–</b></div>
<div class="st"><span>Mode</span><b id="mode">–</b></div>
<div class="st"><span>Kalibrasi</span><b id="calst">–</b></div>
<button id="stop" title="Spasi / Esc">STOP</button>
</header>
<main>
<section class="c7">
<h2>Sensor garis <label><input type="checkbox" id="raw"> nilai mentah</label></h2>
<div id="bars"></div><div id="vals"></div><div id="lbl"></div>
<div id="track"><div id="mark"></div></div>
<div class="row"><span class="flag" id="fl">◀ cabang kiri</span><span class="num" id="pos">–</span>
<span class="flag" id="fr">cabang kanan ▶</span></div>
<div class="row"><button id="calh">Kalibrasi (geser tangan 3 s)</button><button id="cals">Kalibrasi berayun</button>
<span class="mut" id="calinfo"></span></div>
<div class="prog" id="calp" hidden><i></i></div>
</section>
<section class="c5">
<h2>Jalankan</h2>
<div class="row" style="margin-top:0"><select id="route"></select><button class="pri" id="go">Mulai rute</button>
<button id="follow">Ikuti garis</button></div>
<div class="prog" id="runp" hidden><i></i></div>
<div id="run" class="big num" style="margin-top:12px">–</div>
<div id="res" class="mut"></div>
<p class="mut" style="margin:10px 0 0">Mulai = hitung mundur 3 s, taruh robot di garis dulu. Berhenti: STOP / Spasi.</p>
</section>
<section class="c4">
<h2>Kemudi manual</h2>
<div id="pad"><span></span><button data-k="w">▲</button><span></span>
<button data-k="a">◀</button><button data-k="s">▼</button><button data-k="d">▶</button></div>
<div class="row mut" style="justify-content:center"><span class="kbd">W</span><span class="kbd">A</span>
<span class="kbd">S</span><span class="kbd">D</span> / panah, <span class="kbd">Spasi</span> STOP</div>
<div class="row"><label for="spd2" class="mut">Kecepatan</label><input type="range" id="spd2" min="40" max="255"
value="110" style="flex:1"><b class="num" id="spd2v">110</b></div>
</section>
<section class="c4">
<h2>Encoder <button id="enc0">Reset</button></h2>
<div class="kv num"><span>Kiri</span><b id="el">–</b><span>Kanan</span><b id="er">–</b><span>Jarak</span><b id="mm">–</b>
<span>Sudut</span><b id="deg">–</b></div>
</section>
<section class="c4">
<h2>Robot &amp; Wi-Fi</h2>
<div class="kv"><span>Hotspot</span><b id="ap">–</b><span>Router</span><b id="sta">–</b><span>Tombol fisik</span>
<b id="btn">–</b><span>OLED</span><b id="oled">–</b><span>Firmware</span><b id="ver">–</b></div>
<div class="row"><button id="btnt">Tombol fisik on/off</button><button id="wfoff">Matikan Wi-Fi</button></div>
</section>
<section class="c12">
<h2>Pengaturan ikut garis</h2>
<div id="form">
<label>Kp<input type="number" id="kp" step="0.005" min="0" max="0.999"></label>
<label>Kd<input type="number" id="kd" step="0.5" min="0" max="99.9"></label>
<label>Kecepatan (PWM 0–255)<input type="number" id="spd" step="5" min="0" max="255"></label>
<label>Batas percepatan (mm/s², 0 = mati)<input type="number" id="acc" step="100" min="0" max="9990"></label>
<label>Warna garis<select id="warna"><option value="hitam">hitam</option><option value="putih">putih</option></select></label>
</div>
<div class="row"><button class="pri" id="apply">Terapkan</button><button id="save">Simpan ke robot</button>
<span class="mut" id="formmsg">Terapkan = langsung dipakai, Simpan = tetap diingat sesudah robot mati.</span></div>
</section>
<section class="c12">
<h2>Program blok <span class="mut" id="pinfo" style="text-transform:none;letter-spacing:0;font-weight:400"></span></h2>
<textarea id="ptxt" rows="7" spellcheck="false" placeholder="Tempel teks program dari simulator web (tab Teks program, tombol Salin), mis.
pid 0.07 3.5
indeks kanan kanan 120 80
indeks ujung berhenti 120 0"></textarea>
<div class="row"><button id="psave">Simpan ke robot</button><button class="pri" id="prun">Jalankan program</button>
<button id="pshow">Lihat tersimpan (di konsol)</button><span class="mut" id="pmsg">Simpan dulu, lalu Jalankan (hitung mundur 3 s).
Program yang sama bisa dicoba dulu di simulator.</span></div>
</section>
<section class="c12">
<h2>Konsol <button id="clr">Bersihkan</button></h2>
<pre id="log"></pre>
<div class="row"><input type="text" id="cin" autocomplete="off" spellcheck="false"
placeholder="perintah, mis. help, maju 300, putar 90, belok kiri, rute 1 (↑ = perintah sebelumnya)">
<button class="pri" id="send">Kirim</button><button data-c="help">help</button><button data-c="info">info</button>
<button data-c="calshow">calshow</button><button data-c="wifi">wifi</button></div>
</section>
</main>
<div id="cd"><b id="cdn">3</b><p>Klik / Spasi = batal</p></div>
<script>
const $=id=>document.getElementById(id),N=12;
const MODES={idle:'DIAM',follow:'IKUT GARIS',route:'RUTE',calib:'KALIBRASI',motor:'MOTOR',busy:'BERGERAK'};
let st={},logN=-1,online=false,raw=false,dirty=false,routeSet=false,keys={},cdT=null,driving=false,dBusy=false;
for(let i=0;i<N;i++){$('bars').insertAdjacentHTML('beforeend','<div class="b"><i></i></div>');
$('vals').insertAdjacentHTML('beforeend','<span>–</span>');$('lbl').insertAdjacentHTML('beforeend','<span>S'+(i+1)+'</span>')}
const bars=[...$('bars').children],vals=[...$('vals').children];
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function get(p,t=1500){const c=new AbortController(),h=setTimeout(()=>c.abort(),t);
try{const r=await fetch(p,{signal:c.signal,cache:'no-store'});return await r.json()}finally{clearTimeout(h)}}
function logAdd(s){const L=$('log'),end=L.scrollTop+L.clientHeight>=L.scrollHeight-24;L.textContent+=s;
if(L.textContent.length>80000)L.textContent=L.textContent.slice(-50000);if(end)L.scrollTop=L.scrollHeight}
async function cmd(q){for(let k=0;k<30;k++){try{const j=await get('/c?q='+encodeURIComponent(q));if(j.ok)return true;
if(j.err!=='sibuk'){logAdd('! '+j.err+'\n');return false}}catch(e){}await sleep(120)}
logAdd('! robot tidak menjawab\n');return false}
async function stop(){cdCancel();keys={};padShow();for(let k=0;k<3;k++){try{await get('/x',800);return}catch(e){}}}
function setOnline(o){if(o===online)return;online=o;$('hdr').classList.toggle('on',o);
$('conn').textContent=o?'tersambung':'terputus'}
async function loadInfo(){try{const i=await get('/i');$('ver').textContent=i.v+' ('+i.host+')';
$('route').innerHTML=i.routes.map((n,k)=>'<option value="'+k+'">'+(k+1)+'. '+esc(n)+'</option>').join('');routeSet=false}
catch(e){setTimeout(loadInfo,1000)}}
function render(j){
const bat=$('bat');bat.textContent=j.bat?(j.bat/1000).toFixed(2)+' V'+(j.low?' LEMAH':''):'USB / tanpa baterai';
bat.className=j.bat?(j.low?'bad':''):'warn';
$('mode').textContent=MODES[j.m]||j.m;
$('calst').textContent=j.cal?'sudah':'BELUM';$('calst').className=j.cal?'ok':'bad';
const useRaw=raw&&j.r,v=useRaw?j.r:j.s,mx=useRaw?4095:1000;
for(let i=0;i<N;i++){bars[i].firstChild.style.height=Math.min(100,100*v[i]/mx)+'%';
bars[i].classList.toggle('hit',j.s[i]>=500);vals[i].textContent=v[i]}
$('mark').style.left=(50+j.pos/20)+'%';$('track').classList.toggle('lost',!j.line);
$('pos').textContent=j.m==='calib'?'kalibrasi…':j.line?'posisi '+j.pos:'garis tidak terlihat';
$('fl').classList.toggle('lit',!!j.bl);$('fr').classList.toggle('lit',!!j.br);
const cal=j.m==='calib';$('calp').hidden=!cal;if(cal)$('calp').firstChild.style.width=Math.min(100,100*j.ct/j.cd)+'%';
$('calinfo').textContent=cal?'mengkalibrasi…':(j.cal?'':'belum dikalibrasi: nilai 0–1000 belum berarti');
const run=$('run'),rp=$('runp');rp.hidden=j.m!=='route';
if(j.m==='route'){run.textContent='Indeks '+j.ri+'/'+j.rn+' · '+(j.rms/1000).toFixed(1)+' s';
rp.firstChild.style.width=(100*(j.ri-1)/Math.max(1,j.rn))+'%'}
else run.textContent=j.m==='follow'?'Ikut garis…':j.m==='busy'?'Gerak terukur…':j.m==='motor'?'Motor jalan':'Siap';
$('res').textContent=j.res?'Terakhir: '+j.res.msg+', '+(j.res.t/1000).toFixed(2)+' s, indeks '+j.res.i+'/'+j.res.n:'';
const moving=j.m!=='idle'&&j.m!=='motor';['go','follow','calh','cals'].forEach(id=>$(id).disabled=moving);
if(!routeSet&&$('route').options.length){$('route').value=j.rt;routeSet=true}
$('el').textContent=j.el;$('er').textContent=j.er;$('mm').textContent=j.mm.toFixed(1)+' mm';
$('deg').textContent=j.deg.toFixed(1)+'°';
const w=j.wf;$('ap').textContent=w.ap+' · '+w.apip+' · '+w.apn+' perangkat';
$('sta').textContent=w.ssid?w.ssid+': '+w.st+(w.ip!=='-'?' · '+w.ip+' · '+w.rssi+' dBm':''):'tidak dipakai';
$('btn').textContent=(j.btn?'nyala':'mati')+(j.bmv!==undefined?' (GPIO34 '+j.bmv+' mV)':'');
$('oled').textContent=j.oled?'terpasang':'tidak ada';
const fa=document.activeElement;
if(!dirty&&!(fa&&fa.closest&&fa.closest('#form'))){$('kp').value=j.kp.toFixed(3);$('kd').value=j.kd.toFixed(1);
$('spd').value=j.spd;$('acc').value=j.acc;$('warna').value=j.blk?'hitam':'putih'}}
async function poll(){let d=250;try{const j=await get('/s?n='+logN+(raw?'&raw=1':''));setOnline(true);
if(st.up!==undefined&&j.up<st.up){logAdd('\n--- robot menyala ulang ---\n');logN=-1}
else{if(j.rst)logAdd('\n--- robot menyala ulang ---\n');if(j.lg)logAdd(j.lg);logN=j.ln}
st=j;render(j);if(j.more)d=20;else if(j.m==='route'||j.m==='follow'||j.m==='busy')d=400}
catch(e){setOnline(false);d=800}setTimeout(poll,d)}
function cdCancel(){if(cdT){clearInterval(cdT);cdT=null}$('cd').classList.remove('show')}
function countdown(q){if(cdT)return;let n=3;$('cdn').textContent=n;$('cd').classList.add('show');cmd('beep 60');
cdT=setInterval(()=>{n--;if(n>0){$('cdn').textContent=n;cmd('beep 60')}else{cdCancel();cmd(q)}},1000)}
$('cd').onclick=stop;$('stop').onclick=stop;
$('go').onclick=()=>countdown('rute '+(+$('route').value+1));$('follow').onclick=()=>countdown('jalan');
$('calh').onclick=()=>cmd('cal 3000');$('cals').onclick=()=>cmd('cal 3000 putar');
$('raw').onchange=e=>raw=e.target.checked;$('enc0').onclick=()=>cmd('enc 0');
$('btnt').onclick=()=>cmd('tombol '+(st.btn?'off':'on'));
$('wfoff').onclick=()=>{if(confirm('Matikan Wi-Fi robot? Halaman ini akan terputus.\nNyalakan lagi lewat kabel USB: perintah serial "wifi on".'))cmd('wifi off')};
['kp','kd','spd','acc','warna'].forEach(k=>$(k).addEventListener('input',()=>dirty=true));
async function apply(){const q=['kp '+$('kp').value,'kd '+$('kd').value,'spd '+$('spd').value,'acc '+$('acc').value,
'warna '+$('warna').value].join('\n');if(await cmd(q)){dirty=false;$('formmsg').textContent='Diterapkan (belum disimpan).';return true}}
$('apply').onclick=apply;
$('save').onclick=async()=>{if(dirty&&!await apply())return;if(await cmd('simpan'))$('formmsg').textContent='Disimpan ke robot.'};
const hist=[];let hi=0;
function sendC(){const q=$('cin').value.trim();if(!q)return;if(hist[hist.length-1]!==q)hist.push(q);hi=hist.length;
$('cin').value='';cmd(q)}
$('send').onclick=sendC;
$('cin').addEventListener('keydown',e=>{if(e.key==='Enter')sendC();else if(e.key==='ArrowUp'&&hi>0){$('cin').value=hist[--hi];
e.preventDefault()}else if(e.key==='ArrowDown'){hi=Math.min(hist.length,hi+1);$('cin').value=hist[hi]||''}});
document.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>cmd(b.dataset.c));
$('clr').onclick=()=>$('log').textContent='';
$('spd2').oninput=e=>$('spd2v').textContent=e.target.value;
const KM={w:'w',arrowup:'w',s:'s',arrowdown:'s',a:'a',arrowleft:'a',d:'d',arrowright:'d'};
const typing=t=>t&&((t.tagName==='INPUT'&&t.type!=='range'&&t.type!=='checkbox')||t.tagName==='SELECT'||
t.tagName==='TEXTAREA');
function padShow(){document.querySelectorAll('#pad button').forEach(b=>b.classList.toggle('act',!!keys[b.dataset.k]))}
addEventListener('keydown',e=>{if(e.key==='Escape'){stop();return}if(typing(e.target))return;
if(e.key===' '){e.preventDefault();stop();return}const k=KM[e.key.toLowerCase()];
if(k&&!e.ctrlKey&&!e.metaKey&&!e.altKey){e.preventDefault();keys[k]=1;padShow()}});
addEventListener('keyup',e=>{const k=KM[e.key.toLowerCase()];if(k){delete keys[k];padShow()}});
addEventListener('blur',()=>{keys={};padShow()});
document.querySelectorAll('#pad button').forEach(b=>{const k=b.dataset.k;
b.addEventListener('pointerdown',e=>{b.setPointerCapture(e.pointerId);keys[k]=1;padShow()});
['pointerup','pointercancel','lostpointercapture'].forEach(ev=>b.addEventListener(ev,()=>{delete keys[k];padShow()}))});
setInterval(async()=>{const f=(keys.w?1:0)-(keys.s?1:0),t=(keys.d?1:0)-(keys.a?1:0),v=+$('spd2').value;let l=0,r=0;
if(f){l=r=v*f;if(t>0)r=Math.round(r*.35);if(t<0)l=Math.round(l*.35)}else if(t){l=Math.round(v*.6*t);r=-l}
if((!l&&!r&&!driving)||dBusy)return;driving=!!(l||r);dBusy=true;try{await get('/d?l='+l+'&r='+r,500)}catch(e){}
dBusy=false},100);
let progWait=null;
async function progSave(){const t=$('ptxt').value.replace(/\r/g,'');if(!t.trim()){$('pmsg').textContent='Program kosong.';return false}
if(t.length>2000){$('pmsg').textContent='Terlalu panjang untuk robot (maks 2000 huruf).';return false}
$('pmsg').textContent='Mengirim…';if(!await cmd('prog baru'))return false;
let ch=[];const flush=async()=>{if(ch.length&&!await cmd(ch.join('\n')))return false;ch=[];return true};
for(const l of t.split('\n')){const c='prog + '+l.replace(/#.*/,'').trim().slice(0,90);
if(ch.join('\n').length+c.length>200&&!await flush())return false;ch.push(c)}
if(!await flush()||!await cmd('prog simpan'))return false;
progWait=Date.now();$('pmsg').textContent='Terkirim, menunggu robot…';return true}
$('psave').onclick=progSave;
$('prun').onclick=()=>countdown('prog jalan');
$('pshow').onclick=()=>cmd('prog');
const progLog=s=>{if(!progWait)return;const m=s.match(/program (disimpan[^\n]*|salah[^\n]*|terlalu panjang[^\n]*)/);
if(m){$('pmsg').textContent='Robot: '+m[0];progWait=null}};
const logAdd0=logAdd;logAdd=s=>{logAdd0(s);progLog(s)};
loadInfo();poll();
</script>
</body>
</html>
)lfm";
