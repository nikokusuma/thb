/* Kelas Juara — avatar siswa: Komo si komodo, Lumi si lumba-lumba, 30 monster lucu,
   dan semua barang toko. Semua digambar sendiri sebagai SVG (tanpa gambar dari luar). */
'use strict';

const _escAv = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
let _idAv = 0;
const _cerminAv = isi => `<g transform="translate(120 0) scale(-1 1)">${isi}</g>`; // gambar kiri → kanan

/* ---------------- warna (berlaku untuk semua karakter) ---------------- */
const WARNA_KOMO = {
  'w-hijau': ['#4caf50', '#2e7d32', '#dcedc8'], 'w-biru': ['#42a5f5', '#1565c0', '#d6ecff'], 'w-ungu': ['#ab47bc', '#6a1b9a', '#f1dcf5'],
  'w-oranye': ['#ffa726', '#d84315', '#ffe9c7'], 'w-merah': ['#ef5350', '#b71c1c', '#ffdede'], 'w-pink': ['#f48fb1', '#ad1457', '#fde7ef'],
  'w-emas': ['#fbc02d', '#a66d00', '#fff6c4']
};

/* ---------------- 30 monster: id, nama, harga, bentuk, warna (utama, gelap, terang), mata, hiasan kepala, mulut, pola, ekor, sayap, bonus ---------------- */
const MONSTER = [
  ['k-cilok', 'Cilok', 150, 'bulat', '#e8c48a', '#9a6b2f', '#fbe8c4', 'dua', 'tidak', 'lidah', 'bintik', '', '', 't-koki'],
  ['k-klepon', 'Klepon', 150, 'bulat', '#5cbf5a', '#2e7d32', '#eaf7dc', 'besar', 'daun', 'senyum', 'bintik-terang', '', '', 't-bunga'],
  ['k-bakpao', 'Bakpao', 150, 'bulat', '#f7f1e3', '#a8977a', '#ffffff', 'sipit', 'jambul', 'kucing', 'stempel', '', '', 't-pita'],
  ['k-getuk', 'Getuk', 160, 'kotak', '#f48fb1', '#ad1457', '#fde4ef', 'dua', 'telinga-bulat', 'gigi', 'garis', '', '', 'a-kalung-bunga'],
  ['k-serabi', 'Serabi', 160, 'kotak', '#f3d9a4', '#8a5a1f', '#fff3d6', 'kantuk', 'telinga', 'senyum', 'perut', '', '', 't-kupluk'],
  ['k-onde', 'Onde', 170, 'bulat', '#e9b44c', '#a06a12', '#fbe3a6', 'besar', 'antena1', 'o', 'bintik-terang', '', '', 't-antena-bintang'],
  ['k-cimol', 'Cimol', 170, 'awan', '#fff1b8', '#c79a1c', '#fffbe6', 'besar', 'tidak', 'lebar', '', '', '', 'a-kipas'],
  ['k-dawet', 'Dawet', 180, 'hantu', '#9be0b5', '#2f8a5b', '#eafff2', 'dua', 'antena', 'lidah', 'bintik', '', '', 'a-gelembung'],
  ['k-wingko', 'Wingko', 190, 'kotak', '#d9a441', '#7a5310', '#f9e2b0', 'kantuk', 'jambul', 'kucing', 'perut', '', '', 'a-kacamata-hitam'],
  ['k-lemper', 'Lemper', 200, 'lonjong', '#7cb342', '#33691e', '#f1f8e9', 'tiga', 'daun', 'taring', 'garis', '', '', 't-udeng'],
  ['k-bolu', 'Bolu', 200, 'tetes', '#ffd54f', '#c79100', '#fff8d6', 'besar', 'telinga-panjang', 'senyum', 'garis', '', '', 't-pesta'],
  ['k-putu', 'Putu', 200, 'lonjong', '#4db6ac', '#00695c', '#e0f7f4', 'dua', 'antena1', 'o', '', 'bulat', '', 'a-angklung'],
  ['k-cendol', 'Cendol', 210, 'hantu', '#8bd36b', '#3c7f22', '#f0ffe6', 'beda', 'tidak', 'lidah', 'bintik', '', '', 'a-es-krim'],
  ['k-combro', 'Combro', 220, 'tetes', '#e0893a', '#8a3f0a', '#ffd9b0', 'satu', 'tanduk', 'taring', 'bintik', 'iblis', '', 't-tanduk-pelangi'],
  ['k-lupis', 'Lupis', 220, 'segitiga', '#81c784', '#2e7d32', '#f1fff0', 'besar', 'tidak', 'kucing', 'perut', '', '', 'a-permen'],
  ['k-kerupuk', 'Kerupuk', 230, 'awan', '#ffe7c2', '#b0702a', '#fffaf0', 'tiga', 'duri', 'lebar', '', '', '', 't-helm-proyek'],
  ['k-rengginang', 'Rengginang', 230, 'awan', '#f5e6c8', '#9c7a3c', '#fffdf5', 'sipit', 'telinga-bulat', 'gigi', 'bintik', '', '', 't-baling'],
  ['k-apem', 'Apem', 240, 'bulat', '#ffd6e0', '#c2185b', '#fff5f8', 'dua', 'tidak', 'senyum', 'perut', '', '', 't-telinga-kucing'],
  ['k-bakwan', 'Bakwan', 250, 'awan', '#f2b84b', '#8d5a00', '#ffe9b3', 'beda', 'duri', 'taring', 'bintik', '', '', 'a-kumis'],
  ['k-pempek', 'Pempek', 260, 'lonjong', '#f3e3c3', '#8a6d3b', '#fffaf0', 'kantuk', 'sirip', 'o', '', '', '', 't-bajak'],
  ['k-lontong', 'Lontong', 260, 'lonjong', '#9ccc65', '#558b2f', '#ffffff', 'dua', 'daun', 'senyum', 'garis', '', '', 'a-kalung-mutiara'],
  ['k-martabak', 'Martabak', 280, 'kotak', '#f0a03c', '#9c4a00', '#ffe0b2', 'satu', 'antena', 'lebar', 'garis', 'naga', '', 'a-jubah'],
  ['k-risol', 'Risol', 280, 'kacang', '#e8a25a', '#8a4b0e', '#ffe3c2', 'besar', 'telinga-panjang', 'gigi', 'bintik', 'bulat', '', 'a-balon'],
  ['k-kroket', 'Kroket', 300, 'tetes', '#c98a3e', '#6d4310', '#f7d9a8', 'tiga', 'tanduk', 'lidah', 'bintik', 'iblis', 'kelelawar', 't-penyihir'],
  ['k-pastel', 'Pastel', 300, 'segitiga', '#f0c05a', '#a36b00', '#fff0c4', 'satu', 'antena1', 'taring', 'garis', '', '', 'a-monokel'],
  ['k-siomay', 'Siomay', 320, 'bulat', '#d1c4e9', '#5e35b1', '#f3effa', 'dua', 'jambul', 'lebar', 'perut', '', '', 'a-sayap-kupu'],
  ['k-batagor', 'Batagor', 340, 'kotak', '#64b5f6', '#1565c0', '#e3f2fd', 'beda', 'tanduk', 'taring', 'bintik', 'naga', '', 't-headphone'],
  ['k-molen', 'Molen', 360, 'lonjong', '#ffb74d', '#e65100', '#fff3e0', 'sipit', 'antena', 'kucing', 'garis', '', 'kelelawar', 't-halo'],
  ['k-gemblong', 'Gemblong', 400, 'hantu', '#b39ddb', '#4527a0', '#ede7f6', 'satu', 'tanduk1', 'senyum', 'bintik-terang', '', '', 'a-tongkat-sihir'],
  ['k-dodol', 'Dodol', 450, 'tetes', '#8d6e63', '#3e2723', '#d7ccc8', 'tiga', 'duri', 'lebar', 'perut', 'naga', 'kelelawar', 'a-kacamata-bintang']
].map(([id, nama, harga, bentuk, u, g, p, mata, kepala, mulut, pola, ekor, sayap, bonus]) => ({ id, nama, harga, bentuk, warna: [u, g, p], mata, kepala, mulut, pola, ekor, sayap, bonus }));
const MONSTER_ID = Object.fromEntries(MONSTER.map(m => [m.id, m]));

