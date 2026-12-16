/* Video Cerita v2.0.0 - parser-data.js: kamus untuk membaca cerita (tokoh, latar, waktu, emosi) */
(function (root) {
  'use strict';
  var D = (root.CeritaData = {});

  D.MALE = 'budi andi dodi rudi joko agus doni dimas bima raka adi eko hasan rizki rizky fajar bayu tono toni ujang asep dedi iwan yanto anton ali umar ahmad eko hadi imam kevin rafi rafli reza satria wawan yoga arif bagas galih nanda aldi dika fikri hendra irfan jaka kiki lukman made putu wayan komang ketut gede dewa slamet sugeng bambang gatot sadewa arjuna bima rama laksmana'.split(' ');
  D.FEMALE = 'siti ani sari rina dewi putri lina maya nia tika ayu wati rani dina nisa citra lia mira tini tuti yuni sinta rara intan nur nurul fitri indah laila lestari melati mawar melly nadia naura salsa sekar shinta vina wulan yanti zahra dian eka kartika kadek ayunda anisa bunga cantika dinda amel kirana novi rosa sri dyah'.split(' ');

  // kata peran dan hewan (huruf kecil) -> nama tokoh dan jenis
  D.ROLES = {
    ibu: ['Ibu', 'dewasa_p'], bunda: ['Bunda', 'dewasa_p'], emak: ['Emak', 'dewasa_p'], mama: ['Mama', 'dewasa_p'],
    bapak: ['Bapak', 'dewasa_l'], ayah: ['Ayah', 'dewasa_l'], papa: ['Papa', 'dewasa_l'], ayahnya: null,
    kakek: ['Kakek', 'kakek'], nenek: ['Nenek', 'nenek'], eyang: ['Eyang', 'kakek'],
    raja: ['Raja', 'dewasa_l'], ratu: ['Ratu', 'dewasa_p'], pangeran: ['Pangeran', 'dewasa_l'],
    kancil: ['Kancil', 'kancil'], rusa: ['Rusa', 'kancil'], kelinci: ['Kelinci', 'kelinci'], kucing: ['Kucing', 'kucing'],
    anjing: ['Anjing', 'anjing'], harimau: ['Harimau', 'harimau'], macan: ['Macan', 'harimau'], singa: ['Singa', 'harimau'], buaya: ['Buaya', 'buaya'],
    monster: ['Monster', 'monster'], hantu: ['Hantu', 'hantu']
  };
  delete D.ROLES.ayahnya;
  D.TITLES = { pak: 'dewasa_l', bapak: 'dewasa_l', ayah: 'dewasa_l', om: 'dewasa_l', paman: 'dewasa_l', abang: 'dewasa_l', mas: 'dewasa_l',
    bu: 'dewasa_p', ibu: 'dewasa_p', tante: 'dewasa_p', bibi: 'dewasa_p', mbak: 'dewasa_p', kakek: 'kakek', eyang: 'kakek', nenek: 'nenek',
    kak: null, kakak: null, dik: null, adik: null };
  D.TITLE_RE = 'Pak|Bu|Ibu|Bapak|Ayah|Kak|Mbak|Mas|Dik|Adik|Nenek|Kakek|Om|Tante|Paman|Bibi|Abang|Kakak|Eyang';

  // kata yang bukan nama orang (huruf kecil)
  D.STOP = ('suatu pada di ke dari dan lalu kemudian ketika saat setelah sebelum karena namun tetapi tapi akhirnya hari pagi siang sore malam esok keesokan ' +
    'tiba-tiba wah hore aduh ayo mari ya tidak jangan terima maaf tolong halo hai selamat apa siapa kapan mengapa kenapa bagaimana dimana aku kamu kami kita mereka dia ia ' +
    'itu ini ada jika kalau bila sebuah seekor seorang sebagai semua setiap banyak sangat sekali tuhan allah indonesia jawa sumatera bali senin selasa rabu kamis jumat sabtu minggu ' +
    'januari februari maret april mei juni juli agustus september oktober november desember kata ujar tanya jawab seru bisik teriak sahut ucap balas dengan untuk yang atau juga ' +
    'sambil sesudah sejak hingga sampai bahwa agar supaya meskipun walaupun sementara ternyata rupanya mungkin memang bukan belum sudah masih akan telah sedang lagi bahkan ' +
    'sekarang nanti kemarin besok tadi dulu dahulu lama baru sekolah kelas rumah kota desa hutan sungai pantai gunung istana taman pasar kantin kebun sawah jalan mari ' +
    'oh eh hm nah lho dong kok sih deh wow hebat bagus baik benar betul iya oke ok mau bisa boleh harus perlu tentu pasti saya anda engkau kalian beliau').split(' ');
  D.PLACE_PREP = /\b(?:di|ke|dari|menuju|ke arah|sampai di|tiba di|kota|desa|pulau|gunung|sungai|danau|pantai|jalan|provinsi|negara)\s+$/i;

  // verba bicara: bentuk terbalik (kata Budi) dan bentuk aktif (Budi berkata)
  D.VINV = 'kata ujar tanya jawab seru bisik teriak sahut ucap balas tegur pinta ajak sapa gumam bentak keluh timpal lanjut tambah bantah rengek sorak pekik umpat cetus tukas isak desah usul sela goda puji ancam bujuk protes imbuh pikir';
  D.VACT = 'berkata bertanya menjawab berseru berbisik berteriak menyahut mengucap mengucapkan membalas menegur meminta mengajak menyapa bergumam membentak mengeluh menimpali melanjutkan menambahkan membantah merengek bersorak memekik mengumpat mencetus menukas terisak mendesah mengusulkan menyela menggoda memuji mengancam membujuk memprotes menyuruh mengatakan menjelaskan menyahut berpikir';

  // kata kunci latar (urutan = prioritas bila seri)
  D.SETTING_KW = {
    luar_angkasa: ['luar angkasa', 'antariksa', 'astronot', 'roket', 'planet', 'galaksi', 'pesawat luar angkasa'],
    bawah_laut: ['bawah laut', 'dasar laut', 'menyelam', 'terumbu', 'karang laut', 'kapal selam', 'ikan hias'],
    kolong: ['kolong', 'bawah kasur', 'bawah tempat tidur', 'bawah ranjang'],
    loteng: ['loteng', 'gudang tua', 'gudang', 'rumah tua', 'rumah kosong', 'sarang laba-laba'],
    kamar: ['kamar tidur', 'kamarnya', 'kamar', 'kasur', 'tempat tidur', 'ranjang', 'selimut', 'bantal', 'tirai'],
    perpustakaan: ['perpustakaan', 'rak buku', 'meminjam buku', 'pustakawan'],
    dapur: ['dapur', 'kompor', 'memasak', 'panci', 'wajan'],
    kemah: ['kemah', 'berkemah', 'perkemahan', 'tenda', 'api unggun', 'pramuka'],
    taman_bermain: ['taman bermain', 'ayunan', 'perosotan', 'jungkat-jungkit', 'bak pasir'],
    lapangan: ['lapangan sekolah', 'halaman sekolah', 'upacara', 'tiang bendera', 'lapangan'],
    pasar: ['pasar', 'pedagang', 'penjual', 'lapak', 'berbelanja'],
    depan_rumah: ['depan rumah', 'halaman rumah', 'teras', 'pagar rumah', 'pintu depan'],
    gua: ['gua', 'goa', 'lorong gelap'],
    istana: ['istana', 'kerajaan', 'singgasana', 'prajurit', 'raja', 'ratu', 'pangeran'],
    kelas: ['sekolah', 'kelas', 'murid', 'papan tulis', 'guru', 'kantin', 'bel masuk', 'bel pulang'],
    rumah: ['rumah', 'ruang tamu', 'ruang makan', 'sofa', 'meja makan'],
    pantai: ['pantai', 'laut', 'pasir', 'ombak', 'perahu', 'nelayan'],
    sungai: ['sungai', 'kali ', 'jembatan', 'danau', 'air terjun', 'tepi air', 'seberang'],
    gunung: ['gunung', 'bukit', 'puncak', 'lereng'],
    kota: ['kota', 'jalan raya', 'gedung', 'toko', 'mobil', 'lampu jalan', 'terminal', 'stasiun', 'mal '],
    hutan: ['hutan', 'rimba', 'belantara', 'semak', 'pohon'],
    desa: ['desa', 'kampung', 'sawah', 'ladang', 'petani', 'lumbung'],
    padang: ['padang', 'rumput', 'taman', 'kebun', 'bunga']
  };
  D.TIME_KW = {
    pagi: ['pagi', 'fajar', 'subuh', 'matahari terbit', 'sarapan'],
    siang: ['siang', 'tengah hari', 'terik', 'makan siang'],
    sore: ['sore', 'senja', 'petang', 'matahari terbenam'],
    malam: ['malam', 'gelap gulita', 'bulan purnama', 'bintang', 'larut']
  };
  D.RAIN_ON = /\b(hujan|gerimis|badai|petir|mendung)/i;
  D.RAIN_OFF = /\b(hujan (?:reda|berhenti)|cerah|reda)\b/i;

  D.EMO = {
    senang: /\b(senang|gembira|riang|bahagia|tertawa|tawa|tersenyum|senyum|bersorak|sorak|hore|asyik|hebat|lega|bangga|girang|ceria|menari|haha|hihi|yey|yeay|terima kasih|kenyang|bersahabat|sahabat|berteman)/i,
    sedih: /\b(sedih|menangis|tangis|terisak|murung|kecewa|sendirian|kesepian|menyesal|maaf|hiks|huhu|air mata|kasihan|rindu|kangen|lesu|putus asa)/i,
    marah: /\b(marah|kesal|geram|membentak|bentak|murka|jengkel|benci|awas|dasar|kurang ajar|menggeram|emosi|berang|pergi sana)/i,
    kaget: /\b(terkejut|kaget|tersentak|astaga|hah|ya ampun|tiba-tiba|terperanjat|memekik|pekik|wah)/i,
    takut: /\b(takut|gemetar|ngeri|menggigil|bersembunyi|cemas|khawatir|gugup|panik|tolong|seram|mengerikan)/i
  };
  D.EMO_ORDER = ['marah', 'takut', 'sedih', 'kaget', 'senang'];
  D.ANIMAL_WORDS = ['kancil', 'rusa', 'kelinci', 'kucing', 'anjing', 'harimau', 'macan', 'singa', 'buaya', 'monster', 'hantu'];
})(typeof window !== 'undefined' ? window : globalThis);
