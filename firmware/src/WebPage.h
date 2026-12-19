// WebPage.h — halaman kontrol robot (HTML + CSS + JS dalam satu file, tanpa internet/CDN), dikirim WebUi.cpp di
// alamat "/". Bentuknya mengikuti menu OLED (14/12, permintaan user): menu di kiri dengan urutan yang sama (Mulai,
// Pilih rute, Kalibrasi, Lihat sensor, Atur PID, Warna garis, Tes motor, Info robot, Wi-Fi) + Program blok dan
// Konsol, satu halaman per menu. Dibuat untuk layar laptop, tetap bisa di HP (menu jadi deretan di atas).
// Alamat JSON yang dipakai: lihat kepala WebUi.cpp. Ubah di sini, lalu build + upload ulang.
// Pratinjau tanpa robot: python firmware/tools/web_pratinjau.py.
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
--bad:#d1242f;--bar:#1f2328;--sel:#e7efff;--mono:ui-monospace,SFMono-Regular,Consolas,monospace}
@media(prefers-color-scheme:dark){:root{--bg:#0e1013;--card:#171a1f;--fg:#e6e8eb;--mut:#8b939c;--line:#2a2f36;
--acc:#4c8dff;--ok:#3fb950;--warn:#e3a33b;--bad:#f85149;--bar:#e6e8eb;--sel:#1b2a44}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;align-items:center;gap:10px 22px;padding:10px 16px;
background:var(--card);border-bottom:1px solid var(--line)}
h1{margin:0;font-size:18px;letter-spacing:.02em}
.st{display:flex;flex-direction:column;line-height:1.2}
.st b{font-size:15px;font-variant-numeric:tabular-nums}
.st>span{font-size:11px;color:var(--mut);text-transform:uppercase;letter-spacing:.05em}
.dot{width:9px;height:9px;border-radius:50%;background:var(--bad);display:inline-block;margin-right:6px}
.on .dot{background:var(--ok)}
#stop{margin-left:auto;background:var(--bad);color:#fff;border:0;border-radius:10px;padding:12px 38px;font-size:18px;
font-weight:800;letter-spacing:.08em;cursor:pointer;box-shadow:0 2px 0 rgba(0,0,0,.25)}
#stop:active{transform:translateY(1px)}
#wrap{display:grid;grid-template-columns:230px minmax(0,1fr);gap:14px;padding:14px 16px;max-width:1300px;margin:0 auto}
nav{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:8px;align-self:start;position:sticky;
top:76px}
nav a{display:flex;gap:10px;align-items:center;padding:9px 12px;border-radius:8px;color:var(--fg);text-decoration:none}
nav a:hover{background:var(--bg)}
nav a.cur{background:var(--sel);color:var(--acc);font-weight:600}
nav a em{font-style:normal;font-size:12px;color:var(--mut);width:16px;text-align:right}
nav hr{border:0;border-top:1px solid var(--line);margin:6px 4px}
main{min-width:0}
.page{display:none;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.page.cur{display:block}
h2{margin:0 0 4px;font-size:20px}
.lead{margin:0 0 14px;color:var(--mut)}
h3{margin:18px 0 8px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut)}
#msg{margin-top:10px;padding:9px 12px;border-radius:10px;background:var(--card);border:1px solid var(--line);
font:13px var(--mono);color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer}
#msg b{color:var(--fg);font-family:system-ui,sans-serif}
@media(max-width:820px){#wrap{grid-template-columns:1fr;padding:10px}
nav{position:static;display:flex;overflow-x:auto;gap:4px;padding:6px}nav a{white-space:nowrap;padding:7px 10px}
nav a em,nav hr{display:none}#stop{padding:10px 22px}.page{padding:14px}}
button,select,input{font:inherit;color:var(--fg)}
button{padding:8px 14px;border-radius:8px;border:1px solid var(--line);background:var(--bg);cursor:pointer}
button:hover:not(:disabled){border-color:var(--mut)}
button.pri{background:var(--acc);border-color:var(--acc);color:#fff}
button.big{padding:14px 22px;font-size:17px;font-weight:600}
button:disabled{opacity:.45;cursor:not-allowed}
select,input[type=number],input[type=text]{padding:7px 9px;border-radius:8px;border:1px solid var(--line);
background:var(--bg)}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:12px}
.mut{color:var(--mut)}.num{font-variant-numeric:tabular-nums}
.warn{color:var(--warn)}.bad{color:var(--bad)}.ok{color:var(--ok)}
.note{padding:10px 12px;border-radius:10px;background:var(--bg);margin-top:12px}
.note.bad{background:rgba(209,36,47,.1);color:var(--bad)}
.bars{display:grid;grid-template-columns:repeat(12,1fr);gap:5px;text-align:center}
.bars .b{position:relative;background:var(--bg);border-radius:4px;overflow:hidden}
.bars .b i{position:absolute;left:0;right:0;bottom:0;height:0;background:var(--mut)}
.bars .b.hit i{background:var(--bar)}
.big .b{height:150px}.mini .b{height:46px}
.vals{font:11px var(--mono);margin-top:3px}.lbl{font-size:11px;color:var(--mut)}
.track{position:relative;height:26px;margin-top:10px;background:var(--bg);border-radius:6px}
.track:before{content:"";position:absolute;left:50%;top:4px;bottom:4px;border-left:1px dashed var(--mut)}
.track i{position:absolute;top:3px;left:50%;width:14px;height:20px;margin-left:-7px;border-radius:4px;background:var(--acc)}
.track.lost i{background:var(--mut);opacity:.45}
.flag{font-size:12px;padding:2px 9px;border-radius:99px;background:var(--bg);color:var(--mut)}
.flag.lit{background:var(--warn);color:#fff}
.pos{flex:1;text-align:center}
.prog{height:8px;background:var(--bg);border-radius:4px;overflow:hidden;margin-top:12px}
.prog i{display:block;height:100%;width:0;background:var(--acc)}
.kv{display:grid;grid-template-columns:auto 1fr;gap:6px 18px}
.kv>span{color:var(--mut)}
.list{display:flex;flex-direction:column;gap:6px}
.list button{display:flex;justify-content:space-between;text-align:left;padding:11px 14px}
.list button.cur{background:var(--sel);border-color:var(--acc);color:var(--acc);font-weight:600}
.choice{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.choice button{padding:20px 14px;font-size:16px;display:flex;flex-direction:column;gap:10px;align-items:center}
.choice button.cur{border:2px solid var(--acc);background:var(--sel)}
.sw{width:120px;height:44px;border-radius:6px;display:flex;align-items:center;justify-content:center}
.sw i{display:block;width:100%;height:12px}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
@media(max-width:820px){.grid4{grid-template-columns:1fr 1fr}.choice{grid-template-columns:1fr}}
#calg{display:grid;grid-template-columns:repeat(12,1fr);gap:5px;height:150px}
#calg .c{position:relative;background:var(--bg);border-radius:4px}
#calg .c i{position:absolute;left:3px;right:3px;background:var(--acc);opacity:.35;border-radius:3px}
#calg .c.lemah i{background:var(--warn);opacity:.5}#calg .c.gagal i{background:var(--bad);opacity:.6}
#calg .c u{position:absolute;left:0;right:0;height:3px;background:var(--fg)}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
td,th{padding:5px 6px;border-bottom:1px solid var(--line);text-align:center;font-size:13px}
th{color:var(--mut);font-weight:500}td:first-child,th:first-child{text-align:left}
#pad{display:grid;grid-template-columns:repeat(3,64px);grid-template-rows:repeat(2,54px);gap:6px}
#pad button{font-size:20px;user-select:none;touch-action:none}
#pad button.act{background:var(--acc);color:#fff;border-color:var(--acc)}
.kbd{font:11px var(--mono);border:1px solid var(--line);border-bottom-width:2px;border-radius:4px;padding:0 5px}
.form{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;max-width:640px}
.form label{display:flex;flex-direction:column;gap:4px;font-weight:600}
.form small{font-weight:400;color:var(--mut)}
@media(max-width:820px){.form{grid-template-columns:1fr}}
#sb .b{overflow:visible}
#sb .b u{position:absolute;left:-3px;right:-2px;border-top:2px dashed var(--warn);bottom:50%}
#ckout{white-space:pre-wrap;font:12.5px/1.5 var(--mono);margin:10px 0 0;overflow-x:auto}
#ett td{text-align:left;font-size:14px}#ett{max-width:640px}#ett td:first-child{color:var(--mut);width:9em}
#log{height:380px;overflow:auto;margin:0;padding:10px;border-radius:8px;background:#0d1014;color:#d5dae0;
font:12.5px/1.4 var(--mono);white-space:pre-wrap;word-break:break-word}
#cin{flex:1;min-width:220px;font-family:var(--mono)}
#ptxt{width:100%;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--fg);
font:12.5px/1.45 var(--mono);resize:vertical}
#cd{position:fixed;inset:0;display:none;align-items:center;justify-content:center;flex-direction:column;
background:rgba(0,0,0,.6);z-index:9;color:#fff;cursor:pointer}
#cd b{font-size:160px;line-height:1}
#cd.show{display:flex}
.runbig{font-size:24px;font-weight:700;margin-top:14px}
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
<div id="wrap">
<nav id="nav">
<a href="#mulai"><em>1</em>Mulai</a><a href="#rute"><em>2</em>Pilih rute</a><a href="#kalibrasi"><em>3</em>Kalibrasi</a>
<a href="#sensor"><em>4</em>Lihat sensor</a><a href="#pid"><em>5</em>Atur PID</a><a href="#warna"><em>6</em>Warna garis</a>
<a href="#motor"><em>7</em>Tes motor</a><a href="#info"><em>8</em>Info robot</a><a href="#wifi"><em>9</em>Wi-Fi</a><hr>
<a href="#program"><em>+</em>Program blok</a><a href="#konsol"><em>+</em>Konsol</a>
</nav>
<main>

<section class="page" id="p-mulai">
<h2>Mulai</h2>
<p class="lead">Taruh robot lurus di atas garis (bukan di simpang), tekan Mulai, lalu lepas. Sesudah hitung mundur 3 detik robot
menyesuaikan sensornya sendiri, baru jalan. Berhenti: STOP / Spasi.</p>
<div class="kv"><span>Rute terpilih</span><b id="rsel">–</b></div>
<div id="needcal" class="note bad" hidden>Sensor belum dikalibrasi. Buka menu <a href="#kalibrasi">3. Kalibrasi</a> dulu.</div>
<div class="row"><button class="pri big" id="go">Mulai rute</button><button class="big" id="follow">Ikuti garis saja</button></div>
<div class="prog" id="runp" hidden><i></i></div>
<div id="run" class="runbig num">–</div>
<div id="res" class="mut"></div>
<div id="adt" class="mut"></div>
<h3>Sensor sekarang</h3>
<div class="bars mini" id="mb"></div>
<div class="row" style="margin-top:6px"><span class="mut" id="mpos">–</span></div>
</section>

<section class="page" id="p-rute">
<h2>Pilih rute</h2>
<p class="lead">Rute yang dipilih dijalankan tombol Mulai dan langsung disimpan di robot. Isi rute ada di
firmware/src/Routes.cpp; rute buatan sendiri lewat menu Program blok.</p>
<div class="list" id="rlist"></div>
</section>

<section class="page" id="p-kalibrasi">
<h2>Kalibrasi</h2>
<p class="lead">Robot belajar nilai putih (lantai) dan hitam (garis) tiap sensor. Cukup sekali, hasilnya disimpan.
Perubahan lampu dan lantai disesuaikan sendiri tiap kali mulai. Ulangi hanya sesudah sensor atau kabelnya dibetulkan.</p>
<h3>Cara cepat: di putih saja</h3>
<p class="lead">Taruh robot diam dengan <b>semua 12 sensor di atas putih</b>, lalu tekan tombol (2 detik). Sensor yang angkanya
loncat-loncat atau terlalu gelap otomatis tidak dipakai. Nilai hitam tidak diukur, jadi dipakai angka di bawah; kalau garis
tidak terbaca, isi dengan angka mentah hitam terkecil dari menu Lihat sensor.</p>
<div class="row"><button class="pri big" id="calw">Kalibrasi putih</button>
<label class="mut">Angka hitam <input type="number" id="calb" min="600" max="4095" step="50" value="3200" style="width:6em"></label></div>
<div class="row"><span class="mut">Sebagian saja:</span><button id="calw1">Putih S1–S6</button><button id="calw2">Putih S7–S12</button></div>
<h3>Cara lengkap: putih dan hitam</h3>
<ol class="mut" style="margin:0;padding-left:20px">
<li>Taruh robot di lantai dengan garis melintang di bawah sensor.</li>
<li>Pilih lama kalibrasi, tekan <b>Geser tangan</b>, lalu selama waktu itu geser robot ke kiri-kanan sampai <b>semua 12 sensor</b> melewati
garis hitam dan lantai putih.</li>
<li>Lihat hasil di bawah: tiap sensor harus "OK".</li></ol>
<div class="row"><label class="mut">Lama <select id="cald"><option value="3000">3 detik</option><option value="5000">5 detik</option><option value="10000" selected>10 detik</option><option value="15000">15 detik</option><option value="20000">20 detik</option><option value="30000">30 detik</option></select></label></div>
<div class="row"><button class="big" id="calh">Geser tangan</button><button class="big" id="cals">Robot berayun sendiri</button></div>
<h3>Dibagi dua: S1–S6, lalu S7–S12</h3>
<p class="lead">Sama seperti Geser tangan, tapi garis cukup melewati 6 sensor itu. Hasil 6 sensor lainnya <b>tidak berubah</b>,
jadi kalau satu bagian gagal, ulangi bagian itu saja. Lampu / cahaya harus sama dengan waktu robot jalan.</p>
<div class="row"><button class="big" id="calA">Kalibrasi S1–S6</button><button class="big" id="calB">Kalibrasi S7–S12</button></div>
<div class="prog" id="calp" hidden><i></i></div>
<div id="calmsg" class="note">–</div>
<h3>Hasil per sensor (angka mentah 0–4095, putih kecil, hitam besar)</h3>
<div id="calg"></div><div class="bars lbl" id="calgl"></div>
<p class="mut" style="font-size:12px;margin:6px 0 0">Pita = rentang putih→hitam yang tersimpan, garis = bacaan sekarang.
Biru OK, oranye lemah (beda &lt; 1000), merah gagal atau belum dikalibrasi (beda &lt; 100).</p>
<div style="overflow-x:auto;margin-top:10px"><table><thead><tr><th></th><th>S1</th><th>S2</th><th>S3</th><th>S4</th><th>S5</th><th>S6</th>
<th>S7</th><th>S8</th><th>S9</th><th>S10</th><th>S11</th><th>S12</th></tr></thead><tbody id="calt"></tbody></table></div>
</section>

<section class="page" id="p-sensor">
<h2>Lihat sensor</h2>
<p class="lead">Sesudah kalibrasi: bar penuh = sensor melihat garis. Centang nilai mentah untuk melihat angka 0–4095.</p>
<label class="mut"><input type="checkbox" id="raw"> nilai mentah (0–4095)</label>
<div class="bars big" id="sb" style="margin-top:8px"></div><div class="bars vals" id="sv"></div><div class="bars lbl" id="sl"></div>
<div class="track" id="trk"><i></i></div>
<div class="row"><span class="flag" id="fl">◀ cabang kiri</span><span class="num pos" id="pos">–</span>
<span class="flag" id="fr">cabang kanan ▶</span></div>
<div class="mut" id="lvs"></div>
<h3>Cek arah sensor</h3>
<p class="lead">Lihat dari belakang robot, taruh garis di bawah sisi <b>kiri</b> sensor: bar kiri harus penuh dan
tertulis "garis di kiri". Kalau malah kanan, urutan sensor terbalik dan robot akan membelok menjauhi garis: tekan
tombol ini sekali (diingat), lalu cek lagi.</p>
<button id="srev">Balik urutan sensor</button>
<h3>Ambang dan derau</h3>
<p class="lead">Garis putus-putus = ambang: bar yang melewatinya dianggap melihat garis. Derau: bar sampai angka ini diabaikan.
Sensor terlalu peka (bar kecil di putih ikut dihitung) = naikkan derau dulu, baru ambang. Skala 0–1000, langsung disimpan.</p>
<div class="row"><label class="mut">Ambang <input type="number" id="amb" min="100" max="900" step="25" style="width:6em"></label>
<label class="mut">Derau <input type="number" id="der" min="0" max="850" step="25" style="width:6em"></label>
<button id="ambs">Simpan</button><button id="amb0">Bawaan (500 / 150)</button></div>
<h3>Cek sensor</h3>
<p class="lead">Taruh garis searah robot, tekan tombol, lalu selama 8 detik geser robot kiri-kanan sampai S1–S12 semua melewati garis.
Hasilnya: beda putih–hitam tiap sensor, dan sensor "kembar" (tanda jalur mux / ground bermasalah lagi).</p>
<button id="ck">Cek sensor (8 detik)</button><pre id="ckout"></pre>
<h3>Rekam bacaan</h3>
<p class="lead">Simpan nilai mentah S1–S12 + posisi ±30 kali per detik ke file CSV (buka di Excel). Geser robot selama merekam.</p>
<div class="row"><label class="mut">Lama <select id="recd"><option value="5">5 detik</option><option value="10" selected>10 detik</option><option value="30">30 detik</option><option value="60">60 detik</option></select></label>
<button id="rec">Rekam</button><span class="mut" id="recs"></span></div>
<h3>Uji kanal mux (− / +)</h3>
<p class="lead">Robot menahan satu kanal mux, jadi tegangan pin select bisa diukur multimeter (pin IC mux: S0 = 10,
S1 = 11, S2 = 14, S3 = 13, GND = 12; HIGH ±3,3 V, LOW 0 V). S1 = kanal 2 … S12 = kanal 13. Sensor S7–S12 butuh S3 = HIGH.
Coba juga tutup sensornya dengan jari: angka harus berubah.</p>
<div class="row"><button id="mxm">−</button><span class="num" id="mxc" style="min-width:4ch;text-align:center">–</span><button id="mxp">+</button>
<button id="mxoff">Selesai</button></div>
<div class="row mut" id="mxi">belum aktif</div>
</section>

<section class="page" id="p-pid">
<h2>Atur PID</h2>
<p class="lead">Terapkan = langsung dipakai. Simpan = tetap diingat sesudah robot dimatikan.</p>
<div class="form">
<label>Kp<input type="number" id="kp" step="0.005" min="0" max="0.999"><small>Besar = cepat membelok ke garis,
terlalu besar = berayun.</small></label>
<label>Kd<input type="number" id="kd" step="0.5" min="0" max="99.9"><small>Meredam ayunan. Naikkan kalau robot
zig-zag.</small></label>
<label>Kecepatan (PWM 0–255)<input type="number" id="spd" step="5" min="0" max="255"><small>Kecepatan dasar
ikut garis.</small></label>
<label>Batas percepatan (mm/s²)<input type="number" id="acc" step="100" min="0" max="9990"><small>Supaya hidung
tidak terangkat saat start. 0 = mati.</small></label>
<label>Pelan di cabang (PWM)<input type="number" id="rem" step="5" min="0" max="255"><small>Robot mengerem lalu
sepelan ini di cabang dan sebelum belok. 0 = mati. Langsung disimpan.</small></label>
<label>Saringan D (ms)<input type="number" id="saring" step="5" min="0" max="100"><small>Robot kaget-kaget di garis lurus =
naikkan. Berayun pelan = turunkan. 0 = mati. Langsung disimpan.</small></label>
<label>Zona mati (posisi)<input type="number" id="zona" step="5" min="0" max="200"><small>Getaran sekecil ini di tengah garis
diabaikan. 0 = mati. Langsung disimpan.</small></label>
</div>
<div class="row"><button class="pri" id="apply">Terapkan</button><button id="save">Simpan ke robot</button>
<span class="mut" id="formmsg"></span></div>
</section>

<section class="page" id="p-warna">
<h2>Warna garis</h2>
<p class="lead">Pilih jenis lintasan. Langsung dipakai dan disimpan. Arena IARC: garis hitam di lantai putih.</p>
<div class="choice"><button id="wh"><span class="sw" style="background:#fff;border:1px solid #ccc"><i style="background:#111"></i></span>Garis HITAM di lantai putih</button>
<button id="wp"><span class="sw" style="background:#111"><i style="background:#fff"></i></span>Garis PUTIH di lantai hitam</button></div>
</section>

<section class="page" id="p-motor">
<h2>Tes motor</h2>
<p class="lead">Angkat roda dulu. Tiap tes jalan 1,5 detik (PWM 120), STOP menghentikan.</p>
<div class="grid4"><button data-m="120 120">▲ Maju</button><button data-m="-120 -120">▼ Mundur</button>
<button data-m="-120 120">⟲ Putar kiri</button><button data-m="120 -120">⟳ Putar kanan</button></div>
<h3>Per roda (cek arah)</h3>
<div class="grid4"><button data-m="120 0">Kiri maju</button><button data-m="-120 0">Kiri mundur</button>
<button data-m="0 120">Kanan maju</button><button data-m="0 -120">Kanan mundur</button></div>
<h3>Encoder <button id="enc0" style="margin-left:8px;padding:3px 10px;font-size:12px">Reset</button></h3>
<div class="kv num"><span>Kiri</span><b id="el">–</b><span>Kanan</span><b id="er">–</b><span>Jarak</span><b id="mm">–</b>
<span>Sudut</span><b id="deg">–</b></div>
<p class="mut" style="font-size:13px">Saat roda maju, angka kiri dan kanan harus naik.</p>
<h3>Uji encoder</h3>
<p class="lead">Angkat robot, tekan Mulai, putar roda pelan dengan tangan satu per satu. Ganti A dan ganti B harus naik bersama.</p>
<div class="row" style="margin-top:0"><button class="pri" id="et1">Mulai</button><button id="et0">Berhenti</button><button id="etr">Reset</button>
<span class="mut" id="ets"></span></div>
<table id="ett" style="margin-top:10px"><thead><tr><th></th><th style="text-align:left">Roda kiri</th><th style="text-align:left">Roda kanan</th></tr></thead>
<tbody></tbody></table>
<h3>Kalibrasi motor</h3>
<p class="lead">Kerjakan berurutan, <b>sesudah uji encoder kedua roda baik</b>. Langsung disimpan di robot.</p>
<ol class="mut" style="margin:0;padding-left:20px">
<li><b>CPR</b>: di Uji encoder tekan Reset, putar satu roda tepat 10 kali. CPR = hitungan / 10.</li>
<li><b>Diameter</b>: tekan Maju 500 mm di lantai, ukur jarak sebenarnya. Diameter baru = diameter lama × jarak sebenarnya / 500.</li>
<li><b>Jarak ban</b>: tekan Putar 360°, ukur sudut sebenarnya. Jarak ban baru = jarak ban lama × 360 / sudut sebenarnya.</li>
<li><b>Trim</b>: tekan Lurus 2 detik. Belok ke kiri = isi angka +, belok ke kanan = isi angka −, mulai dari 3.</li></ol>
<div class="form" style="margin-top:14px">
<label>CPR (hitungan per putaran)<input type="number" id="mcC" min="100" max="5000" step="1"></label>
<label>Diameter ban (mm)<input type="number" id="mcD" min="20" max="80" step="0.01"></label>
<label>Jarak tengah ban (mm)<input type="number" id="mcT" min="50" max="200" step="0.01"></label>
<label>Trim (%)<input type="number" id="mcM" min="-30" max="30" step="0.5"></label>
<label>Jarak sebenarnya dari Maju 500 (mm)<input type="number" id="mxD" min="100" max="2000" step="1" placeholder="hasil ukur"><small>Diisi = diameter dihitung otomatis.</small></label>
<label>Sudut sebenarnya dari Putar 360 (°)<input type="number" id="mxT" min="90" max="1080" step="1" placeholder="hasil ukur"><small>Diisi = jarak ban dihitung otomatis.</small></label>
</div>
<div class="row"><button class="pri" id="mcs">Simpan kalibrasi</button><button data-c="maju 500">Maju 500 mm</button>
<button data-c="putar 360">Putar 360°</button><button data-c="m 120 120 2000">Lurus 2 detik</button></div>
<div class="row"><button data-c="balik motor kiri">Balik motor kiri</button><button data-c="balik motor kanan">Balik motor kanan</button>
<button data-c="balik enc kiri">Balik encoder kiri</button><button data-c="balik enc kanan">Balik encoder kanan</button></div>
<p class="mut" id="mci" style="font-size:13px"></p>
<h3>Kemudi manual</h3>
<div class="row" style="align-items:flex-start;gap:24px"><div id="pad"><span></span><button data-k="w">▲</button><span></span>
<button data-k="a">◀</button><button data-k="s">▼</button><button data-k="d">▶</button></div>
<div><p class="mut" style="margin:0 0 8px">Tahan <span class="kbd">W</span> <span class="kbd">A</span>
<span class="kbd">S</span> <span class="kbd">D</span> / panah (berlaku di menu mana pun), <span class="kbd">Spasi</span> STOP.
Robot berhenti sendiri 0,4 s sesudah dilepas.</p>
<label class="mut">Kecepatan <input type="range" id="spd2" min="40" max="255" value="110"> <b class="num" id="spd2v">110</b></label></div></div>
</section>

<section class="page" id="p-info">
<h2>Info robot</h2>
<div class="kv"><span>Firmware</span><b id="ver">–</b><span>Baterai</span><b id="bat2">–</b><span>Menyala</span><b id="up">–</b>
<span>Kalibrasi</span><b id="cal2">–</b><span>Warna garis</span><b id="blk2">–</b><span>Kp / Kd / kecepatan</span><b id="pid2">–</b>
<span>OLED</span><b id="oled">–</b><span>Tombol fisik</span><b id="btn">–</b></div>
<div class="row"><button id="btnt">Tombol fisik on/off</button><button data-c="info">Info lengkap (di konsol)</button></div>
</section>

<section class="page" id="p-wifi">
<h2>Wi-Fi</h2>
<div class="kv"><span>Hotspot</span><b id="ap">–</b><span>Router</span><b id="sta">–</b></div>
<div class="note">Sebelum lomba Wi-Fi wajib dimatikan (robot harus otonom). Menyalakan lagi: kabel USB, perintah
serial <b>wifi on</b>.</div>
<div class="row"><button id="wfoff">Matikan Wi-Fi</button><button data-c="wifi">Status (di konsol)</button>
<button data-c="wifi scan">Cari jaringan</button></div>
</section>

<section class="page" id="p-program">
<h2>Program blok</h2>
<p class="lead">Tempel teks program dari simulator web (tab Teks program, tombol Salin). Simpan dulu, lalu Jalankan
(hitung mundur 3 s). <span id="pinfo"></span></p>
<textarea id="ptxt" rows="10" spellcheck="false" placeholder="mis.
pid 0.07 3.5
indeks kanan kanan 120 80
indeks ujung berhenti 120 0"></textarea>
<div class="row"><button id="psave">Simpan ke robot</button><button class="pri" id="prun">Jalankan program</button>
<button id="pshow">Lihat tersimpan (di konsol)</button><span class="mut" id="pmsg"></span></div>
</section>

<section class="page" id="p-konsol">
<h2>Konsol</h2>
<p class="lead">Perintah sama dengan serial USB. Ketik help untuk daftar.</p>
<pre id="log"></pre>
<div class="row"><input type="text" id="cin" autocomplete="off" spellcheck="false"
placeholder="perintah, mis. help, raw, calshow, maju 300 (↑ = perintah sebelumnya)">
<button class="pri" id="send">Kirim</button><button data-c="help">help</button><button data-c="calshow">calshow</button>
<button id="clr">Bersihkan</button></div>
</section>

<div id="msg" title="Buka konsol"><b>Robot:</b> <span id="last">–</span></div>
</main>
</div>
<div id="cd"><b id="cdn">3</b><p>Klik / Spasi = batal</p></div>
<script>
const $=id=>document.getElementById(id),N=12,PAGES=['mulai','rute','kalibrasi','sensor','pid','warna','motor','info',
'wifi','program','konsol'];
const MODES={idle:'DIAM',follow:'IKUT GARIS',route:'RUTE',calib:'KALIBRASI',motor:'MOTOR',busy:'BERGERAK'};
let st={},curRt=-1,info=null,logN=-1,online=false,raw=false,dirty=false,keys={},cdT=null,driving=false,dBusy=false,page='mulai',
calWait=false,calPart='semua sensor';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function mkBars(id,vid,lid){const b=$(id);for(let i=0;i<N;i++){b.insertAdjacentHTML('beforeend','<div class="b"><i></i></div>');
if(vid)$(vid).insertAdjacentHTML('beforeend','<span>–</span>');if(lid)$(lid).insertAdjacentHTML('beforeend','<span>S'+(i+1)+'</span>')}
return[...b.children]}
const sb=mkBars('sb','sv','sl');sb.forEach(b=>b.insertAdjacentHTML('beforeend','<u></u>'));const sv=[...$('sv').children],mb=mkBars('mb');
for(let i=0;i<N;i++){$('calg').insertAdjacentHTML('beforeend','<div class="c"><i></i><u></u></div>');
$('calgl').insertAdjacentHTML('beforeend','<span>S'+(i+1)+'</span>')}
const cg=[...$('calg').children];
async function get(p,t=1500){const c=new AbortController(),h=setTimeout(()=>c.abort(),t);
try{const r=await fetch(p,{signal:c.signal,cache:'no-store'});return await r.json()}finally{clearTimeout(h)}}
let lastLine='';
function logAdd(s){const L=$('log'),end=L.scrollTop+L.clientHeight>=L.scrollHeight-24;L.textContent+=s;
if(L.textContent.length>80000)L.textContent=L.textContent.slice(-50000);if(end)L.scrollTop=L.scrollHeight;
const ls=s.split('\n').map(x=>x.trim()).filter(x=>x);if(ls.length){lastLine=ls[ls.length-1];$('last').textContent=lastLine}
progLog(s);calLog(s);ckLog(s)}
async function cmd(q){for(let k=0;k<30;k++){try{const j=await get('/c?q='+encodeURIComponent(q));if(j.ok)return true;
if(j.err!=='sibuk'){logAdd('! '+j.err+'\n');return false}}catch(e){}await sleep(120)}
logAdd('! robot tidak menjawab\n');return false}
async function stop(){cdCancel();keys={};padShow();for(let k=0;k<3;k++){try{await get('/x',800);return}catch(e){}}}
function setOnline(o){if(o===online)return;online=o;$('hdr').classList.toggle('on',o);
$('conn').textContent=o?'tersambung':'terputus'}
function show(p){if(!PAGES.includes(p))p='mulai';page=p;
PAGES.forEach(x=>$('p-'+x).classList.toggle('cur',x===p));
document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('cur',a.getAttribute('href')==='#'+p));
if(p==='konsol'){const L=$('log');L.scrollTop=L.scrollHeight}liveSet()}
addEventListener('hashchange',()=>show(location.hash.slice(1)));
$('msg').onclick=()=>{location.hash='konsol'};
async function loadInfo(){try{info=await get('/i');$('ver').textContent=info.v+' ('+info.host+')';renderRoutes()}
catch(e){setTimeout(loadInfo,1000)}}
function renderRoutes(){if(!info)return;const cur=Math.max(0,curRt);
$('rlist').innerHTML=info.routes.map((n,k)=>'<button data-r="'+(k+1)+'" class="'+(k===cur?'cur':'')+'"><span>'+(k+1)+'. '+
esc(n)+'</span><span class="mut">'+(info.rlen?info.rlen[k]+' indeks':'')+(k===cur?' · dipilih':'')+'</span></button>').join('');
$('rlist').querySelectorAll('button').forEach(b=>b.onclick=()=>cmd('rute pilih '+b.dataset.r));
$('rsel').textContent=(cur+1)+'. '+(info.routes[cur]||'?')+(info.rlen?' ('+info.rlen[cur]+' indeks)':'')}
function bars(els,v,mx,hit){for(let i=0;i<N;i++){els[i].firstChild.style.height=Math.min(100,100*v[i]/mx)+'%';
els[i].classList.toggle('hit',hit[i]>=(st.th||500))}}
function posText(j){return j.m==='calib'?'kalibrasi…':j.line?'posisi '+j.pos+(j.pos<-100?' (garis di kiri)':j.pos>100?
' (garis di kanan)':' (tengah)'):'garis tidak terlihat'}
// Siaran sensor /e: robot mengirim sendiri ±30x per detik. Kalau tidak jalan, bar kembali diisi /s.
let es=null,lv=null,lvT=0,lvN=0,lvQ=false,lvOff=0,lvS=Date.now();
const liveOk=()=>lv&&Date.now()-lvT<600;
function liveSet(){const w=(['mulai','sensor','kalibrasi'].includes(page)||rec)&&!document.hidden&&online;
if(w&&!es&&window.EventSource&&Date.now()>lvOff){es=new EventSource('/e');es.onmessage=liveMsg;
es.onerror=()=>{if(es&&es.readyState===2){es=null;lvOff=Date.now()+10000}}}
else if(!w&&es){es.close();es=lv=null}}
function liveMsg(e){const a=e.data.split(',').map(Number),f=a[25];if(a.length<28)return;
lv={r:a.slice(0,12),s:a.slice(12,24),pos:a[24],line:f&1,bl:f&2,br:f&4,up:a[26],us:a[27]};lvT=Date.now();lvN++;recAdd(lv);
if(!lvQ){lvQ=true;requestAnimationFrame(()=>{lvQ=false;if(st.m&&lv)renderLive(Object.assign({},st,lv))})}}
function liveInfo(){const d=Date.now()-lvS;if(d<1000)return;
$('lvs').textContent=liveOk()?'Siaran '+Math.round(lvN*1000/d)+' kali/detik · baca 12 sensor '+(lv.us/1000).toFixed(2)+' ms':'Siaran langsung tidak jalan, bar diperbarui ±4 kali/detik';
lvN=0;lvS=Date.now()}
document.addEventListener('visibilitychange',()=>liveSet());
function renderLive(j){bars(mb,j.s,1000,j.s);$('mpos').textContent=posText(j);
const useRaw=raw&&j.r,v=useRaw?j.r:j.s;bars(sb,v,useRaw?4095:1000,j.s);for(let i=0;i<N;i++){sv[i].textContent=v[i];
sb[i].lastChild.style.display=useRaw?'none':'';sb[i].lastChild.style.bottom=(j.th||500)/10+'%';
cg[i].lastChild.style.display=j.r?'':'none';if(j.r)cg[i].lastChild.style.bottom=100*j.r[i]/4095+'%'}
$('trk').firstChild.style.left=(50+j.pos/20)+'%';$('trk').classList.toggle('lost',!j.line);$('pos').textContent=posText(j);
$('fl').classList.toggle('lit',!!j.bl);$('fr').classList.toggle('lit',!!j.br)}
function render(j){
const bt=j.bat?(j.bat/1000).toFixed(2)+' V'+(j.low>1?' MOTOR MATI':j.low?' LEMAH':''):'USB / tanpa baterai';
$('bat').textContent=bt;$('bat').className=j.bat?(j.low?'bad':''):'warn';$('bat2').textContent=bt;
$('mode').textContent=MODES[j.m]||j.m;
$('calst').textContent=j.cal?'sudah':'BELUM';$('calst').className=j.cal?'ok':'bad';
const moving=j.m!=='idle'&&j.m!=='motor';
// Mulai
$('needcal').hidden=!!j.cal;$('go').disabled=$('follow').disabled=moving||!j.cal;
const run=$('run'),rp=$('runp');rp.hidden=j.m!=='route';
if(j.m==='route'){run.textContent='Indeks '+j.ri+'/'+j.rn+' · '+(j.rms/1000).toFixed(1)+' s';
rp.firstChild.style.width=(100*(j.ri-1)/Math.max(1,j.rn))+'%'}
else run.textContent=j.m==='follow'?'Ikut garis…':j.m==='busy'?'Gerak terukur…':j.m==='motor'?'Motor jalan':'Siap';
$('res').textContent=j.res?'Terakhir: '+j.res.msg+', '+(j.res.t/1000).toFixed(2)+' s, indeks '+j.res.i+'/'+j.res.n:'';
$('adt').textContent=j.adt?'Sensor: '+j.adt:'';$('adt').className=j.ad?'mut':'warn';
if(!liveOk())renderLive(j);liveInfo();
if(curRt!==j.rt||!$('rlist').children.length){curRt=j.rt;renderRoutes()}
// Lihat sensor
if(!['amb','der'].includes(document.activeElement.id)&&!ambDirty){$('amb').value=j.th;$('der').value=j.nf}
// Kalibrasi
const cal=j.m==='calib';$('calp').hidden=!cal;['calw','calw1','calw2','calh','cals','calA','calB'].forEach(k=>$(k).disabled=moving);
if(cal){$('calp').firstChild.style.width=Math.min(100,100*j.ct/j.cd)+'%';$('calmsg').textContent=j.cw?'Mengukur putih '+calPart+'… robot jangan digeser.':'Mengkalibrasi '+calPart+'… geser robot melintasi garis.';
$('calmsg').className='note'}
else if(!calWait&&!$('calmsg').dataset.set){$('calmsg').textContent=j.cal?'Sudah dikalibrasi. Cek tabel: semua sensor harus OK.':
'Belum dikalibrasi.';$('calmsg').className=j.cal?'note':'note bad'}
if(j.cmin&&j.cmax)renderCal(j);
// Tes motor / info / wifi
$('el').textContent=j.el;$('er').textContent=j.er;$('mm').textContent=j.mm.toFixed(1)+' mm';$('deg').textContent=j.deg.toFixed(1)+'°';
$('up').textContent=Math.floor(j.up/60000)+' menit';$('cal2').textContent=j.cal?'sudah':'BELUM';
$('blk2').textContent=j.blk?'hitam di lantai putih':'putih di lantai hitam';
$('pid2').textContent=j.kp.toFixed(3)+' / '+j.kd.toFixed(1)+' / '+j.spd;
$('oled').textContent=j.oled?'terpasang':'tidak ada';
$('btn').textContent=(j.btn?'nyala':'mati')+(j.bmv!==undefined?' (GPIO34 '+j.bmv+' mV)':'');
$('wh').classList.toggle('cur',!!j.blk);$('wp').classList.toggle('cur',!j.blk);
const w=j.wf;if(w){$('ap').textContent=w.ap+' · '+w.apip+' · '+w.apn+' perangkat';
$('sta').textContent=w.ssid?w.ssid+': '+w.st+(w.ip!=='-'?' · '+w.ip+' · '+w.rssi+' dBm':''):'tidak dipakai'}
const fa=document.activeElement;
if(!dirty&&!(fa&&fa.closest&&fa.closest('.form'))){$('kp').value=j.kp.toFixed(3);$('kd').value=j.kd.toFixed(1);
$('spd').value=j.spd;$('acc').value=j.acc;$('rem').value=j.rem;$('saring').value=j.sar;$('zona').value=j.zon}}
function renderCal(j){const rows={min:[],max:[],beda:[],status:[]},none=!j.cal&&j.cmin.every(x=>x===0)&&j.cmax.every(x=>x===4095);
for(let i=0;i<N;i++){const mn=j.cmin[i],mx=j.cmax[i],d=mx-mn,def=none;
const s=def?'belum':d<100?'gagal':d<1000?'lemah':'OK';
const c=cg[i];c.className='c '+(s==='gagal'||s==='belum'?'gagal':s==='lemah'?'lemah':'');
c.firstChild.style.bottom=100*mn/4095+'%';c.firstChild.style.top=100*(1-mx/4095)+'%';
rows.min.push(def?'–':mn);rows.max.push(def?'–':mx);rows.beda.push(def?'–':d);
rows.status.push('<span class="'+(s==='OK'?'ok':s==='lemah'?'warn':'bad')+'">'+s+'</span>')}
$('calt').innerHTML=[['Putih (min)',rows.min],['Hitam (max)',rows.max],['Beda',rows.beda],['Status',rows.status]]
.map(([k,a])=>'<tr><td>'+k+'</td>'+a.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')}
async function poll(){let d=250;
const wantRaw=!liveOk()&&((page==='sensor'&&(raw||rec))||page==='kalibrasi'),wantCal=page==='kalibrasi',wantEnc=page==='motor';
try{const j=await get('/s?n='+logN+(wantRaw?'&raw=1':'')+(wantCal?'&cal=1':'')+(wantEnc?'&enc=1':''));setOnline(true);liveSet();
if(st.up!==undefined&&j.up<st.up){logAdd('\n--- robot menyala ulang ---\n');logN=-1}
else{if(j.rst)logAdd('\n--- robot menyala ulang ---\n');if(j.lg)logAdd(j.lg);logN=j.ln}
st=j;render(j);if(!liveOk())recAdd(j);mxRender(j);etRender(j);if(j.more)d=20;else if(j.m==='route'||j.m==='follow'||j.m==='busy')d=400}
catch(e){setOnline(false);liveSet();d=800}setTimeout(poll,d)}
function cdCancel(){if(cdT){clearInterval(cdT);cdT=null}$('cd').classList.remove('show')}
function countdown(q){if(cdT)return;let n=3;$('cdn').textContent=n;$('cd').classList.add('show');cmd('beep 60');
cdT=setInterval(()=>{n--;if(n>0){$('cdn').textContent=n;cmd('beep 60')}else{cdCancel();cmd(q)}},1000)}
$('cd').onclick=stop;$('stop').onclick=stop;
$('go').onclick=()=>countdown('rute '+(Math.max(0,curRt)+1));$('follow').onclick=()=>countdown('jalan');
function calStart(q){const p=q.match(/(\d+)-(\d+)/);calPart=p?'S'+p[1]+'–S'+p[2]:'semua sensor';calWait=true;delete $('calmsg').dataset.set;cmd(q)}
try{const v=localStorage.getItem('cald');if(v&&$('cald').querySelector('option[value="'+v+'"]'))$('cald').value=v}catch(e){}
$('cald').onchange=e=>{try{localStorage.setItem('cald',e.target.value)}catch(x){}};
$('calh').onclick=()=>calStart('cal '+$('cald').value);$('cals').onclick=()=>calStart('cal '+$('cald').value+' putar');
$('calA').onclick=()=>calStart('cal 1-6 '+$('cald').value);$('calB').onclick=()=>calStart('cal 7-12 '+$('cald').value);
try{const v=+localStorage.getItem('calb');if(v>=600&&v<=4095)$('calb').value=v}catch(e){}
const calWhite=part=>{const b=Math.min(4095,Math.max(600,Math.round(+$('calb').value)||3200));$('calb').value=b;
try{localStorage.setItem('calb',b)}catch(x){}calStart('cal putih '+part+'2000 '+b)};
$('calw').onclick=()=>calWhite('');$('calw1').onclick=()=>calWhite('1-6 ');$('calw2').onclick=()=>calWhite('7-12 ');
function calLog(s){const m=s.match(/Kalibrasi (putih )?(?:(S\d+-S\d+) )?(berhasil[^\n]*|GAGAL[^\n]*)/);if(!m)return;calWait=false;
const w=!!m[1],part=m[2],ok=m[3].startsWith('berhasil'),el=$('calmsg');el.dataset.set=1;el.className=ok?'note':'note bad';
if(part){el.textContent='Kalibrasi '+(w?'putih ':'')+part+' '+m[3]+(ok?(w?' Cek hitamnya di menu Lihat sensor.':''):' Ulangi bagian ini saja: '+
(w?'pastikan keenam sensor itu di atas putih.':'pastikan keenam sensor itu melewati garis hitam DAN lantai putih.'));return}
el.textContent=w?(ok?'Kalibrasi putih berhasil dan disimpan. Sekarang cek hitamnya: di menu Lihat sensor, geser garis melewati S1 sampai S12, tiap bar harus penuh.':
'Kalibrasi putih '+m[3]+' Pastikan semua sensor di atas putih lalu ulangi. Kalau sensor yang sama gagal lagi, cek solderan dan kabelnya.'):
ok?'Kalibrasi berhasil dan disimpan.':'Kalibrasi '+m[3]+' Ulangi: pastikan semua sensor melewati garis hitam DAN lantai putih.'}
$('raw').onchange=e=>raw=e.target.checked;
let rec=null;
$('rec').onclick=()=>{if(rec)return;rec={t0:Date.now(),until:Date.now()+$('recd').value*1000,rows:[]};$('rec').disabled=true};
function recAdd(j){if(!rec)return;const t=Date.now();
if(j.r){if(rec.u0===undefined)rec.u0=j.up;rec.rows.push([((j.up-rec.u0)/1000).toFixed(2),...j.r,j.pos,j.line])}
$('recs').textContent=' merekam… '+rec.rows.length+' sampel';
if(t>=rec.until){const h='waktu_s,'+Array.from({length:12},(_,i)=>'S'+(i+1)).join(',')+',posisi,garis\n';
const b=new Blob([h+rec.rows.map(r=>r.join(',')).join('\n')+'\n'],{type:'text/csv'});
const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='rekam-sensor-'+new Date().toISOString().slice(0,19).replace(/:/g,'')+'.csv';
document.body.appendChild(a);a.click();a.remove();$('recs').textContent=' selesai: '+rec.rows.length+' sampel, file CSV diunduh';
rec=null;$('rec').disabled=false}}
let mxCh=-1;const mxSet=c=>{mxCh=Math.max(0,Math.min(15,c));cmd('mux '+mxCh)};
$('mxm').onclick=()=>mxSet(mxCh<0?8:mxCh-1);$('mxp').onclick=()=>mxSet(mxCh<0?8:mxCh+1);
$('mxoff').onclick=()=>{mxCh=-1;cmd('mux off');$('mxc').textContent='–';$('mxi').textContent='belum aktif'};
function mxRender(j){if(j.mx===undefined)return;const c=j.mx,sn=c-1,b=[3,2,1,0].map(k=>(c>>k)&1).join('');
$('mxc').textContent=c;$('mxi').textContent='kanal '+c+' = '+(sn>=1&&sn<=12?'S'+sn:'kaki kosong')+' · S3 S2 S1 S0 = '+b+' · ADC '+j.mv}$('srev').onclick=()=>cmd('sensor balik');$('enc0').onclick=()=>cmd('enc 0');
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>cmd('m '+b.dataset.m+' 1500'));
$('btnt').onclick=()=>cmd('tombol '+(st.btn?'off':'on'));
$('wfoff').onclick=()=>{if(confirm('Matikan Wi-Fi robot? Halaman ini akan terputus.\nNyalakan lagi lewat kabel USB: perintah serial "wifi on".'))cmd('wifi off')};
$('wh').onclick=()=>cmd('warna hitam\nsimpan');$('wp').onclick=()=>cmd('warna putih\nsimpan');
['kp','kd','spd','acc','rem','saring','zona'].forEach(k=>$(k).addEventListener('input',()=>{dirty=true;$('formmsg').textContent='Belum diterapkan.'}));
async function apply(){const q=['kp','kd','spd','acc','rem','saring','zona'].map(k=>k+' '+$(k).value).join('\n');
if(await cmd(q)){dirty=false;$('formmsg').textContent='Diterapkan (belum disimpan).';return true}}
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
let ambDirty=false;['amb','der'].forEach(k=>$(k).oninput=()=>ambDirty=true);
const ambSend=async(a,d)=>{if(await cmd('ambang '+a+'\nderau '+d))setTimeout(()=>ambDirty=false,600)};
$('ambs').onclick=()=>ambSend($('amb').value,$('der').value);$('amb0').onclick=()=>{ambDirty=true;ambSend(500,150)};
let ckBuf=null;$('ck').onclick=()=>{ckBuf='';$('ckout').textContent='Geser robot sekarang…';$('ck').disabled=true;
setTimeout(()=>{if(ckBuf!==null){ckBuf=null;$('ck').disabled=false;$('ckout').textContent='Tidak ada hasil. Lihat menu Konsol.'}},14000);cmd('cek sensor 8')};
function ckLog(s){if(ckBuf===null)return;ckBuf+=s;const m=ckBuf.match(/cek sensor (selesai[^\n]*|dibatalkan)\n/);if(!m)return;
$('ckout').textContent=ckBuf.split('\n').filter(l=>/^ {2}\S|^cek sensor (selesai|dibatalkan)/.test(l)).join('\n');
ckBuf=null;$('ck').disabled=false}
const ETR=[['Hitungan','n'],['Pin A','a'],['Pin B','b'],['Ganti A','ga'],['Ganti B','gb'],['Kesimpulan','t']];
$('ett').tBodies[0].innerHTML=ETR.map(r=>'<tr><td>'+r[0]+'</td><td>–</td><td>–</td></tr>').join('');
let mcDirty=false,mc0=null;
$('et1').onclick=()=>cmd('enc pin web');$('et0').onclick=()=>cmd('enc pin off');$('etr').onclick=()=>cmd('enc pin 0');
function etRender(j){const e=j.et,m=j.mc;if(!e||!m)return;
$('ets').textContent=e.on?'berjalan, putar roda':'';$('et1').disabled=!!e.on;$('et0').disabled=$('etr').disabled=!e.on;
if(e.on)[...$('ett').tBodies[0].rows].forEach((row,i)=>e.w.forEach((w,k)=>{const c=row.cells[k+1],f=ETR[i][1];c.textContent=w[f];
if(f==='t')c.className=w.v===1?'ok':w.v?'bad':'mut'}));
mc0=m;if(!mcDirty){$('mcC').value=m.cpr;$('mcD').value=m.d.toFixed(2);$('mcT').value=m.tr.toFixed(2);$('mcM').value=m.tm.toFixed(1)}
const d=x=>x?'terbalik':'normal';$('mci').textContent='1 hitungan = '+m.k+' mm · motor kiri '+d(m.inv[0])+', kanan '+d(m.inv[1])+
' · encoder kiri '+d(m.inv[2])+', kanan '+d(m.inv[3])}
['mcC','mcD','mcT','mcM'].forEach(k=>$(k).oninput=()=>mcDirty=true);
$('mxD').oninput=()=>{const v=+$('mxD').value;if(mc0&&v>=100){mcDirty=true;$('mcD').value=(mc0.d*v/500).toFixed(2)}};
$('mxT').oninput=()=>{const v=+$('mxT').value;if(mc0&&v>=90){mcDirty=true;$('mcT').value=(mc0.tr*360/v).toFixed(2)}};
$('mcs').onclick=async()=>{if(await cmd('cpr '+$('mcC').value+'\nroda '+$('mcD').value+'\njarakban '+$('mcT').value+'\ntrim '+$('mcM').value)){
$('mxD').value=$('mxT').value='';setTimeout(()=>mcDirty=false,600)}};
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
function progLog(s){if(!progWait)return;const m=s.match(/program (disimpan[^\n]*|salah[^\n]*|terlalu panjang[^\n]*)/);
if(m){$('pmsg').textContent='Robot: '+m[0];progWait=null}}
show(location.hash.slice(1));loadInfo();poll();
</script>
</body>
</html>
)lfm";
