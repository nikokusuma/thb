/* Lab Blok — definisi blok, tema, generator kode, toolbox, dan pembuat program contoh.
   Blok bergaya Scratch berbahasa Indonesia di atas Google Blockly (renderer "zelos"). */
(function () {
'use strict';

/* ---------- Pesan Blockly: pakai kata "variabel" ---------- */
for (const k in Blockly.Msg) {
  if (typeof Blockly.Msg[k] === 'string') Blockly.Msg[k] = Blockly.Msg[k].replace(/peubah/g, 'variabel').replace(/Peubah/g, 'Variabel');
}
Object.assign(Blockly.Msg, {
  PROCEDURES_DEFNORETURN_TITLE: 'definisikan',
  PROCEDURES_DEFNORETURN_PROCEDURE: 'blokku',
  PROCEDURES_BEFORE_PARAMS: 'masukan:',
  PROCEDURES_CALL_BEFORE_PARAMS: 'masukan:',
  PROCEDURES_DEFNORETURN_TOOLTIP: 'Blok buatanmu sendiri. Susun blok di bawahnya.',
  NEW_VARIABLE_TITLE: 'Nama variabel baru:',
  VARIABLE_ALREADY_EXISTS: 'Variabel "%1" sudah ada.',
  DELETE_VARIABLE_CONFIRMATION: 'Hapus %1 blok yang memakai variabel "%2"?'
});

/* ---------- Warna kategori (mirip Scratch) ---------- */
const WARNA = {
  gerak: ['#4C97FF', '#4280D7', '#3373CC'],
  tampilan: ['#9966FF', '#855CD6', '#774DCB'],
  suara: ['#CF63CF', '#C94FC9', '#BD42BD'],
  pena: ['#0FBD8C', '#0DA57A', '#0B8E69'],
  peristiwa: ['#FFBF00', '#E6AC00', '#CC9900'],
  kontrol: ['#FFAB19', '#EC9C13', '#CF8B17'],
  indera: ['#5CB1D6', '#47A8D1', '#2E8EB8'],
  operator: ['#59C059', '#46B946', '#389438'],
  variabel: ['#FF8C1A', '#FF8000', '#DB6E00'],
  daftar: ['#FF661A', '#FF5500', '#E64D00'],
  bloksaya: ['#FF6680', '#FF4D6A', '#FF3355']
};
const blockStyles = {};
const categoryStyles = {};
for (const k in WARNA) {
  blockStyles[k] = { colourPrimary: WARNA[k][0], colourSecondary: WARNA[k][1], colourTertiary: WARNA[k][2] };
  categoryStyles[k] = { colour: WARNA[k][0] };
}
blockStyles.peristiwa.hat = 'cap';
blockStyles.procedure_blocks = Object.assign({ hat: 'cap' }, blockStyles.bloksaya);
blockStyles.nilai = { colourPrimary: '#FFFFFF', colourSecondary: '#FFFFFF', colourTertiary: '#C9C9C9' };
blockStyles.variable_blocks = blockStyles.variabel;

const TEMA = Blockly.Theme.defineTheme('labblok', {
  base: Blockly.Themes.Classic,
  blockStyles, categoryStyles,
  componentStyles: {
    workspaceBackgroundColour: '#F9F9FB',
    toolboxBackgroundColour: '#FFFFFF',
    toolboxForegroundColour: '#575E75',
    flyoutBackgroundColour: '#F1F3F8',
    flyoutForegroundColour: '#575E75',
    flyoutOpacity: 1,
    scrollbarColour: '#CECDCE',
    insertionMarkerColour: '#000000',
    insertionMarkerOpacity: 0.2
  },
  fontStyle: { family: '"Nunito", "Segoe UI", Helvetica, Arial, sans-serif', weight: '700', size: 11 },
  startHats: true
});

/* ---------- Pilihan dropdown ---------- */
const TOMBOL = [['spasi', 'spasi'], ['panah atas', 'atas'], ['panah bawah', 'bawah'], ['panah kiri', 'kiri'], ['panah kanan', 'kanan']]
  .concat('abcdefghijklmnopqrstuvwxyz'.split('').map(c => [c, c]))
  .concat('0123456789'.split('').map(c => [c, c]));
const BENDA = [['tepi', 'tepi'], ['bintang', 'bintang'], ['tembok', 'tembok'], ['bendera finis', 'finis']];
const WARNA_PENA = [['hitam', '#222222'], ['merah', '#E63946'], ['biru', '#1E63D6'], ['hijau', '#16A34A'], ['kuning', '#F5B800'], ['ungu', '#8B5CF6'], ['oranye', '#F97316'], ['merah muda', '#EC4899']];
const KOSTUM = [['Bito jalan 1', '1'], ['Bito jalan 2', '2'], ['Bito senang', '3'], ['Bito kaget', '4']];
const SUARA = [['pop', 'pop'], ['ding', 'ding'], ['lompat', 'lompat'], ['hore', 'hore'], ['ups', 'ups']];
const NADA = [['Do', '60'], ['Re', '62'], ['Mi', '64'], ['Fa', '65'], ['Sol', '67'], ['La', '69'], ['Si', '71'], ['Do tinggi', '72']];

/* ---------- Definisi blok ---------- */
const N = (name, check) => ({ type: 'input_value', name, check: check || null });
const BOOL = name => ({ type: 'input_value', name, check: 'Boolean' });
const DD = (name, options) => ({ type: 'field_dropdown', name, options });
const TXT = (name, text) => ({ type: 'field_input', name, text });
const VAR = (name) => ({ type: 'field_variable', name, variable: null });
const LIST = (name) => ({ type: 'field_variable', name, variable: null, variableTypes: ['daftar'], defaultType: 'daftar' });

function stmt(type, style, message0, args0, extra) {
  return Object.assign({ type, style, message0, args0: args0 || [], previousStatement: null, nextStatement: null }, extra || {});
}
function rep(type, style, message0, args0, extra) {
  return Object.assign({ type, style, message0, args0: args0 || [], output: null }, extra || {});
}
function boo(type, style, message0, args0) {
  return { type, style, message0, args0: args0 || [], output: 'Boolean' };
}
function hat(type, message0, args0) {
  return { type, style: 'peristiwa', message0, args0: args0 || [], nextStatement: null };
}

const DEFS = [
  /* nilai (slot putih) */
  { type: 'lb_angka', style: 'nilai', message0: '%1', args0: [{ type: 'field_number', name: 'NUM', value: 0 }], output: 'Number' },
  { type: 'lb_teks', style: 'nilai', message0: '%1', args0: [{ type: 'field_input', name: 'TEKS', text: '' }], output: 'String' },

  /* Peristiwa */
  hat('lb_bendera', 'ketika 🏁 diklik'),
  hat('lb_tombol', 'ketika tombol %1 ditekan', [DD('KUNCI', TOMBOL)]),
  hat('lb_klik', 'ketika Bito diklik'),
  hat('lb_terima', 'ketika aku menerima %1', [TXT('PESAN', 'pesan1')]),
  stmt('lb_siarkan', 'peristiwa', 'siarkan %1', [TXT('PESAN', 'pesan1')]),
  stmt('lb_siarkan_tunggu', 'peristiwa', 'siarkan %1 dan tunggu', [TXT('PESAN', 'pesan1')]),

  /* Gerakan */
  stmt('lb_gerak', 'gerak', 'gerak %1 langkah', [N('LANGKAH')]),
  stmt('lb_kanan', 'gerak', 'putar ↻ %1 derajat', [N('DERAJAT')]),
  stmt('lb_kiri', 'gerak', 'putar ↺ %1 derajat', [N('DERAJAT')]),
  stmt('lb_pergi', 'gerak', 'pergi ke x: %1 y: %2', [N('X'), N('Y')]),
  stmt('lb_luncur', 'gerak', 'meluncur %1 detik ke x: %2 y: %3', [N('DETIK'), N('X'), N('Y')]),
  stmt('lb_hadap', 'gerak', 'hadap arah %1', [N('ARAH')]),
  stmt('lb_ubah_x', 'gerak', 'ubah x sebesar %1', [N('NILAI')]),
  stmt('lb_atur_x', 'gerak', 'atur x ke %1', [N('NILAI')]),
  stmt('lb_ubah_y', 'gerak', 'ubah y sebesar %1', [N('NILAI')]),
  stmt('lb_atur_y', 'gerak', 'atur y ke %1', [N('NILAI')]),
  stmt('lb_pantul', 'gerak', 'jika di tepi, pantulkan'),
  stmt('lb_gaya_putar', 'gerak', 'atur gaya putar %1', [DD('GAYA', [['kiri-kanan', 'kirikanan'], ['segala arah', 'semua'], ['jangan berputar', 'tidak']])]),
  rep('lb_x', 'gerak', 'posisi x'),
  rep('lb_y', 'gerak', 'posisi y'),
  rep('lb_arah', 'gerak', 'arah'),

  /* Tampilan */
  stmt('lb_katakan_detik', 'tampilan', 'katakan %1 selama %2 detik', [N('TEKS'), N('DETIK')]),
  stmt('lb_katakan', 'tampilan', 'katakan %1', [N('TEKS')]),
  stmt('lb_pikir', 'tampilan', 'pikirkan %1', [N('TEKS')]),
  stmt('lb_kostum', 'tampilan', 'ganti kostum ke %1', [DD('KOSTUM', KOSTUM)]),
  stmt('lb_kostum_lanjut', 'tampilan', 'kostum berikutnya'),
  stmt('lb_ukuran_ubah', 'tampilan', 'ubah ukuran sebesar %1', [N('NILAI')]),
  stmt('lb_ukuran_atur', 'tampilan', 'atur ukuran ke %1 %%', [N('NILAI')]),
  stmt('lb_tampil', 'tampilan', 'tampilkan'),
  stmt('lb_sembunyi', 'tampilan', 'sembunyikan'),
  rep('lb_nomor_kostum', 'tampilan', 'nomor kostum'),
  rep('lb_ukuran', 'tampilan', 'ukuran'),

  /* Suara */
  stmt('lb_suara', 'suara', 'mainkan suara %1', [DD('SUARA', SUARA)]),
  stmt('lb_nada', 'suara', 'mainkan nada %1 selama %2 detik', [DD('NADA', NADA), N('DETIK')]),

  /* Pena */
  stmt('lb_hapus', 'pena', 'hapus semua gambar'),
  stmt('lb_pena_turun', 'pena', 'pena turun'),
  stmt('lb_pena_naik', 'pena', 'pena naik'),
  stmt('lb_warna_pena', 'pena', 'atur warna pena ke %1', [DD('WARNA', WARNA_PENA)]),
  stmt('lb_tebal_pena', 'pena', 'atur ukuran pena ke %1', [N('NILAI')]),

  /* Kontrol */
  stmt('lb_tunggu', 'kontrol', 'tunggu %1 detik', [N('DETIK')]),
  stmt('lb_ulangi', 'kontrol', 'ulangi %1 kali %2 %3', [N('KALI'), { type: 'input_dummy' }, { type: 'input_statement', name: 'DO' }]),
  { type: 'lb_selamanya', style: 'kontrol', message0: 'selamanya %1 %2', args0: [{ type: 'input_dummy' }, { type: 'input_statement', name: 'DO' }], previousStatement: null },
  stmt('lb_jika', 'kontrol', 'jika %1 maka %2 %3', [BOOL('SYARAT'), { type: 'input_dummy' }, { type: 'input_statement', name: 'DO' }]),
  stmt('lb_jika_lain', 'kontrol', 'jika %1 maka %2 %3', [BOOL('SYARAT'), { type: 'input_dummy' }, { type: 'input_statement', name: 'DO' }],
    { message1: 'lainnya %1', args1: [{ type: 'input_statement', name: 'ELSE' }] }),
  stmt('lb_tunggu_sampai', 'kontrol', 'tunggu sampai %1', [BOOL('SYARAT')]),
  stmt('lb_ulangi_sampai', 'kontrol', 'ulangi sampai %1 %2 %3', [BOOL('SYARAT'), { type: 'input_dummy' }, { type: 'input_statement', name: 'DO' }]),
  { type: 'lb_berhenti', style: 'kontrol', message0: 'hentikan %1', args0: [DD('APA', [['semua', 'semua'], ['skrip ini', 'skrip']])], previousStatement: null },

  /* Penginderaan */
  boo('lb_menyentuh', 'indera', 'menyentuh %1 ?', [DD('BENDA', BENDA)]),
  stmt('lb_tanya', 'indera', 'tanya %1 dan tunggu', [N('TEKS')]),
  rep('lb_jawaban', 'indera', 'jawaban'),
  boo('lb_tombol_ditekan', 'indera', 'tombol %1 ditekan?', [DD('KUNCI', TOMBOL)]),
  rep('lb_jarak', 'indera', 'jarak ke %1', [DD('BENDA', [['bintang terdekat', 'bintang'], ['bendera finis', 'finis'], ['tembok terdekat', 'tembok']])]),
  rep('lb_bintang_dapat', 'indera', 'bintang terkumpul'),
  rep('lb_timer', 'indera', 'pengatur waktu'),
  stmt('lb_reset_timer', 'indera', 'atur ulang pengatur waktu'),

  /* Operator */
  rep('lb_tambah', 'operator', '%1 + %2', [N('A'), N('B')], { inputsInline: true }),
  rep('lb_kurang', 'operator', '%1 − %2', [N('A'), N('B')], { inputsInline: true }),
  rep('lb_kali', 'operator', '%1 × %2', [N('A'), N('B')], { inputsInline: true }),
  rep('lb_bagi', 'operator', '%1 ÷ %2', [N('A'), N('B')], { inputsInline: true }),
  rep('lb_acak', 'operator', 'acak %1 sampai %2', [N('A'), N('B')], { inputsInline: true }),
  { type: 'lb_banding', style: 'operator', message0: '%1 %2 %3', args0: [N('A'), DD('OP', [['>', 'gt'], ['<', 'lt'], ['=', 'eq'], ['≥', 'ge'], ['≤', 'le'], ['≠', 'ne']]), N('B')], output: 'Boolean', inputsInline: true },
  { type: 'lb_dan', style: 'operator', message0: '%1 dan %2', args0: [BOOL('A'), BOOL('B')], output: 'Boolean', inputsInline: true },
  { type: 'lb_atau', style: 'operator', message0: '%1 atau %2', args0: [BOOL('A'), BOOL('B')], output: 'Boolean', inputsInline: true },
  { type: 'lb_tidak', style: 'operator', message0: 'tidak %1', args0: [BOOL('A')], output: 'Boolean', inputsInline: true },
  rep('lb_gabung', 'operator', 'gabungkan %1 %2', [N('A'), N('B')], { inputsInline: true }),
  rep('lb_huruf', 'operator', 'huruf ke %1 dari %2', [N('N'), N('TEKS')], { inputsInline: true }),
  rep('lb_panjang', 'operator', 'panjang %1', [N('TEKS')], { inputsInline: true }),
  boo('lb_berisi', 'operator', '%1 berisi %2 ?', [N('A'), N('B')]),
  rep('lb_sisa', 'operator', 'sisa bagi %1 oleh %2', [N('A'), N('B')], { inputsInline: true }),
  rep('lb_bulat', 'operator', 'bulatkan %1', [N('A')], { inputsInline: true }),
  rep('lb_mat', 'operator', '%1 dari %2', [DD('FN', [['nilai mutlak', 'abs'], ['akar', 'akar'], ['bulat ke bawah', 'bawah'], ['bulat ke atas', 'atas']]), N('A')], { inputsInline: true }),

  /* Variabel */
  stmt('lb_var_atur', 'variabel', 'atur %1 ke %2', [VAR('VAR'), N('NILAI')]),
  stmt('lb_var_ubah', 'variabel', 'ubah %1 sebesar %2', [VAR('VAR'), N('NILAI')]),
  rep('lb_var', 'variabel', '%1', [VAR('VAR')]),

  /* Daftar */
  stmt('lb_daftar_tambah', 'daftar', 'tambahkan %1 ke %2', [N('ITEM'), LIST('DAFTAR')]),
  stmt('lb_daftar_hapus', 'daftar', 'hapus item ke %1 dari %2', [N('N'), LIST('DAFTAR')]),
  stmt('lb_daftar_kosong', 'daftar', 'hapus semua isi %1', [LIST('DAFTAR')]),
  stmt('lb_daftar_ganti', 'daftar', 'ganti item ke %1 dari %2 dengan %3', [N('N'), LIST('DAFTAR'), N('ITEM')]),
  rep('lb_daftar_item', 'daftar', 'item ke %1 dari %2', [N('N'), LIST('DAFTAR')], { inputsInline: true }),
  rep('lb_daftar_panjang', 'daftar', 'panjang daftar %1', [LIST('DAFTAR')]),
  boo('lb_daftar_berisi', 'daftar', '%1 berisi %2 ?', [LIST('DAFTAR'), N('ITEM')]),
  rep('lb_daftar_isi', 'daftar', '%1', [LIST('DAFTAR')])
];
Blockly.common.defineBlocksWithJsonArray(DEFS);

const DEF_MAP = {};
DEFS.forEach(d => { DEF_MAP[d.type] = d; });

/* Info input per tipe blok, dipakai pembuat program contoh dan bawaan toolbox */
function argsOf(type) {
  const d = DEF_MAP[type]; if (!d) return [];
  let all = [];
  for (let i = 0; i < 3; i++) { const a = d['args' + i]; if (a) all = all.concat(a); }
  return all;
}

/* ---------- Isian bawaan (shadow) per blok ---------- */
const BAWAAN = {
  lb_gerak: { LANGKAH: 10 }, lb_kanan: { DERAJAT: 15 }, lb_kiri: { DERAJAT: 15 },
  lb_pergi: { X: 0, Y: 0 }, lb_luncur: { DETIK: 1, X: 0, Y: 0 }, lb_hadap: { ARAH: 90 },
  lb_ubah_x: { NILAI: 10 }, lb_atur_x: { NILAI: 0 }, lb_ubah_y: { NILAI: 10 }, lb_atur_y: { NILAI: 0 },
  lb_katakan_detik: { TEKS: 'Halo!', DETIK: 2 }, lb_katakan: { TEKS: 'Halo!' }, lb_pikir: { TEKS: 'Hmm...' },
  lb_ukuran_ubah: { NILAI: 10 }, lb_ukuran_atur: { NILAI: 100 }, lb_nada: { DETIK: 0.5 },
  lb_tebal_pena: { NILAI: 3 }, lb_tunggu: { DETIK: 1 }, lb_ulangi: { KALI: 10 },
  lb_tanya: { TEKS: 'Siapa namamu?' },
  lb_tambah: { A: '', B: '' }, lb_kurang: { A: '', B: '' }, lb_kali: { A: '', B: '' }, lb_bagi: { A: '', B: '' },
  lb_acak: { A: 1, B: 10 }, lb_banding: { A: '', B: '50' }, lb_gabung: { A: 'apel ', B: 'pisang' },
  lb_huruf: { N: 1, TEKS: 'apel' }, lb_panjang: { TEKS: 'apel' }, lb_berisi: { A: 'apel', B: 'a' },
  lb_sisa: { A: '', B: 2 }, lb_bulat: { A: '' }, lb_mat: { A: '' },
  lb_var_atur: { NILAI: '0' }, lb_var_ubah: { NILAI: 1 },
  lb_daftar_tambah: { ITEM: 'benda' }, lb_daftar_hapus: { N: 1 }, lb_daftar_ganti: { N: 1, ITEM: 'benda' },
  lb_daftar_item: { N: 1 }, lb_daftar_berisi: { ITEM: 'benda' }
};
const SLOT_ANGKA = new Set(['LANGKAH', 'DERAJAT', 'X', 'Y', 'DETIK', 'ARAH', 'NILAI', 'KALI', 'N']);

const SLOT_TEKS = { lb_var_atur: ['NILAI'], lb_daftar_tambah: ['ITEM'], lb_daftar_ganti: ['ITEM'], lb_daftar_berisi: ['ITEM'] };
function shadowFor(name, v, type) {
  if (type && SLOT_TEKS[type] && SLOT_TEKS[type].indexOf(name) >= 0) return { type: 'lb_teks', fields: { TEKS: String(v) } };
  if (typeof v === 'number' || (v === '' && SLOT_ANGKA.has(name))) {
    return { type: 'lb_angka', fields: { NUM: v === '' ? 0 : v } };
  }
  if (typeof v === 'string' && /^-?\d+(\.\d+)?$/.test(v) && SLOT_ANGKA.has(name)) return { type: 'lb_angka', fields: { NUM: Number(v) } };
  return { type: 'lb_teks', fields: { TEKS: String(v) } };
}

/* ---------- Pembuat program (untuk contoh, kode awal, uji) ----------
   b('lb_gerak', {LANGKAH: 100})
   b('lb_ulangi', {KALI: 4}, {DO: [b(...), b(...)]})
   prog([b('lb_bendera'), b(...), ...], [kelompok lain], ...) */
function Pembuat() {
  const vars = {};
  let n = 0;
  function varId(name, type) {
    const key = (type || '') + '|' + name;
    if (!vars[key]) vars[key] = { name, id: 'v' + (++n) + '_' + name.replace(/\W/g, ''), type: type || '' };
    return vars[key].id;
  }
  function chain(list) {
    if (!list || !list.length) return null;
    for (let i = list.length - 1; i > 0; i--) list[i - 1].next = { block: list[i] };
    return list[0];
  }
  function b(type, args, stmts) {
    args = args || {};
    const blk = { type };
    const defs = argsOf(type);
    const inputs = {}, fields = {};
    const base = Object.assign({}, BAWAAN[type] || {}, args);
    defs.forEach(a => {
      if (a.type === 'input_value') {
        const v = base[a.name];
        if (a.check === 'Boolean') { if (v && typeof v === 'object') inputs[a.name] = { block: v }; return; }
        if (v === undefined) return;
        if (v && typeof v === 'object') {
          inputs[a.name] = { shadow: shadowFor(a.name, SLOT_ANGKA.has(a.name) ? 0 : '', type), block: v };
        } else inputs[a.name] = { shadow: shadowFor(a.name, v, type) };
      } else if (a.type === 'field_variable') {
        const v = args[a.name];
        if (v !== undefined) fields[a.name] = { id: varId(v, (a.variableTypes || [''])[0]) };
      } else if (a.type && a.type.indexOf('field_') === 0) {
        if (args[a.name] !== undefined) fields[a.name] = args[a.name];
      }
    });
    if (Object.keys(inputs).length) blk.inputs = inputs;
    if (Object.keys(fields).length) blk.fields = fields;
    if (stmts) {
      blk.inputs = blk.inputs || {};
      for (const k in stmts) { const c = chain(stmts[k]); if (c) blk.inputs[k] = { block: c }; }
    }
    return blk;
  }
  function v(name) { return b('lb_var', { VAR: name }); }
  function d(name) { return b('lb_daftar_isi', { DAFTAR: name }); }
  function def(name, params, body) {
    params.forEach(p => varId(p, ''));
    const blk = { type: 'procedures_defnoreturn', fields: { NAME: name },
      extraState: { params: params.map(p => ({ name: p, id: varId(p, '') })) } };
    const c = chain(body); if (c) blk.inputs = { STACK: { block: c } };
    return [blk];
  }
  function call(name, params, values) {
    const blk = { type: 'procedures_callnoreturn', extraState: { name, params } };
    if (params.length) {
      blk.inputs = {};
      params.forEach((p, i) => {
        const val = values ? values[i] : 0;
        blk.inputs['ARG' + i] = (val && typeof val === 'object') ? { shadow: shadowFor('N', 0), block: val } : { shadow: shadowFor('N', val) };
      });
    }
    return blk;
  }
  function prog() {
    const groups = Array.prototype.slice.call(arguments);
    const blocks = [];
    let y = 30;
    groups.forEach(g => {
      const top = chain(g.slice());
      if (!top) return;
      top.x = 30; top.y = y;
      y += 60 + 52 * countDeep(g);
      blocks.push(top);
    });
    return { blocks: { languageVersion: 0, blocks }, variables: Object.keys(vars).map(k => vars[k]) };
  }
  function countDeep(list) {
    let c = 0;
    list.forEach(x => { c++; if (x.inputs) for (const k in x.inputs) { if (k === 'DO' || k === 'ELSE' || k === 'STACK') { let p = x.inputs[k].block; const arr = []; while (p) { arr.push(p); p = p.next && p.next.block; } c += countDeep(arr); } } });
    return c;
  }
  function variabel(name, type) { varId(name, type || ''); }
  return { b, v, d, def, call, prog, variabel };
}

/* ---------- Toolbox ---------- */
function T(type, extra) {
  const x = { kind: 'block', type };
  const base = Object.assign({}, BAWAAN[type] || {}, extra || {});
  const inputs = {};
  argsOf(type).forEach(a => {
    if (a.type === 'input_value' && a.check !== 'Boolean' && base[a.name] !== undefined) inputs[a.name] = { shadow: shadowFor(a.name, base[a.name], type) };
  });
  if (Object.keys(inputs).length) x.inputs = inputs;
  const fields = {};
  argsOf(type).forEach(a => { if (a.type === 'field_dropdown' && extra && extra[a.name] !== undefined) fields[a.name] = extra[a.name]; });
  if (Object.keys(fields).length) x.fields = fields;
  return x;
}

/* Tingkat alat: setiap pelajaran memilih set blok */
const SET = {
  peristiwa: ['lb_bendera', 'lb_tombol', 'lb_klik', 'lb_terima', 'lb_siarkan', 'lb_siarkan_tunggu'],
  gerak: ['lb_gerak', 'lb_kanan', 'lb_kiri', 'lb_pergi', 'lb_luncur', 'lb_hadap', 'lb_ubah_x', 'lb_atur_x', 'lb_ubah_y', 'lb_atur_y', 'lb_pantul', 'lb_gaya_putar', 'lb_x', 'lb_y', 'lb_arah'],
  tampilan: ['lb_katakan_detik', 'lb_katakan', 'lb_pikir', 'lb_kostum', 'lb_kostum_lanjut', 'lb_ukuran_ubah', 'lb_ukuran_atur', 'lb_tampil', 'lb_sembunyi', 'lb_nomor_kostum', 'lb_ukuran'],
  suara: ['lb_suara', 'lb_nada'],
  pena: ['lb_hapus', 'lb_pena_turun', 'lb_pena_naik', 'lb_warna_pena', 'lb_tebal_pena'],
  kontrol: ['lb_tunggu', 'lb_ulangi', 'lb_selamanya', 'lb_jika', 'lb_jika_lain', 'lb_tunggu_sampai', 'lb_ulangi_sampai', 'lb_berhenti'],
  indera: ['lb_menyentuh', 'lb_tanya', 'lb_jawaban', 'lb_tombol_ditekan', 'lb_jarak', 'lb_bintang_dapat', 'lb_timer', 'lb_reset_timer'],
  operator: ['lb_tambah', 'lb_kurang', 'lb_kali', 'lb_bagi', 'lb_acak', 'lb_banding:gt', 'lb_banding:lt', 'lb_banding:eq', 'lb_dan', 'lb_atau', 'lb_tidak', 'lb_gabung', 'lb_huruf', 'lb_panjang', 'lb_berisi', 'lb_sisa', 'lb_bulat', 'lb_mat', 'lb_angka', 'lb_teks']
};
const NAMA_KAT = { peristiwa: 'Peristiwa', gerak: 'Gerakan', tampilan: 'Tampilan', suara: 'Suara', pena: 'Pena', kontrol: 'Kontrol', indera: 'Indra', operator: 'Operator', variabel: 'Variabel', daftar: 'Daftar', bloksaya: 'Blok Saya' };

const TINGKAT = {
  awal: { peristiwa: ['lb_bendera'], tampilan: ['lb_katakan_detik', 'lb_katakan', 'lb_pikir'] },
  gerak1: { peristiwa: ['lb_bendera'], gerak: ['lb_gerak', 'lb_kanan', 'lb_kiri'], tampilan: ['lb_katakan_detik', 'lb_katakan'] },
  koordinat: { peristiwa: ['lb_bendera'], gerak: ['lb_gerak', 'lb_kanan', 'lb_kiri', 'lb_pergi', 'lb_luncur', 'lb_hadap', 'lb_x', 'lb_y'], tampilan: ['lb_katakan_detik', 'lb_katakan'] },
  pena: { peristiwa: ['lb_bendera'], gerak: ['lb_gerak', 'lb_kanan', 'lb_kiri', 'lb_pergi', 'lb_hadap'], pena: 'semua', tampilan: ['lb_katakan'] },
  ulangi: { peristiwa: ['lb_bendera'], gerak: ['lb_gerak', 'lb_kanan', 'lb_kiri', 'lb_pergi', 'lb_hadap'], pena: 'semua', kontrol: ['lb_ulangi'], tampilan: ['lb_katakan'] },
  dasar: { peristiwa: ['lb_bendera', 'lb_tombol', 'lb_klik'], gerak: 'semua', tampilan: 'semua', suara: 'semua', pena: 'semua', kontrol: ['lb_tunggu', 'lb_ulangi', 'lb_selamanya'] },
  menengah: { peristiwa: 'semua', gerak: 'semua', tampilan: 'semua', suara: 'semua', pena: 'semua', kontrol: 'semua', indera: 'semua', operator: 'semua', variabel: 'semua' },
  akhir: { peristiwa: 'semua', gerak: 'semua', tampilan: 'semua', suara: 'semua', pena: 'semua', kontrol: 'semua', indera: 'semua', operator: 'semua', variabel: 'semua', daftar: 'semua', bloksaya: 'semua' }
};

function toolbox(tingkat) {
  const t = TINGKAT[tingkat] || TINGKAT.akhir;
  const contents = [];
  ['peristiwa', 'gerak', 'tampilan', 'suara', 'pena', 'kontrol', 'indera', 'operator', 'variabel', 'daftar', 'bloksaya'].forEach(k => {
    if (!t[k]) return;
    if (k === 'variabel') { contents.push({ kind: 'category', name: NAMA_KAT[k], categorystyle: k, custom: 'LB_VARIABEL' }); return; }
    if (k === 'daftar') { contents.push({ kind: 'category', name: NAMA_KAT[k], categorystyle: k, custom: 'LB_DAFTAR' }); return; }
    if (k === 'bloksaya') { contents.push({ kind: 'category', name: NAMA_KAT[k], categorystyle: k, custom: 'LB_BLOKSAYA' }); return; }
    const list = t[k] === 'semua' ? SET[k] : t[k];
    contents.push({ kind: 'category', name: NAMA_KAT[k], categorystyle: k, contents: list.map(s => {
      const [type, op] = s.split(':');
      if (type === 'lb_banding') { const x = T(type); x.fields = { OP: op }; return x; }
      if (type === 'lb_angka') return { kind: 'block', type, fields: { NUM: 10 } };
      if (type === 'lb_teks') return { kind: 'block', type, fields: { TEKS: 'teks' } };
      return T(type);
    }) });
  });
  return { kind: 'categoryToolbox', contents };
}

/* Isi kategori dinamis */
function varsOfType(ws, t) {
  const m = ws.getVariableMap ? ws.getVariableMap() : null;
  return (m && m.getVariablesOfType) ? m.getVariablesOfType(t) : ws.getVariablesOfType(t);
}
function flyoutVariabel(ws) {
  const out = [{ kind: 'button', text: 'Buat Variabel', callbackkey: 'LB_BUAT_VAR' }];
  const vs = varsOfType(ws, '').slice().sort((a, b) => a.getName().localeCompare(b.getName()));
  if (vs.length) {
    vs.forEach(v => out.push({ kind: 'block', type: 'lb_var', fields: { VAR: { id: v.getId() } } }));
    const f = { VAR: { id: vs[0].getId() } };
    out.push(Object.assign(T('lb_var_atur'), { fields: f }));
    out.push(Object.assign(T('lb_var_ubah'), { fields: f }));
  }
  return out;
}
function flyoutDaftar(ws) {
  const out = [{ kind: 'button', text: 'Buat Daftar', callbackkey: 'LB_BUAT_DAFTAR' }];
  const vs = varsOfType(ws, 'daftar').slice().sort((a, b) => a.getName().localeCompare(b.getName()));
  if (vs.length) {
    vs.forEach(v => out.push({ kind: 'block', type: 'lb_daftar_isi', fields: { DAFTAR: { id: v.getId() } } }));
    const f = { DAFTAR: { id: vs[0].getId() } };
    ['lb_daftar_tambah', 'lb_daftar_hapus', 'lb_daftar_kosong', 'lb_daftar_ganti', 'lb_daftar_item', 'lb_daftar_panjang', 'lb_daftar_berisi']
      .forEach(t => out.push(Object.assign(T(t), { fields: f })));
  }
  return out;
}
function flyoutBlokSaya(ws) {
  const out = [{ kind: 'button', text: 'Buat Blok Baru', callbackkey: 'LB_BUAT_BLOK' }];
  const defs = ws.getTopBlocks(false).filter(b => b.type === 'procedures_defnoreturn');
  defs.forEach(d => {
    const name = d.getFieldValue('NAME');
    const params = (d.getProcedureDef ? d.getProcedureDef()[1] : d.arguments_) || [];
    const blk = { kind: 'block', type: 'procedures_callnoreturn', extraState: { name, params } };
    if (params.length) {
      blk.inputs = {};
      params.forEach((p, i) => { blk.inputs['ARG' + i] = { shadow: { type: 'lb_angka', fields: { NUM: 10 } } }; });
    }
    out.push(blk);
  });
  defs.forEach(d => {
    (d.getVarModels ? d.getVarModels() : []).forEach(m => out.push({ kind: 'block', type: 'lb_var', fields: { VAR: { id: m.getId() } } }));
  });
  return out;
}

/* ---------- Generator kode ----------
   Setiap skrip menjadi fungsi generator (function*). Mesin menjalankan semua skrip
   bergiliran per bingkai (30 bingkai per detik), seperti Scratch. */
const G = new Blockly.Generator('LabBlok');
G.ORDER_ATOMIC = 0; G.ORDER_NONE = 99;
G.INDENT = '  ';
G.STATEMENT_PREFIX = 'yield* api.langkah(%1);\n';
G.scrub_ = function (block, code, thisOnly) {
  const next = block.nextConnection && block.nextConnection.targetBlock();
  return code + (thisOnly ? '' : G.blockToCode(next));
};
G.init = function () { G.kbParams = null; G.loopN = 0; };
G.finish = function (code) { return code; };
const q = s => JSON.stringify(String(s));
const val = (b, name, def) => G.valueToCode(b, name, G.ORDER_NONE) || (def === undefined ? '0' : def);
const body = (b, name) => G.statementToCode(b, name);
const R = code => [code, G.ORDER_ATOMIC];
const f = G.forBlock;

f.lb_angka = b => R(String(Number(b.getFieldValue('NUM')) || 0));
f.lb_teks = b => R(q(b.getFieldValue('TEKS')));

f.lb_siarkan = b => `api.siarkan(${q(b.getFieldValue('PESAN'))});\n`;
f.lb_siarkan_tunggu = b => `yield* api.siarkanTunggu(${q(b.getFieldValue('PESAN'))});\n`;

f.lb_gerak = b => `api.gerak(${val(b, 'LANGKAH')});\n`;
f.lb_kanan = b => `api.putar(${val(b, 'DERAJAT')});\n`;
f.lb_kiri = b => `api.putar(-api.num(${val(b, 'DERAJAT')}));\n`;
f.lb_pergi = b => `api.pergi(${val(b, 'X')}, ${val(b, 'Y')});\n`;
f.lb_luncur = b => `yield* api.luncur(${val(b, 'DETIK')}, ${val(b, 'X')}, ${val(b, 'Y')});\n`;
f.lb_hadap = b => `api.hadap(${val(b, 'ARAH')});\n`;
f.lb_ubah_x = b => `api.pergi(api.r.x + api.num(${val(b, 'NILAI')}), api.r.y);\n`;
f.lb_atur_x = b => `api.pergi(${val(b, 'NILAI')}, api.r.y);\n`;
f.lb_ubah_y = b => `api.pergi(api.r.x, api.r.y + api.num(${val(b, 'NILAI')}));\n`;
f.lb_atur_y = b => `api.pergi(api.r.x, ${val(b, 'NILAI')});\n`;
f.lb_pantul = () => `api.pantul();\n`;
f.lb_gaya_putar = b => `api.r.gaya = ${q(b.getFieldValue('GAYA'))};\n`;
f.lb_x = () => R('api.bulat6(api.r.x)');
f.lb_y = () => R('api.bulat6(api.r.y)');
f.lb_arah = () => R('api.bulat6(api.r.arah)');

f.lb_katakan_detik = b => `yield* api.katakanDetik(${val(b, 'TEKS', '""')}, ${val(b, 'DETIK')}, false);\n`;
f.lb_katakan = b => `api.katakan(${val(b, 'TEKS', '""')}, false);\n`;
f.lb_pikir = b => `api.katakan(${val(b, 'TEKS', '""')}, true);\n`;
f.lb_kostum = b => `api.kostum(${Number(b.getFieldValue('KOSTUM'))});\n`;
f.lb_kostum_lanjut = () => `api.kostum(api.r.kostum % 4 + 1);\n`;
f.lb_ukuran_ubah = b => `api.ukuran(api.r.ukuran + api.num(${val(b, 'NILAI')}));\n`;
f.lb_ukuran_atur = b => `api.ukuran(${val(b, 'NILAI')});\n`;
f.lb_tampil = () => `api.r.tampil = true;\n`;
f.lb_sembunyi = () => `api.r.tampil = false;\n`;
f.lb_nomor_kostum = () => R('api.r.kostum');
f.lb_ukuran = () => R('api.bulat6(api.r.ukuran)');

f.lb_suara = b => `api.suara(${q(b.getFieldValue('SUARA'))});\n`;
f.lb_nada = b => `yield* api.nada(${Number(b.getFieldValue('NADA'))}, ${val(b, 'DETIK')});\n`;

f.lb_hapus = () => `api.hapusGambar();\n`;
f.lb_pena_turun = () => `api.pena(true);\n`;
f.lb_pena_naik = () => `api.pena(false);\n`;
f.lb_warna_pena = b => `api.r.warna = ${q(b.getFieldValue('WARNA'))};\n`;
f.lb_tebal_pena = b => `api.r.tebal = Math.max(1, Math.min(50, api.num(${val(b, 'NILAI')})));\n`;

function loopVar() { G.loopN = (G.loopN || 0) + 1; return '_i' + G.loopN; }
f.lb_tunggu = b => `yield* api.tunggu(${val(b, 'DETIK')});\n`;
f.lb_ulangi = b => {
  const i = loopVar();
  return `for (let ${i} = 0, ${i}n = Math.round(api.num(${val(b, 'KALI')})); ${i} < ${i}n; ${i}++) {\n${body(b, 'DO')}  yield;\n}\n`;
};
f.lb_selamanya = b => `while (true) {\n${body(b, 'DO')}  yield;\n}\n`;
f.lb_jika = b => `if (api.bool(${val(b, 'SYARAT', 'false')})) {\n${body(b, 'DO')}}\n`;
f.lb_jika_lain = b => `if (api.bool(${val(b, 'SYARAT', 'false')})) {\n${body(b, 'DO')}} else {\n${body(b, 'ELSE')}}\n`;
f.lb_tunggu_sampai = b => `while (!api.bool(${val(b, 'SYARAT', 'false')})) yield;\n`;
f.lb_ulangi_sampai = b => `while (!api.bool(${val(b, 'SYARAT', 'false')})) {\n${body(b, 'DO')}  yield;\n}\n`;
f.lb_berhenti = b => b.getFieldValue('APA') === 'semua' ? `api.hentikanSemua();\nyield;\nreturn;\n` : `return;\n`;

f.lb_menyentuh = b => R(`api.menyentuh(${q(b.getFieldValue('BENDA'))})`);
f.lb_tanya = b => `yield* api.tanya(${val(b, 'TEKS', '""')});\n`;
f.lb_jawaban = () => R('api.jawaban');
f.lb_tombol_ditekan = b => R(`api.tombolDitekan(${q(b.getFieldValue('KUNCI'))})`);
f.lb_jarak = b => R(`api.jarak(${q(b.getFieldValue('BENDA'))})`);
f.lb_bintang_dapat = () => R('api.bintangDapat()');
f.lb_timer = () => R('api.timer()');
f.lb_reset_timer = () => `api.resetTimer();\n`;

f.lb_tambah = b => R(`api.op('+', ${val(b, 'A')}, ${val(b, 'B')})`);
f.lb_kurang = b => R(`api.op('-', ${val(b, 'A')}, ${val(b, 'B')})`);
f.lb_kali = b => R(`api.op('*', ${val(b, 'A')}, ${val(b, 'B')})`);
f.lb_bagi = b => R(`api.op('/', ${val(b, 'A')}, ${val(b, 'B')})`);
f.lb_acak = b => R(`api.acak(${val(b, 'A')}, ${val(b, 'B')})`);
f.lb_banding = b => R(`api.banding(${val(b, 'A', '""')}, ${q(b.getFieldValue('OP'))}, ${val(b, 'B', '""')})`);
f.lb_dan = b => R(`(api.bool(${val(b, 'A', 'false')}) && api.bool(${val(b, 'B', 'false')}))`);
f.lb_atau = b => R(`(api.bool(${val(b, 'A', 'false')}) || api.bool(${val(b, 'B', 'false')}))`);
f.lb_tidak = b => R(`(!api.bool(${val(b, 'A', 'false')}))`);
f.lb_gabung = b => R(`(api.teks(${val(b, 'A', '""')}) + api.teks(${val(b, 'B', '""')}))`);
f.lb_huruf = b => R(`api.huruf(${val(b, 'N')}, ${val(b, 'TEKS', '""')})`);
f.lb_panjang = b => R(`api.teks(${val(b, 'TEKS', '""')}).length`);
f.lb_berisi = b => R(`api.berisi(${val(b, 'A', '""')}, ${val(b, 'B', '""')})`);
f.lb_sisa = b => R(`api.sisa(${val(b, 'A')}, ${val(b, 'B')})`);
f.lb_bulat = b => R(`Math.round(api.num(${val(b, 'A')}))`);
f.lb_mat = b => R(`api.mat(${q(b.getFieldValue('FN'))}, ${val(b, 'A')})`);

function varName(b, field) { return b.getField(field).getText(); }
function isParam(name) { return G.kbParams && G.kbParams.indexOf(name) >= 0; }
f.lb_var = b => { const n = varName(b, 'VAR'); return R(isParam(n) ? `L[${q(n)}]` : `api.V[${q(n)}]`); };
f.lb_var_atur = b => {
  const n = varName(b, 'VAR'), v = val(b, 'NILAI', '0');
  return isParam(n) ? `L[${q(n)}] = ${v};\n` : `api.aturV(${q(n)}, ${v});\n`;
};
f.lb_var_ubah = b => {
  const n = varName(b, 'VAR'), v = val(b, 'NILAI', '0');
  return isParam(n) ? `L[${q(n)}] = api.num(L[${q(n)}]) + api.num(${v});\n` : `api.aturV(${q(n)}, api.num(api.V[${q(n)}]) + api.num(${v}));\n`;
};
const D = b => `api.daftar(${q(varName(b, 'DAFTAR'))})`;
f.lb_daftar_tambah = b => `${D(b)}.push(api.simpanNilai(${val(b, 'ITEM', '""')}));\n`;
f.lb_daftar_hapus = b => `api.hapusItem(${q(varName(b, 'DAFTAR'))}, ${val(b, 'N')});\n`;
f.lb_daftar_kosong = b => `${D(b)}.length = 0;\n`;
f.lb_daftar_ganti = b => `api.gantiItem(${q(varName(b, 'DAFTAR'))}, ${val(b, 'N')}, ${val(b, 'ITEM', '""')});\n`;
f.lb_daftar_item = b => R(`api.item(${q(varName(b, 'DAFTAR'))}, ${val(b, 'N')})`);
f.lb_daftar_panjang = b => R(`${D(b)}.length`);
f.lb_daftar_berisi = b => R(`api.daftarBerisi(${q(varName(b, 'DAFTAR'))}, ${val(b, 'ITEM', '""')})`);
f.lb_daftar_isi = b => R(`api.isiDaftar(${q(varName(b, 'DAFTAR'))})`);

f.procedures_callnoreturn = b => {
  const name = b.getFieldValue('NAME');
  const params = b.arguments_ || [];
  const obj = params.map((p, i) => `${q(p)}: api.simpanNilai(${val(b, 'ARG' + i, '""')})`).join(', ');
  return `yield* api.panggil(P, ${q(name)}, {${obj}});\n`;
};
f.procedures_defnoreturn = () => '';

/* Kompilasi ruang kerja → teks program JavaScript */
const HAT = { lb_bendera: 'bendera', lb_tombol: 'tombol', lb_klik: 'klik', lb_terima: 'pesan' };
function kompilasi(ws) {
  G.init(ws);
  const tops = ws.getTopBlocks(true);
  let src = '"use strict";\nconst P = {};\n';
  const skrip = [];
  let lepas = 0;
  const pakai = new Set();
  let jumlah = 0;
  let bersarang = false;
  const procNames = [];
  function catat(blk) {
    blk.getDescendants(false).forEach(d => {
      if (d.isShadow() || !d.isEnabled()) return;
      pakai.add(d.type); jumlah++;
      if (d.type === 'lb_ulangi' || d.type === 'lb_ulangi_sampai' || d.type === 'lb_selamanya') {
        const anak = d.getDescendants(false).filter(x => x !== d && (x.type === 'lb_ulangi' || x.type === 'lb_ulangi_sampai' || x.type === 'lb_selamanya'));
        if (anak.length) bersarang = true;
      }
    });
  }
  tops.forEach(t => {
    if (!t.isEnabled()) return;
    if (t.type === 'procedures_defnoreturn') {
      const name = t.getFieldValue('NAME');
      const params = ((t.getProcedureDef ? t.getProcedureDef()[1] : t.arguments_) || []).slice();
      G.kbParams = params;
      const isi = G.statementToCode(t, 'STACK');
      G.kbParams = null;
      src += `P[${q(name)}] = function* (L) {\n${isi}};\n`;
      procNames.push({ name, params: params.length });
      catat(t);
    }
  });
  tops.forEach(t => {
    if (!t.isEnabled()) return;
    if (HAT[t.type]) {
      const next = t.getNextBlock();
      const isi = next ? G.blockToCode(next) : '';
      let kunci = null;
      if (t.type === 'lb_tombol') kunci = t.getFieldValue('KUNCI');
      if (t.type === 'lb_terima') kunci = String(t.getFieldValue('PESAN')).trim().toLowerCase();
      skrip.push({ jenis: HAT[t.type], kunci, id: t.id, n: skrip.length });
      src += `S.push(function* () {\n${isi}});\n`;
      catat(t);
    } else if (t.type !== 'procedures_defnoreturn' && !t.outputConnection) {
      lepas++;
    } else if (t.outputConnection) {
      lepas++;
    }
  });
  const full = 'const S = [];\n' + src + 'return {S, P};';
  let fns;
  try { fns = (new Function('api', full)); } catch (e) { return { error: 'Program tidak bisa dibaca: ' + e.message, src: full }; }
  return { buat: fns, skrip, lepas, pakai, jumlah, bersarang, procs: procNames, src: full };
}

window.LB = window.LB || {};
Object.assign(window.LB, { varsOfType, TEMA, toolbox, flyoutVariabel, flyoutDaftar, flyoutBlokSaya, kompilasi, Pembuat, WARNA, KOSTUM, NADA, WARNA_PENA, NAMA_KAT, DEF_MAP });
})();