/* ---------------- katalog toko (sama dengan tabel kj_barang) ---------------- */
const KATALOG = [
  ['k-komo', 'Komo si Komodo', 'karakter', 0], ['k-lumba', 'Lumi si Lumba-lumba', 'karakter', 0],
  ...MONSTER.map(m => [m.id, 'Monster ' + m.nama, 'karakter', m.harga, m.bonus]),
  ['w-hijau', 'Hijau Komodo', 'warna', 0], ['w-biru', 'Biru Laut', 'warna', 40], ['w-ungu', 'Ungu Anggrek', 'warna', 60], ['w-oranye', 'Oranye Jeruk', 'warna', 60],
  ['w-merah', 'Merah Cabai', 'warna', 80], ['w-pink', 'Merah Muda', 'warna', 80], ['w-emas', 'Emas Juara', 'warna', 400],
  ['t-pet', 'Topi Pet', 'topi', 60], ['t-caping', 'Caping Sawah', 'topi', 80], ['t-peci', 'Peci Hitam', 'topi', 100], ['t-blangkon', 'Blangkon', 'topi', 120],
  ['t-toga', 'Topi Toga', 'topi', 200], ['t-astronot', 'Helm Astronot', 'topi', 300], ['t-mahkota', 'Mahkota Juara', 'topi', 500],
  ['t-kupluk', 'Kupluk Rajut', 'topi', 80], ['t-pita', 'Pita Besar', 'topi', 80], ['t-pesta', 'Topi Pesta', 'topi', 90], ['t-telinga-kucing', 'Bando Telinga Kucing', 'topi', 90],
  ['t-helm-proyek', 'Helm Proyek', 'topi', 90], ['t-koki', 'Topi Koki', 'topi', 100], ['t-bunga', 'Mahkota Bunga', 'topi', 100], ['t-baling', 'Topi Baling-baling', 'topi', 110],
  ['t-antena-bintang', 'Bando Antena Bintang', 'topi', 120], ['t-udeng', 'Udeng Bali', 'topi', 120], ['t-headphone', 'Headphone', 'topi', 130],
  ['t-tanduk-pelangi', 'Bando Tanduk Pelangi', 'topi', 140], ['t-bajak', 'Topi Bajak Laut', 'topi', 150], ['t-penyihir', 'Topi Penyihir', 'topi', 160], ['t-halo', 'Lingkaran Cahaya', 'topi', 180],
  ['a-kacamata', 'Kacamata Bulat', 'aksesori', 50], ['a-dasi', 'Dasi Kupu-kupu', 'aksesori', 60], ['a-buku', 'Buku Ajaib', 'aksesori', 70], ['a-syal', 'Syal Batik', 'aksesori', 90],
  ['a-ransel', 'Ransel Petualang', 'aksesori', 110], ['a-medali', 'Medali Emas', 'aksesori', 250],
  ['a-permen', 'Permen Lolipop', 'aksesori', 60], ['a-kumis', 'Kumis Tebal', 'aksesori', 70], ['a-balon', 'Balon Merah', 'aksesori', 70], ['a-es-krim', 'Es Krim', 'aksesori', 70],
  ['a-kipas', 'Kipas Batik', 'aksesori', 80], ['a-kacamata-hitam', 'Kacamata Hitam', 'aksesori', 90], ['a-gelembung', 'Gelembung Sabun', 'aksesori', 90], ['a-kalung-bunga', 'Kalung Melati', 'aksesori', 90],
  ['a-monokel', 'Monokel', 'aksesori', 100], ['a-kacamata-bintang', 'Kacamata Bintang', 'aksesori', 110], ['a-angklung', 'Angklung', 'aksesori', 110], ['a-kalung-mutiara', 'Kalung Mutiara', 'aksesori', 120],
  ['a-tongkat-sihir', 'Tongkat Sihir', 'aksesori', 140], ['a-jubah', 'Jubah Pahlawan', 'aksesori', 160], ['a-sayap-kupu', 'Sayap Kupu-kupu', 'aksesori', 170],
  ['l-kelas', 'Ruang Kelas', 'latar', 60], ['l-taman', 'Taman Bunga', 'latar', 80], ['l-pantai', 'Pantai Kuta', 'latar', 120], ['l-gunung', 'Gunung Merbabu', 'latar', 120], ['l-angkasa', 'Luar Angkasa', 'latar', 200]
].map(([id, nama, jenis, harga, bonus]) => ({ id, nama, jenis, harga, bonus: bonus || null }));

