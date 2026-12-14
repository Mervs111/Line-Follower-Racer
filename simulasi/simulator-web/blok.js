// blok.js — blok Blockly LFM X1: definisi, penerjemah blok -> teks program (format LfProgram, sama dengan robot), dan
// teks -> blok (untuk contoh dan "tempel teks"). Butuh Blockly (global) sudah dimuat.
(function (global) {
  'use strict';
  const B = global.Blockly;

  const COL = { mulai: '#c2185b', rute: '#1f4fbf', gerak: '#0f7f84', kontrol: '#b26a00', suara: '#7b3fbf', atur: '#55606e' };
  const TRIG = [['ada persimpangan', 'simpang'], ['ada cabang kiri', 'kiri'], ['ada cabang kanan', 'kanan'],
    ['ada cabang kiri & kanan', 'dua'], ['garis habis', 'ujung'], ['langsung (tanpa sensor)', 'langsung']];
  const ACT = [['lurus', 'lurus'], ['belok kiri', 'kiri'], ['belok kanan', 'kanan'], ['putar balik', 'balik'], ['berhenti', 'berhenti']];
  const num = (name, value, min, max) => ({ type: 'field_number', name, value, min, max, precision: 1 });
  const dec = (name, value, min, max) => ({ type: 'field_number', name, value, min, max, precision: 0.001 });
  const stmt = { previousStatement: null, nextStatement: null };

  const DEFS = [
    { type: 'lfm_index', ...stmt, colour: COL.rute,
      message0: 'jika %1 lakukan %2', args0: [{ type: 'field_dropdown', name: 'TRIG', options: TRIG }, { type: 'field_dropdown', name: 'ACT', options: ACT }],
      message1: 'lalu ikuti garis kecepatan %1 sejauh %2 mm', args1: [num('SPD', 120, 0, 255), num('MM', 80, 0, 20000)],
      tooltip: 'Satu langkah rute (indeks): ikuti garis sampai pemicu terlihat, lakukan aksi dengan poros roda di tengah persimpangan, lalu ikuti garis sejauh mm sebelum langkah berikutnya mencari pemicunya. Pemicu yang bukan miliknya dilewati lurus.' },
    { type: 'lfm_follow_mm', ...stmt, colour: COL.rute,
      message0: 'ikuti garis kecepatan %1 sejauh %2 mm', args0: [num('SPD', 120, 0, 255), num('MM', 500, 0, 20000)],
      tooltip: 'Ikuti garis (PID) sejauh jarak dari encoder.' },
    { type: 'lfm_follow_ms', ...stmt, colour: COL.rute,
      message0: 'ikuti garis kecepatan %1 selama %2 ms', args0: [num('SPD', 120, 0, 255), num('MS', 1000, 0, 600000)],
      tooltip: 'Ikuti garis (PID) selama waktu tertentu. Garis hilang 1,5 detik = gagal.' },
    { type: 'lfm_turn_line', ...stmt, colour: COL.rute,
      message0: 'belok %1 sampai ketemu garis, kecepatan %2', args0: [{ type: 'field_dropdown', name: 'DIR', options: [['kiri', 'kiri'], ['kanan', 'kanan']] }, num('SPD', 90, 0, 255)],
      tooltip: 'Putar di tempat minimal 60 derajat, lalu berhenti saat sensor tengah menemukan garis.' },
    { type: 'lfm_forward', ...stmt, colour: COL.gerak,
      message0: 'maju %1 mm kecepatan %2', args0: [num('MM', 100, -20000, 20000), num('SPD', 120, 0, 255)],
      tooltip: 'Maju lurus sejauh mm (encoder), angka negatif = mundur. Arah ditahan dari selisih encoder.' },
    { type: 'lfm_turn_deg', ...stmt, colour: COL.gerak,
      message0: 'putar ke %1 %2 derajat kecepatan %3', args0: [{ type: 'field_dropdown', name: 'DIR', options: [['kiri', 'kiri'], ['kanan', 'kanan']] }, num('DEG', 90, 0, 3600), num('SPD', 90, 0, 255)],
      tooltip: 'Putar di tempat sejauh sudut dari selisih encoder (tanpa sensor).' },
    { type: 'lfm_motor', ...stmt, colour: COL.gerak,
      message0: 'motor kiri %1 kanan %2 selama %3 ms', args0: [num('L', 150, -255, 255), num('R', 150, -255, 255), num('MS', 300, 0, 600000)],
      tooltip: 'Kecepatan tiap motor -255..255 (minus = mundur) selama waktu tertentu, lalu rem.' },
    { type: 'lfm_stop', ...stmt, colour: COL.gerak, message0: 'berhenti', tooltip: 'Rem kedua motor.' },
    { type: 'lfm_repeat', ...stmt, colour: COL.kontrol,
      message0: 'ulangi %1 kali', args0: [num('N', 4, 0, 100000)], message1: '%1', args1: [{ type: 'input_statement', name: 'DO' }],
      tooltip: 'Ulangi blok di dalamnya.' },
    { type: 'lfm_forever', previousStatement: null, colour: COL.kontrol,
      message0: 'ulangi selamanya', message1: '%1', args1: [{ type: 'input_statement', name: 'DO' }],
      tooltip: 'Ulangi terus sampai STOP (atau finish di simulator).' },
    { type: 'lfm_wait', ...stmt, colour: COL.kontrol, message0: 'tunggu %1 ms', args0: [num('MS', 500, 0, 600000)],
      tooltip: 'Rem lalu diam selama waktu tertentu.' },
    { type: 'lfm_beep', ...stmt, colour: COL.suara, message0: 'bunyi %1 ms', args0: [num('MS', 200, 0, 10000)],
      tooltip: 'Buzzer berbunyi (program tidak menunggu).' },
    { type: 'lfm_pid', ...stmt, colour: COL.atur, message0: 'atur PID Kp %1 Kd %2', args0: [dec('KP', 0.07, 0, 10), dec('KD', 3.5, 0, 100)],
      tooltip: 'Penguat PID ikut garis. Kp: seberapa kuat membelok saat garis bergeser; Kd: peredam goyangan. Titik awal 0,07 / 3,5.' },
    { type: 'lfm_color', ...stmt, colour: COL.atur, message0: 'warna garis %1', args0: [{ type: 'field_dropdown', name: 'C', options: [['hitam', 'hitam'], ['putih', 'putih']] }],
      tooltip: 'Hitam = garis hitam di lantai putih (arena IARC).' },
    { type: 'lfm_accel', ...stmt, colour: COL.atur, message0: 'batas percepatan %1 mm/s²', args0: [num('A', 800, 0, 9990)],
      tooltip: 'Kecepatan dinaikkan bertahap supaya hidung robot tidak terangkat. 0 = tanpa batas.' },
    { type: 'lfm_calibrate', ...stmt, colour: COL.atur, message0: 'kalibrasi sensor (robot berayun) %1 ms', args0: [num('MS', 1500, 100, 10000)],
      tooltip: 'Robot berayun kiri-kanan di atas garis sambil merekam nilai lantai dan garis tiap sensor.' },
  ];

  function define() {
    B.common.defineBlocksWithJsonArray(DEFS);
    B.Blocks.lfm_start = {
      init() {
        this.jsonInit({ message0: 'saat robot mulai', nextStatement: null, colour: COL.mulai,
          tooltip: 'Program dimulai dari sini. Blok yang tidak tersambung ke sini tidak dijalankan.' });
        this.hat = 'cap';
      },
    };
  }

  const TOOLBOX = {
    kind: 'categoryToolbox',
    contents: [
      { kind: 'category', name: 'Rute & garis', colour: COL.rute, contents: [
        { kind: 'block', type: 'lfm_index' }, { kind: 'block', type: 'lfm_follow_mm' }, { kind: 'block', type: 'lfm_follow_ms' },
        { kind: 'block', type: 'lfm_turn_line' }] },
      { kind: 'category', name: 'Gerak', colour: COL.gerak, contents: [
        { kind: 'block', type: 'lfm_forward' }, { kind: 'block', type: 'lfm_turn_deg' }, { kind: 'block', type: 'lfm_motor' },
        { kind: 'block', type: 'lfm_stop' }] },
      { kind: 'category', name: 'Kontrol', colour: COL.kontrol, contents: [
        { kind: 'block', type: 'lfm_start' }, { kind: 'block', type: 'lfm_repeat' }, { kind: 'block', type: 'lfm_forever' },
        { kind: 'block', type: 'lfm_wait' }] },
      { kind: 'category', name: 'Suara', colour: COL.suara, contents: [{ kind: 'block', type: 'lfm_beep' }] },
      { kind: 'category', name: 'Pengaturan', colour: COL.atur, contents: [
        { kind: 'block', type: 'lfm_pid' }, { kind: 'block', type: 'lfm_accel' }, { kind: 'block', type: 'lfm_color' },
        { kind: 'block', type: 'lfm_calibrate' }] },
    ],
  };

  // ---------------------------------------------------------------- blok -> teks
  const fmtNum = (v) => String(Math.round(Number(v) * 1000) / 1000);
  function lineOf(b) {
    const f = (n) => b.getFieldValue(n);
    switch (b.type) {
      case 'lfm_index': return `indeks ${f('TRIG')} ${f('ACT')} ${fmtNum(f('SPD'))} ${fmtNum(f('MM'))}`;
      case 'lfm_follow_mm': return `ikuti ${fmtNum(f('SPD'))} ${fmtNum(f('MM'))}`;
      case 'lfm_follow_ms': return `ikuti_ms ${fmtNum(f('SPD'))} ${fmtNum(f('MS'))}`;
      case 'lfm_turn_line': return `belok ${f('DIR')} ${fmtNum(f('SPD'))}`;
      case 'lfm_forward': return `maju ${fmtNum(f('MM'))} ${fmtNum(f('SPD'))}`;
      case 'lfm_turn_deg': return `putar ${f('DIR') === 'kanan' ? '-' : ''}${fmtNum(f('DEG'))} ${fmtNum(f('SPD'))}`;
      case 'lfm_motor': return `motor ${fmtNum(f('L'))} ${fmtNum(f('R'))} ${fmtNum(f('MS'))}`;
      case 'lfm_stop': return 'berhenti';
      case 'lfm_wait': return `tunggu ${fmtNum(f('MS'))}`;
      case 'lfm_beep': return `bunyi ${fmtNum(f('MS'))}`;
      case 'lfm_pid': return `pid ${fmtNum(f('KP'))} ${fmtNum(f('KD'))}`;
      case 'lfm_color': return `warna ${f('C')}`;
      case 'lfm_accel': return `akselerasi ${fmtNum(f('A'))}`;
      case 'lfm_calibrate': return `kalibrasi ${fmtNum(f('MS'))}`;
    }
    return null;
  }

  // Hasil: { text, blockOfLine[] (id blok tiap baris, null untuk komentar), start }
  function workspaceToProgram(ws) {
    const lines = ['# Program LFM X1 (dibuat dari blok)'], ids = [null];
    const starts = ws.getTopBlocks(true).filter((b) => b.type === 'lfm_start' && b.isEnabled());
    const walk = (b, depth) => {
      for (; b; b = b.getNextBlock()) {
        if (!b.isEnabled()) continue;
        const pad = '  '.repeat(depth);
        if (b.type === 'lfm_repeat' || b.type === 'lfm_forever') {
          lines.push(pad + (b.type === 'lfm_forever' ? 'ulangi selamanya' : `ulangi ${fmtNum(b.getFieldValue('N'))}`)); ids.push(b.id);
          walk(b.getInputTargetBlock('DO'), depth + 1);
          lines.push(pad + 'akhir'); ids.push(b.id);
          continue;
        }
        const l = lineOf(b);
        if (l) { lines.push(pad + l); ids.push(b.id); }
      }
    };
    if (starts.length) walk(starts[0].getNextBlock(), 0);
    return { text: lines.join('\n') + '\n', blockOfLine: ids, start: starts[0] || null, starts: starts.length };
  }

  // ---------------------------------------------------------------- teks -> blok (JSON serialisasi Blockly)
  function programToState(text) {
    const root = { type: 'lfm_start', x: 24, y: 24 };
    const stack = [{ holder: root, key: 'next', loop: null }];
    let lineNo = 0;
    const errors = [];
    const attach = (blk) => {
      const top = stack[stack.length - 1];
      if (top.key === 'next') top.holder.next = { block: blk };
      else top.holder.inputs = { DO: { block: blk } };
      top.holder = blk;
      top.key = 'next';
    };
    for (const raw of text.split('\n')) {
      lineNo++;
      const t = raw.replace(/#.*/, '').trim();
      if (!t) continue;
      const w = t.split(/\s+/), c = w[0], n = (i) => Number(String(w[i]).replace(',', '.'));
      let blk = null;
      switch (c) {
        case 'indeks': blk = { type: 'lfm_index', fields: { TRIG: w[1], ACT: w[2], SPD: n(3), MM: n(4) } }; break;
        case 'ikuti': blk = { type: 'lfm_follow_mm', fields: { SPD: n(1), MM: n(2) } }; break;
        case 'ikuti_ms': blk = { type: 'lfm_follow_ms', fields: { SPD: n(1), MS: n(2) } }; break;
        case 'belok': blk = { type: 'lfm_turn_line', fields: { DIR: w[1], SPD: n(2) } }; break;
        case 'maju': blk = { type: 'lfm_forward', fields: { MM: n(1), SPD: n(2) } }; break;
        case 'putar': blk = { type: 'lfm_turn_deg', fields: { DIR: n(1) < 0 ? 'kanan' : 'kiri', DEG: Math.abs(n(1)), SPD: n(2) } }; break;
        case 'motor': blk = { type: 'lfm_motor', fields: { L: n(1), R: n(2), MS: n(3) } }; break;
        case 'berhenti': blk = { type: 'lfm_stop' }; break;
        case 'tunggu': blk = { type: 'lfm_wait', fields: { MS: n(1) } }; break;
        case 'bunyi': blk = { type: 'lfm_beep', fields: { MS: n(1) } }; break;
        case 'pid': blk = { type: 'lfm_pid', fields: { KP: n(1), KD: n(2) } }; break;
        case 'warna': blk = { type: 'lfm_color', fields: { C: w[1] } }; break;
        case 'akselerasi': blk = { type: 'lfm_accel', fields: { A: n(1) } }; break;
        case 'kalibrasi': blk = { type: 'lfm_calibrate', fields: { MS: n(1) } }; break;
        case 'ulangi': {
          const forever = w.length === 1 || w[1] === 'selamanya';
          blk = forever ? { type: 'lfm_forever' } : { type: 'lfm_repeat', fields: { N: n(1) } };
          attach(blk);
          stack.push({ holder: blk, key: 'DO', loop: blk });
          continue;
        }
        case 'akhir':
          if (stack.length > 1) stack.pop(); else errors.push(`baris ${lineNo}: akhir tanpa ulangi`);
          continue;
        default:
          errors.push(`baris ${lineNo}: "${c}" tidak dikenal`);
          continue;
      }
      if (blk.fields) for (const k in blk.fields) if (typeof blk.fields[k] === 'number' && !isFinite(blk.fields[k])) errors.push(`baris ${lineNo}: angka salah`);
      attach(blk);
    }
    if (stack.length > 1) errors.push('ulangi tanpa akhir');
    return { state: { blocks: { languageVersion: 0, blocks: [root] } }, errors };
  }

  global.LFMBlok = { define, TOOLBOX, COL, workspaceToProgram, programToState };
})(globalThis);
