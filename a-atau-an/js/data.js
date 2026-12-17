/* =========================================================================
   A atau An? — data kata dan level
   Format satu kartu: [teks, jawaban, emoji, arti]
   - Kata benda   : "apple"                    (dibaca: ___ apple)
   - Frasa / kalimat: pakai ___ sebagai tempat a/an, contoh "___ big elephant"
   Kata kunci = kata tepat sesudah ___ (itulah yang menentukan a atau an).
   Untuk menambah kata: tambahkan baris baru di kelompok yang sesuai.
   ========================================================================= */
window.AAN_DATA = (function () {
  const P = {
    /* ---------- Level 1: huruf pertama ---------- */
    dasarAn: [
      ['apple', 'an', '🍎', 'sebuah apel'],
      ['ant', 'an', '🐜', 'seekor semut'],
      ['egg', 'an', '🥚', 'sebutir telur'],
      ['elephant', 'an', '🐘', 'seekor gajah'],
      ['ice cream', 'an', '🍦', 'sebuah es krim'],
      ['orange', 'an', '🍊', 'sebuah jeruk'],
      ['owl', 'an', '🦉', 'seekor burung hantu'],
      ['octopus', 'an', '🐙', 'seekor gurita'],
      ['umbrella', 'an', '☂️', 'sebuah payung'],
      ['eagle', 'an', '🦅', 'seekor burung elang']
    ],
    dasarA: [
      ['cat', 'a', '🐱', 'seekor kucing'],
      ['dog', 'a', '🐶', 'seekor anjing'],
      ['ball', 'a', '⚽', 'sebuah bola'],
      ['book', 'a', '📖', 'sebuah buku'],
      ['banana', 'a', '🍌', 'sebuah pisang'],
      ['fish', 'a', '🐟', 'seekor ikan'],
      ['bird', 'a', '🐦', 'seekor burung'],
      ['mango', 'a', '🥭', 'sebuah mangga'],
      ['rabbit', 'a', '🐰', 'seekor kelinci'],
      ['duck', 'a', '🦆', 'seekor bebek']
    ],
    /* ---------- Level 2: hewan dan buah ---------- */
    hewanAn: [
      ['alligator', 'an', '🐊', 'seekor aligator'],
      ['avocado', 'an', '🥑', 'sebuah alpukat'],
      ['iguana', 'an', '🦎', 'seekor iguana'],
      ['insect', 'an', '🐞', 'seekor serangga'],
      ['onion', 'an', '🧅', 'sebuah bawang bombai'],
      ['ox', 'an', '🐂', 'seekor sapi jantan'],
      ['eagle', 'an', '🦅', 'seekor burung elang'],
      ['ant', 'an', '🐜', 'seekor semut'],
      ['orange', 'an', '🍊', 'sebuah jeruk'],
      ['owl', 'an', '🦉', 'seekor burung hantu']
    ],
    hewanA: [
      ['monkey', 'a', '🐒', 'seekor monyet'],
      ['tiger', 'a', '🐯', 'seekor harimau'],
      ['chicken', 'a', '🐔', 'seekor ayam'],
      ['frog', 'a', '🐸', 'seekor katak'],
      ['turtle', 'a', '🐢', 'seekor kura-kura'],
      ['lion', 'a', '🦁', 'seekor singa'],
      ['zebra', 'a', '🦓', 'seekor zebra'],
      ['giraffe', 'a', '🦒', 'seekor jerapah'],
      ['watermelon', 'a', '🍉', 'sebuah semangka'],
      ['pineapple', 'a', '🍍', 'sebuah nanas'],
      ['coconut', 'a', '🥥', 'sebuah kelapa'],
      ['lemon', 'a', '🍋', 'sebuah lemon'],
      ['tomato', 'a', '🍅', 'sebuah tomat'],
      ['carrot', 'a', '🥕', 'sebuah wortel'],
      ['snake', 'a', '🐍', 'seekor ular'],
      ['cow', 'a', '🐄', 'seekor sapi'],
      ['goat', 'a', '🐐', 'seekor kambing'],
      ['bee', 'a', '🐝', 'seekor lebah'],
      ['butterfly', 'a', '🦋', 'seekor kupu-kupu'],
      ['crab', 'a', '🦀', 'seekor kepiting']
    ],
    /* ---------- Level 3: benda di sekitar ---------- */
    bendaAn: [
      ['anchor', 'an', '⚓', 'sebuah jangkar'],
      ['airplane', 'an', '✈️', 'sebuah pesawat terbang'],
      ['ambulance', 'an', '🚑', 'sebuah ambulans'],
      ['alarm clock', 'an', '⏰', 'sebuah jam weker'],
      ['envelope', 'an', '✉️', 'sebuah amplop'],
      ['ear', 'an', '👂', 'sebuah telinga'],
      ['eye', 'an', '👁️', 'sebuah mata'],
      ['island', 'an', '🏝️', 'sebuah pulau'],
      ['arm', 'an', '💪', 'sebuah lengan'],
      ['ice cream', 'an', '🍦', 'sebuah es krim']
    ],
    bendaA: [
      ['car', 'a', '🚗', 'sebuah mobil'],
      ['bus', 'a', '🚌', 'sebuah bus'],
      ['pencil', 'a', '✏️', 'sebuah pensil'],
      ['bag', 'a', '🎒', 'sebuah tas'],
      ['cake', 'a', '🎂', 'sebuah kue'],
      ['tree', 'a', '🌳', 'sebatang pohon'],
      ['flower', 'a', '🌸', 'setangkai bunga'],
      ['kite', 'a', '🪁', 'sebuah layang-layang'],
      ['chair', 'a', '🪑', 'sebuah kursi'],
      ['bicycle', 'a', '🚲', 'sebuah sepeda'],
      ['ship', 'a', '🚢', 'sebuah kapal'],
      ['train', 'a', '🚆', 'sebuah kereta'],
      ['shirt', 'a', '👕', 'sebuah kaus'],
      ['guitar', 'a', '🎸', 'sebuah gitar'],
      ['drum', 'a', '🥁', 'sebuah drum'],
      ['spoon', 'a', '🥄', 'sebuah sendok'],
      ['ruler', 'a', '📏', 'sebuah penggaris'],
      ['computer', 'a', '💻', 'sebuah komputer'],
      ['key', 'a', '🔑', 'sebuah kunci'],
      ['star', 'a', '⭐', 'sebuah bintang'],
      ['robot', 'a', '🤖', 'sebuah robot'],
      ['rocket', 'a', '🚀', 'sebuah roket'],
      ['candle', 'a', '🕯️', 'sebatang lilin'],
      ['television', 'a', '📺', 'sebuah televisi']
    ],
    /* ---------- Level 4: kata sifat di depan kata benda ---------- */
    sifatAn: [
      ['___ old car', 'an', '🚗', 'sebuah mobil tua'],
      ['___ orange cat', 'an', '🐱', 'seekor kucing oranye'],
      ['___ empty box', 'an', '📦', 'sebuah kotak kosong'],
      ['___ angry dog', 'an', '🐶', 'seekor anjing yang marah'],
      ['___ old house', 'an', '🏠', 'sebuah rumah tua'],
      ['___ expensive watch', 'an', '⌚', 'sebuah jam tangan mahal'],
      ['___ interesting book', 'an', '📖', 'sebuah buku yang menarik'],
      ['___ easy game', 'an', '🎮', 'sebuah permainan yang mudah'],
      ['___ amazing kite', 'an', '🪁', 'sebuah layang-layang yang hebat'],
      ['___ active monkey', 'an', '🐒', 'seekor monyet yang lincah'],
      ['___ awesome robot', 'an', '🤖', 'sebuah robot yang keren']
    ],
    sifatA: [
      ['___ big elephant', 'a', '🐘', 'seekor gajah besar'],
      ['___ red apple', 'a', '🍎', 'sebuah apel merah'],
      ['___ small egg', 'a', '🥚', 'sebutir telur kecil'],
      ['___ happy owl', 'a', '🦉', 'seekor burung hantu yang gembira'],
      ['___ new umbrella', 'a', '☂️', 'sebuah payung baru'],
      ['___ green apple', 'a', '🍏', 'sebuah apel hijau'],
      ['___ beautiful island', 'a', '🏝️', 'sebuah pulau yang indah'],
      ['___ little ant', 'a', '🐜', 'seekor semut kecil'],
      ['___ fast airplane', 'a', '✈️', 'sebuah pesawat yang cepat'],
      ['___ brown egg', 'a', '🥚', 'sebutir telur cokelat'],
      ['___ yellow banana', 'a', '🍌', 'sebuah pisang kuning']
    ],
    /* ---------- Level 5: dengar bunyinya ---------- */
    bunyiAn: [
      ['hour', 'an', '⏳', 'satu jam'],
      ['___ honest boy', 'an', '👦', 'seorang anak laki-laki yang jujur'],
      ['___ honest girl', 'an', '👧', 'seorang anak perempuan yang jujur'],
      ['umbrella', 'an', '☂️', 'sebuah payung'],
      ['uncle', 'an', '👨', 'seorang paman']
    ],
    bunyiU: [
      ['unicorn', 'a', '🦄', 'seekor unicorn'],
      ['uniform', 'a', '👔', 'sebuah seragam'],
      ['university', 'a', '🎓', 'sebuah universitas'],
      ['___ useful bag', 'a', '🎒', 'sebuah tas yang berguna']
    ],
    bunyiH: [
      ['horse', 'a', '🐴', 'seekor kuda'],
      ['hat', 'a', '🎩', 'sebuah topi'],
      ['house', 'a', '🏠', 'sebuah rumah'],
      ['hippo', 'a', '🦛', 'seekor kuda nil'],
      ['helicopter', 'a', '🚁', 'sebuah helikopter'],
      ['hamburger', 'a', '🍔', 'sebuah hamburger'],
      ['___ huge octopus', 'a', '🐙', 'seekor gurita raksasa']
    ],
    /* ---------- Level 6: kalimat ---------- */
    kalimatAn: [
      ['Dimas eats ___ apple every day.', 'an', '🍎', 'Dimas makan sebuah apel setiap hari.'],
      ['There is ___ owl in the tree.', 'an', '🦉', 'Ada seekor burung hantu di pohon.'],
      ['My mother buys ___ egg at the market.', 'an', '🥚', 'Ibuku membeli sebutir telur di pasar.'],
      ['I need ___ umbrella. It is raining.', 'an', '☂️', 'Aku butuh sebuah payung. Hari sedang hujan.'],
      ['We wait for ___ hour.', 'an', '⏳', 'Kami menunggu selama satu jam.'],
      ['I see ___ elephant at the zoo.', 'an', '🐘', 'Aku melihat seekor gajah di kebun binatang.'],
      ['There is ___ ant on the table.', 'an', '🐜', 'Ada seekor semut di atas meja.'],
      ['Udin wants ___ ice cream.', 'an', '🍦', 'Udin ingin sebuah es krim.'],
      ['Mrs. Wati is ___ honest teacher.', 'an', '👩', 'Bu Wati adalah guru yang jujur.'],
      ['Bayu sees ___ eagle in the sky.', 'an', '🦅', 'Bayu melihat seekor elang di langit.'],
      ['Sinta has ___ orange cat.', 'an', '🐱', 'Sinta punya seekor kucing oranye.'],
      ['My father cuts ___ onion.', 'an', '🧅', 'Ayahku memotong sebuah bawang bombai.']
    ],
    kalimatA: [
      ['Siti has ___ cat.', 'a', '🐱', 'Siti punya seekor kucing.'],
      ['Budi rides ___ bicycle to school.', 'a', '🚲', 'Budi naik sepeda ke sekolah.'],
      ['Rina draws ___ unicorn.', 'a', '🦄', 'Rina menggambar seekor unicorn.'],
      ['Putri wears ___ uniform to school.', 'a', '👔', 'Putri memakai seragam ke sekolah.'],
      ['Andi flies ___ kite.', 'a', '🪁', 'Andi menerbangkan sebuah layang-layang.'],
      ['Ani eats ___ banana.', 'a', '🍌', 'Ani makan sebuah pisang.'],
      ['Eko reads ___ book.', 'a', '📖', 'Eko membaca sebuah buku.'],
      ['Lina has ___ rabbit.', 'a', '🐰', 'Lina punya seekor kelinci.'],
      ['There is ___ horse on the farm.', 'a', '🐴', 'Ada seekor kuda di peternakan.'],
      ['Tono buys ___ guitar.', 'a', '🎸', 'Tono membeli sebuah gitar.'],
      ['Indah has ___ red umbrella.', 'a', '☂️', 'Indah punya sebuah payung merah.'],
      ['Omar lives in ___ house near the river.', 'a', '🏠', 'Omar tinggal di sebuah rumah dekat sungai.']
    ]
  };

  /* Catatan bunyi untuk kata yang hurufnya "menipu".
     v = true bila bunyi awalnya vokal (pakai an). */
  const BUNYI = {
    hour:       { v: true,  baca: 'a-wer', ket: 'Huruf h pada "hour" tidak dibaca. Bunyinya "a-wer", diawali bunyi vokal.' },
    honest:     { v: true,  baca: 'o-nest', ket: 'Huruf h pada "honest" tidak dibaca. Bunyinya "o-nest", diawali bunyi vokal.' },
    umbrella:   { v: true,  baca: 'am-bre-la', ket: '"umbrella" dibaca "am-bre-la". Bunyi awalnya vokal.' },
    uncle:      { v: true,  baca: 'ang-kel', ket: '"uncle" dibaca "ang-kel". Bunyi awalnya vokal.' },
    unicorn:    { v: false, baca: 'yu-ni-korn', ket: '"unicorn" dibaca "yu-ni-korn". Walau hurufnya u, bunyi awalnya "y", yaitu konsonan.' },
    uniform:    { v: false, baca: 'yu-ni-form', ket: '"uniform" dibaca "yu-ni-form". Walau hurufnya u, bunyi awalnya "y", yaitu konsonan.' },
    university: { v: false, baca: 'yu-ni-ver-si-ti', ket: '"university" dibaca "yu-ni-ver-si-ti". Walau hurufnya u, bunyi awalnya "y", yaitu konsonan.' },
    useful:     { v: false, baca: 'yus-ful', ket: '"useful" dibaca "yus-ful". Walau hurufnya u, bunyi awalnya "y", yaitu konsonan.' },
    horse:      { v: false, baca: 'hors', ket: 'Huruf h pada "horse" dibaca jelas. Bunyi awalnya "h", yaitu konsonan.' },
    hat:        { v: false, baca: 'het', ket: 'Huruf h pada "hat" dibaca jelas. Bunyi awalnya "h", yaitu konsonan.' },
    house:      { v: false, baca: 'haus', ket: 'Huruf h pada "house" dibaca jelas. Bunyi awalnya "h", yaitu konsonan.' },
    hippo:      { v: false, baca: 'hi-po', ket: 'Huruf h pada "hippo" dibaca jelas. Bunyi awalnya "h", yaitu konsonan.' },
    helicopter: { v: false, baca: 'he-li-kop-ter', ket: 'Huruf h pada "helicopter" dibaca jelas. Bunyi awalnya "h", yaitu konsonan.' },
    hamburger:  { v: false, baca: 'hem-ber-ger', ket: 'Huruf h pada "hamburger" dibaca jelas. Bunyi awalnya "h", yaitu konsonan.' },
    huge:       { v: false, baca: 'hyuj', ket: 'Huruf h pada "huge" dibaca jelas. Bunyi awalnya "h", yaitu konsonan.' }
  };

  /* Tips Kiko (muncul sebelum level yang membawa aturan baru) */
  const TIPS = {
    dasar: {
      judul: 'a atau an?',
      isi: [
        '<b>a</b> dan <b>an</b> artinya <i>sebuah, seekor, satu</i>. Dipakai di depan <b>satu</b> benda.',
        'Kalau kata sesudahnya diawali <b>bunyi vokal</b> (a, i, u, e, o), pakai <b class="t-an">an</b>.',
        'Kalau diawali <b>bunyi konsonan</b> (b, c, d, k, m, …), pakai <b class="t-a">a</b>.'
      ],
      contoh: [['an', 'apple'], ['an', 'egg'], ['a', 'cat'], ['a', 'book']]
    },
    sifat: {
      judul: 'Lihat kata tepat sesudahnya!',
      isi: [
        'Kadang ada kata sifat di depan kata benda, misalnya <i>big</i> (besar) atau <i>old</i> (tua).',
        'Pilih <b>a</b> atau <b>an</b> dari kata yang <b>tepat sesudahnya</b>, bukan dari kata bendanya.'
      ],
      contoh: [['a', 'big elephant'], ['an', 'old car'], ['a', 'red apple'], ['an', 'orange cat']]
    },
    bunyi: {
      judul: 'Dengar bunyinya, bukan hurufnya!',
      isi: [
        'Yang menentukan adalah <b>bunyi</b> awal kata, bukan huruf awalnya. Tekan 🔊 untuk mendengar.',
        '<b>hour</b> dibaca "a-wer" (h tidak dibaca) → <b class="t-an">an</b> hour. Tetapi <b>horse</b> dibaca "hors" → <b class="t-a">a</b> horse.',
        '<b>unicorn</b> dibaca "yu-ni-korn" → <b class="t-a">a</b> unicorn. Tetapi <b>umbrella</b> dibaca "am-bre-la" → <b class="t-an">an</b> umbrella.'
      ],
      contoh: [['an', 'hour'], ['a', 'horse'], ['a', 'unicorn'], ['an', 'umbrella']]
    },
    kalimat: {
      judul: 'Di dalam kalimat',
      isi: [
        'Lihat kata <b>tepat sesudah titik-titik</b>.',
        'Nama orang di awal kalimat tidak berpengaruh. <i>Andi flies <b>a</b> kite</i> — yang dilihat "kite", bukan "Andi".'
      ],
      contoh: [['a', 'kite'], ['an', 'apple'], ['an', 'hour'], ['a', 'unicorn']]
    }
  };

  /* Level: pick = ambil n kartu acak dari kelompok */
  const LEVELS = [
    { id: 1, nama: 'Huruf Pertama', kelas: 3, tip: 'dasar', petunjuk: true,
      pick: [['dasarAn', 4], ['dasarA', 4]] },
    { id: 2, nama: 'Hewan & Buah', kelas: 3, tip: null, petunjuk: true,
      pick: [['hewanAn', 5], ['hewanA', 5]] },
    { id: 3, nama: 'Benda di Sekitar', kelas: 4, tip: null, petunjuk: false,
      pick: [['bendaAn', 5], ['bendaA', 5]] },
    { id: 4, nama: 'Kata Sifat', kelas: 4, tip: 'sifat', petunjuk: true,
      pick: [['sifatAn', 5], ['sifatA', 5]] },
    { id: 5, nama: 'Dengar Bunyinya', kelas: 5, tip: 'bunyi', petunjuk: false,
      pick: [['bunyiAn', 5], ['bunyiU', 3], ['bunyiH', 2]] },
    { id: 6, nama: 'Kalimat di Pasar', kelas: 5, tip: 'kalimat', petunjuk: false,
      pick: [['kalimatAn', 5], ['kalimatA', 5]] },
    { id: 7, nama: 'Ujian Kiko', kelas: 6, tip: null, petunjuk: false,
      pick: [['bendaAn', 1], ['bendaA', 1], ['sifatAn', 1], ['sifatA', 1], ['bunyiAn', 2],
             ['bunyiU', 1], ['bunyiH', 1], ['kalimatAn', 2], ['kalimatA', 2]] }
  ];

  return { P, BUNYI, TIPS, LEVELS };
})();