/* ---------------- latar ---------------- */
function latarKomo(id) {
  switch (id) {
    case 'l-kelas': return '<rect width="120" height="120" fill="#fff8e1"/><rect x="14" y="12" width="92" height="44" rx="3" fill="#2e5e3a" stroke="#8d6e63" stroke-width="4"/><text x="24" y="40" font-size="13" fill="#fff" font-family="sans-serif">1+2=3</text><rect y="100" width="120" height="20" fill="#bcaaa4"/>';
    case 'l-taman': return '<rect width="120" height="120" fill="#c8f0ff"/><circle cx="98" cy="20" r="10" fill="#ffd54f"/><rect y="88" width="120" height="32" fill="#8bc34a"/>' + [12, 30, 92, 108].map((x, i) => `<circle cx="${x}" cy="${96 + (i % 2) * 6}" r="4" fill="${['#e91e63', '#ffeb3b', '#ff5722', '#9c27b0'][i]}"/>`).join('');
    case 'l-pantai': return '<rect width="120" height="120" fill="#b3e5fc"/><circle cx="20" cy="20" r="9" fill="#ffee58"/><rect y="74" width="120" height="22" fill="#29b6f6"/><path d="M0 80 q10 -5 20 0 t20 0 t20 0 t20 0 t20 0 t20 0" stroke="#e1f5fe" stroke-width="2" fill="none"/><rect y="96" width="120" height="24" fill="#ffe0a3"/>';
    case 'l-gunung': return '<rect width="120" height="120" fill="#dff3ff"/><path d="M-5 100 L35 40 L60 75 L85 30 L130 100 Z" fill="#78909c"/><path d="M85 30 L94 44 L78 44 Z M35 40 L42 51 L28 51 Z" fill="#fff"/><rect y="96" width="120" height="24" fill="#66bb6a"/>';
    case 'l-angkasa': return '<rect width="120" height="120" fill="#1a1f4b"/>' + [[12, 14], [100, 18], [30, 40], [88, 52], [16, 80], [108, 90], [60, 10]].map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="1.6" fill="#fff"/>`).join('') + '<circle cx="98" cy="30" r="10" fill="#ff8a65"/><ellipse cx="98" cy="30" rx="16" ry="4" fill="none" stroke="#ffccbc" stroke-width="2"/>';
    default: return '<rect width="120" height="120" fill="#e7f0ff"/>';
  }
}

/* ---------------- bagian wajah bersama ---------------- */
const _PUPIL = '#1f2937';
function _mataAv(jenis, y, g, u) {
  const bola = (x, r = 8.5, pr = 4.6) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff"/><circle cx="${x + 1.2}" cy="${y + 1}" r="${pr}" fill="${_PUPIL}"/><circle cx="${x + 2.6}" cy="${y - 0.8}" r="${pr * 0.36}" fill="#fff"/>`;
  switch (jenis) {
    case 'besar': return [48, 72].map(x => `<circle cx="${x}" cy="${y}" r="10" fill="#fff"/><circle cx="${x + 1}" cy="${y + 1.2}" r="6.4" fill="${_PUPIL}"/><circle cx="${x + 3.4}" cy="${y - 1.4}" r="2.4" fill="#fff"/><circle cx="${x - 1.6}" cy="${y + 3.6}" r="1.2" fill="#fff"/>`).join('');
    case 'satu': return `<circle cx="60" cy="${y}" r="14" fill="#fff"/><circle cx="61.5" cy="${y + 1.5}" r="8" fill="${_PUPIL}"/><circle cx="65" cy="${y - 2.2}" r="3" fill="#fff"/><circle cx="58" cy="${y + 5}" r="1.4" fill="#fff"/><path d="M46 ${y - 15} Q60 ${y - 22} 74 ${y - 15}" stroke="${g}" stroke-width="2.4" fill="none" stroke-linecap="round"/>`;
    case 'tiga': return bola(48) + bola(72) + `<circle cx="60" cy="${y - 15}" r="5.5" fill="#fff"/><circle cx="60.6" cy="${y - 14.4}" r="3" fill="${_PUPIL}"/><circle cx="61.6" cy="${y - 15.6}" r="1" fill="#fff"/>`;
    case 'sipit': return [48, 72].map(x => `<path d="M${x - 7} ${y + 2} Q${x} ${y - 7} ${x + 7} ${y + 2}" stroke="${_PUPIL}" stroke-width="3" fill="none" stroke-linecap="round"/>`).join('');
    case 'kantuk': return [48, 72].map(x => `<circle cx="${x}" cy="${y}" r="8.5" fill="#fff"/><circle cx="${x + 1}" cy="${y + 2.4}" r="4.4" fill="${_PUPIL}"/><path d="M${x - 9} ${y} A9 9 0 0 1 ${x + 9} ${y} Z" fill="${u}"/><path d="M${x - 8.5} ${y} H${x + 8.5}" stroke="${g}" stroke-width="2" stroke-linecap="round"/>`).join('');
    case 'beda': return `<circle cx="47" cy="${y}" r="10.5" fill="#fff"/><circle cx="48" cy="${y + 1}" r="6" fill="${_PUPIL}"/><circle cx="50.5" cy="${y - 1.6}" r="2.2" fill="#fff"/>` + bola(73, 6.2, 3.4);
    default: return bola(48) + bola(72);
  }
}
function _mulutAv(jenis, y, g) {
  const garis = `stroke="${g}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"`;
  switch (jenis) {
    case 'taring': return `<path d="M50 ${y} Q60 ${y + 8} 70 ${y}" ${garis}/><path d="M53.5 ${y + 2.4} l2 4.6 l2 -3.2 Z M66.5 ${y + 2.4} l-2 4.6 l-2 -3.2 Z" fill="#fff" stroke="${g}" stroke-width=".8"/>`;
    case 'lidah': return `<path d="M51 ${y - 1} Q60 ${y + 12} 69 ${y - 1} Z" fill="#5b1f2a"/><path d="M55 ${y + 4} Q60 ${y + 11} 65 ${y + 4} Q60 ${y + 1} 55 ${y + 4} Z" fill="#ff7a93"/>`;
    case 'o': return `<ellipse cx="60" cy="${y + 2}" rx="4.6" ry="5.6" fill="#5b1f2a"/><ellipse cx="60" cy="${y + 4}" rx="2.6" ry="2.2" fill="#ff7a93"/>`;
    case 'gigi': return `<path d="M50 ${y} Q60 ${y + 8} 70 ${y}" ${garis}/><rect x="57.4" y="${y + 3}" width="5.2" height="5" rx="1" fill="#fff" stroke="${g}" stroke-width=".9"/>`;
    case 'lebar': return `<path d="M47 ${y - 2} Q60 ${y + 16} 73 ${y - 2} Z" fill="#5b1f2a"/><path d="M48.5 ${y - 1.2} L71.5 ${y - 1.2} L70 ${y + 2.6} L50 ${y + 2.6} Z" fill="#fff"/><path d="M53 ${y + 8} Q60 ${y + 12} 67 ${y + 8} Q60 ${y + 5} 53 ${y + 8} Z" fill="#ff7a93"/>`;
    case 'kucing': return `<path d="M51 ${y} Q55.5 ${y + 5} 60 ${y} Q64.5 ${y + 5} 69 ${y}" ${garis}/>`;
    default: return `<path d="M51 ${y} Q60 ${y + 7} 69 ${y}" ${garis}/>`;
  }
}
const _pipiAv = (y, dx = 22) => `<circle cx="${60 - dx}" cy="${y}" r="4.2" fill="#ff8a80" opacity=".45"/><circle cx="${60 + dx}" cy="${y}" r="4.2" fill="#ff8a80" opacity=".45"/>`;

/* ---------------- Komo ---------------- */
function gambarKomo([u, g, p]) {
  return {
    belakang: `<path d="M80 96 Q108 100 106 80 Q105 70 96 72" stroke="${u}" stroke-width="9" fill="none" stroke-linecap="round"/>`,
    badan: `<ellipse cx="60" cy="90" rx="27" ry="22" fill="${u}"/><ellipse cx="60" cy="94" rx="16" ry="14" fill="${p}"/>
  <ellipse cx="44" cy="110" rx="10" ry="5" fill="${g}"/><ellipse cx="76" cy="110" rx="10" ry="5" fill="${g}"/>
  <ellipse cx="35" cy="88" rx="6" ry="9" fill="${u}" transform="rotate(25 35 88)"/><ellipse cx="85" cy="88" rx="6" ry="9" fill="${u}" transform="rotate(-25 85 88)"/>
  <circle cx="70" cy="84" r="2.2" fill="${g}" opacity=".35"/><circle cx="50" cy="100" r="2" fill="${g}" opacity=".35"/>
  <ellipse cx="60" cy="52" rx="31" ry="26" fill="${u}"/>
  <circle cx="51" cy="31" r="2.6" fill="${g}" opacity=".35"/><circle cx="63" cy="29" r="2.2" fill="${g}" opacity=".35"/><circle cx="71" cy="34" r="2" fill="${g}" opacity=".35"/>
  <ellipse cx="60" cy="63" rx="21" ry="11" fill="${p}"/>
  <circle cx="54" cy="59" r="1.6" fill="${g}"/><circle cx="66" cy="59" r="1.6" fill="${g}"/>
  ${_mataAv('dua', 46, g, u)}
  <path d="M51 66 Q60 73 69 66" stroke="${g}" stroke-width="2.4" fill="none" stroke-linecap="round"/>
  <circle cx="38" cy="58" r="4" fill="#ff8a80" opacity=".45"/><circle cx="82" cy="58" r="4" fill="#ff8a80" opacity=".45"/>`,
    a: { kepala: 0, mata: 46, mulut: 66, leher: 74, tangan: [85, 88], helm: [60, 52, 36] }
  };
}

/* ---------------- Lumi si lumba-lumba ---------------- */
const WARNA_LUMBA = ['#5aa9e6', '#2b6cb0', '#e8f6ff'];
function gambarLumba([u, g, p]) {
  return {
    belakang: `<path d="M57 30 Q61 6 82 8 Q71 15 72 32 Z" fill="${g}"/>
  <path d="M76 100 Q94 102 99 86" stroke="${u}" stroke-width="10" fill="none" stroke-linecap="round"/>
  <path d="M99 87 Q101 70 115 70 Q109 79 104 86 Q114 90 116 101 Q104 98 99 87 Z" fill="${g}"/>`,
    badan: `<path d="M60 22 C87 22 96 47 92 72 C89 96 76 112 60 112 C44 112 31 96 28 72 C24 47 33 22 60 22 Z" fill="${u}"/>
  <path d="M38 76 Q60 68 82 76 Q84 99 60 109 Q36 99 38 76 Z" fill="${p}"/>
  <ellipse cx="45" cy="33" rx="10" ry="5" fill="#fff" opacity=".3" transform="rotate(-24 45 33)"/>
  <ellipse cx="60" cy="28.5" rx="3" ry="1.5" fill="${g}" opacity=".7"/>
  <ellipse cx="29" cy="85" rx="6.5" ry="13" fill="${g}" transform="rotate(38 29 85)"/><ellipse cx="91" cy="85" rx="6.5" ry="13" fill="${g}" transform="rotate(-38 91 85)"/>
  ${_mataAv('besar', 46, g, u)}
  <ellipse cx="60" cy="66.5" rx="12.5" ry="6" fill="${g}" opacity=".22"/>
  <ellipse cx="60" cy="62.5" rx="12.5" ry="7.5" fill="${u}"/><ellipse cx="60" cy="61.5" rx="11" ry="6" fill="#fff" opacity=".22"/>
  <ellipse cx="56" cy="59.5" rx="4" ry="1.8" fill="#fff" opacity=".55"/>
  <path d="M47 66.5 Q60 76 73 66.5" stroke="${g}" stroke-width="2.2" fill="none" stroke-linecap="round"/>
  <path d="M55.5 70.4 Q60 74.6 64.5 70.4 Q60 72 55.5 70.4 Z" fill="#ff8fa8"/>
  <circle cx="35" cy="59" r="4.6" fill="#ff7aa8" opacity=".5"/><circle cx="85" cy="59" r="4.6" fill="#ff7aa8" opacity=".5"/>`,
    a: { kepala: -2, mata: 46, mulut: 66, leher: 80, tangan: [92, 86], helm: [60, 56, 40] }
  };
}

/* ---------------- monster ---------------- */
const BENTUK_AV = {
  // atas, mata, mulut, leher, bawah, lebar kepala (setengah) dekat puncak, tangan kanan, helm
  bulat:    { atas: 34, mata: 60, mulut: 77, leher: 93, bawah: 108, wt: 27, lengan: 80, lx: 24, helm: [60, 70, 44], gambar: f => `<ellipse cx="60" cy="71" rx="38" ry="37" ${f}/>` },
  lonjong:  { atas: 22, mata: 46, mulut: 63, leher: 82, bawah: 110, wt: 20, lengan: 76, lx: 32, helm: [60, 58, 40], gambar: f => `<ellipse cx="60" cy="66" rx="30" ry="44" ${f}/>` },
  kotak:    { atas: 28, mata: 54, mulut: 71, leher: 88, bawah: 108, wt: 28, lengan: 78, lx: 24, helm: [60, 66, 44], gambar: f => `<rect x="24" y="28" width="72" height="80" rx="26" ${f}/>` },
  tetes:    { atas: 24, mata: 58, mulut: 75, leher: 90, bawah: 112, wt: 15, lengan: 86, lx: 26, helm: [60, 68, 44], gambar: f => `<path d="M60 24 C80 24 91 50 95 76 C99 104 82 112 60 112 C38 112 21 104 25 76 C29 50 40 24 60 24 Z" ${f}/>` },
  hantu:    { atas: 22, mata: 50, mulut: 67, leher: 84, bawah: 106, wt: 24, lengan: 74, lx: 28, helm: [60, 62, 42], kaki: false,
              gambar: f => `<path d="M26 58 C26 34 42 22 60 22 C78 22 94 34 94 58 L94 104 Q88 112 82 104 Q76 96 70 104 Q64 112 58 104 Q52 96 46 104 Q40 112 34 104 Q28 96 26 104 Z" ${f}/>` },
  awan:     { atas: 28, mata: 62, mulut: 79, leher: 94, bawah: 108, wt: 24, lengan: 82, lx: 22, helm: [60, 70, 46],
              gambar: f => `<circle cx="60" cy="70" r="33" ${f}/>` + Array.from({ length: 14 }, (_, i) => { const s = i / 14 * Math.PI * 2; return `<circle cx="${(60 + Math.cos(s) * 33).toFixed(1)}" cy="${(70 + Math.sin(s) * 33).toFixed(1)}" r="9.5" ${f}/>`; }).join('') },
  segitiga: { atas: 22, mata: 70, mulut: 86, leher: 98, bawah: 110, wt: 8, lengan: 92, lx: 28, helm: [60, 76, 44], topiTurun: 12,
              gambar: f => `<path d="M60 22 Q67 22 72 32 L99 92 Q105 110 86 110 L34 110 Q15 110 21 92 L48 32 Q53 22 60 22 Z" ${f}/>` },
  kacang:   { atas: 25, mata: 47, mulut: 63, leher: 76, bawah: 110, wt: 20, lengan: 88, lx: 36, helm: [60, 54, 38],
              gambar: f => `<ellipse cx="60" cy="92" rx="25" ry="20" ${f}/><ellipse cx="60" cy="51" rx="30" ry="26" ${f}/>` }
};
function _hiasanKepala(jenis, t, wt, u, g, p) {
  const kiri = s => s + _cerminAv(s);
  switch (jenis) {
    case 'tanduk': return kiri(`<path d="M${60 - wt + 8} ${t + 12} Q${60 - wt - 2} ${t - 2} ${60 - wt + 2} ${t - 14} Q${60 - wt + 10} ${t - 4} ${60 - wt + 16} ${t + 8} Z" fill="#fff3d6" stroke="${g}" stroke-width="1.6"/>`);
    case 'tanduk1': return `<path d="M53 ${t + 8} L60 ${t - 22} L67 ${t + 8} Z" fill="#ffe082" stroke="#e0a000" stroke-width="1.4"/><path d="M56 ${t - 2} L64 ${t - 5} M55 ${t + 5} L65 ${t + 1} M57.5 ${t - 9} L62.5 ${t - 11}" stroke="#e0a000" stroke-width="1.4"/>`;
    case 'antena': return kiri(`<path d="M${60 - 8} ${t + 6} Q${60 - 12} ${t - 6} ${60 - 18} ${t - 14}" stroke="${g}" stroke-width="3" fill="none" stroke-linecap="round"/><circle cx="${60 - 19}" cy="${t - 16}" r="5" fill="#ff8a65" stroke="${g}" stroke-width="1.4"/><circle cx="${60 - 20.5}" cy="${t - 17.5}" r="1.5" fill="#fff"/>`);
    case 'antena1': return `<path d="M60 ${t + 6} Q67 ${t - 6} 61 ${t - 16}" stroke="${g}" stroke-width="3" fill="none" stroke-linecap="round"/><circle cx="61" cy="${t - 18}" r="5.5" fill="#ffd54f" stroke="${g}" stroke-width="1.4"/><circle cx="59.5" cy="${t - 19.5}" r="1.6" fill="#fff"/>`;
    case 'telinga': return kiri(`<path d="M${60 - wt - 4} ${t + 22} L${60 - wt - 2} ${t - 8} L${60 - wt + 18} ${t + 10} Z" fill="${u}" stroke="${g}" stroke-width="1.4" stroke-linejoin="round"/><path d="M${60 - wt + 1} ${t + 16} L${60 - wt + 1} ${t + 1} L${60 - wt + 11} ${t + 11} Z" fill="${p}"/>`);
    case 'telinga-bulat': return kiri(`<circle cx="${60 - wt + 2}" cy="${t + 6}" r="10" fill="${u}" stroke="${g}" stroke-width="1.4"/><circle cx="${60 - wt + 2}" cy="${t + 6}" r="5" fill="${p}"/>`);
    case 'telinga-panjang': return kiri(`<ellipse cx="${60 - 12}" cy="${t - 10}" rx="7.5" ry="19" fill="${u}" stroke="${g}" stroke-width="1.4" transform="rotate(-14 ${60 - 12} ${t - 10})"/><ellipse cx="${60 - 12}" cy="${t - 9}" rx="3.6" ry="13" fill="${p}" transform="rotate(-14 ${60 - 12} ${t - 9})"/>`);
    case 'jambul': return `<circle cx="53" cy="${t + 1}" r="6.5" fill="${g}"/><circle cx="60" cy="${t - 4}" r="7.5" fill="${g}"/><circle cx="67" cy="${t + 1}" r="6.5" fill="${g}"/><path d="M60 ${t - 11} q4 -6 9 -4" stroke="${g}" stroke-width="2.6" fill="none" stroke-linecap="round"/>`;
    case 'duri': return [-20, -10, 0, 10, 20].filter(dx => Math.abs(dx) <= wt + 4).map(dx => `<path d="M${60 + dx - 6} ${t + 8 + Math.abs(dx) * 0.25} L${60 + dx} ${t - 9 + Math.abs(dx) * 0.3} L${60 + dx + 6} ${t + 8 + Math.abs(dx) * 0.25} Z" fill="${g}" stroke="${g}" stroke-width="1" stroke-linejoin="round"/>`).join('');
    case 'daun': return `<path d="M60 ${t + 4} L60 ${t - 8}" stroke="#2e7d32" stroke-width="2.6" stroke-linecap="round"/><ellipse cx="52.5" cy="${t - 11}" rx="8" ry="4.2" fill="#66bb6a" transform="rotate(-28 52.5 ${t - 11})"/><ellipse cx="67.5" cy="${t - 13}" rx="8.5" ry="4.4" fill="#43a047" transform="rotate(24 67.5 ${t - 13})"/>`;
    case 'sirip': return `<path d="M46 ${t + 10} Q50 ${t - 18} 72 ${t - 10} Q66 ${t} 76 ${t + 10} Z" fill="${g}"/>`;
    default: return '';
  }
}
function _polaAv(jenis, d, u, g, p, idK) {
  const { atas: t, bawah: b, mata: m } = d;
  switch (jenis) {
    case 'bintik': case 'bintik-terang': {
      const w = jenis === 'bintik' ? `fill="${g}" opacity=".26"` : `fill="#fffdf2" opacity=".85"`;
      return `<g clip-path="url(#${idK})">` + [[36, t + 14, 4.5], [84, t + 18, 3.6], [28, m + 16, 3.4], [92, m + 10, 4.2], [42, b - 12, 3.4], [80, b - 14, 4.4], [60, t + 6, 3], [70, b - 26, 2.6]]
        .map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" ${w}/>`).join('') + '</g>';
    }
    case 'garis': return `<g clip-path="url(#${idK})" fill="none" stroke="${g}" stroke-width="5" opacity=".22">` +
      [t + 8, b - 26, b - 12].map(y => `<path d="M10 ${y} Q35 ${y - 6} 60 ${y} T110 ${y}"/>`).join('') + '</g>';
    case 'perut': return `<ellipse cx="60" cy="${(d.mulut + b) / 2 + 4}" rx="20" ry="${Math.max(10, (b - d.mulut) / 2 - 2)}" fill="${p}"/>`;
    case 'stempel': return `<circle cx="60" cy="${t + 10}" r="3.4" fill="#e53935"/>`;
    default: return '';
  }
}
function _ekorAv(jenis, b, u, g, p) {
  switch (jenis) {
    case 'iblis': return `<path d="M80 ${b - 12} Q104 ${b - 8} 102 ${b - 30}" stroke="${g}" stroke-width="4.5" fill="none" stroke-linecap="round"/><path d="M95 ${b - 30} L103 ${b - 42} L109 ${b - 28} Z" fill="${g}"/>`;
    case 'bulat': return `<circle cx="92" cy="${b - 10}" r="8.5" fill="${p}" stroke="${g}" stroke-width="1.4"/>`;
    case 'naga': return `<path d="M78 ${b - 8} Q100 ${b - 2} 108 ${b - 22}" stroke="${u}" stroke-width="10" fill="none" stroke-linecap="round"/>` +
      [[90, b - 9], [99, b - 13], [105, b - 21]].map(([x, y]) => `<path d="M${x - 4} ${y - 3} L${x + 1} ${y - 12} L${x + 4} ${y - 2} Z" fill="${g}"/>`).join('');
    default: return '';
  }
}
function gambarMonster(m, pal) {
  const [u, g, p] = pal, d = BENTUK_AV[m.bentuk] || BENTUK_AV.bulat, idK = 'mk' + (++_idAv);
  const isi = `fill="${u}"`;
  const lengan = `<ellipse cx="${d.lx}" cy="${d.lengan}" rx="6.5" ry="9.5" fill="${u}" stroke="${g}" stroke-width="1.2" transform="rotate(28 ${d.lx} ${d.lengan})"/>`;
  const kaki = d.kaki === false ? '' : `<ellipse cx="45" cy="${d.bawah}" rx="10" ry="5.2" fill="${g}"/><ellipse cx="75" cy="${d.bawah}" rx="10" ry="5.2" fill="${g}"/>`;
  const sayap = m.sayap === 'kelelawar' ? [0, 1].map(k => {
    const s = `<path d="M40 ${d.leher - 10} L10 ${d.leher - 30} L14 ${d.leher - 18} L4 ${d.leher - 14} L14 ${d.leher - 6} L6 ${d.leher + 2} L36 ${d.leher + 2} Z" fill="${g}" stroke="${g}" stroke-width="1.4" stroke-linejoin="round"/>`;
    return k ? _cerminAv(s) : s;
  }).join('') : '';
  return {
    belakang: sayap + _ekorAv(m.ekor, d.bawah, u, g, p) + _hiasanKepala(m.kepala, d.atas, d.wt, u, g, p) + lengan + _cerminAv(lengan),
    badan: `<defs><clipPath id="${idK}">${d.gambar('')}</clipPath></defs>${d.gambar(isi)}
  ${_polaAv(m.pola, d, u, g, p, idK)}
  <ellipse cx="${60 - 14}" cy="${d.atas + 12}" rx="9" ry="4.5" fill="#fff" opacity=".28" transform="rotate(-24 ${60 - 14} ${d.atas + 12})"/>
  ${kaki}${_mataAv(m.mata, d.mata, g, u)}${_mulutAv(m.mulut, d.mulut, g)}${_pipiAv(d.mulut - 5, m.mata === 'satu' ? 24 : 23)}`,
    a: { kepala: d.atas - 26 + (d.topiTurun || 0), mata: d.mata, mulut: d.mulut, leher: d.leher, tangan: [120 - d.lx + 2, d.lengan + 2], helm: d.helm, satu: m.mata === 'satu' }
  };
}

/* ---------------- barang di kepala (topi) ---------------- */
const _bintangAv = (cx, cy, r, f, extra = '') => `<path d="${Array.from({ length: 10 }, (_, i) => { const s = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; return (i ? 'L' : 'M') + (cx + Math.cos(s) * rr).toFixed(1) + ' ' + (cy + Math.sin(s) * rr).toFixed(1); }).join(' ')} Z" fill="${f}" ${extra}/>`;
function topiKomo(id) {
  const kiri = s => s + _cerminAv(s);
  switch (id) {
    case 't-pet': return '<path d="M34 34 Q60 6 86 34 Z" fill="#e53935"/><path d="M60 34 Q88 30 98 38 Q80 40 60 37 Z" fill="#b71c1c"/><circle cx="60" cy="15" r="3" fill="#b71c1c"/>';
    case 't-caping': return '<path d="M22 36 L60 8 L98 36 Q60 42 22 36 Z" fill="#e0b867" stroke="#a1782f" stroke-width="1.5"/><path d="M41 22 L79 22 M32 30 L88 30" stroke="#a1782f" stroke-width="1.2"/>';
    case 't-peci': return '<path d="M40 31 L42 18 Q60 13 78 18 L80 31 Q60 35 40 31 Z" fill="#212121"/><path d="M42 19 Q60 15 78 19" stroke="#555" stroke-width="1.2" fill="none"/>';
    case 't-blangkon': return '<path d="M34 34 Q36 14 60 13 Q84 14 86 34 Q60 30 34 34 Z" fill="#6d4c41"/><path d="M40 22 h40 M37 28 h46" stroke="#d7a86e" stroke-width="2" stroke-dasharray="3 3"/><circle cx="86" cy="30" r="6" fill="#5d4037"/>';
    case 't-toga': return '<path d="M30 20 L60 8 L90 20 L60 32 Z" fill="#212121"/><path d="M44 26 L44 34 Q60 40 76 34 L76 26" fill="#333"/><path d="M88 20 L90 36" stroke="#fbc02d" stroke-width="2"/><circle cx="90" cy="38" r="3" fill="#fbc02d"/>';
    case 't-mahkota': return '<path d="M38 32 L36 12 L48 22 L60 8 L72 22 L84 12 L82 32 Z" fill="#fbc02d" stroke="#e09d00" stroke-width="1.5"/><circle cx="60" cy="24" r="3" fill="#e53935"/><circle cx="46" cy="27" r="2.2" fill="#1e88e5"/><circle cx="74" cy="27" r="2.2" fill="#43a047"/>';
    case 't-tanduk-pelangi': return '<path d="M33 40 Q60 19 87 40" stroke="#7c4dff" stroke-width="4" fill="none" stroke-linecap="round"/>' +
      kiri('<path d="M38 32 Q33 18 29 4 Q44 11 49 28 Z" fill="#ff5252"/><path d="M34.5 21 Q31.5 12 29 4 Q40 9.5 45 19.5 Z" fill="#ffd740"/><path d="M31 11 L29 4 Q35.5 7 38.5 11.5 Z" fill="#40c4ff"/>');
    case 't-antena-bintang': return '<path d="M32 40 Q60 20 88 40" stroke="#ec407a" stroke-width="4" fill="none" stroke-linecap="round"/>' +
      kiri('<path d="M46 28 l-4 -3 l4 -3 l-4 -3 l4 -3 l-4 -3 l3 -3" stroke="#90a4ae" stroke-width="1.8" fill="none" stroke-linejoin="round"/>' + _bintangAv(42, 4, 7, '#ffd54f', 'stroke="#f9a825" stroke-width="1"'));
    case 't-pesta': return '<g transform="rotate(12 60 30)"><path d="M44 34 L62 2 L78 34 Z" fill="#42a5f5"/><circle cx="57" cy="25" r="2.6" fill="#ffeb3b"/><circle cx="66" cy="17" r="2.2" fill="#ffeb3b"/><circle cx="69" cy="29" r="2.6" fill="#ff7043"/><circle cx="60" cy="13" r="1.8" fill="#ff7043"/><path d="M44 34 Q61 38 78 34" stroke="#1565c0" stroke-width="2" fill="none"/><circle cx="62" cy="2" r="4.6" fill="#ff7043"/></g>';
    case 't-pita': return '<path d="M76 24 Q60 9 61 25 Q63 37 76 24 Z M76 24 Q92 9 91 25 Q89 37 76 24 Z" fill="#f06292" stroke="#c2185b" stroke-width="1.2"/><path d="M73 27 L68 40 L73 37 L75 42 Z M79 27 L84 40 L79 37 L77 42 Z" fill="#ec407a"/><circle cx="76" cy="24" r="4.6" fill="#c2185b"/>' + [[66, 21], [69, 28], [86, 21], [83, 28]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="1.3" fill="#fff"/>`).join('');
    case 't-telinga-kucing': return '<path d="M33 40 Q60 22 87 40" stroke="#424242" stroke-width="4" fill="none" stroke-linecap="round"/>' +
      kiri('<path d="M36 34 L38 11 L55 27 Z" fill="#424242" stroke-linejoin="round"/><path d="M40 30 L41 17 L50 26 Z" fill="#f8bbd0"/>');
    case 't-baling': return '<path d="M34 36 Q34 14 60 14 Q86 14 86 36 Z" fill="#ffeb3b"/><path d="M60 14 Q50 20 47 36 L55 36 Q56 22 60 14 Z" fill="#e53935"/><path d="M60 14 Q70 20 73 36 L65 36 Q64 22 60 14 Z" fill="#1e88e5"/><path d="M30 36 Q60 31 90 36 Q60 43 30 36 Z" fill="#fbc02d"/><path d="M60 14 V7" stroke="#455a64" stroke-width="2"/><ellipse cx="51" cy="6" rx="9" ry="2.6" fill="#e53935"/><ellipse cx="69" cy="6" rx="9" ry="2.6" fill="#1e88e5"/><circle cx="60" cy="6" r="2.4" fill="#455a64"/>';
    case 't-koki': return '<circle cx="46" cy="18" r="9.5" fill="#fff" stroke="#e0e0e0" stroke-width="1.4"/><circle cx="74" cy="18" r="9.5" fill="#fff" stroke="#e0e0e0" stroke-width="1.4"/><circle cx="60" cy="12" r="11.5" fill="#fff" stroke="#e0e0e0" stroke-width="1.4"/><rect x="40" y="22" width="40" height="13" rx="2.5" fill="#fff" stroke="#e0e0e0" stroke-width="1.4"/><path d="M50 22 V35 M60 22 V35 M70 22 V35" stroke="#eeeeee" stroke-width="1.4"/>';
    case 't-penyihir': return '<ellipse cx="60" cy="34" rx="31" ry="6" fill="#4527a0"/><path d="M44 34 Q55 18 57 6 Q64 -3 78 1 Q67 6 66 14 Q70 26 76 34 Z" fill="#673ab7"/><path d="M45.5 31 Q60 34 74.5 31 L75.5 34 Q60 37.5 44.5 34 Z" fill="#ffca28"/>' + _bintangAv(62, 20, 4, '#ffd54f') + _bintangAv(55, 27, 2.4, '#fff59d');
    case 't-bajak': return '<path d="M27 33 Q43 22 60 26 Q77 22 93 33 Q87 13 60 9 Q33 13 27 33 Z" fill="#263238" stroke="#ffca28" stroke-width="1.6" stroke-linejoin="round"/><circle cx="60" cy="18" r="4.6" fill="#fff"/><rect x="57.6" y="21" width="4.8" height="3.4" rx=".8" fill="#fff"/><circle cx="58.3" cy="18" r="1.1" fill="#263238"/><circle cx="61.7" cy="18" r="1.1" fill="#263238"/><path d="M53 26 L67 30 M67 26 L53 30" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>';
    case 't-bunga': return '<path d="M32 38 Q60 26 88 38" stroke="#66bb6a" stroke-width="3" fill="none" stroke-linecap="round"/>' +
      [[36, 34.5, '#f48fb1'], [47, 30, '#fff176'], [60, 28.4, '#ce93d8'], [73, 30, '#fff176'], [84, 34.5, '#f48fb1']].map(([x, y, w]) =>
        Array.from({ length: 5 }, (_, i) => { const s = i / 5 * Math.PI * 2 - Math.PI / 2; return `<circle cx="${(x + Math.cos(s) * 3.4).toFixed(1)}" cy="${(y + Math.sin(s) * 3.4).toFixed(1)}" r="3" fill="${w}"/>`; }).join('') + `<circle cx="${x}" cy="${y}" r="2" fill="#ffa000"/>`).join('');
    case 't-headphone': return '<path d="M29 46 Q29 13 60 13 Q91 13 91 46" stroke="#37474f" stroke-width="5" fill="none" stroke-linecap="round"/>' +
      kiri('<rect x="21" y="37" width="13" height="19" rx="5.5" fill="#ef5350" stroke="#37474f" stroke-width="2"/><rect x="24" y="41" width="4" height="11" rx="2" fill="#ffcdd2"/>');
    case 't-kupluk': return '<path d="M32 38 Q32 12 60 12 Q88 12 88 38 Z" fill="#26a69a"/><path d="M40 16 Q44 26 44 37 M50 13 Q52 25 52 37 M60 12 V37 M70 13 Q68 25 68 37 M80 16 Q76 26 76 37" stroke="#4db6ac" stroke-width="1.6" fill="none"/><path d="M31 33 Q60 28 89 33 L89 40 Q60 35 31 40 Z" fill="#00796b"/><circle cx="60" cy="10" r="6.5" fill="#fff" stroke="#e0e0e0" stroke-width="1.2"/>';
    case 't-udeng': return '<path d="M31 36 Q60 26 89 36 L89 43 Q60 34 31 43 Z" fill="#6d4c41"/><path d="M51 33 Q57 10 60 9 Q63 10 69 33 Q60 30 51 33 Z" fill="#795548" stroke="#4e342e" stroke-width="1.2"/><path d="M60 11 L60 30" stroke="#4e342e" stroke-width="1.2"/>' +
      [36, 44, 76, 84].map(x => `<path d="M${x} 37.5 l2 -2 l2 2 l-2 2 Z" fill="#ffca28"/>`).join('') + '<circle cx="60" cy="24" r="2" fill="#ffca28"/>';
    case 't-helm-proyek': return '<path d="M32 38 Q32 12 60 12 Q88 12 88 38 Z" fill="#fdd835"/><rect x="56" y="11" width="8" height="27" rx="3" fill="#fbc02d"/><path d="M26 38 Q60 32 94 38 Q60 46 26 38 Z" fill="#f9a825"/><ellipse cx="45" cy="22" rx="5" ry="2.6" fill="#fff" opacity=".45" transform="rotate(-30 45 22)"/>';
    case 't-halo': return '<ellipse cx="60" cy="10" rx="20" ry="5.5" fill="none" stroke="#ffd54f" stroke-width="4"/><ellipse cx="60" cy="10" rx="20" ry="5.5" fill="none" stroke="#fff8c4" stroke-width="1.4"/>' + _bintangAv(34, 8, 3.4, '#fff59d') + _bintangAv(88, 14, 2.8, '#fff59d');
    default: return '';
  }
}

/* ---------------- aksesori: posisi menentukan titik tempelnya pada tiap karakter ---------------- */
const POSISI_AKSESORI = {
  'a-kacamata': 'mata', 'a-kacamata-hitam': 'mata', 'a-kacamata-bintang': 'mata', 'a-monokel': 'mata', 'a-kumis': 'mulut',
  'a-dasi': 'leher', 'a-syal': 'leher', 'a-medali': 'leher', 'a-kalung-mutiara': 'leher', 'a-kalung-bunga': 'leher',
  'a-buku': 'tangan', 'a-balon': 'tangan', 'a-permen': 'tangan', 'a-es-krim': 'tangan', 'a-kipas': 'tangan', 'a-tongkat-sihir': 'tangan', 'a-angklung': 'tangan',
  'a-ransel': 'belakang', 'a-jubah': 'belakang', 'a-sayap-kupu': 'belakang', 'a-gelembung': 'sekitar'
};
function aksesoriBelakang(id) {
  switch (id) {
    case 'a-ransel': return '<rect x="16" y="72" width="18" height="28" rx="5" fill="#ff7043"/><rect x="19.5" y="85" width="11" height="8" rx="2" fill="#ffab91"/><path d="M19.5 80 h11" stroke="#e64a19" stroke-width="1.4"/>';
    case 'a-jubah': return '<path d="M38 68 Q24 92 16 118 Q60 110 104 118 Q96 92 82 68 Q60 76 38 68 Z" fill="#e53935"/><path d="M40 72 Q30 94 26 114 Q60 108 94 114 Q90 94 80 72 Q60 78 40 72 Z" fill="#c62828"/>';
    case 'a-sayap-kupu': return '<g opacity=".95">' + ['<ellipse cx="28" cy="58" rx="19" ry="14" fill="#ba68c8" transform="rotate(-24 28 58)"/><ellipse cx="31" cy="82" rx="13" ry="10" fill="#4fc3f7" transform="rotate(18 31 82)"/><circle cx="24" cy="56" r="4" fill="#fff59d"/><circle cx="29" cy="83" r="3" fill="#fff"/>'].map(s => s + _cerminAv(s)).join('') + '</g>';
    default: return '';
  }
}
function aksesoriKomo(id, a) {
  a = a || {};
  switch (id) {
    case 'a-kacamata': return a.satu ? '<circle cx="60" cy="46" r="15" fill="none" stroke="#333" stroke-width="2.6"/><path d="M45 46 H38 M75 46 H82" stroke="#333" stroke-width="2.4"/>'
      : '<circle cx="48" cy="46" r="10" fill="none" stroke="#333" stroke-width="2.4"/><circle cx="72" cy="46" r="10" fill="none" stroke="#333" stroke-width="2.4"/><path d="M58 46 h4" stroke="#333" stroke-width="2.4"/>';
    case 'a-kacamata-hitam': return (a.satu ? '<rect x="42" y="38" width="36" height="15" rx="7" fill="#212121"/>'
      : '<rect x="36.5" y="39.5" width="22.5" height="13" rx="5.5" fill="#212121"/><rect x="61" y="39.5" width="22.5" height="13" rx="5.5" fill="#212121"/><path d="M59 44 h2" stroke="#212121" stroke-width="2.4"/>') +
      '<path d="M41 49 L47 42.5 M65.5 49 L71.5 42.5" stroke="#fff" stroke-width="1.8" opacity=".5" stroke-linecap="round"/>';
    case 'a-kacamata-bintang': return a.satu ? _bintangAv(60, 46, 18, 'rgba(255,192,203,.3)', 'stroke="#ec407a" stroke-width="2.6" stroke-linejoin="round"')
      : _bintangAv(48, 46, 13, 'rgba(255,192,203,.3)', 'stroke="#ec407a" stroke-width="2.4" stroke-linejoin="round"') + _bintangAv(72, 46, 13, 'rgba(255,192,203,.3)', 'stroke="#ec407a" stroke-width="2.4" stroke-linejoin="round"') + '<path d="M57 44 h6" stroke="#ec407a" stroke-width="2.2"/>';
    case 'a-monokel': { const [x, r] = a.satu ? [60, 16] : [72, 10.5];
      return `<circle cx="${x}" cy="46" r="${r}" fill="rgba(255,255,255,.18)" stroke="#c9a227" stroke-width="2.4"/><path d="M${x + r * 0.7} ${46 + r * 0.7} Q${x + r + 8} ${60 + r} ${x + r} ${74 + r * 0.4}" stroke="#c9a227" stroke-width="1.3" fill="none" stroke-dasharray="2 1.6"/>`; }
    case 'a-kumis': return '<path d="M60 62 Q52 55 44 61 Q40 65 35.5 61 Q39 69 48 67 Q56 67 60 64 Q64 67 72 67 Q81 69 84.5 61 Q80 65 76 61 Q68 55 60 62 Z" fill="#4e342e"/>';
    case 'a-dasi': return '<path d="M60 74 L48 68 L48 80 Z M60 74 L72 68 L72 80 Z" fill="#e53935"/><circle cx="60" cy="74" r="3.5" fill="#b71c1c"/>';
    case 'a-syal': return '<path d="M36 70 Q60 82 84 70 L86 78 Q60 90 34 78 Z" fill="#c62828"/><path d="M76 76 L80 98 L70 96 Z" fill="#c62828"/>' + [42, 52, 62, 72].map(x => `<circle cx="${x}" cy="${76 + (x === 52 || x === 62 ? 3 : 0)}" r="1.8" fill="#ffd54f"/>`).join('');
    case 'a-medali': return '<path d="M52 70 L60 86 L68 70" stroke="#1e88e5" stroke-width="4" fill="none"/><circle cx="60" cy="90" r="7" fill="#fbc02d" stroke="#e09d00" stroke-width="1.5"/><text x="60" y="93.5" font-size="8" text-anchor="middle" fill="#a66d00" font-family="sans-serif" font-weight="bold">1</text>';
    case 'a-kalung-mutiara': return Array.from({ length: 11 }, (_, i) => { const s = i / 10, x = 40 + s * 40, y = 70 + Math.sin(s * Math.PI) * 10; return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2.9" fill="#fafafa" stroke="#bdbdbd" stroke-width=".8"/>`; }).join('') + '<path d="M60 82 l-4 5 l4 5 l4 -5 Z" fill="#f48fb1" stroke="#c2185b" stroke-width=".8"/>';
    case 'a-kalung-bunga': return Array.from({ length: 9 }, (_, i) => { const s = i / 8, x = 38 + s * 44, y = 69 + Math.sin(s * Math.PI) * 12; return (i % 2 ? `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="3.4" ry="2" fill="#66bb6a" transform="rotate(${(s - 0.5) * 60} ${x.toFixed(1)} ${y.toFixed(1)})"/>` : '') +
      Array.from({ length: 5 }, (_, k) => { const t = k / 5 * Math.PI * 2; return `<circle cx="${(x + Math.cos(t) * 2.4).toFixed(1)}" cy="${(y + Math.sin(t) * 2.4).toFixed(1)}" r="2.1" fill="#fff" stroke="#e0e0e0" stroke-width=".4"/>`; }).join('') + `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="1.3" fill="#ffd54f"/>`; }).join('');
    case 'a-ransel': return '<path d="M42 71 Q45 81 42 91 M78 71 Q75 81 78 91" stroke="#ff7043" stroke-width="4.2" fill="none" stroke-linecap="round"/><rect x="41" y="79" width="5" height="4" rx="1" fill="#ffca28"/><rect x="74" y="79" width="5" height="4" rx="1" fill="#ffca28"/>';
    case 'a-jubah': return '<path d="M44 70 L52 74 L48 78 Z M76 70 L68 74 L72 78 Z" fill="#e53935"/><circle cx="60" cy="74" r="4.2" fill="#ffca28" stroke="#f9a825" stroke-width="1.2"/>';
    case 'a-buku': return '<g transform="rotate(-12 92 92)"><rect x="80" y="80" width="22" height="26" rx="2" fill="#1e88e5"/><rect x="83" y="84" width="16" height="3" fill="#bbdefb"/><path d="M84 92 h14 M84 96 h10" stroke="#bbdefb" stroke-width="1.5"/></g>';
    case 'a-balon': return '<path d="M88 90 Q96 64 99 42" stroke="#757575" stroke-width="1.1" fill="none"/><ellipse cx="99" cy="28" rx="11" ry="13" fill="#e53935"/><path d="M97 41 L101 41 L99 44 Z" fill="#c62828"/><ellipse cx="94.5" cy="23" rx="3" ry="4.4" fill="#fff" opacity=".45" transform="rotate(-20 94.5 23)"/>';
    case 'a-permen': return '<path d="M86 104 L95 78" stroke="#eceff1" stroke-width="3.4" stroke-linecap="round"/><circle cx="97" cy="70" r="10.5" fill="#ff80ab"/><path d="M97 70 m-2 0 a2 2 0 1 1 4 0 a4 4 0 1 1 -8 0 a6 6 0 1 1 12 0 a8 8 0 1 1 -16 0" stroke="#fff" stroke-width="2" fill="none"/>';
    case 'a-es-krim': return '<path d="M86 88 L93 112 L100 88 Z" fill="#e0a35f" stroke="#a5672a" stroke-width="1"/><path d="M88 93 L97 102 M90 99 L95 104 M98 93 L89 102" stroke="#a5672a" stroke-width=".9"/><circle cx="93" cy="84" r="7.4" fill="#f8bbd0"/><circle cx="93" cy="75" r="6.4" fill="#fff59d"/><circle cx="94" cy="68.5" r="2.6" fill="#e53935"/>';
    case 'a-kipas': return '<path d="M92 106 L71.5 97.5 A22 22 0 0 1 112.5 97.5 Z" fill="#ffcc80" stroke="#8d6e63" stroke-width="1.2" stroke-linejoin="round"/>' +
      [-150, -125, -100, -75, -50].map(s => { const r = s * Math.PI / 180; return `<path d="M92 106 L${(92 + Math.cos(r) * 21).toFixed(1)} ${(106 + Math.sin(r) * 21).toFixed(1)}" stroke="#8d6e63" stroke-width=".9"/>`; }).join('') +
      '<path d="M78 95 Q92 84 106 95" stroke="#d84315" stroke-width="1.6" fill="none" stroke-dasharray="2 2"/><circle cx="92" cy="106" r="2" fill="#5d4037"/>';
    case 'a-tongkat-sihir': return '<path d="M85 105 L99 76" stroke="#5d4037" stroke-width="3.2" stroke-linecap="round"/>' + _bintangAv(100.5, 70, 8.5, '#ffd54f', 'stroke="#f9a825" stroke-width="1.2"') +
      [[88, 64, 2.6], [110, 80, 2.2], [112, 62, 1.8]].map(([x, y, r]) => `<path d="M${x} ${y - r * 2} L${x + r * 0.5} ${y - r * 0.5} L${x + r * 2} ${y} L${x + r * 0.5} ${y + r * 0.5} L${x} ${y + r * 2} L${x - r * 0.5} ${y + r * 0.5} L${x - r * 2} ${y} L${x - r * 0.5} ${y - r * 0.5} Z" fill="#fff59d"/>`).join('');
    case 'a-angklung': return '<rect x="83" y="72" width="22" height="30" rx="2" fill="none" stroke="#a1782f" stroke-width="2.2"/><rect x="87" y="76" width="6" height="22" rx="2.6" fill="#e0b867" stroke="#a1782f" stroke-width="1"/><rect x="95" y="80" width="6" height="18" rx="2.6" fill="#e0b867" stroke="#a1782f" stroke-width="1"/><rect x="82" y="100" width="24" height="5" rx="1.5" fill="#8d6e63"/>';
    case 'a-gelembung': return [[16, 30, 7], [104, 42, 8.5], [12, 72, 5], [108, 84, 6], [24, 104, 4.4], [96, 14, 4]].map(([x, y, r]) =>
      `<circle cx="${x}" cy="${y}" r="${r}" fill="rgba(179,229,252,.35)" stroke="#4fc3f7" stroke-width="1.5"/><path d="M${x - r * 0.55} ${y - r * 0.15} A${r * 0.6} ${r * 0.6} 0 0 1 ${x - r * 0.1} ${y - r * 0.6}" stroke="#fff" stroke-width="1.3" fill="none" stroke-linecap="round"/>`).join('');
    default: return '';
  }
}

/* ---------------- gambar avatar lengkap ---------------- */
function _karakterAv(av) {
  const k = av.karakter || 'k-komo', w = WARNA_KOMO[av.warna];
  if (k === 'k-lumba') return gambarLumba(w || WARNA_LUMBA);
  if (MONSTER_ID[k]) return gambarMonster(MONSTER_ID[k], w || MONSTER_ID[k].warna);
  return gambarKomo(w || WARNA_KOMO['w-hijau']);
}
function _geserAv(isi, dx, dy) { return isi && (dx || dy) ? `<g transform="translate(${+dx.toFixed(2)} ${+dy.toFixed(2)})">${isi}</g>` : isi; }
function komo(av, ukuran = 96, opsi = {}) {
  av = av || {};
  const c = _karakterAv(av), a = c.a, aks = av.aksesori, pos = POSISI_AKSESORI[aks];
  const dyPos = { mata: a.mata - 46, mulut: a.mulut - 66, leher: a.leher - 74, belakang: a.leher - 74, dada: a.mulut - 66 - (a.mulut > 80 ? 6 : 0) };
  let depan = '';
  if (aks && pos && pos !== 'belakang') {
    depan = pos === 'tangan' ? _geserAv(aksesoriKomo(aks, a), Math.max(-4, Math.min(3, a.tangan[0] - 85)), Math.max(-14, Math.min(12, a.tangan[1] - 88)))
      : pos === 'sekitar' ? aksesoriKomo(aks, a) : _geserAv(aksesoriKomo(aks, a), 0, dyPos[pos]);
  } else if (aks === 'a-jubah' || aks === 'a-ransel') depan = _geserAv(aksesoriKomo(aks, a), 0, dyPos.dada);
  const belakangAks = pos === 'belakang' ? _geserAv(aksesoriBelakang(aks), 0, dyPos.belakang) : '';
  let topi = '';
  if (av.topi === 't-astronot') {
    const [hx, hy, hr] = a.helm;
    topi = `<circle cx="${hx}" cy="${hy}" r="${hr}" fill="rgba(200,230,255,.28)" stroke="#cfd8dc" stroke-width="5"/><path d="M${hx - hr * 0.62} ${hy - hr * 0.5} Q${hx - hr * 0.4} ${hy - hr * 0.78} ${hx - hr * 0.05} ${hy - hr * 0.84}" stroke="#fff" stroke-width="3" fill="none" opacity=".8"/>`;
  } else if (av.topi) topi = _geserAv(topiKomo(av.topi), 0, a.kepala);
  const idL = 'kp' + (++_idAv);
  return `<svg class="komo" viewBox="0 0 120 120" width="${ukuran}" height="${ukuran}" role="img" aria-label="${_escAv(opsi.label || 'Avatar')}">
  <defs><clipPath id="${idL}"><circle cx="60" cy="60" r="60"/></clipPath></defs>
  <g clip-path="url(#${idL})">${latarKomo(av.latar)}</g>
  ${belakangAks}${c.belakang}${c.badan}${depan}${topi}</svg>`;
}

/* ---------------- ikon aplikasi: lumba-lumba melompat ---------------- */
const IKON_LUMBA = '<path d="M13 47 C14 31 28 18 45 18 C51 18 55.5 20.5 58 24.5 L63 27 L57.5 29.5 C52 28.5 48 28 43.5 29.5 C33 32.5 25 40 20.5 49.5 Z" fill="#fff"/><path d="M34 21 Q36 10 46 11 Q40 15 41 20 Z" fill="#fff"/><path d="M15.5 46 L5.5 49 Q10.5 45 9 38.5 Z M16 47.5 L12 59 Q16.5 54.5 22 55 Z" fill="#fff"/><path d="M41 30.5 Q38 39 31 41 Q36 35.5 35.5 30 Z" fill="#cfe8ff"/><circle cx="50.5" cy="23.5" r="2" fill="#1d4ed8"/>';
const ikonLumba = (ukuran = 24) => `<svg viewBox="0 0 64 64" width="${ukuran}" height="${ukuran}" aria-hidden="true">${IKON_LUMBA}</svg>`;
