-- =====================================================================
--  KELAS JUARA v1.0.0 – v1.5.0 — skrip database lengkap (Supabase proyek thb-app)
--  Sudah dipasang. Simpan sebagai cadangan; aman dijalankan ulang di SQL Editor
--  (tidak menghapus data). Urutan bagian sama dengan urutan pemasangan.
-- =====================================================================

-- ---------- bagian: kelas_juara_1_tabel ----------
-- =====================================================================
--  KELAS JUARA v1.0.0 — database (Supabase proyek thb-app)
--  Misi harian, materi per kelas, PR guru, koin/XP/runtun, toko avatar.
--  Soal diambil langsung dari Bank Soal (skema bank, tabel bank.soal).
--  Semua nama berawalan "kj_". Tabel tidak bisa dibaca langsung dari web;
--  semua lewat fungsi RPC. Aman dijalankan ulang.
-- =====================================================================
create extension if not exists pgcrypto with schema extensions;

create table if not exists public.kj_pengaturan (
  kunci text primary key,
  nilai jsonb not null
);

create table if not exists public.kj_guru (
  username        text primary key check (username ~ '^[a-z0-9_.]{3,20}$'),
  nama            text not null check (char_length(nama) between 1 and 60),
  sandi_hash      text not null,
  peran           text not null default 'guru' check (peran in ('admin','guru')),
  salah           smallint not null default 0,
  terkunci_sampai timestamptz,
  dibuat          timestamptz not null default now(),
  terakhir        timestamptz
);

create table if not exists public.kj_siswa (
  username        text primary key check (username ~ '^[a-z0-9_.]{3,20}$'),
  pin_hash        text not null,
  nama            text not null check (char_length(nama) between 1 and 60),
  kelas           smallint not null check (kelas between 1 and 6),
  rombel          text not null default '' check (char_length(rombel) <= 10),
  status          text not null default 'aktif' check (status in ('aktif','menunggu','lulus')),
  koin            integer not null default 0 check (koin >= 0),
  xp              integer not null default 0 check (xp >= 0),
  runtun          integer not null default 0,
  runtun_maks     integer not null default 0,
  runtun_tgl      date,
  pembeku         smallint not null default 0,
  bonus_tgl       date,
  bonus_hari      integer not null default 0,
  benar_total     integer not null default 0,
  misi_selesai    integer not null default 0,
  misi_sempurna   integer not null default 0,
  pr_selesai      integer not null default 0,
  avatar          jsonb not null default '{}'::jsonb,
  barang          text[] not null default '{}',
  salah_pin       smallint not null default 0,
  terkunci_sampai timestamptz,
  dibuat          timestamptz not null default now(),
  terakhir        timestamptz
);
create index if not exists kj_siswa_kelas on public.kj_siswa (kelas, rombel);

create table if not exists public.kj_sesi (
  token_hash  text primary key,
  peran       text not null check (peran in ('siswa','guru')),
  pemilik     text not null,
  kedaluwarsa timestamptz not null
);
create index if not exists kj_sesi_pemilik on public.kj_sesi (pemilik);

create table if not exists public.kj_materi (
  kelas       smallint not null,
  mapel       text not null,
  materi      text not null,
  isi         text not null default '',
  video       text not null default '',
  diubah      timestamptz not null default now(),
  diubah_oleh text,
  primary key (kelas, mapel, materi)
);

-- satu baris per jawaban (dibersihkan otomatis setelah 1 tahun)
create table if not exists public.kj_jawab (
  username  text not null references public.kj_siswa(username) on delete cascade on update cascade,
  soal_id   text not null,
  sumber    text not null check (sumber in ('misi','latihan','ulang','pr')),
  benar     boolean not null,
  percobaan smallint not null default 1,
  koin      smallint not null default 0,
  xp        smallint not null default 0,
  dijawab   timestamptz not null default now()
);
create index if not exists kj_jawab_user on public.kj_jawab (username, dijawab desc);
create index if not exists kj_jawab_waktu on public.kj_jawab (dijawab);

create table if not exists public.kj_kuasai (
  username   text not null references public.kj_siswa(username) on delete cascade on update cascade,
  kelas      smallint not null,
  mapel      text not null,
  materi     text not null,
  benar      integer not null default 0,
  total      integer not null default 0,
  skor       real not null default 0,
  diperbarui timestamptz not null default now(),
  primary key (username, kelas, mapel, materi)
);

create table if not exists public.kj_harian (
  username     text not null references public.kj_siswa(username) on delete cascade on update cascade,
  tanggal      date not null,
  soal         text[] not null,
  status       jsonb not null default '{}'::jsonb,
  selesai_pada timestamptz,
  sempurna     boolean not null default false,
  primary key (username, tanggal)
);

create table if not exists public.kj_log (
  id       bigserial primary key,
  username text not null references public.kj_siswa(username) on delete cascade on update cascade,
  jenis    text not null,
  koin     integer not null default 0,
  xp       integer not null default 0,
  ket      text not null default '',
  waktu    timestamptz not null default now()
);
create index if not exists kj_log_user on public.kj_log (username, waktu desc);

create table if not exists public.kj_pr (
  id           bigserial primary key,
  judul        text not null check (char_length(judul) between 1 and 120),
  catatan      text not null default '',
  guru         text not null,
  kelas        smallint not null check (kelas between 1 and 6),
  rombel       text not null default '',
  mapel        text not null default '',
  soal         text[] not null,
  mulai        timestamptz not null default now(),
  tenggat      timestamptz not null,
  maks_coba    smallint not null default 1 check (maks_coba between 1 and 5),
  tampil_kunci text not null default 'selesai' check (tampil_kunci in ('selesai','tenggat','tidak')),
  acak         boolean not null default true,
  dibuat       timestamptz not null default now()
);

create table if not exists public.kj_pr_kerja (
  pr_id         bigint not null references public.kj_pr(id) on delete cascade,
  username      text not null references public.kj_siswa(username) on delete cascade on update cascade,
  coba          smallint not null default 0,
  jawaban       jsonb not null default '{}'::jsonb,
  hasil         jsonb not null default '{}'::jsonb,
  nilai_uraian  jsonb not null default '{}'::jsonb,
  benar         integer not null default 0,
  jumlah        integer not null default 0,
  nilai         numeric,
  nilai_terbaik numeric,
  perlu_dinilai boolean not null default false,
  selesai       timestamptz,
  primary key (pr_id, username)
);

create table if not exists public.kj_pengumuman (
  id     bigserial primary key,
  guru   text not null,
  kelas  smallint,
  rombel text not null default '',
  judul  text not null check (char_length(judul) between 1 and 120),
  isi    text not null default '' check (char_length(isi) <= 2000),
  dibuat timestamptz not null default now()
);

create table if not exists public.kj_laporan (
  id       bigserial primary key,
  soal_id  text not null,
  username text references public.kj_siswa(username) on delete set null on update cascade,
  alasan   text not null default '',
  jawaban  text not null default '',
  dibuat   timestamptz not null default now(),
  selesai  boolean not null default false
);

create table if not exists public.kj_barang (
  id    text primary key,
  nama  text not null,
  jenis text not null check (jenis in ('warna','topi','aksesori','latar','pembeku')),
  harga integer not null check (harga >= 0)
);

insert into public.kj_barang (id, nama, jenis, harga) values
  ('w-hijau','Hijau Komodo','warna',0), ('w-biru','Biru Laut','warna',40), ('w-ungu','Ungu Anggrek','warna',60),
  ('w-oranye','Oranye Jeruk','warna',60), ('w-merah','Merah Cabai','warna',80), ('w-pink','Merah Muda','warna',80),
  ('w-emas','Emas Juara','warna',400),
  ('t-pet','Topi Pet','topi',60), ('t-caping','Caping Sawah','topi',80), ('t-peci','Peci Hitam','topi',100),
  ('t-blangkon','Blangkon','topi',120), ('t-toga','Topi Toga','topi',200), ('t-astronot','Helm Astronot','topi',300),
  ('t-mahkota','Mahkota Juara','topi',500),
  ('a-kacamata','Kacamata Bulat','aksesori',50), ('a-dasi','Dasi Kupu-kupu','aksesori',60), ('a-syal','Syal Batik','aksesori',90),
  ('a-buku','Buku Ajaib','aksesori',70), ('a-ransel','Ransel Petualang','aksesori',110), ('a-medali','Medali Emas','aksesori',250),
  ('l-kelas','Ruang Kelas','latar',60), ('l-taman','Taman Bunga','latar',80), ('l-pantai','Pantai Kuta','latar',120),
  ('l-gunung','Gunung Merbabu','latar',120), ('l-angkasa','Luar Angkasa','latar',200),
  ('pembeku','Pembeku Runtun','pembeku',50)
on conflict (id) do update set nama = excluded.nama, jenis = excluded.jenis, harga = excluded.harga;

insert into public.kj_pengaturan (kunci, nilai) values
  ('sekolah', '"Sekolah Tunas Harum Bangsa"'),
  ('mapel_aktif', 'null'),
  ('misi_jumlah', '10'),
  ('misi_buka', '"05:00"'),
  ('misi_tutup', '"21:00"'),
  ('akhir_pekan_libur', 'true'),
  ('peringkat', 'true'),
  ('toko', 'true'),
  ('pendaftaran', 'false')
on conflict (kunci) do nothing;

-- indeks bantu di Bank Soal (hanya mempercepat, tidak mengubah data)
create index if not exists kj_bank_soal_kelas on bank.soal (kelas, mapel, materi);

alter table public.kj_pengaturan enable row level security;
alter table public.kj_guru       enable row level security;
alter table public.kj_siswa      enable row level security;
alter table public.kj_sesi       enable row level security;
alter table public.kj_materi     enable row level security;
alter table public.kj_jawab      enable row level security;
alter table public.kj_kuasai     enable row level security;
alter table public.kj_harian     enable row level security;
alter table public.kj_log        enable row level security;
alter table public.kj_pr         enable row level security;
alter table public.kj_pr_kerja   enable row level security;
alter table public.kj_pengumuman enable row level security;
alter table public.kj_laporan    enable row level security;
alter table public.kj_barang     enable row level security;
revoke all on table public.kj_pengaturan, public.kj_guru, public.kj_siswa, public.kj_sesi, public.kj_materi,
  public.kj_jawab, public.kj_kuasai, public.kj_harian, public.kj_log, public.kj_pr, public.kj_pr_kerja,
  public.kj_pengumuman, public.kj_laporan, public.kj_barang from anon, authenticated;
revoke all on sequence public.kj_log_id_seq, public.kj_pr_id_seq, public.kj_pengumuman_id_seq, public.kj_laporan_id_seq from anon, authenticated;

-- ---------- bagian: kelas_juara_2_pembantu ----------
-- ---------- pembantu (tidak bisa dipanggil dari browser) ----------

create or replace function public.kj__hari() returns date language sql stable as $$
  select (now() at time zone 'Asia/Jakarta')::date;
$$;

create or replace function public.kj__atur(p_kunci text) returns jsonb language sql stable security definer set search_path = public as $$
  select nilai from public.kj_pengaturan where kunci = p_kunci;
$$;

create or replace function public.kj__mapel_ok(p_mapel text) returns boolean language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_typeof(public.kj__atur('mapel_aktif')) <> 'array', true)
      or public.kj__atur('mapel_aktif') ? p_mapel;
$$;

-- jumlah hari sekolah yang terlewat di antara dua tanggal (tidak termasuk ujungnya)
create or replace function public.kj__terlewat(p_dari date, p_sampai date) returns integer language sql stable security definer set search_path = public as $$
  select count(*)::int from generate_series(p_dari + 1, p_sampai - 1, interval '1 day') d
  where not (coalesce((public.kj__atur('akhir_pekan_libur'))::boolean, true) and extract(isodow from d) in (6, 7));
$$;

create or replace function public.kj__token() returns text language sql volatile as $$
  select encode(extensions.gen_random_bytes(24), 'hex');
$$;

create or replace function public.kj__hash(p text) returns text language sql immutable as $$
  select encode(extensions.digest(coalesce(p, ''), 'sha256'), 'hex');
$$;

create or replace function public.kj__siswa(p_t text) returns public.kj_siswa language plpgsql stable security definer set search_path = public as $$
declare r public.kj_siswa;
begin
  select s.* into r from public.kj_sesi x join public.kj_siswa s on s.username = x.pemilik
   where x.token_hash = public.kj__hash(p_t) and x.peran = 'siswa' and x.kedaluwarsa > now() and s.status = 'aktif';
  return r;
end $$;

create or replace function public.kj__guru(p_t text) returns public.kj_guru language plpgsql stable security definer set search_path = public as $$
declare r public.kj_guru;
begin
  select g.* into r from public.kj_sesi x join public.kj_guru g on g.username = x.pemilik
   where x.token_hash = public.kj__hash(p_t) and x.peran = 'guru' and x.kedaluwarsa > now();
  return r;
end $$;

create or replace function public.kj__sesi_habis() returns jsonb language sql immutable as $$
  select jsonb_build_object('ok', false, 'sesi', true, 'pesan', 'Sesi berakhir. Silakan masuk lagi.');
$$;

create or replace function public.kj__nama_pendek(p text) returns text language sql immutable as $$
  select case when array_length(regexp_split_to_array(btrim(p), '\s+'), 1) > 1
    then split_part(btrim(p), ' ', 1) || ' ' || left(split_part(regexp_replace(btrim(p), '\s+', ' ', 'g'), ' ', 2), 1) || '.'
    else btrim(p) end;
$$;

-- ---------- pemeriksa jawaban isian ----------
create or replace function public.kj__norm(s text) returns text language plpgsql immutable as $$
declare r text := coalesce(s, '');
begin
  r := regexp_replace(r, '\[([^\[\]|]+)\|[^\[\]|]+\]', '\1', 'g');           -- [汉字|pinyin] -> 汉字
  r := regexp_replace(r, '(\d)\s*\{', '\1 {', 'g');                           -- 1{3/10} -> 1 {3/10}
  r := regexp_replace(r, '\{\s*([^{}/]+?)\s*/\s*([^{}/]+?)\s*\}', '\1/\2', 'g'); -- {3/4} -> 3/4
  r := translate(r, '−–—×÷  ', '---x:  ');
  r := lower(btrim(r));
  r := regexp_replace(r, '\s+', ' ', 'g');
  r := regexp_replace(r, '\s*/\s*', '/', 'g');
  r := regexp_replace(r, '^["''“”‘’«»]+|["''“”‘’«»]+$', '', 'g');
  r := regexp_replace(r, '[\s.!?。！？,，]+$', '');
  return btrim(r);
end $$;

create or replace function public.kj__angka(s text) returns numeric language plpgsql immutable as $$
declare r text := replace(coalesce(s, ''), ' ', '');
begin
  r := regexp_replace(r, '^rp\.?', '');
  if r ~ '^-?\d{1,3}(\.\d{3})+(,\d+)?$' then r := replace(replace(r, '.', ''), ',', '.');
  elsif r ~ '^-?\d+,\d+$' then r := replace(r, ',', '.');
  elsif r ~ '^-?\d+(\.\d+)?$' then null;
  else return null;
  end if;
  return r::numeric;
exception when others then return null;
end $$;

create or replace function public.kj__sama(p_kunci text, p_jawab text) returns boolean language plpgsql immutable as $$
declare
  x text := public.kj__norm(p_kunci); y text := public.kj__norm(p_jawab);
  mx text[]; my text[]; nx numeric; ny numeric; lx text[]; ly text[]; semua_angka boolean;
begin
  if x = '' or y = '' then return false; end if;
  if x = y then return true; end if;
  if replace(x, ' ', '') = replace(y, ' ', '') and (x ~ '[一-鿿]' or x ~ '^[0-9 /]+$') then return true; end if;
  -- angka, boleh dengan satuan di salah satu sisi
  mx := regexp_match(x, '^(rp\.? ?)?(-?[0-9][0-9.,]*)\s*([a-z%°²³][a-z0-9²³]*)?$');
  my := regexp_match(y, '^(rp\.? ?)?(-?[0-9][0-9.,]*)\s*([a-z%°²³][a-z0-9²³]*)?$');
  if mx is not null and my is not null then
    nx := public.kj__angka(mx[2]); ny := public.kj__angka(my[2]);
    if nx is not null and ny is not null and nx = ny
       and (mx[3] is null or my[3] is null or mx[3] = my[3]) then return true; end if;
  end if;
  -- daftar: "3, 6, 9" (urutan bebas)
  if x ~ ', ' then
    lx := regexp_split_to_array(regexp_replace(x, ',?\s+dan\s+', ', ', 'g'), '\s*,\s*');
    semua_angka := not exists (select 1 from unnest(lx) t where public.kj__angka(t) is null);
    if semua_angka then
      ly := regexp_split_to_array(regexp_replace(y, '\s+dan\s+', ' ', 'g'), '[,;\s]+');
      return (select array_agg(public.kj__angka(t) order by public.kj__angka(t)) from unnest(lx) t)
           = (select array_agg(public.kj__angka(t) order by public.kj__angka(t)) from unnest(ly) t where t <> '');
    else
      ly := regexp_split_to_array(regexp_replace(y, ',?\s+dan\s+', ', ', 'g'), '\s*[,;]\s*');
      return (select array_agg(btrim(t) order by btrim(t)) from unnest(lx) t)
           = (select array_agg(btrim(t) order by btrim(t)) from unnest(ly) t where btrim(t) <> '');
    end if;
  end if;
  return false;
end $$;

-- satu kunci boleh berisi alternatif: "a atau b", "koma (,)", "{2/4} (sama dengan {1/2})"
create or replace function public.kj__sama_alt(p_kunci text, p_jawab text) returns boolean language plpgsql immutable as $$
declare alts text[] := '{}'; utama text; m text[]; a text; b text;
begin
  utama := btrim(regexp_replace(p_kunci, '\s*\([^()]*\)', '', 'g'));
  alts := alts || utama;
  for m in select regexp_matches(p_kunci, '\(([^()]*)\)', 'g') loop
    alts := alts || btrim(regexp_replace(m[1], '^\s*(sama dengan|atau|yaitu|=)\s*', '', 'i'));
  end loop;
  foreach a in array alts loop
    foreach b in array regexp_split_to_array(a, '\s+atau\s+', 'i') loop
      if public.kj__sama(b, p_jawab) then return true; end if;
    end loop;
  end loop;
  return false;
end $$;

-- jumlah kotak isian (kunci "saya; kamu" = 2 kotak)
create or replace function public.kj__n_isian(p_jenis text, p_kunci text) returns integer language sql immutable as $$
  select case when p_jenis = 'isian' and position(';' in regexp_replace(coalesce(p_kunci, ''), '\([^()]*\)', '', 'g')) > 0
    then array_length(regexp_split_to_array(btrim(regexp_replace(p_kunci, '\([^()]*\)', '', 'g')), '\s*;\s*'), 1) else 1 end;
$$;

create or replace function public.kj__cek(p_jenis text, p_kunci text, p_jawab text) returns boolean language plpgsql immutable as $$
declare k text; parts text[]; jp text[]; i int;
begin
  if p_jawab is null or btrim(p_jawab) = '' then return false; end if;
  if p_jenis = 'pg' then return lower(btrim(p_jawab)) = lower(btrim(p_kunci)); end if;
  if p_jenis <> 'isian' then return null; end if;
  k := btrim(regexp_replace(p_kunci, '\s*\([^()]*\)', '', 'g'));
  if position(';' in k) > 0 then
    parts := regexp_split_to_array(k, '\s*;\s*');
    jp := regexp_split_to_array(btrim(p_jawab), '\s*;\s*');
    if coalesce(array_length(jp, 1), 0) <> array_length(parts, 1) then
      jp := regexp_split_to_array(btrim(p_jawab), '\s*[,;]\s*');
    end if;
    if coalesce(array_length(jp, 1), 0) <> array_length(parts, 1) then return false; end if;
    for i in 1 .. array_length(parts, 1) loop
      if not public.kj__sama_alt(parts[i], jp[i]) then return false; end if;
    end loop;
    return true;
  end if;
  return public.kj__sama_alt(p_kunci, p_jawab);
end $$;

-- teks kunci untuk ditampilkan
create or replace function public.kj__kunci_teks(p_jenis text, p_opsi jsonb, p_kunci text) returns text language sql immutable as $$
  select case when p_jenis = 'pg'
    then coalesce(upper(p_kunci) || '. ' || (p_opsi ->> (ascii(lower(p_kunci)) - 97)), p_kunci)
    else p_kunci end;
$$;

-- soal untuk siswa (tanpa kunci)
create or replace function public.kj__soal_json(s bank.soal) returns jsonb language sql stable as $$
  select jsonb_build_object('id', s.id, 'jenis', s.jenis, 'soal', s.soal,
    'opsi', case when s.jenis = 'pg' then s.opsi else '[]'::jsonb end,
    'n', public.kj__n_isian(s.jenis, s.kunci), 'mapel', s.mapel, 'materi', s.materi,
    'bacaan', nullif(s.bacaan, ''), 'gambar', nullif(s.gambar, ''));
$$;

-- teks bacaan untuk sekumpulan soal
create or replace function public.kj__bacaan(p_ids text[]) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_object_agg(b.id, jsonb_build_object('judul', b.judul, 'teks', b.teks, 'gambar', nullif(b.gambar, ''))), '{}'::jsonb)
  from bank.bacaan b where b.id in (select distinct s.bacaan from bank.soal s where s.id = any(p_ids) and coalesce(s.bacaan, '') <> '');
$$;

-- penguasaan topik: rata-rata bergerak (0–100)
create or replace function public.kj__kuasai(p_u text, p_kelas smallint, p_mapel text, p_materi text, p_benar boolean) returns void
language sql security definer set search_path = public as $$
  insert into public.kj_kuasai as k (username, kelas, mapel, materi, benar, total, skor, diperbarui)
  values (p_u, p_kelas, p_mapel, p_materi, case when p_benar then 1 else 0 end, 1, case when p_benar then 15 else 0 end, now())
  on conflict (username, kelas, mapel, materi) do update set
    benar = k.benar + case when p_benar then 1 else 0 end, total = k.total + 1,
    skor = round((k.skor * 0.85 + case when p_benar then 15 else 0 end)::numeric, 2), diperbarui = now();
$$;

-- tingkat penguasaan
create or replace function public.kj__medali(p_skor real, p_total integer) returns text language sql immutable as $$
  select case when coalesce(p_total, 0) = 0 then ''
    when p_skor >= 85 and p_total >= 12 then 'emas'
    when p_skor >= 65 and p_total >= 8 then 'perak'
    when p_skor >= 40 and p_total >= 4 then 'perunggu'
    else 'mulai' end;
$$;

-- runtun yang masih berlaku hari ini
create or replace function public.kj__runtun_kini(s public.kj_siswa) returns integer language sql stable security definer set search_path = public as $$
  select case when s.runtun_tgl is null then 0
    when s.runtun_tgl >= public.kj__hari() - 1 then s.runtun
    when public.kj__terlewat(s.runtun_tgl, public.kj__hari()) <= s.pembeku then s.runtun
    else 0 end;
$$;

-- apakah misi harian sedang buka (jam WIB)
create or replace function public.kj__misi_buka() returns boolean language sql stable security definer set search_path = public as $$
  select (now() at time zone 'Asia/Jakarta')::time
    between coalesce((public.kj__atur('misi_buka') #>> '{}')::time, '05:00')
        and coalesce((public.kj__atur('misi_tutup') #>> '{}')::time, '21:00');
$$;

-- menyusun misi harian adaptif: 2 soal ulangan (pernah salah) + soal dari topik yang paling lemah, tersebar per mapel
create or replace function public.kj__misi_buat(p_u text, p_kelas smallint) returns text[] language plpgsql volatile security definer set search_path = public as $$
declare n int := greatest(3, least(20, coalesce((public.kj__atur('misi_jumlah'))::int, 10)));
  ulang text[]; pilih text[]; m int; batas int;
begin
  select array_agg(id) into ulang from (
    select j.soal_id id from public.kj_jawab j join bank.soal s on s.id = j.soal_id
    where j.username = p_u and not j.benar and s.kelas = p_kelas and s.jenis in ('pg','isian')
      and coalesce(s.bacaan, '') = '' and public.kj__mapel_ok(s.mapel)
      and not exists (select 1 from public.kj_jawab j2 where j2.username = p_u and j2.soal_id = j.soal_id and j2.benar and j2.dijawab > j.dijawab)
    group by j.soal_id order by random() limit 2) z;
  ulang := coalesce(ulang, '{}');

  select count(distinct mapel) into m from bank.soal where kelas = p_kelas and jenis in ('pg','isian') and public.kj__mapel_ok(mapel);
  batas := greatest(2, ceil(n::numeric / greatest(m, 1))::int + 1);

  with kandidat as (
    select s.id, s.mapel,
      -ln(greatest(random(), 1e-9)) / (1 + (100 - coalesce(k.skor, 50)) / 50.0) as kunci_acak
    from bank.soal s
    left join public.kj_kuasai k on k.username = p_u and k.kelas = s.kelas and k.mapel = s.mapel and k.materi = s.materi
    where s.kelas = p_kelas and s.jenis in ('pg','isian') and coalesce(s.bacaan, '') = '' and public.kj__mapel_ok(s.mapel)
      and s.id <> all(ulang)
      and not exists (select 1 from public.kj_jawab j where j.username = p_u and j.soal_id = s.id and j.benar and j.dijawab > now() - interval '21 days')
  ), urut as (
    select id, kunci_acak, row_number() over (partition by mapel order by kunci_acak) rn from kandidat
  )
  select array_agg(id) into pilih from (select id from urut where rn <= batas order by kunci_acak limit n - cardinality(ulang)) z;
  pilih := coalesce(pilih, '{}');

  -- cadangan bila soal baru habis: ambil acak tanpa batasan
  if cardinality(ulang) + cardinality(pilih) < n then
    select pilih || coalesce(array_agg(id), '{}') into pilih from (
      select s.id from bank.soal s where s.kelas = p_kelas and s.jenis in ('pg','isian') and coalesce(s.bacaan, '') = ''
        and public.kj__mapel_ok(s.mapel) and s.id <> all(ulang) and s.id <> all(pilih)
      order by random() limit n - cardinality(ulang) - cardinality(pilih)) z;
  end if;

  return (select array_agg(id order by random()) from unnest(ulang || pilih) id);
end $$;

-- pembersihan berkala (dipanggil saat panel guru dibuka)
create or replace function public.kj__bersih() returns void language sql security definer set search_path = public as $$
  delete from public.kj_sesi where kedaluwarsa < now();
  delete from public.kj_jawab where dijawab < now() - interval '365 days';
  delete from public.kj_harian where tanggal < public.kj__hari() - 90;
$$;

revoke execute on function public.kj__hari(), public.kj__atur(text), public.kj__mapel_ok(text), public.kj__terlewat(date, date),
  public.kj__token(), public.kj__hash(text), public.kj__siswa(text), public.kj__guru(text), public.kj__sesi_habis(),
  public.kj__nama_pendek(text), public.kj__norm(text), public.kj__angka(text), public.kj__sama(text, text),
  public.kj__sama_alt(text, text), public.kj__n_isian(text, text), public.kj__cek(text, text, text),
  public.kj__kunci_teks(text, jsonb, text), public.kj__soal_json(bank.soal), public.kj__bacaan(text[]),
  public.kj__kuasai(text, smallint, text, text, boolean), public.kj__medali(real, integer), public.kj__runtun_kini(public.kj_siswa),
  public.kj__misi_buka(), public.kj__misi_buat(text, smallint), public.kj__bersih()
from public, anon, authenticated;

-- ---------- bagian: kelas_juara_3_perbaikan_cek ----------
create or replace function public.kj__norm(s text) returns text language plpgsql immutable as $$
declare r text := coalesce(s, ''); r2 text;
begin
  r := regexp_replace(r, '\[([^\[\]|]+)\|[^\[\]|]+\]', '\1', 'g');
  r := regexp_replace(r, '(\d)\s*\{', '\1 {', 'g');
  r := regexp_replace(r, '\{\s*([^{}/]+?)\s*/\s*([^{}/]+?)\s*\}', '\1/\2', 'g');
  r := translate(r, '−–—×÷  ', '---x:  ');
  r := lower(btrim(r));
  r := regexp_replace(r, '\s+', ' ', 'g');
  r := regexp_replace(r, '\s*/\s*', '/', 'g');
  r2 := regexp_replace(r, '^["''“”‘’«»]+|["''“”‘’«»]+$', '', 'g');
  if btrim(r2) <> '' then r := r2; end if;
  r2 := regexp_replace(r, '[\s.!?。！？,，]+$', '');
  if btrim(r2) <> '' then r := r2; end if;
  return btrim(r);
end $$;

create or replace function public.kj__sama_alt(p_kunci text, p_jawab text) returns boolean language plpgsql immutable as $$
declare alts text[] := '{}'; m text[]; a text; b text; jw text[];
begin
  alts := alts || btrim(regexp_replace(p_kunci, '\s*\([^()]*\)', '', 'g')) || btrim(p_kunci);
  for m in select regexp_matches(p_kunci, '\(([^()]*)\)', 'g') loop
    alts := alts || btrim(regexp_replace(m[1], '^\s*(sama dengan|atau|yaitu|=)\s*', '', 'i'));
  end loop;
  jw := array[p_jawab];
  if p_jawab ~ '\([^()]*\)' then jw := jw || btrim(regexp_replace(p_jawab, '\s*\([^()]*\)', '', 'g')); end if;
  foreach a in array alts loop
    foreach b in array regexp_split_to_array(a, '\s+atau\s+', 'i') loop
      if btrim(b) <> '' and (public.kj__sama(b, jw[1]) or (cardinality(jw) > 1 and public.kj__sama(b, jw[2]))) then return true; end if;
    end loop;
  end loop;
  return false;
end $$;
revoke execute on function public.kj__norm(text), public.kj__sama_alt(text, text) from public, anon, authenticated;

-- ---------- bagian: kelas_juara_4_perbaikan_pecahan ----------
create or replace function public.kj__sama(p_kunci text, p_jawab text) returns boolean language plpgsql immutable as $$
declare
  x text := public.kj__norm(p_kunci); y text := public.kj__norm(p_jawab);
  mx text[]; my text[]; nx numeric; ny numeric; lx text[]; ly text[]; semua_angka boolean;
begin
  if x = '' or y = '' then return false; end if;
  if x = y then return true; end if;
  if x ~ '[一-鿿]' and replace(x, ' ', '') = replace(y, ' ', '') then return true; end if;
  mx := regexp_match(x, '^(rp\.? ?)?(-?[0-9][0-9.,]*)\s*([a-z%°²³][a-z0-9²³]*)?$');
  my := regexp_match(y, '^(rp\.? ?)?(-?[0-9][0-9.,]*)\s*([a-z%°²³][a-z0-9²³]*)?$');
  if mx is not null and my is not null then
    nx := public.kj__angka(mx[2]); ny := public.kj__angka(my[2]);
    if nx is not null and ny is not null and nx = ny
       and (mx[3] is null or my[3] is null or mx[3] = my[3]) then return true; end if;
  end if;
  if x ~ ', ' then
    lx := regexp_split_to_array(regexp_replace(x, ',?\s+dan\s+', ', ', 'g'), '\s*,\s*');
    semua_angka := not exists (select 1 from unnest(lx) t where public.kj__angka(t) is null);
    if semua_angka then
      ly := regexp_split_to_array(regexp_replace(y, '\s+dan\s+', ' ', 'g'), '[,;\s]+');
      return (select array_agg(public.kj__angka(t) order by public.kj__angka(t)) from unnest(lx) t)
           = (select array_agg(public.kj__angka(t) order by public.kj__angka(t)) from unnest(ly) t where t <> '');
    else
      ly := regexp_split_to_array(regexp_replace(y, ',?\s+dan\s+', ', ', 'g'), '\s*[,;]\s*');
      return (select array_agg(btrim(t) order by btrim(t)) from unnest(lx) t)
           = (select array_agg(btrim(t) order by btrim(t)) from unnest(ly) t where btrim(t) <> '');
    end if;
  end if;
  return false;
end $$;
revoke execute on function public.kj__sama(text, text) from public, anon, authenticated;

-- ---------- bagian: kelas_juara_5a_fungsi_siswa ----------
-- ===================== FUNGSI UNTUK SISWA (1) =====================
create or replace function public.kj_info() returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('ok', true, 'sekolah', public.kj__atur('sekolah'),
    'pendaftaran', coalesce((public.kj__atur('pendaftaran'))::boolean, false),
    'guru_ada', exists (select 1 from public.kj_guru));
$$;

create or replace function public.kj_masuk(p_username text, p_pin text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; tok text;
begin
  p_username := lower(btrim(coalesce(p_username, '')));
  select * into s from public.kj_siswa where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Username atau PIN salah.'); end if;
  if s.terkunci_sampai is not null and s.terkunci_sampai > now() then
    return jsonb_build_object('ok', false, 'pesan', 'Terlalu banyak salah PIN. Tunggu ' || ceil(extract(epoch from s.terkunci_sampai - now()) / 60)::int || ' menit lagi.');
  end if;
  if s.pin_hash <> extensions.crypt(coalesce(p_pin, ''), s.pin_hash) then
    update public.kj_siswa set
      salah_pin = case when salah_pin + 1 >= 5 then 0 else salah_pin + 1 end,
      terkunci_sampai = case when salah_pin + 1 >= 5 then now() + interval '5 minutes' else terkunci_sampai end
    where username = s.username;
    return jsonb_build_object('ok', false, 'pesan', 'Username atau PIN salah.');
  end if;
  if s.status = 'menunggu' then return jsonb_build_object('ok', false, 'pesan', 'Akunmu belum disetujui guru. Coba lagi nanti, ya.'); end if;
  if s.status = 'lulus' then return jsonb_build_object('ok', false, 'pesan', 'Akun ini sudah lulus. Selamat!'); end if;
  update public.kj_siswa set salah_pin = 0, terkunci_sampai = null, terakhir = now() where username = s.username;
  delete from public.kj_sesi where pemilik = s.username and peran = 'siswa' and kedaluwarsa < now();
  tok := public.kj__token();
  insert into public.kj_sesi (token_hash, peran, pemilik, kedaluwarsa) values (public.kj__hash(tok), 'siswa', s.username, now() + interval '30 days');
  return jsonb_build_object('ok', true, 'token', tok, 'nama', s.nama);
end $$;

create or replace function public.kj_daftar(p_nama text, p_kelas integer, p_rombel text, p_username text, p_pin text) returns jsonb
language plpgsql security definer set search_path = public as $$
begin
  if not coalesce((public.kj__atur('pendaftaran'))::boolean, false) then
    return jsonb_build_object('ok', false, 'pesan', 'Pendaftaran sedang ditutup. Minta akun kepada gurumu.');
  end if;
  p_username := lower(btrim(coalesce(p_username, '')));
  if p_username !~ '^[a-z0-9_.]{3,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Username 3–20 huruf kecil/angka, tanpa spasi.'); end if;
  if coalesce(p_pin, '') !~ '^\d{4}$' then return jsonb_build_object('ok', false, 'pesan', 'PIN harus 4 angka.'); end if;
  if coalesce(btrim(p_nama), '') = '' or char_length(p_nama) > 60 then return jsonb_build_object('ok', false, 'pesan', 'Isi nama lengkapmu.'); end if;
  if p_kelas not between 1 and 6 then return jsonb_build_object('ok', false, 'pesan', 'Pilih kelas 1–6.'); end if;
  if exists (select 1 from public.kj_siswa where username = p_username) then return jsonb_build_object('ok', false, 'pesan', 'Username sudah dipakai. Pilih yang lain.'); end if;
  insert into public.kj_siswa (username, pin_hash, nama, kelas, rombel, status)
  values (p_username, extensions.crypt(p_pin, extensions.gen_salt('bf', 8)), btrim(p_nama), p_kelas, upper(left(btrim(coalesce(p_rombel, '')), 10)), 'menunggu');
  return jsonb_build_object('ok', true, 'pesan', 'Pendaftaran terkirim! Tunggu gurumu menyetujui akunmu.');
end $$;

create or replace function public.kj_keluar(p_t text) returns jsonb language sql security definer set search_path = public as $$
  delete from public.kj_sesi where token_hash = public.kj__hash(p_t);
  select jsonb_build_object('ok', true);
$$;

create or replace function public.kj__ulang_ids(p_u text, p_kelas smallint) returns text[] language sql stable security definer set search_path = public as $$
  select coalesce(array_agg(distinct j.soal_id), '{}') from public.kj_jawab j join bank.soal so on so.id = j.soal_id and so.kelas = p_kelas
  where j.username = p_u and not j.benar and so.jenis in ('pg','isian')
    and not exists (select 1 from public.kj_jawab j2 where j2.username = j.username and j2.soal_id = j.soal_id and j2.benar and j2.dijawab > j.dijawab);
$$;

create or replace function public.kj__statistik(s public.kj_siswa) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('benar', s.benar_total, 'misi', s.misi_selesai, 'sempurna', s.misi_sempurna, 'pr', s.pr_selesai,
    'emas', (select count(*) from public.kj_kuasai k where k.username = s.username and public.kj__medali(k.skor, k.total) = 'emas'),
    'perak', (select count(*) from public.kj_kuasai k where k.username = s.username and public.kj__medali(k.skor, k.total) in ('emas','perak')),
    'barang', cardinality(s.barang), 'runtun_maks', s.runtun_maks);
$$;
revoke execute on function public.kj__ulang_ids(text, smallint), public.kj__statistik(public.kj_siswa) from public, anon, authenticated;

create or replace function public.kj_saya(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; hari date := public.kj__hari(); h public.kj_harian;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  update public.kj_siswa set terakhir = now() where username = s.username;
  select * into h from public.kj_harian where username = s.username and tanggal = hari;
  return jsonb_build_object('ok', true,
    'siswa', jsonb_build_object('username', s.username, 'nama', s.nama, 'kelas', s.kelas, 'rombel', s.rombel,
      'koin', s.koin, 'xp', s.xp, 'runtun', public.kj__runtun_kini(s), 'runtun_maks', s.runtun_maks, 'pembeku', s.pembeku,
      'avatar', s.avatar, 'barang', to_jsonb(s.barang)),
    'atur', jsonb_build_object('sekolah', public.kj__atur('sekolah'), 'toko', public.kj__atur('toko'), 'peringkat', public.kj__atur('peringkat'),
      'misi_buka', public.kj__atur('misi_buka'), 'misi_tutup', public.kj__atur('misi_tutup'),
      'misi_jumlah', public.kj__atur('misi_jumlah'), 'buka', public.kj__misi_buka()),
    'misi', case when h.username is null then null else jsonb_build_object('jumlah', cardinality(h.soal),
      'dijawab', (select count(*) from jsonb_each(h.status) e where coalesce((e.value->>'b')::boolean, false) or coalesce((e.value->>'c')::int, 0) >= 2),
      'benar', (select count(*) from jsonb_each(h.status) e where coalesce((e.value->>'b')::boolean, false)),
      'selesai', h.selesai_pada is not null, 'sempurna', h.sempurna) end,
    'bonus', s.bonus_tgl is distinct from hari, 'bonus_hari', s.bonus_hari,
    'pr', (select coalesce(jsonb_agg(x), '[]'::jsonb) from (
        select jsonb_build_object('id', p.id, 'judul', p.judul, 'mapel', p.mapel, 'tenggat', p.tenggat, 'jumlah', cardinality(p.soal)) x
        from public.kj_pr p where p.kelas = s.kelas and (p.rombel = '' or p.rombel = s.rombel) and p.mulai <= now() and p.tenggat > now()
          and not exists (select 1 from public.kj_pr_kerja k where k.pr_id = p.id and k.username = s.username and k.coba > 0)
        order by p.tenggat limit 5) z),
    'pengumuman', (select coalesce(jsonb_agg(x), '[]'::jsonb) from (
        select jsonb_build_object('id', a.id, 'judul', a.judul, 'isi', a.isi, 'dibuat', a.dibuat,
          'guru', coalesce((select g.nama from public.kj_guru g where g.username = a.guru), a.guru)) x
        from public.kj_pengumuman a where (a.kelas is null or a.kelas = s.kelas) and (a.rombel = '' or a.rombel = s.rombel)
          and a.dibuat > now() - interval '30 days' order by a.dibuat desc limit 3) z),
    'statistik', public.kj__statistik(s),
    'ulang', cardinality(public.kj__ulang_ids(s.username, s.kelas)));
end $$;

create or replace function public.kj_bonus(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; hari date := public.kj__hari(); n int; k int;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if s.bonus_tgl = hari then return jsonb_build_object('ok', false, 'pesan', 'Bonus hari ini sudah diambil. Datang lagi besok!'); end if;
  n := case when s.bonus_tgl is not null and (s.bonus_tgl = hari - 1 or public.kj__terlewat(s.bonus_tgl, hari) = 0) then s.bonus_hari + 1 else 1 end;
  k := 2 + least(n, 7);
  update public.kj_siswa set bonus_tgl = hari, bonus_hari = n, koin = koin + k, xp = xp + 5 where username = s.username;
  insert into public.kj_log (username, jenis, koin, xp, ket) values (s.username, 'bonus', k, 5, 'Bonus harian hari ke-' || n);
  return jsonb_build_object('ok', true, 'koin', k, 'xp', 5, 'hari', n);
end $$;

create or replace function public.kj_misi(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; hari date := public.kj__hari(); h public.kj_harian; arr text[];
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not public.kj__misi_buka() then
    return jsonb_build_object('ok', true, 'tutup', true, 'buka', public.kj__atur('misi_buka'), 'jam_tutup', public.kj__atur('misi_tutup'));
  end if;
  select * into h from public.kj_harian where username = s.username and tanggal = hari;
  if not found then
    arr := public.kj__misi_buat(s.username, s.kelas);
    if arr is null or cardinality(arr) = 0 then return jsonb_build_object('ok', false, 'pesan', 'Belum ada soal untuk kelasmu. Beri tahu gurumu, ya.'); end if;
    insert into public.kj_harian (username, tanggal, soal) values (s.username, hari, arr) on conflict do nothing;
    select * into h from public.kj_harian where username = s.username and tanggal = hari;
  end if;
  return jsonb_build_object('ok', true, 'tutup', false, 'tanggal', hari, 'selesai', h.selesai_pada is not null, 'sempurna', h.sempurna,
    'status', h.status,
    'soal', (select coalesce(jsonb_agg(public.kj__soal_json(so) order by array_position(h.soal, so.id)), '[]'::jsonb) from bank.soal so where so.id = any(h.soal)));
end $$;

create or replace function public.kj_jawab(p_t text, p_soal text, p_jawab text, p_sumber text, p_coba integer default 1) returns jsonb
language plpgsql security definer set search_path = public as $$
declare
  s public.kj_siswa; so bank.soal; hari date := public.kj__hari(); h public.kj_harian; st jsonb; st2 jsonb;
  c int; b boolean; kn int := 0; xn int := 0; tampil boolean; selesai boolean := false; bonus jsonb; sudah boolean;
  smp boolean; lewat int; pakai int := 0; baru int; bk int; bx int;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if p_sumber not in ('misi', 'latihan', 'ulang') then return jsonb_build_object('ok', false, 'pesan', 'Sumber tidak dikenal.'); end if;
  select * into so from bank.soal where id = p_soal;
  if not found or so.kelas <> s.kelas or so.jenis not in ('pg', 'isian') then
    return jsonb_build_object('ok', false, 'pesan', 'Soal ini tidak tersedia untuk kelasmu.');
  end if;
  b := coalesce(public.kj__cek(so.jenis, so.kunci, left(coalesce(p_jawab, ''), 500)), false);

  if p_sumber = 'misi' then
    if not public.kj__misi_buka() then return jsonb_build_object('ok', false, 'pesan', 'Misi harian sedang tutup.'); end if;
    select * into h from public.kj_harian where username = s.username and tanggal = hari for update;
    if not found or not (p_soal = any(h.soal)) then return jsonb_build_object('ok', false, 'pesan', 'Soal ini bukan bagian misi hari ini.'); end if;
    st := coalesce(h.status -> p_soal, '{}'::jsonb);
    if coalesce((st->>'b')::boolean, false) or coalesce((st->>'c')::int, 0) >= 2 then
      return jsonb_build_object('ok', false, 'pesan', 'Soal ini sudah selesai.', 'status', st);
    end if;
    c := coalesce((st->>'c')::int, 0) + 1;
    if b then kn := case when c = 1 then 5 else 2 end; xn := case when c = 1 then 10 else 5 end; else xn := 1; end if;
    tampil := b or c >= 2;
    st := jsonb_build_object('c', c, 'b', b, 'j', left(coalesce(p_jawab, ''), 200))
      || case when tampil then jsonb_build_object('kunci', so.kunci, 'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci)) else '{}'::jsonb end;
    update public.kj_harian set status = status || jsonb_build_object(p_soal, st) where username = s.username and tanggal = hari
      returning status into st2;
  else
    c := greatest(1, least(2, coalesce(p_coba, 1)));
    sudah := exists (select 1 from public.kj_jawab j where j.username = s.username and j.soal_id = p_soal and j.benar
                     and j.dijawab >= (hari::timestamp at time zone 'Asia/Jakarta'));
    if b and not sudah then
      if p_sumber = 'ulang' then kn := case when c = 1 then 2 else 1 end; xn := case when c = 1 then 6 else 3 end;
      else kn := case when c = 1 then 1 else 0 end; xn := case when c = 1 then 4 else 2 end; end if;
    end if;
    tampil := b or c >= 2;
  end if;

  insert into public.kj_jawab (username, soal_id, sumber, benar, percobaan, koin, xp) values (s.username, p_soal, p_sumber, b, c, kn, xn);
  if c = 1 then perform public.kj__kuasai(s.username, so.kelas, so.mapel, so.materi, b); end if;
  update public.kj_siswa set koin = koin + kn, xp = xp + xn, benar_total = benar_total + case when b then 1 else 0 end, terakhir = now()
  where username = s.username;

  if p_sumber = 'misi' and h.selesai_pada is null then
    if not exists (select 1 from unnest(h.soal) x where exists (select 1 from bank.soal where id = x)
                   and not (coalesce(((st2 -> x) ->> 'b')::boolean, false) or coalesce(((st2 -> x) ->> 'c')::int, 0) >= 2)) then
      selesai := true;
      smp := not exists (select 1 from unnest(h.soal) x where exists (select 1 from bank.soal where id = x)
                         and not (coalesce(((st2 -> x) ->> 'b')::boolean, false) and coalesce(((st2 -> x) ->> 'c')::int, 0) = 1));
      select * into s from public.kj_siswa where username = s.username;
      if s.runtun_tgl is null then baru := 1;
      elsif s.runtun_tgl >= hari then baru := s.runtun;
      elsif s.runtun_tgl = hari - 1 then baru := s.runtun + 1;
      else
        lewat := public.kj__terlewat(s.runtun_tgl, hari);
        if lewat = 0 then baru := s.runtun + 1;
        elsif lewat <= s.pembeku then baru := s.runtun + 1; pakai := lewat;
        else baru := 1; end if;
      end if;
      bk := 20 + case when smp then 10 else 0 end; bx := 30;
      update public.kj_harian set selesai_pada = now(), sempurna = smp where username = s.username and tanggal = hari;
      update public.kj_siswa set runtun = baru, runtun_maks = greatest(runtun_maks, baru), runtun_tgl = hari, pembeku = pembeku - pakai,
        koin = koin + bk, xp = xp + bx, misi_selesai = misi_selesai + 1, misi_sempurna = misi_sempurna + case when smp then 1 else 0 end
      where username = s.username;
      insert into public.kj_log (username, jenis, koin, xp, ket)
      values (s.username, 'misi', bk, bx, 'Misi harian selesai' || case when smp then ' — sempurna!' else '' end);
      bonus := jsonb_build_object('koin', bk, 'xp', bx, 'sempurna', smp, 'runtun', baru, 'pembeku_dipakai', pakai);
    end if;
  end if;

  return jsonb_build_object('ok', true, 'benar', b, 'coba', c, 'boleh_ulang', not tampil,
    'kunci', case when tampil then so.kunci end,
    'kunci_teks', case when tampil then public.kj__kunci_teks(so.jenis, so.opsi, so.kunci) end,
    'koin', kn, 'xp', xn, 'misi_selesai', selesai, 'bonus', bonus, 'mapel', so.mapel, 'materi', so.materi);
end $$;

-- ---------- bagian: kelas_juara_5b_fungsi_siswa ----------
-- ===================== FUNGSI UNTUK SISWA (2) =====================
create or replace function public.kj__topik_json(p_u text, p_kelas smallint) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('mapel', t.mapel, 'materi', t.materi, 'n', t.n, 'n_semua', t.n_semua,
      'skor', round(coalesce(t.skor, 0)), 'total', coalesce(t.total, 0), 'medali', public.kj__medali(t.skor, t.total),
      'ada_materi', exists (select 1 from public.kj_materi m where m.kelas = p_kelas and m.mapel = t.mapel and m.materi = t.materi and btrim(m.isi) <> ''))
    order by t.mapel, t.materi), '[]'::jsonb)
  from (select so.mapel, so.materi, count(*) filter (where so.jenis in ('pg','isian')) n, count(*) n_semua, max(k.skor) skor, max(k.total) total
        from bank.soal so left join public.kj_kuasai k on k.username = p_u and k.kelas = so.kelas and k.mapel = so.mapel and k.materi = so.materi
        where so.kelas = p_kelas and public.kj__mapel_ok(so.mapel) group by so.mapel, so.materi) t;
$$;
revoke execute on function public.kj__topik_json(text, smallint) from public, anon, authenticated;

create or replace function public.kj_topik(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'kelas', s.kelas, 'topik', public.kj__topik_json(s.username, s.kelas),
    'ulang', cardinality(public.kj__ulang_ids(s.username, s.kelas)));
end $$;

create or replace function public.kj_materi_buka(p_t text, p_mapel text, p_materi text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; m public.kj_materi; k public.kj_kuasai;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not exists (select 1 from bank.soal where kelas = s.kelas and mapel = p_mapel and materi = p_materi) then
    return jsonb_build_object('ok', false, 'pesan', 'Materi ini bukan untuk kelasmu.');
  end if;
  select * into m from public.kj_materi where kelas = s.kelas and mapel = p_mapel and materi = p_materi;
  select * into k from public.kj_kuasai where username = s.username and kelas = s.kelas and mapel = p_mapel and materi = p_materi;
  return jsonb_build_object('ok', true, 'mapel', p_mapel, 'materi', p_materi, 'kelas', s.kelas,
    'isi', coalesce(m.isi, ''), 'video', coalesce(m.video, ''),
    'skor', round(coalesce(k.skor, 0)), 'total', coalesce(k.total, 0), 'medali', public.kj__medali(k.skor, k.total),
    'n', (select count(*) from bank.soal where kelas = s.kelas and mapel = p_mapel and materi = p_materi and jenis in ('pg','isian')),
    'contoh', (select coalesce(jsonb_agg(public.kj__soal_json(so) || jsonb_build_object('kunci', so.kunci, 'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci))), '[]'::jsonb)
               from (select * from bank.soal where kelas = s.kelas and mapel = p_mapel and materi = p_materi and jenis in ('pg','isian')
                     and coalesce(bacaan, '') = '' order by md5(id) limit 3) so));
end $$;

create or replace function public.kj_latihan(p_t text, p_mapel text, p_materi text, p_jumlah integer default 10) returns jsonb
language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; ids text[];
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  select array_agg(id) into ids from (
    select so.id from bank.soal so where so.kelas = s.kelas and so.mapel = p_mapel and so.materi = p_materi and so.jenis in ('pg','isian')
    order by exists (select 1 from public.kj_jawab j where j.username = s.username and j.soal_id = so.id and j.benar and j.dijawab > now() - interval '7 days'), random()
    limit greatest(5, least(20, coalesce(p_jumlah, 10)))) z;
  if ids is null then return jsonb_build_object('ok', false, 'pesan', 'Belum ada soal latihan untuk topik ini.'); end if;
  return jsonb_build_object('ok', true, 'soal', (select jsonb_agg(public.kj__soal_json(so) order by random()) from bank.soal so where so.id = any(ids)),
    'bacaan', public.kj__bacaan(ids));
end $$;

create or replace function public.kj_ulang(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; semua text[]; ids text[];
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  semua := public.kj__ulang_ids(s.username, s.kelas);
  select array_agg(x) into ids from (select x from unnest(semua) x order by random() limit 10) z;
  if ids is null then return jsonb_build_object('ok', true, 'total', 0, 'soal', '[]'::jsonb, 'bacaan', '{}'::jsonb); end if;
  return jsonb_build_object('ok', true, 'total', cardinality(semua),
    'soal', (select jsonb_agg(public.kj__soal_json(so)) from bank.soal so where so.id = any(ids)), 'bacaan', public.kj__bacaan(ids));
end $$;

create or replace function public.kj_pr_daftar(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'pr', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'judul', p.judul, 'catatan', p.catatan, 'mapel', p.mapel,
      'mulai', p.mulai, 'tenggat', p.tenggat, 'jumlah', cardinality(p.soal), 'maks_coba', p.maks_coba, 'coba', coalesce(k.coba, 0),
      'nilai', k.nilai, 'nilai_terbaik', k.nilai_terbaik, 'perlu_dinilai', coalesce(k.perlu_dinilai, false), 'selesai', k.selesai,
      'lewat', p.tenggat < now(), 'guru', coalesce((select g.nama from public.kj_guru g where g.username = p.guru), p.guru))
    order by (coalesce(k.coba, 0) > 0), p.tenggat), '[]'::jsonb)
    from public.kj_pr p left join public.kj_pr_kerja k on k.pr_id = p.id and k.username = s.username
    where p.kelas = s.kelas and (p.rombel = '' or p.rombel = s.rombel) and p.mulai <= now() and p.tenggat > now() - interval '45 days'));
end $$;

create or replace function public.kj_pr_buka(p_t text, p_id bigint) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; p public.kj_pr; k public.kj_pr_kerja; tampil boolean;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  select * into p from public.kj_pr where id = p_id and kelas = s.kelas and (rombel = '' or rombel = s.rombel) and mulai <= now();
  if not found then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  select * into k from public.kj_pr_kerja where pr_id = p.id and username = s.username;
  tampil := coalesce(k.coba, 0) > 0 and ((p.tampil_kunci = 'selesai' and (k.coba >= p.maks_coba or now() > p.tenggat))
                                       or (p.tampil_kunci = 'tenggat' and now() > p.tenggat));
  return jsonb_build_object('ok', true,
    'pr', jsonb_build_object('id', p.id, 'judul', p.judul, 'catatan', p.catatan, 'mapel', p.mapel, 'tenggat', p.tenggat,
      'maks_coba', p.maks_coba, 'acak', p.acak, 'tampil_kunci', p.tampil_kunci, 'lewat', now() > p.tenggat),
    'kerja', case when k.pr_id is null then null else jsonb_build_object('coba', k.coba, 'jawaban', k.jawaban, 'nilai', k.nilai,
      'nilai_terbaik', k.nilai_terbaik, 'benar', k.benar, 'jumlah', k.jumlah, 'perlu_dinilai', k.perlu_dinilai, 'selesai', k.selesai) end,
    'boleh', coalesce(k.coba, 0) < p.maks_coba, 'tampil', tampil,
    'soal', (select coalesce(jsonb_agg(public.kj__soal_json(so) || case when tampil then jsonb_build_object('kunci', so.kunci,
                'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci), 'hasil', k.hasil -> so.id, 'nilai_uraian', k.nilai_uraian -> so.id) else '{}'::jsonb end
              order by array_position(p.soal, so.id)), '[]'::jsonb) from bank.soal so where so.id = any(p.soal)),
    'bacaan', public.kj__bacaan(p.soal));
end $$;

create or replace function public.kj_pr_kumpul(p_t text, p_id bigint, p_jawaban jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; p public.kj_pr; k public.kj_pr_kerja; so bank.soal; hasil jsonb := '{}'::jsonb; bn int := 0; jml int := 0;
  ada_uraian boolean := false; b boolean; nilai numeric; pertama boolean; kn int := 0; xn int := 0;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if p_jawaban is null or jsonb_typeof(p_jawaban) <> 'object' or pg_column_size(p_jawaban) > 200000 then
    return jsonb_build_object('ok', false, 'pesan', 'Jawaban tidak valid.');
  end if;
  select * into p from public.kj_pr where id = p_id and kelas = s.kelas and (rombel = '' or rombel = s.rombel) and mulai <= now();
  if not found then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  select * into k from public.kj_pr_kerja where pr_id = p.id and username = s.username for update;
  if coalesce(k.coba, 0) >= p.maks_coba then return jsonb_build_object('ok', false, 'pesan', 'Kesempatan mengerjakan PR ini sudah habis.'); end if;
  pertama := coalesce(k.coba, 0) = 0;
  for so in select * from bank.soal where id = any(p.soal) loop
    jml := jml + 1;
    if so.jenis in ('pg', 'isian') then
      b := coalesce(public.kj__cek(so.jenis, so.kunci, left(coalesce(p_jawaban ->> so.id, ''), 500)), false);
      hasil := hasil || jsonb_build_object(so.id, b);
      if b then bn := bn + 1; end if;
      insert into public.kj_jawab (username, soal_id, sumber, benar) values (s.username, so.id, 'pr', b);
      perform public.kj__kuasai(s.username, so.kelas, so.mapel, so.materi, b);
    else
      ada_uraian := true;
      hasil := hasil || jsonb_build_object(so.id, null);
    end if;
  end loop;
  nilai := case when jml > 0 then round(100.0 * bn / jml, 1) else 0 end;
  insert into public.kj_pr_kerja as w (pr_id, username, coba, jawaban, hasil, nilai_uraian, benar, jumlah, nilai, nilai_terbaik, perlu_dinilai, selesai)
  values (p.id, s.username, 1, p_jawaban, hasil, '{}'::jsonb, bn, jml, nilai, nilai, ada_uraian, now())
  on conflict (pr_id, username) do update set coba = w.coba + 1, jawaban = excluded.jawaban, hasil = excluded.hasil, nilai_uraian = '{}'::jsonb,
    benar = excluded.benar, jumlah = excluded.jumlah, nilai = excluded.nilai,
    nilai_terbaik = greatest(coalesce(w.nilai_terbaik, 0), excluded.nilai), perlu_dinilai = excluded.perlu_dinilai, selesai = now();
  if pertama then
    kn := 10 + case when nilai = 100 and not ada_uraian then 10 else 0 end; xn := 20;
    update public.kj_siswa set koin = koin + kn, xp = xp + xn, pr_selesai = pr_selesai + 1, benar_total = benar_total + bn where username = s.username;
    insert into public.kj_log (username, jenis, koin, xp, ket) values (s.username, 'pr', kn, xn, 'PR: ' || p.judul);
  else
    update public.kj_siswa set benar_total = benar_total + bn where username = s.username;
  end if;
  return jsonb_build_object('ok', true, 'nilai', nilai, 'benar', bn, 'jumlah', jml, 'perlu_dinilai', ada_uraian, 'koin', kn, 'xp', xn);
end $$;

create or replace function public.kj_beli(p_t text, p_id text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; b public.kj_barang;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not coalesce((public.kj__atur('toko'))::boolean, true) then return jsonb_build_object('ok', false, 'pesan', 'Toko sedang ditutup oleh guru.'); end if;
  select * into b from public.kj_barang where id = p_id;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Barang tidak ditemukan.'); end if;
  if b.jenis = 'pembeku' then
    if s.pembeku >= 2 then return jsonb_build_object('ok', false, 'pesan', 'Kamu sudah punya 2 pembeku (paling banyak 2).'); end if;
  elsif b.harga = 0 or b.id = any(s.barang) then return jsonb_build_object('ok', false, 'pesan', 'Barang ini sudah kamu miliki.');
  end if;
  if s.koin < b.harga then return jsonb_build_object('ok', false, 'pesan', 'Koinmu belum cukup. Kerjakan misi harian untuk menambah koin!'); end if;
  update public.kj_siswa set koin = koin - b.harga,
    barang = case when b.jenis = 'pembeku' then barang else barang || b.id end,
    pembeku = pembeku + case when b.jenis = 'pembeku' then 1 else 0 end
  where username = s.username returning * into s;
  insert into public.kj_log (username, jenis, koin, xp, ket) values (s.username, 'beli', -b.harga, 0, 'Membeli ' || b.nama);
  return jsonb_build_object('ok', true, 'koin', s.koin, 'barang', to_jsonb(s.barang), 'pembeku', s.pembeku, 'nama', b.nama);
end $$;

create or replace function public.kj_avatar(p_t text, p_avatar jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; j text; v text; hasil jsonb := '{}'::jsonb;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  foreach j in array array['warna', 'topi', 'aksesori', 'latar'] loop
    v := coalesce(p_avatar ->> j, '');
    if v <> '' then
      if not exists (select 1 from public.kj_barang b where b.id = v and b.jenis = j and (b.harga = 0 or b.id = any(s.barang))) then
        return jsonb_build_object('ok', false, 'pesan', 'Barang belum dimiliki.');
      end if;
      hasil := hasil || jsonb_build_object(j, v);
    end if;
  end loop;
  update public.kj_siswa set avatar = hasil where username = s.username;
  return jsonb_build_object('ok', true, 'avatar', hasil);
end $$;

create or replace function public.kj_peringkat(p_t text, p_lingkup text default 'rombel') returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; mulai timestamptz;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not coalesce((public.kj__atur('peringkat'))::boolean, true) then return jsonb_build_object('ok', false, 'pesan', 'Papan peringkat sedang dimatikan guru.'); end if;
  mulai := date_trunc('week', now() at time zone 'Asia/Jakarta') at time zone 'Asia/Jakarta';
  return (with peserta as (
      select username, nama, avatar from public.kj_siswa where status = 'aktif' and kelas = s.kelas and (p_lingkup = 'kelas' or rombel = s.rombel)),
    skor as (select p.username, p.nama, p.avatar,
      coalesce((select sum(xp) from public.kj_jawab j where j.username = p.username and j.dijawab >= mulai), 0)
      + coalesce((select sum(xp) from public.kj_log l where l.username = p.username and l.waktu >= mulai), 0) as xp from peserta p),
    urut as (select *, rank() over (order by xp desc) nomor from skor)
    select jsonb_build_object('ok', true, 'mulai', mulai, 'lingkup', p_lingkup,
      'daftar', coalesce((select jsonb_agg(jsonb_build_object('nomor', nomor, 'nama', public.kj__nama_pendek(nama), 'avatar', avatar, 'xp', xp,
                 'saya', username = s.username) order by nomor, nama) from (select * from urut where xp > 0 order by nomor limit 30) t), '[]'::jsonb),
      'saya', (select jsonb_build_object('nomor', nomor, 'xp', xp) from urut where username = s.username)));
end $$;

create or replace function public.kj_rapor(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa; hari date := public.kj__hari();
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'topik', public.kj__topik_json(s.username, s.kelas), 'statistik', public.kj__statistik(s),
    'akurasi', (select coalesce(jsonb_agg(jsonb_build_object('mapel', mapel, 'benar', bn, 'total', tt) order by mapel), '[]'::jsonb) from (
        select so.mapel, count(*) filter (where j.benar) bn, count(*) tt from public.kj_jawab j join bank.soal so on so.id = j.soal_id
        where j.username = s.username and j.dijawab > now() - interval '30 days' group by so.mapel) z),
    'harian', (select jsonb_agg(jsonb_build_object('tgl', d::date, 'total', coalesce(x.tt, 0), 'benar', coalesce(x.bn, 0)) order by d) from
        generate_series(hari - 13, hari, interval '1 day') d left join (
          select (dijawab at time zone 'Asia/Jakarta')::date tg, count(*) tt, count(*) filter (where benar) bn from public.kj_jawab
          where username = s.username and dijawab > now() - interval '15 days' group by 1) x on x.tg = d::date),
    'pr', (select coalesce(jsonb_agg(jsonb_build_object('judul', p.judul, 'mapel', p.mapel, 'nilai', k.nilai_terbaik, 'selesai', k.selesai,
              'perlu_dinilai', k.perlu_dinilai) order by k.selesai desc), '[]'::jsonb)
           from public.kj_pr_kerja k join public.kj_pr p on p.id = k.pr_id where k.username = s.username and k.coba > 0),
    'log', (select coalesce(jsonb_agg(jsonb_build_object('jenis', jenis, 'koin', koin, 'xp', xp, 'ket', ket, 'waktu', waktu) order by waktu desc), '[]'::jsonb)
            from (select * from public.kj_log where username = s.username order by waktu desc limit 15) l));
end $$;

create or replace function public.kj_ganti_pin(p_t text, p_lama text, p_baru text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if s.pin_hash <> extensions.crypt(coalesce(p_lama, ''), s.pin_hash) then return jsonb_build_object('ok', false, 'pesan', 'PIN lama salah.'); end if;
  if coalesce(p_baru, '') !~ '^\d{4}$' then return jsonb_build_object('ok', false, 'pesan', 'PIN baru harus 4 angka.'); end if;
  update public.kj_siswa set pin_hash = extensions.crypt(p_baru, extensions.gen_salt('bf', 8)) where username = s.username;
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.kj_lapor(p_t text, p_soal text, p_alasan text, p_jawaban text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not exists (select 1 from bank.soal where id = p_soal) then return jsonb_build_object('ok', false, 'pesan', 'Soal tidak ditemukan.'); end if;
  if (select count(*) from public.kj_laporan where username = s.username and not selesai) >= 20 then
    return jsonb_build_object('ok', false, 'pesan', 'Laporanmu sudah banyak. Tunggu guru memeriksanya dulu, ya.');
  end if;
  if exists (select 1 from public.kj_laporan where username = s.username and soal_id = p_soal and not selesai) then
    return jsonb_build_object('ok', true, 'pesan', 'Soal ini sudah kamu laporkan. Terima kasih!');
  end if;
  insert into public.kj_laporan (soal_id, username, alasan, jawaban) values (p_soal, s.username, left(coalesce(p_alasan, ''), 300), left(coalesce(p_jawaban, ''), 300));
  return jsonb_build_object('ok', true, 'pesan', 'Terima kasih! Gurumu akan memeriksa soal ini.');
end $$;

create or replace function public.kj_gambar(p_t text, p_id text) returns jsonb language plpgsql security definer set search_path = public as $$
declare d text; s public.kj_siswa; g public.kj_guru;
begin
  s := public.kj__siswa(p_t); g := public.kj__guru(p_t);
  if s.username is null and g.username is null then return public.kj__sesi_habis(); end if;
  select data into d from bank.gambar where id = p_id;
  return jsonb_build_object('ok', d is not null, 'data', d);
end $$;

-- ---------- bagian: kelas_juara_6_fungsi_guru_a ----------
-- ===================== FUNGSI UNTUK GURU (1) =====================

create or replace function public.kj__rapor_json(s public.kj_siswa) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('topik', public.kj__topik_json(s.username, s.kelas), 'statistik', public.kj__statistik(s),
    'akurasi', (select coalesce(jsonb_agg(jsonb_build_object('mapel', mapel, 'benar', bn, 'total', tt) order by mapel), '[]'::jsonb) from (
        select so.mapel, count(*) filter (where j.benar) bn, count(*) tt from public.kj_jawab j join bank.soal so on so.id = j.soal_id
        where j.username = s.username and j.dijawab > now() - interval '30 days' group by so.mapel) z),
    'harian', (select jsonb_agg(jsonb_build_object('tgl', d::date, 'total', coalesce(x.tt, 0), 'benar', coalesce(x.bn, 0),
                 'misi', exists (select 1 from public.kj_harian h where h.username = s.username and h.tanggal = d::date and h.selesai_pada is not null)) order by d)
      from generate_series(public.kj__hari() - 13, public.kj__hari(), interval '1 day') d left join (
          select (dijawab at time zone 'Asia/Jakarta')::date tg, count(*) tt, count(*) filter (where benar) bn from public.kj_jawab
          where username = s.username and dijawab > now() - interval '15 days' group by 1) x on x.tg = d::date),
    'pr', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'judul', p.judul, 'mapel', p.mapel, 'nilai', k.nilai_terbaik, 'coba', k.coba,
              'selesai', k.selesai, 'perlu_dinilai', k.perlu_dinilai, 'tenggat', p.tenggat) order by k.selesai desc), '[]'::jsonb)
           from public.kj_pr_kerja k join public.kj_pr p on p.id = k.pr_id where k.username = s.username and k.coba > 0),
    'log', (select coalesce(jsonb_agg(jsonb_build_object('jenis', jenis, 'koin', koin, 'xp', xp, 'ket', ket, 'waktu', waktu) order by waktu desc), '[]'::jsonb)
            from (select * from public.kj_log where username = s.username order by waktu desc limit 15) l));
$$;
revoke execute on function public.kj__rapor_json(public.kj_siswa) from public, anon, authenticated;

create or replace function public.kj_rapor(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.kj_siswa;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true) || public.kj__rapor_json(s);
end $$;

create or replace function public.kj_guru_siapkan(p_username text, p_nama text, p_sandi text) returns jsonb language plpgsql security definer set search_path = public as $$
declare tok text;
begin
  if exists (select 1 from public.kj_guru) then return jsonb_build_object('ok', false, 'pesan', 'Akun admin sudah dibuat. Silakan masuk.'); end if;
  p_username := lower(btrim(coalesce(p_username, '')));
  if p_username !~ '^[a-z0-9_.]{3,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Username 3–20 huruf kecil/angka, tanpa spasi.'); end if;
  if char_length(coalesce(p_sandi, '')) < 6 then return jsonb_build_object('ok', false, 'pesan', 'Kata sandi minimal 6 karakter.'); end if;
  if coalesce(btrim(p_nama), '') = '' then return jsonb_build_object('ok', false, 'pesan', 'Isi nama guru.'); end if;
  insert into public.kj_guru (username, nama, sandi_hash, peran, terakhir)
  values (p_username, left(btrim(p_nama), 60), extensions.crypt(p_sandi, extensions.gen_salt('bf', 8)), 'admin', now());
  tok := public.kj__token();
  insert into public.kj_sesi (token_hash, peran, pemilik, kedaluwarsa) values (public.kj__hash(tok), 'guru', p_username, now() + interval '12 hours');
  return jsonb_build_object('ok', true, 'token', tok);
end $$;

create or replace function public.kj_guru_masuk(p_username text, p_sandi text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; tok text;
begin
  p_username := lower(btrim(coalesce(p_username, '')));
  select * into g from public.kj_guru where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Username atau kata sandi salah.'); end if;
  if g.terkunci_sampai is not null and g.terkunci_sampai > now() then
    return jsonb_build_object('ok', false, 'pesan', 'Terlalu banyak percobaan. Tunggu ' || ceil(extract(epoch from g.terkunci_sampai - now()) / 60)::int || ' menit.');
  end if;
  if g.sandi_hash <> extensions.crypt(coalesce(p_sandi, ''), g.sandi_hash) then
    update public.kj_guru set salah = case when salah + 1 >= 8 then 0 else salah + 1 end,
      terkunci_sampai = case when salah + 1 >= 8 then now() + interval '10 minutes' else terkunci_sampai end where username = g.username;
    return jsonb_build_object('ok', false, 'pesan', 'Username atau kata sandi salah.');
  end if;
  update public.kj_guru set salah = 0, terkunci_sampai = null, terakhir = now() where username = g.username;
  tok := public.kj__token();
  insert into public.kj_sesi (token_hash, peran, pemilik, kedaluwarsa) values (public.kj__hash(tok), 'guru', g.username, now() + interval '12 hours');
  return jsonb_build_object('ok', true, 'token', tok);
end $$;

create or replace function public.kj__atur_semua() returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_object_agg(kunci, nilai), '{}'::jsonb) from public.kj_pengaturan;
$$;
revoke execute on function public.kj__atur_semua() from public, anon, authenticated;

create or replace function public.kj_g_saya(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  perform public.kj__bersih();
  return jsonb_build_object('ok', true, 'guru', jsonb_build_object('username', g.username, 'nama', g.nama, 'peran', g.peran),
    'atur', public.kj__atur_semua(),
    'mapel', (select coalesce(jsonb_agg(m order by m), '[]'::jsonb) from (select distinct mapel m from bank.soal) z),
    'rombel', (select coalesce(jsonb_agg(jsonb_build_object('kelas', kelas, 'rombel', rombel) order by kelas, rombel), '[]'::jsonb)
               from (select distinct kelas, rombel from public.kj_siswa where status <> 'lulus') z));
end $$;

create or replace function public.kj_g_ringkas(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; hari date := public.kj__hari(); awal timestamptz;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  awal := hari::timestamp at time zone 'Asia/Jakarta';
  return jsonb_build_object('ok', true,
    'kelas', (select coalesce(jsonb_agg(jsonb_build_object('kelas', kelas, 'rombel', rombel, 'siswa', n, 'aktif', aktif, 'misi', misi,
                'benar7', coalesce(bn, 0), 'total7', coalesce(tt, 0)) order by kelas, rombel), '[]'::jsonb) from (
        select s.kelas, s.rombel, count(*) n, count(*) filter (where s.terakhir >= awal) aktif,
          count(h.username) filter (where h.selesai_pada is not null) misi,
          sum(a.bn) bn, sum(a.tt) tt
        from public.kj_siswa s
        left join public.kj_harian h on h.username = s.username and h.tanggal = hari
        left join lateral (select count(*) filter (where benar) bn, count(*) tt from public.kj_jawab j
                           where j.username = s.username and j.dijawab > now() - interval '7 days') a on true
        where s.status = 'aktif' group by s.kelas, s.rombel) z),
    'menunggu', (select count(*) from public.kj_siswa where status = 'menunggu'),
    'laporan', (select count(*) from public.kj_laporan where not selesai),
    'pr_aktif', (select count(*) from public.kj_pr where tenggat > now()),
    'perlu_dinilai', (select count(*) from public.kj_pr_kerja where perlu_dinilai),
    'soal', (select jsonb_object_agg(kelas, n) from (select kelas, count(*) n from bank.soal where jenis in ('pg','isian') group by kelas) z),
    'materi', (select count(*) from public.kj_materi where btrim(isi) <> ''),
    'topik', (select count(*) from (select distinct kelas, mapel, materi from bank.soal) z),
    'aktivitas', (select jsonb_agg(jsonb_build_object('tgl', d::date, 'jawab', coalesce(x.n, 0), 'siswa', coalesce(x.u, 0)) order by d)
       from generate_series(hari - 6, hari, interval '1 day') d left join (
         select (dijawab at time zone 'Asia/Jakarta')::date tg, count(*) n, count(distinct username) u from public.kj_jawab
         where dijawab > now() - interval '8 days' group by 1) x on x.tg = d::date));
end $$;

create or replace function public.kj_g_siswa(p_t text, p_kelas integer default null, p_status text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; hari date := public.kj__hari();
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'siswa', (select coalesce(jsonb_agg(jsonb_build_object('username', s.username, 'nama', s.nama,
      'kelas', s.kelas, 'rombel', s.rombel, 'status', s.status, 'koin', s.koin, 'xp', s.xp, 'runtun', public.kj__runtun_kini(s),
      'terakhir', s.terakhir, 'dibuat', s.dibuat, 'misi', s.misi_selesai, 'pr', s.pr_selesai, 'benar_total', s.benar_total,
      'benar30', a.bn, 'total30', a.tt,
      'misi7', (select count(*) from public.kj_harian h where h.username = s.username and h.tanggal > hari - 7 and h.selesai_pada is not null),
      'emas', (select count(*) from public.kj_kuasai k where k.username = s.username and k.kelas = s.kelas and public.kj__medali(k.skor, k.total) = 'emas'),
      'avatar', s.avatar)
    order by s.kelas, s.rombel, s.nama), '[]'::jsonb)
    from public.kj_siswa s
    left join lateral (select count(*) filter (where benar) bn, count(*) tt from public.kj_jawab j
                       where j.username = s.username and j.dijawab > now() - interval '30 days') a on true
    where (p_kelas is null or s.kelas = p_kelas) and (p_status is null or s.status = p_status)));
end $$;

create or replace function public.kj_g_siswa_tambah(p_t text, p_daftar jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; r jsonb; u text; pin text; nm text; kl int; rb text; dibuat int := 0; gagal jsonb := '[]'::jsonb;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if jsonb_typeof(p_daftar) <> 'array' or jsonb_array_length(p_daftar) > 60 then
    return jsonb_build_object('ok', false, 'pesan', 'Kirim paling banyak 60 siswa sekali kirim.');
  end if;
  for r in select * from jsonb_array_elements(p_daftar) loop
    u := lower(btrim(coalesce(r->>'username', ''))); pin := btrim(coalesce(r->>'pin', '')); nm := btrim(coalesce(r->>'nama', ''));
    rb := upper(left(btrim(coalesce(r->>'rombel', '')), 10));
    begin kl := (r->>'kelas')::int; exception when others then kl := null; end;
    if u !~ '^[a-z0-9_.]{3,20}$' then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'username tidak valid');
    elsif pin !~ '^\d{4}$' then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'PIN harus 4 angka');
    elsif nm = '' or char_length(nm) > 60 then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'nama kosong/terlalu panjang');
    elsif kl is null or kl not between 1 and 6 then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'kelas harus 1–6');
    elsif exists (select 1 from public.kj_siswa where username = u) then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'username sudah dipakai');
    else
      insert into public.kj_siswa (username, pin_hash, nama, kelas, rombel, status)
      values (u, extensions.crypt(pin, extensions.gen_salt('bf', 8)), nm, kl, rb, 'aktif');
      dibuat := dibuat + 1;
    end if;
  end loop;
  return jsonb_build_object('ok', true, 'dibuat', dibuat, 'gagal', gagal);
end $$;

create or replace function public.kj_g_siswa_ubah(p_t text, p_username text, p_data jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; s public.kj_siswa; kl int;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into s from public.kj_siswa where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Siswa tidak ditemukan.'); end if;
  if p_data ? 'pin' and coalesce(p_data->>'pin', '') <> '' then
    if (p_data->>'pin') !~ '^\d{4}$' then return jsonb_build_object('ok', false, 'pesan', 'PIN harus 4 angka.'); end if;
    update public.kj_siswa set pin_hash = extensions.crypt(p_data->>'pin', extensions.gen_salt('bf', 8)), salah_pin = 0, terkunci_sampai = null where username = s.username;
  end if;
  if p_data ? 'kelas' then
    kl := (p_data->>'kelas')::int;
    if kl not between 1 and 6 then return jsonb_build_object('ok', false, 'pesan', 'Kelas harus 1–6.'); end if;
  end if;
  if p_data ? 'status' and (p_data->>'status') not in ('aktif', 'menunggu', 'lulus') then return jsonb_build_object('ok', false, 'pesan', 'Status tidak dikenal.'); end if;
  if p_data ? 'nama' and (btrim(coalesce(p_data->>'nama', '')) = '' or char_length(p_data->>'nama') > 60) then return jsonb_build_object('ok', false, 'pesan', 'Nama tidak valid.'); end if;
  update public.kj_siswa set
    nama = coalesce(nullif(btrim(p_data->>'nama'), ''), nama),
    kelas = coalesce(kl, kelas),
    rombel = case when p_data ? 'rombel' then upper(left(btrim(coalesce(p_data->>'rombel', '')), 10)) else rombel end,
    status = coalesce(p_data->>'status', status)
  where username = s.username;
  if p_data ? 'status' and (p_data->>'status') <> 'aktif' then delete from public.kj_sesi where pemilik = s.username and peran = 'siswa'; end if;
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.kj_g_siswa_hapus(p_t text, p_username text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  delete from public.kj_sesi where pemilik = p_username and peran = 'siswa';
  delete from public.kj_siswa where username = p_username;
  return jsonb_build_object('ok', found);
end $$;

create or replace function public.kj_g_siswa_detail(p_t text, p_username text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; s public.kj_siswa;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into s from public.kj_siswa where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Siswa tidak ditemukan.'); end if;
  return jsonb_build_object('ok', true, 'siswa', jsonb_build_object('username', s.username, 'nama', s.nama, 'kelas', s.kelas, 'rombel', s.rombel,
      'status', s.status, 'koin', s.koin, 'xp', s.xp, 'runtun', public.kj__runtun_kini(s), 'runtun_maks', s.runtun_maks,
      'terakhir', s.terakhir, 'dibuat', s.dibuat, 'avatar', s.avatar)) || public.kj__rapor_json(s);
end $$;

create or replace function public.kj_g_naik_kelas(p_t text, p_konfirmasi text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; lulus int; naik int;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin yang bisa menaikkan kelas.'); end if;
  if coalesce(p_konfirmasi, '') <> 'NAIK KELAS' then return jsonb_build_object('ok', false, 'pesan', 'Ketik NAIK KELAS untuk konfirmasi.'); end if;
  update public.kj_siswa set status = 'lulus' where kelas = 6 and status in ('aktif', 'menunggu');
  get diagnostics lulus = row_count;
  update public.kj_siswa set kelas = kelas + 1 where kelas < 6 and status in ('aktif', 'menunggu');
  get diagnostics naik = row_count;
  delete from public.kj_sesi s using public.kj_siswa x where s.pemilik = x.username and s.peran = 'siswa' and x.status = 'lulus';
  return jsonb_build_object('ok', true, 'naik', naik, 'lulus', lulus);
end $$;

-- ---------- bagian: kelas_juara_7_fungsi_guru_b ----------
-- ===================== FUNGSI UNTUK GURU (2) =====================

create or replace function public.kj_g_topik(p_t text, p_kelas integer) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'topik', (select coalesce(jsonb_agg(jsonb_build_object('mapel', t.mapel, 'materi', t.materi,
      'pg', t.pg, 'isian', t.isian, 'uraian', t.uraian,
      'ada_materi', exists (select 1 from public.kj_materi m where m.kelas = p_kelas and m.mapel = t.mapel and m.materi = t.materi and btrim(m.isi) <> ''),
      'rata', (select round(avg(k.skor)) from public.kj_kuasai k join public.kj_siswa s on s.username = k.username and s.status = 'aktif' and s.kelas = p_kelas
               where k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi),
      'berlatih', (select count(*) from public.kj_kuasai k join public.kj_siswa s on s.username = k.username and s.status = 'aktif' and s.kelas = p_kelas
               where k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi))
    order by t.mapel, t.materi), '[]'::jsonb)
    from (select mapel, materi, count(*) filter (where jenis = 'pg') pg, count(*) filter (where jenis = 'isian') isian,
            count(*) filter (where jenis = 'uraian') uraian from bank.soal where kelas = p_kelas group by mapel, materi) t));
end $$;

create or replace function public.kj_g_soal(p_t text, p_kelas integer, p_mapel text, p_materi text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; ids text[];
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select array_agg(id) into ids from bank.soal where kelas = p_kelas and mapel = p_mapel and (p_materi is null or materi = p_materi) and jenis in ('pg','isian','uraian');
  return jsonb_build_object('ok', true,
    'soal', (select coalesce(jsonb_agg(jsonb_build_object('id', so.id, 'jenis', so.jenis, 'soal', so.soal, 'opsi', so.opsi, 'kunci', so.kunci,
        'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci), 'materi', so.materi, 'bacaan', nullif(so.bacaan, ''), 'gambar', nullif(so.gambar, ''),
        'n', public.kj__n_isian(so.jenis, so.kunci)) order by so.materi, so.jenis, so.dibuat), '[]'::jsonb) from bank.soal so where so.id = any(coalesce(ids, '{}'))),
    'bacaan', public.kj__bacaan(coalesce(ids, '{}')));
end $$;

create or replace function public.kj_g_materi(p_t text, p_kelas integer, p_mapel text, p_materi text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; m public.kj_materi;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into m from public.kj_materi where kelas = p_kelas and mapel = p_mapel and materi = p_materi;
  return jsonb_build_object('ok', true, 'isi', coalesce(m.isi, ''), 'video', coalesce(m.video, ''), 'diubah', m.diubah,
    'oleh', (select nama from public.kj_guru where username = m.diubah_oleh));
end $$;

create or replace function public.kj_g_materi_simpan(p_t text, p_kelas integer, p_mapel text, p_materi text, p_isi text, p_video text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if char_length(coalesce(p_isi, '')) > 40000 then return jsonb_build_object('ok', false, 'pesan', 'Materi terlalu panjang (maks. 40.000 huruf).'); end if;
  if coalesce(p_video, '') <> '' and p_video !~ '^https://(www\.)?(youtube\.com/(watch\?v=|embed/|shorts/)|youtu\.be/)[A-Za-z0-9_-]{6,}' then
    return jsonb_build_object('ok', false, 'pesan', 'Tautan video harus dari YouTube (https://www.youtube.com/... atau https://youtu.be/...).');
  end if;
  if not exists (select 1 from bank.soal where kelas = p_kelas and mapel = p_mapel and materi = p_materi) then
    return jsonb_build_object('ok', false, 'pesan', 'Topik tidak ditemukan di Bank Soal.');
  end if;
  insert into public.kj_materi (kelas, mapel, materi, isi, video, diubah, diubah_oleh)
  values (p_kelas, p_mapel, p_materi, coalesce(p_isi, ''), coalesce(p_video, ''), now(), g.username)
  on conflict (kelas, mapel, materi) do update set isi = excluded.isi, video = excluded.video, diubah = now(), diubah_oleh = g.username;
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.kj_g_pr_simpan(p_t text, p_data jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; ids text[]; kl int; mp text; rb text; materi text[]; n int; jenis text[]; mulai timestamptz; tenggat timestamptz; pid bigint;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  kl := (p_data->>'kelas')::int;
  if kl is null or kl not between 1 and 6 then return jsonb_build_object('ok', false, 'pesan', 'Pilih kelas.'); end if;
  if btrim(coalesce(p_data->>'judul', '')) = '' then return jsonb_build_object('ok', false, 'pesan', 'Isi judul PR.'); end if;
  mp := coalesce(p_data->>'mapel', ''); rb := upper(btrim(coalesce(p_data->>'rombel', '')));
  begin
    mulai := coalesce(nullif(p_data->>'mulai', '')::timestamptz, now());
    tenggat := (p_data->>'tenggat')::timestamptz;
  exception when others then return jsonb_build_object('ok', false, 'pesan', 'Tanggal tidak valid.'); end;
  if tenggat is null or tenggat <= mulai then return jsonb_build_object('ok', false, 'pesan', 'Tenggat harus sesudah waktu mulai.'); end if;

  if jsonb_typeof(p_data->'soal') = 'array' and jsonb_array_length(p_data->'soal') > 0 then
    select array_agg(x) into ids from (select distinct on (x) x, o from jsonb_array_elements_text(p_data->'soal') with ordinality t(x, o) order by x, o) z;
    select array_agg(x order by o) into ids from (select x, min(o) o from jsonb_array_elements_text(p_data->'soal') with ordinality t(x, o) group by x) z;
  else
    n := greatest(1, least(50, coalesce((p_data->>'jumlah')::int, 10)));
    select coalesce(array_agg(x), '{}') into materi from jsonb_array_elements_text(coalesce(p_data->'materi', '[]'::jsonb)) x;
    jenis := case when coalesce((p_data->>'uraian')::boolean, false) then array['pg','isian','uraian'] else array['pg','isian'] end;
    select array_agg(id) into ids from (select id from bank.soal where kelas = kl and (mp = '' or mapel = mp)
      and (cardinality(materi) = 0 or materi = any(materi)) and jenis = any(jenis) order by random() limit n) z;
  end if;
  if ids is null or cardinality(ids) = 0 then return jsonb_build_object('ok', false, 'pesan', 'Belum ada soal yang dipilih.'); end if;
  if cardinality(ids) > 60 then return jsonb_build_object('ok', false, 'pesan', 'Paling banyak 60 soal per PR.'); end if;
  if (select count(*) from bank.soal where id = any(ids) and kelas = kl) <> cardinality(ids) then
    return jsonb_build_object('ok', false, 'pesan', 'Ada soal yang bukan untuk kelas ' || kl || '.');
  end if;

  if coalesce(p_data->>'id', '') <> '' then
    update public.kj_pr set judul = left(btrim(p_data->>'judul'), 120), catatan = left(coalesce(p_data->>'catatan', ''), 1000), kelas = kl, rombel = rb,
      mapel = mp, soal = ids, mulai = mulai, tenggat = tenggat,
      maks_coba = greatest(1, least(5, coalesce((p_data->>'maks_coba')::int, 1))),
      tampil_kunci = coalesce(nullif(p_data->>'tampil_kunci', ''), 'selesai'), acak = coalesce((p_data->>'acak')::boolean, true)
    where id = (p_data->>'id')::bigint returning id into pid;
    if pid is null then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  else
    insert into public.kj_pr (judul, catatan, guru, kelas, rombel, mapel, soal, mulai, tenggat, maks_coba, tampil_kunci, acak)
    values (left(btrim(p_data->>'judul'), 120), left(coalesce(p_data->>'catatan', ''), 1000), g.username, kl, rb, mp, ids, mulai, tenggat,
      greatest(1, least(5, coalesce((p_data->>'maks_coba')::int, 1))), coalesce(nullif(p_data->>'tampil_kunci', ''), 'selesai'),
      coalesce((p_data->>'acak')::boolean, true))
    returning id into pid;
  end if;
  return jsonb_build_object('ok', true, 'id', pid, 'jumlah', cardinality(ids));
end $$;

create or replace function public.kj_g_pr_daftar(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'pr', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'judul', p.judul, 'kelas', p.kelas, 'rombel', p.rombel,
      'mapel', p.mapel, 'mulai', p.mulai, 'tenggat', p.tenggat, 'jumlah', cardinality(p.soal), 'maks_coba', p.maks_coba, 'tampil_kunci', p.tampil_kunci,
      'acak', p.acak, 'catatan', p.catatan, 'soal', to_jsonb(p.soal),
      'guru', coalesce((select nama from public.kj_guru where username = p.guru), p.guru),
      'target', (select count(*) from public.kj_siswa s where s.status = 'aktif' and s.kelas = p.kelas and (p.rombel = '' or s.rombel = p.rombel)),
      'kumpul', (select count(*) from public.kj_pr_kerja k where k.pr_id = p.id and k.coba > 0),
      'rata', (select round(avg(k.nilai_terbaik), 1) from public.kj_pr_kerja k where k.pr_id = p.id and k.coba > 0),
      'perlu', (select count(*) from public.kj_pr_kerja k where k.pr_id = p.id and k.perlu_dinilai))
    order by p.dibuat desc), '[]'::jsonb) from (select * from public.kj_pr order by dibuat desc limit 200) p));
end $$;

create or replace function public.kj_g_pr_hasil(p_t text, p_id bigint) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; p public.kj_pr;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into p from public.kj_pr where id = p_id;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  return jsonb_build_object('ok', true,
    'pr', jsonb_build_object('id', p.id, 'judul', p.judul, 'kelas', p.kelas, 'rombel', p.rombel, 'mapel', p.mapel, 'mulai', p.mulai,
      'tenggat', p.tenggat, 'maks_coba', p.maks_coba, 'tampil_kunci', p.tampil_kunci, 'catatan', p.catatan),
    'soal', (select coalesce(jsonb_agg(jsonb_build_object('id', so.id, 'jenis', so.jenis, 'soal', so.soal, 'opsi', so.opsi, 'kunci', so.kunci,
        'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci), 'materi', so.materi, 'bacaan', nullif(so.bacaan, '')) order by array_position(p.soal, so.id)), '[]'::jsonb)
      from bank.soal so where so.id = any(p.soal)),
    'siswa', (select coalesce(jsonb_agg(jsonb_build_object('username', s.username, 'nama', s.nama, 'rombel', s.rombel, 'coba', coalesce(k.coba, 0),
        'nilai', k.nilai, 'nilai_terbaik', k.nilai_terbaik, 'benar', k.benar, 'jumlah', k.jumlah, 'perlu_dinilai', coalesce(k.perlu_dinilai, false),
        'selesai', k.selesai, 'jawaban', k.jawaban, 'hasil', k.hasil, 'nilai_uraian', k.nilai_uraian) order by s.rombel, s.nama), '[]'::jsonb)
      from public.kj_siswa s left join public.kj_pr_kerja k on k.pr_id = p.id and k.username = s.username
      where (s.status = 'aktif' and s.kelas = p.kelas and (p.rombel = '' or s.rombel = p.rombel)) or k.pr_id is not null),
    'bacaan', public.kj__bacaan(p.soal));
end $$;

create or replace function public.kj_g_pr_nilai(p_t text, p_id bigint, p_username text, p_nilai jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; p public.kj_pr; k public.kj_pr_kerja; nu jsonb; e record; perlu boolean; total numeric; nilai numeric;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into p from public.kj_pr where id = p_id;
  select * into k from public.kj_pr_kerja where pr_id = p_id and username = p_username for update;
  if p.id is null or k.pr_id is null then return jsonb_build_object('ok', false, 'pesan', 'Pekerjaan siswa tidak ditemukan.'); end if;
  nu := k.nilai_uraian;
  for e in select key, value from jsonb_each(coalesce(p_nilai, '{}'::jsonb)) loop
    if exists (select 1 from bank.soal where id = e.key and jenis = 'uraian' and id = any(p.soal)) and jsonb_typeof(e.value) = 'number' then
      nu := nu || jsonb_build_object(e.key, greatest(0, least(1, (e.value #>> '{}')::numeric)));
    end if;
  end loop;
  perlu := exists (select 1 from bank.soal so where so.id = any(p.soal) and so.jenis = 'uraian' and not (nu ? so.id));
  select coalesce(sum((v #>> '{}')::numeric), 0) into total from jsonb_each(nu) as t(kk, v);
  nilai := case when k.jumlah > 0 then round(100.0 * (k.benar + total) / k.jumlah, 1) else 0 end;
  update public.kj_pr_kerja set nilai_uraian = nu, nilai = nilai, nilai_terbaik = greatest(coalesce(nilai_terbaik, 0), nilai), perlu_dinilai = perlu
  where pr_id = p_id and username = p_username;
  return jsonb_build_object('ok', true, 'nilai', nilai, 'perlu_dinilai', perlu);
end $$;

create or replace function public.kj_g_pr_reset(p_t text, p_id bigint, p_username text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  delete from public.kj_pr_kerja where pr_id = p_id and username = p_username;
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.kj_g_pr_hapus(p_t text, p_id bigint) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  delete from public.kj_pr where id = p_id and (guru = g.username or g.peran = 'admin');
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Hanya pembuat PR atau admin yang bisa menghapus.'); end if;
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.kj_g_pengumuman(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'daftar', (select coalesce(jsonb_agg(jsonb_build_object('id', a.id, 'judul', a.judul, 'isi', a.isi, 'kelas', a.kelas,
    'rombel', a.rombel, 'dibuat', a.dibuat, 'guru', coalesce((select nama from public.kj_guru where username = a.guru), a.guru),
    'milik', a.guru = g.username or g.peran = 'admin') order by a.dibuat desc), '[]'::jsonb)
    from (select * from public.kj_pengumuman order by dibuat desc limit 60) a));
end $$;

create or replace function public.kj_g_pengumuman_simpan(p_t text, p_kelas integer, p_rombel text, p_judul text, p_isi text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if btrim(coalesce(p_judul, '')) = '' then return jsonb_build_object('ok', false, 'pesan', 'Isi judul pengumuman.'); end if;
  if p_kelas is not null and p_kelas not between 1 and 6 then return jsonb_build_object('ok', false, 'pesan', 'Kelas tidak valid.'); end if;
  insert into public.kj_pengumuman (guru, kelas, rombel, judul, isi)
  values (g.username, p_kelas, case when p_kelas is null then '' else upper(btrim(coalesce(p_rombel, ''))) end, left(btrim(p_judul), 120), left(coalesce(p_isi, ''), 2000));
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.kj_g_pengumuman_hapus(p_t text, p_id bigint) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  delete from public.kj_pengumuman where id = p_id and (guru = g.username or g.peran = 'admin');
  return jsonb_build_object('ok', found);
end $$;

create or replace function public.kj_g_laporan(p_t text, p_semua boolean default false) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'daftar', (select coalesce(jsonb_agg(jsonb_build_object('id', l.id, 'soal_id', l.soal_id, 'alasan', l.alasan,
      'jawaban', l.jawaban, 'dibuat', l.dibuat, 'selesai', l.selesai,
      'siswa', coalesce((select nama || ' (' || kelas || rombel || ')' from public.kj_siswa where username = l.username), '-'),
      'soal', so.soal, 'jenis', so.jenis, 'opsi', so.opsi, 'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci),
      'kelas', so.kelas, 'mapel', so.mapel, 'materi', so.materi) order by l.dibuat desc), '[]'::jsonb)
    from (select * from public.kj_laporan where p_semua or not selesai order by dibuat desc limit 200) l left join bank.soal so on so.id = l.soal_id));
end $$;

create or replace function public.kj_g_laporan_selesai(p_t text, p_id bigint) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  update public.kj_laporan set selesai = true where id = p_id;
  return jsonb_build_object('ok', found);
end $$;

create or replace function public.kj_g_analisis(p_t text, p_kelas integer, p_rombel text default '') returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; peserta text[];
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select coalesce(array_agg(username), '{}') into peserta from public.kj_siswa
   where status = 'aktif' and kelas = p_kelas and (coalesce(p_rombel, '') = '' or rombel = upper(p_rombel));
  return jsonb_build_object('ok', true, 'peserta', cardinality(peserta),
    'topik', (select coalesce(jsonb_agg(jsonb_build_object('mapel', t.mapel, 'materi', t.materi,
        'rata', (select round(avg(k.skor)) from public.kj_kuasai k where k.username = any(peserta) and k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi),
        'berlatih', (select count(*) from public.kj_kuasai k where k.username = any(peserta) and k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi),
        'emas', (select count(*) from public.kj_kuasai k where k.username = any(peserta) and k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi
                 and public.kj__medali(k.skor, k.total) = 'emas'),
        'benar', a.bn, 'total', a.tt) order by t.mapel, t.materi), '[]'::jsonb)
      from (select distinct mapel, materi from bank.soal where kelas = p_kelas) t
      left join lateral (select count(*) filter (where j.benar) bn, count(*) tt from public.kj_jawab j join bank.soal so on so.id = j.soal_id
                         where j.username = any(peserta) and so.kelas = p_kelas and so.mapel = t.mapel and so.materi = t.materi
                           and j.dijawab > now() - interval '30 days') a on true),
    'sulit', (select coalesce(jsonb_agg(jsonb_build_object('id', so.id, 'soal', so.soal, 'jenis', so.jenis, 'opsi', so.opsi, 'mapel', so.mapel, 'materi', so.materi,
        'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci), 'benar', x.bn, 'total', x.tt) order by x.bn::numeric / x.tt, x.tt desc), '[]'::jsonb)
      from (select j.soal_id, count(*) filter (where j.benar) bn, count(*) tt from public.kj_jawab j
            where j.username = any(peserta) and j.dijawab > now() - interval '30 days' and j.percobaan = 1
            group by j.soal_id having count(*) >= 3 order by count(*) filter (where j.benar)::numeric / count(*), count(*) desc limit 15) x
      join bank.soal so on so.id = x.soal_id),
    'bantuan', (select coalesce(jsonb_agg(jsonb_build_object('username', s.username, 'nama', s.nama, 'rombel', s.rombel, 'benar', a.bn, 'total', a.tt)
        order by a.bn::numeric / a.tt), '[]'::jsonb)
      from public.kj_siswa s join lateral (select count(*) filter (where benar) bn, count(*) tt from public.kj_jawab j
                                           where j.username = s.username and j.dijawab > now() - interval '30 days') a on true
      where s.username = any(peserta) and a.tt >= 10 and a.bn::numeric / a.tt < 0.6));
end $$;

create or replace function public.kj_g_atur(p_t text, p_kunci text, p_nilai jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; ok boolean := false;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin yang bisa mengubah pengaturan.'); end if;
  ok := case p_kunci
    when 'sekolah' then jsonb_typeof(p_nilai) = 'string' and char_length(p_nilai #>> '{}') between 1 and 80
    when 'mapel_aktif' then jsonb_typeof(p_nilai) = 'null' or (jsonb_typeof(p_nilai) = 'array' and jsonb_array_length(p_nilai) > 0)
    when 'misi_jumlah' then jsonb_typeof(p_nilai) = 'number' and (p_nilai #>> '{}')::numeric between 3 and 20
    when 'misi_buka' then jsonb_typeof(p_nilai) = 'string' and (p_nilai #>> '{}') ~ '^([01]\d|2[0-3]):[0-5]\d$'
    when 'misi_tutup' then jsonb_typeof(p_nilai) = 'string' and (p_nilai #>> '{}') ~ '^([01]\d|2[0-3]):[0-5]\d$'
    when 'akhir_pekan_libur' then jsonb_typeof(p_nilai) = 'boolean'
    when 'peringkat' then jsonb_typeof(p_nilai) = 'boolean'
    when 'toko' then jsonb_typeof(p_nilai) = 'boolean'
    when 'pendaftaran' then jsonb_typeof(p_nilai) = 'boolean'
    else false end;
  if not ok then return jsonb_build_object('ok', false, 'pesan', 'Nilai pengaturan tidak valid.'); end if;
  insert into public.kj_pengaturan (kunci, nilai) values (p_kunci, p_nilai) on conflict (kunci) do update set nilai = excluded.nilai;
  return jsonb_build_object('ok', true, 'atur', public.kj__atur_semua());
end $$;

create or replace function public.kj_g_guru(p_t text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'daftar', (select coalesce(jsonb_agg(jsonb_build_object('username', username, 'nama', nama, 'peran', peran,
    'terakhir', terakhir) order by peran, nama), '[]'::jsonb) from public.kj_guru));
end $$;

create or replace function public.kj_g_guru_tambah(p_t text, p_username text, p_nama text, p_sandi text, p_peran text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin yang bisa menambah guru.'); end if;
  p_username := lower(btrim(coalesce(p_username, '')));
  if p_username !~ '^[a-z0-9_.]{3,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Username 3–20 huruf kecil/angka, tanpa spasi.'); end if;
  if char_length(coalesce(p_sandi, '')) < 6 then return jsonb_build_object('ok', false, 'pesan', 'Kata sandi minimal 6 karakter.'); end if;
  if coalesce(btrim(p_nama), '') = '' then return jsonb_build_object('ok', false, 'pesan', 'Isi nama guru.'); end if;
  if exists (select 1 from public.kj_guru where username = p_username) then return jsonb_build_object('ok', false, 'pesan', 'Username sudah dipakai.'); end if;
  insert into public.kj_guru (username, nama, sandi_hash, peran)
  values (p_username, left(btrim(p_nama), 60), extensions.crypt(p_sandi, extensions.gen_salt('bf', 8)), case when p_peran = 'admin' then 'admin' else 'guru' end);
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.kj_g_guru_hapus(p_t text, p_username text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin.'); end if;
  if p_username = g.username then return jsonb_build_object('ok', false, 'pesan', 'Tidak bisa menghapus akun sendiri.'); end if;
  delete from public.kj_sesi where pemilik = p_username and peran = 'guru';
  delete from public.kj_guru where username = p_username;
  return jsonb_build_object('ok', found);
end $$;

create or replace function public.kj_g_guru_sandi(p_t text, p_username text, p_sandi text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin.'); end if;
  if char_length(coalesce(p_sandi, '')) < 6 then return jsonb_build_object('ok', false, 'pesan', 'Kata sandi minimal 6 karakter.'); end if;
  update public.kj_guru set sandi_hash = extensions.crypt(p_sandi, extensions.gen_salt('bf', 8)), salah = 0, terkunci_sampai = null where username = p_username;
  delete from public.kj_sesi where pemilik = p_username and peran = 'guru' and p_username <> g.username;
  return jsonb_build_object('ok', found);
end $$;

create or replace function public.kj_g_ganti_sandi(p_t text, p_lama text, p_baru text) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.sandi_hash <> extensions.crypt(coalesce(p_lama, ''), g.sandi_hash) then return jsonb_build_object('ok', false, 'pesan', 'Kata sandi lama salah.'); end if;
  if char_length(coalesce(p_baru, '')) < 6 then return jsonb_build_object('ok', false, 'pesan', 'Kata sandi baru minimal 6 karakter.'); end if;
  update public.kj_guru set sandi_hash = extensions.crypt(p_baru, extensions.gen_salt('bf', 8)) where username = g.username;
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.kj_g_keluar(p_t text) returns jsonb language sql security definer set search_path = public as $$
  delete from public.kj_sesi where token_hash = public.kj__hash(p_t) and peran = 'guru';
  select jsonb_build_object('ok', true);
$$;

-- fungsi publik boleh dipanggil dari halaman web (kunci anon)
do $$
declare f record;
begin
  for f in select p.oid::regprocedure sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
           where n.nspname = 'public' and p.proname like 'kj\_%' and p.proname not like 'kj\_\_%' loop
    execute format('grant execute on function %s to anon, authenticated', f.sig);
  end loop;
end $$;

-- ---------- bagian: kelas_juara_8_perbaikan_pr ----------
create or replace function public.kj_g_pr_simpan(p_t text, p_data jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; ids text[]; kl int; mp text; rb text; v_materi text[]; n int; v_jenis text[]; v_mulai timestamptz; v_tenggat timestamptz; pid bigint;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  kl := (p_data->>'kelas')::int;
  if kl is null or kl not between 1 and 6 then return jsonb_build_object('ok', false, 'pesan', 'Pilih kelas.'); end if;
  if btrim(coalesce(p_data->>'judul', '')) = '' then return jsonb_build_object('ok', false, 'pesan', 'Isi judul PR.'); end if;
  mp := coalesce(p_data->>'mapel', ''); rb := upper(btrim(coalesce(p_data->>'rombel', '')));
  begin
    v_mulai := coalesce(nullif(p_data->>'mulai', '')::timestamptz, now());
    v_tenggat := (p_data->>'tenggat')::timestamptz;
  exception when others then return jsonb_build_object('ok', false, 'pesan', 'Tanggal tidak valid.'); end;
  if v_tenggat is null or v_tenggat <= v_mulai then return jsonb_build_object('ok', false, 'pesan', 'Tenggat harus sesudah waktu mulai.'); end if;

  if jsonb_typeof(p_data->'soal') = 'array' and jsonb_array_length(p_data->'soal') > 0 then
    select array_agg(x order by o) into ids from (select x, min(o) o from jsonb_array_elements_text(p_data->'soal') with ordinality t(x, o) group by x) z;
  else
    n := greatest(1, least(50, coalesce((p_data->>'jumlah')::int, 10)));
    select coalesce(array_agg(x), '{}') into v_materi from jsonb_array_elements_text(coalesce(p_data->'materi', '[]'::jsonb)) x;
    v_jenis := case when coalesce((p_data->>'uraian')::boolean, false) then array['pg','isian','uraian'] else array['pg','isian'] end;
    select array_agg(z.id) into ids from (select so.id from bank.soal so where so.kelas = kl and (mp = '' or so.mapel = mp)
      and (cardinality(v_materi) = 0 or so.materi = any(v_materi)) and so.jenis = any(v_jenis) order by random() limit n) z;
  end if;
  if ids is null or cardinality(ids) = 0 then return jsonb_build_object('ok', false, 'pesan', 'Belum ada soal yang dipilih.'); end if;
  if cardinality(ids) > 60 then return jsonb_build_object('ok', false, 'pesan', 'Paling banyak 60 soal per PR.'); end if;
  if (select count(*) from bank.soal so where so.id = any(ids) and so.kelas = kl) <> cardinality(ids) then
    return jsonb_build_object('ok', false, 'pesan', 'Ada soal yang bukan untuk kelas ' || kl || '.');
  end if;

  if coalesce(p_data->>'id', '') <> '' then
    update public.kj_pr p set judul = left(btrim(p_data->>'judul'), 120), catatan = left(coalesce(p_data->>'catatan', ''), 1000), kelas = kl, rombel = rb,
      mapel = mp, soal = ids, mulai = v_mulai, tenggat = v_tenggat,
      maks_coba = greatest(1, least(5, coalesce((p_data->>'maks_coba')::int, 1))),
      tampil_kunci = coalesce(nullif(p_data->>'tampil_kunci', ''), 'selesai'), acak = coalesce((p_data->>'acak')::boolean, true)
    where p.id = (p_data->>'id')::bigint returning p.id into pid;
    if pid is null then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  else
    insert into public.kj_pr (judul, catatan, guru, kelas, rombel, mapel, soal, mulai, tenggat, maks_coba, tampil_kunci, acak)
    values (left(btrim(p_data->>'judul'), 120), left(coalesce(p_data->>'catatan', ''), 1000), g.username, kl, rb, mp, ids, v_mulai, v_tenggat,
      greatest(1, least(5, coalesce((p_data->>'maks_coba')::int, 1))), coalesce(nullif(p_data->>'tampil_kunci', ''), 'selesai'),
      coalesce((p_data->>'acak')::boolean, true))
    returning id into pid;
  end if;
  return jsonb_build_object('ok', true, 'id', pid, 'jumlah', cardinality(ids));
end $$;

create or replace function public.kj_g_pr_nilai(p_t text, p_id bigint, p_username text, p_nilai jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare g public.kj_guru; p public.kj_pr; k public.kj_pr_kerja; nu jsonb; e record; v_perlu boolean; v_total numeric; v_nilai numeric;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into p from public.kj_pr where id = p_id;
  select * into k from public.kj_pr_kerja where pr_id = p_id and username = p_username for update;
  if p.id is null or k.pr_id is null then return jsonb_build_object('ok', false, 'pesan', 'Pekerjaan siswa tidak ditemukan.'); end if;
  nu := k.nilai_uraian;
  for e in select key, value from jsonb_each(coalesce(p_nilai, '{}'::jsonb)) loop
    if exists (select 1 from bank.soal so where so.id = e.key and so.jenis = 'uraian' and so.id = any(p.soal)) and jsonb_typeof(e.value) = 'number' then
      nu := nu || jsonb_build_object(e.key, greatest(0, least(1, (e.value #>> '{}')::numeric)));
    end if;
  end loop;
  v_perlu := exists (select 1 from bank.soal so where so.id = any(p.soal) and so.jenis = 'uraian' and not (nu ? so.id));
  select coalesce(sum((t.v #>> '{}')::numeric), 0) into v_total from jsonb_each(nu) as t(kk, v);
  v_nilai := case when k.jumlah > 0 then round(100.0 * (k.benar + v_total) / k.jumlah, 1) else 0 end;
  update public.kj_pr_kerja w set nilai_uraian = nu, nilai = v_nilai, nilai_terbaik = greatest(coalesce(w.nilai_terbaik, 0), v_nilai), perlu_dinilai = v_perlu
  where w.pr_id = p_id and w.username = p_username;
  return jsonb_build_object('ok', true, 'nilai', v_nilai, 'perlu_dinilai', v_perlu);
end $$;


-- =====================================================================
--  KELAS JUARA v1.3.0 – v1.3.1 — keamanan masuk, agama siswa, waktu belajar,
--  misi seimbang per mapel. Definisi fungsi di bawah diambil langsung dari
--  database (Supabase thb-app) pada 20 Desember 2026. Aman dijalankan ulang.
--
--  Pemasangan baru: sebelum membuat akun admin pertama, pengelola sistem membuat
--  kode penyiapan (huruf/angka). Contoh untuk kode ABCD1234:
--    insert into public.kj_pengaturan (kunci, nilai)
--    values ('_kode_siapkan', to_jsonb(public.kj__hash('ABCD1234')))
--    on conflict (kunci) do update set nilai = excluded.nilai;
--  Kode itu dihapus otomatis setelah admin pertama dibuat.
--  Soal agama Kristen, Katolik, Hindu, Buddha, dan Khonghucu ada di Bank Soal
--  (skema bank) dan sengaja tidak disimpan di repo publik ini karena memuat kunci jawaban.
-- =====================================================================

set check_function_bodies = off;

-- ---------- kolom baru ----------
alter table public.kj_siswa add column if not exists agama text;
alter table public.kj_siswa add column if not exists detak timestamptz;   -- detak aktif terakhir (waktu belajar)
do $$ begin
  alter table public.kj_siswa add constraint kj_siswa_agama_cek
    check (agama is null or agama in ('Islam','Kristen','Katolik','Hindu','Buddha','Khonghucu'));
exception when duplicate_object then null; end $$;

alter table public.kj_guru add column if not exists kelas smallint[];               -- null = semua kelas
alter table public.kj_guru add column if not exists wajib_ganti boolean not null default false;

alter table public.kj_sesi add column if not exists dibuat    timestamptz not null default now();
alter table public.kj_sesi add column if not exists terakhir  timestamptz not null default now();
alter table public.kj_sesi add column if not exists perangkat text not null default '';
alter table public.kj_sesi add column if not exists ip        text not null default '';

-- ---------- tabel baru ----------
create table if not exists public.kj_percobaan (      -- penghitung salah masuk (per akun & per jaringan)
  kunci        text primary key,
  gagal        integer not null default 0,
  tingkat      smallint not null default 0,
  kunci_sampai timestamptz,
  terakhir     timestamptz not null default now()
);

create table if not exists public.kj_audit (          -- log keamanan
  id        bigserial primary key,
  waktu     timestamptz not null default now(),
  pelaku    text not null default '',
  peran     text not null default '',
  aksi      text not null,
  sasaran   text not null default '',
  ket       text not null default '',
  ip        text not null default '',
  perangkat text not null default ''
);
create index if not exists kj_audit_waktu on public.kj_audit (waktu desc);
create index if not exists kj_audit_pelaku on public.kj_audit (pelaku, waktu desc);

create table if not exists public.kj_waktu (          -- detik belajar aktif per hari
  username text not null references public.kj_siswa(username) on delete cascade on update cascade,
  tanggal  date not null,
  detik    integer not null default 0 check (detik >= 0),
  primary key (username, tanggal)
);

alter table public.kj_percobaan enable row level security;
alter table public.kj_audit enable row level security;
alter table public.kj_waktu enable row level security;
revoke all on public.kj_percobaan, public.kj_audit, public.kj_waktu from anon, authenticated;
revoke all on sequence public.kj_audit_id_seq from anon, authenticated;

insert into public.kj_pengaturan (kunci, nilai) values ('pin_panjang', '4') on conflict (kunci) do nothing;

-- ---------- tanda tangan fungsi lama yang diganti ----------
drop function if exists public.kj_daftar(text, integer, text, text, text);
drop function if exists public.kj_keluar(text);
drop function if exists public.kj_g_keluar(text);
drop function if exists public.kj_guru_siapkan(text, text, text);
drop function if exists public.kj_g_siswa_hapus(text, text);
drop function if exists public.kj_g_naik_kelas(text, text);
drop function if exists public.kj_g_guru_tambah(text, text, text, text, text);
drop function if exists public.kj_g_guru_hapus(text, text);
drop function if exists public.kj_g_guru_sandi(text, text, text);

-- ---------- semua fungsi Kelas Juara (111 fungsi) ----------
CREATE OR REPLACE FUNCTION public.kj__agama_mapel(p_mapel text)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case
    when p_mapel = 'Pendidikan Agama Islam' then 'Islam'
    when p_mapel = 'Pendidikan Agama Kristen' then 'Kristen'
    when p_mapel = 'Pendidikan Agama Katolik' then 'Katolik'
    when p_mapel = 'Pendidikan Agama Hindu' then 'Hindu'
    when p_mapel = 'Pendidikan Agama Buddha' then 'Buddha'
    when p_mapel in ('Pendidikan Agama Konghucu', 'Pendidikan Agama Khonghucu') then 'Khonghucu'
    when p_mapel ilike 'Pendidikan Agama %' then '?'
    else null end;
$function$;

CREATE OR REPLACE FUNCTION public.kj__agama_norm(p text)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case regexp_replace(lower(btrim(coalesce(p, ''))), '[^a-z]', '', 'g')
    when 'islam' then 'Islam'
    when 'kristen' then 'Kristen' when 'protestan' then 'Kristen' when 'kristenprotestan' then 'Kristen' when 'nasrani' then 'Kristen'
    when 'katolik' then 'Katolik' when 'katholik' then 'Katolik' when 'kristenkatolik' then 'Katolik'
    when 'hindu' then 'Hindu'
    when 'buddha' then 'Buddha' when 'budha' then 'Buddha' when 'budhis' then 'Buddha'
    when 'khonghucu' then 'Khonghucu' when 'konghucu' then 'Khonghucu' when 'konghuchu' then 'Khonghucu' when 'khonghuchu' then 'Khonghucu'
    else null end;
$function$;

CREATE OR REPLACE FUNCTION public.kj__angka(s text)
 RETURNS numeric
 LANGUAGE plpgsql
 IMMUTABLE
AS $function$
declare r text := replace(coalesce(s, ''), ' ', '');
begin
  r := regexp_replace(r, '^rp\.?', '');
  if r ~ '^-?\d{1,3}(\.\d{3})+(,\d+)?$' then r := replace(replace(r, '.', ''), ',', '.');
  elsif r ~ '^-?\d+,\d+$' then r := replace(r, ',', '.');
  elsif r ~ '^-?\d+(\.\d+)?$' then null;
  else return null;
  end if;
  return r::numeric;
exception when others then return null;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__atur(p_kunci text)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select nilai from public.kj_pengaturan where kunci = p_kunci;
$function$;

CREATE OR REPLACE FUNCTION public.kj__atur_semua()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_object_agg(kunci, nilai), '{}'::jsonb) from public.kj_pengaturan where kunci not like '\_%';
$function$;

CREATE OR REPLACE FUNCTION public.kj__audit(p_pelaku text, p_peran text, p_aksi text, p_sasaran text DEFAULT ''::text, p_ket text DEFAULT ''::text)
 RETURNS void
 LANGUAGE sql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  insert into public.kj_audit (pelaku, peran, aksi, sasaran, ket, ip, perangkat)
  values (left(coalesce(p_pelaku, ''), 40), coalesce(p_peran, ''), p_aksi, left(coalesce(p_sasaran, ''), 120), left(coalesce(p_ket, ''), 300),
          public.kj__ip(), public.kj__perangkat());
$function$;

CREATE OR REPLACE FUNCTION public.kj__bacaan(p_ids text[])
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_object_agg(b.id, jsonb_build_object('judul', b.judul, 'teks', b.teks, 'gambar', nullif(b.gambar, ''))), '{}'::jsonb)
  from bank.bacaan b where b.id in (select distinct s.bacaan from bank.soal s where s.id = any(p_ids) and coalesce(s.bacaan, '') <> '');
$function$;

CREATE OR REPLACE FUNCTION public.kj__berhasil(p_kunci text)
 RETURNS void
 LANGUAGE sql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  delete from public.kj_percobaan where kunci = p_kunci;
$function$;

CREATE OR REPLACE FUNCTION public.kj__bersih()
 RETURNS void
 LANGUAGE sql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  delete from public.kj_sesi where kedaluwarsa < now() or terakhir < now() - interval '1 day';
  delete from public.kj_jawab where dijawab < now() - interval '365 days';
  delete from public.kj_harian where tanggal < public.kj__hari() - 90;
  delete from public.kj_percobaan where terakhir < now() - interval '2 days' and (kunci_sampai is null or kunci_sampai < now());
  delete from public.kj_audit where waktu < now() - interval '180 days';
  delete from public.kj_waktu where tanggal < public.kj__hari() - 400;
$function$;

CREATE OR REPLACE FUNCTION public.kj__cek(p_jenis text, p_kunci text, p_jawab text)
 RETURNS boolean
 LANGUAGE plpgsql
 IMMUTABLE
AS $function$
declare k text; parts text[]; jp text[]; i int;
begin
  if p_jawab is null or btrim(p_jawab) = '' then return false; end if;
  if p_jenis = 'pg' then return lower(btrim(p_jawab)) = lower(btrim(p_kunci)); end if;
  if p_jenis <> 'isian' then return null; end if;
  k := btrim(regexp_replace(p_kunci, '\s*\([^()]*\)', '', 'g'));
  if position(';' in k) > 0 then
    parts := regexp_split_to_array(k, '\s*;\s*');
    jp := regexp_split_to_array(btrim(p_jawab), '\s*;\s*');
    if coalesce(array_length(jp, 1), 0) <> array_length(parts, 1) then
      jp := regexp_split_to_array(btrim(p_jawab), '\s*[,;]\s*');
    end if;
    if coalesce(array_length(jp, 1), 0) <> array_length(parts, 1) then return false; end if;
    for i in 1 .. array_length(parts, 1) loop
      if not public.kj__sama_alt(parts[i], jp[i]) then return false; end if;
    end loop;
    return true;
  end if;
  return public.kj__sama_alt(p_kunci, p_jawab);
end $function$;

CREATE OR REPLACE FUNCTION public.kj__g_kelas_ok(g kj_guru, p_kelas integer)
 RETURNS boolean
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select g.peran = 'admin' or g.kelas is null or cardinality(g.kelas) = 0 or p_kelas = any(g.kelas);
$function$;

CREATE OR REPLACE FUNCTION public.kj__g_konfirmasi(g kj_guru, p_sandi text)
 RETURNS text
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare sisa int; m int;
begin
  m := public.kj__terkunci('g:' || g.username);
  if m > 0 then return 'Akun dikunci sementara. Coba lagi ' || m || ' menit lagi.'; end if;
  if g.sandi_hash = extensions.crypt(coalesce(p_sandi, ''), g.sandi_hash) then return null; end if;
  sisa := public.kj__gagal('g:' || g.username, 5, interval '30 minutes', array[interval '15 minutes', interval '60 minutes', interval '240 minutes']);
  perform public.kj__audit(g.username, 'guru', 'konfirmasi_gagal', g.username, 'Kata sandi konfirmasi salah');
  if sisa = 0 then
    delete from public.kj_sesi where pemilik = g.username and peran = 'guru';
    perform public.kj__audit(g.username, 'guru', 'akun_dikunci', g.username, 'Kata sandi konfirmasi salah berulang; semua sesi ditutup');
    return 'Kata sandi salah terlalu sering. Akun dikunci sementara dan semua sesi ditutup.';
  end if;
  return 'Kata sandi salah. Sisa ' || sisa || ' kali percobaan.';
end $function$;

CREATE OR REPLACE FUNCTION public.kj__gagal(p_kunci text, p_batas integer, p_jendela interval, p_lama interval[])
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r public.kj_percobaan; t int;
begin
  insert into public.kj_percobaan (kunci, terakhir) values (p_kunci, now()) on conflict (kunci) do nothing;
  select * into r from public.kj_percobaan where kunci = p_kunci for update;
  if r.terakhir < now() - interval '24 hours' then r.tingkat := 0; r.gagal := 0;
  elsif r.terakhir < now() - p_jendela then r.gagal := 0; end if;
  r.gagal := r.gagal + 1;
  if r.gagal >= p_batas then
    t := least(r.tingkat + 1, array_length(p_lama, 1));
    update public.kj_percobaan set gagal = 0, tingkat = t, kunci_sampai = now() + p_lama[t], terakhir = now() where kunci = p_kunci;
    return 0;
  end if;
  update public.kj_percobaan set gagal = r.gagal, tingkat = r.tingkat, terakhir = now() where kunci = p_kunci;
  return p_batas - r.gagal;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__guru(p_t text)
 RETURNS kj_guru
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r public.kj_guru; kosong public.kj_guru;
begin
  r := public.kj__guru_sesi(p_t);
  if r.username is null or r.wajib_ganti then return kosong; end if;
  return r;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__guru_sesi(p_t text)
 RETURNS kj_guru
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r public.kj_guru; x public.kj_sesi;
begin
  if coalesce(p_t, '') = '' then return r; end if;
  select * into x from public.kj_sesi where token_hash = public.kj__hash(p_t) and peran = 'guru';
  if not found then return r; end if;
  if x.kedaluwarsa <= now() or x.terakhir < now() - interval '30 minutes' then
    delete from public.kj_sesi where token_hash = x.token_hash;
    return r;
  end if;
  select * into r from public.kj_guru where username = x.pemilik;
  if r.username is not null and x.terakhir < now() - interval '15 seconds' then
    update public.kj_sesi set terakhir = now() where token_hash = x.token_hash;
  end if;
  return r;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__hari()
 RETURNS date
 LANGUAGE sql
 STABLE
AS $function$
  select (now() at time zone 'Asia/Jakarta')::date;
$function$;

CREATE OR REPLACE FUNCTION public.kj__hash(p text)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select encode(extensions.digest(coalesce(p, ''), 'sha256'), 'hex');
$function$;

CREATE OR REPLACE FUNCTION public.kj__hdr(p text)
 RETURNS text
 LANGUAGE plpgsql
 STABLE
AS $function$
declare h text := current_setting('request.headers', true);
begin
  if coalesce(h, '') = '' then return null; end if;
  return nullif(btrim(coalesce(h::json ->> p, '')), '');
exception when others then return null;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__ip()
 RETURNS text
 LANGUAGE sql
 STABLE
AS $function$
  select left(coalesce(public.kj__hdr('cf-connecting-ip'), public.kj__hdr('x-real-ip'),
                       nullif(btrim(split_part(coalesce(public.kj__hdr('x-forwarded-for'), ''), ',', 1)), ''), ''), 45);
$function$;

CREATE OR REPLACE FUNCTION public.kj__kelas_arr(p jsonb)
 RETURNS smallint[]
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case when p is null or jsonb_typeof(p) <> 'array' or jsonb_array_length(p) = 0 then null
    else (select array_agg(distinct (x #>> '{}')::smallint order by (x #>> '{}')::smallint) from jsonb_array_elements(p) x
          where (x #>> '{}') ~ '^[1-6]$') end;
$function$;

CREATE OR REPLACE FUNCTION public.kj__kuasai(p_u text, p_kelas smallint, p_mapel text, p_materi text, p_benar boolean)
 RETURNS void
 LANGUAGE sql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  insert into public.kj_kuasai as k (username, kelas, mapel, materi, benar, total, skor, diperbarui)
  values (p_u, p_kelas, p_mapel, p_materi, case when p_benar then 1 else 0 end, 1, case when p_benar then 15 else 0 end, now())
  on conflict (username, kelas, mapel, materi) do update set
    benar = k.benar + case when p_benar then 1 else 0 end, total = k.total + 1,
    skor = round((k.skor * 0.85 + case when p_benar then 15 else 0 end)::numeric, 2), diperbarui = now();
$function$;

CREATE OR REPLACE FUNCTION public.kj__kunci_teks(p_jenis text, p_opsi jsonb, p_kunci text)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case when p_jenis = 'pg'
    then coalesce(upper(p_kunci) || '. ' || (p_opsi ->> (ascii(lower(p_kunci)) - 97)), p_kunci)
    else p_kunci end;
$function$;

CREATE OR REPLACE FUNCTION public.kj__mapel_boleh(p_mapel text, p_agama text)
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select public.kj__mapel_ok(p_mapel) and (public.kj__agama_mapel(p_mapel) is null or public.kj__agama_mapel(p_mapel) = p_agama);
$function$;

CREATE OR REPLACE FUNCTION public.kj__mapel_ok(p_mapel text)
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_typeof(public.kj__atur('mapel_aktif')) <> 'array', true)
      or public.kj__atur('mapel_aktif') ? p_mapel;
$function$;

CREATE OR REPLACE FUNCTION public.kj__mapel_siswa(p_kelas smallint, p_agama text)
 RETURNS text[]
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(array_agg(m), '{}') from (select distinct mapel m from bank.soal where kelas = p_kelas) z
  where public.kj__mapel_ok(m) and (public.kj__agama_mapel(m) is null or public.kj__agama_mapel(m) = p_agama);
$function$;

CREATE OR REPLACE FUNCTION public.kj__medali(p_skor real, p_total integer)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case when coalesce(p_total, 0) = 0 then ''
    when p_skor >= 85 and p_total >= 12 then 'emas'
    when p_skor >= 65 and p_total >= 8 then 'perak'
    when p_skor >= 40 and p_total >= 4 then 'perunggu'
    else 'mulai' end;
$function$;

CREATE OR REPLACE FUNCTION public.kj__misi_buat(p_u text, p_kelas smallint)
 RETURNS text[]
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare n int := greatest(3, least(20, coalesce((public.kj__atur('misi_jumlah'))::int, 10)));
  ulang text[]; pilih text[]; m int; batas int; v_mapel text[] := public.kj__mapel_siswa(p_kelas, (select agama from public.kj_siswa where username = p_u));
begin
  select array_agg(id) into ulang from (
    select j.soal_id id from public.kj_jawab j join bank.soal s on s.id = j.soal_id
    where j.username = p_u and not j.benar and s.kelas = p_kelas and s.jenis in ('pg','isian')
      and coalesce(s.bacaan, '') = '' and s.mapel = any(v_mapel)
      and not exists (select 1 from public.kj_jawab j2 where j2.username = p_u and j2.soal_id = j.soal_id and j2.benar and j2.dijawab > j.dijawab)
    group by j.soal_id order by random() limit 2) z;
  ulang := coalesce(ulang, '{}');

  m := cardinality(v_mapel);
  batas := greatest(2, ceil(n::numeric / greatest(m, 1))::int + 1);

  with kandidat as (
    select s.id, s.mapel, 1 + (100 - coalesce(k.skor, 50)) / 50.0 as bobot
    from bank.soal s
    left join public.kj_kuasai k on k.username = p_u and k.kelas = s.kelas and k.mapel = s.mapel and k.materi = s.materi
    where s.kelas = p_kelas and s.jenis in ('pg','isian') and coalesce(s.bacaan, '') = '' and s.mapel = any(v_mapel)
      and s.id <> all(ulang)
      and not exists (select 1 from public.kj_jawab j where j.username = p_u and j.soal_id = s.id and j.benar and j.dijawab > now() - interval '21 days')
  ), urut as (
    -- di dalam tiap mapel: soal dari topik lemah lebih mungkin terpilih
    select id, bobot, row_number() over (partition by mapel order by -ln(greatest(random(), 1e-9)) / bobot) rn from kandidat
  )
  -- antar-mapel: putaran per peringkat (1 soal tiap mapel dulu), urutan diundi lagi dengan bobot yang sama,
  -- sehingga banyaknya soal di bank tidak membuat satu mapel lebih sering muncul
  select array_agg(id) into pilih from (
    select id from urut where rn <= batas order by rn, -ln(greatest(random(), 1e-9)) / bobot limit n - cardinality(ulang)) z;
  pilih := coalesce(pilih, '{}');

  if cardinality(ulang) + cardinality(pilih) < n then
    select pilih || coalesce(array_agg(id), '{}') into pilih from (
      select s.id from bank.soal s where s.kelas = p_kelas and s.jenis in ('pg','isian') and coalesce(s.bacaan, '') = ''
        and s.mapel = any(v_mapel) and s.id <> all(ulang) and s.id <> all(pilih)
      order by random() limit n - cardinality(ulang) - cardinality(pilih)) z;
  end if;

  return (select array_agg(id order by random()) from unnest(ulang || pilih) id);
end $function$;

CREATE OR REPLACE FUNCTION public.kj__misi_buka()
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select (now() at time zone 'Asia/Jakarta')::time
    between coalesce((public.kj__atur('misi_buka') #>> '{}')::time, '05:00')
        and coalesce((public.kj__atur('misi_tutup') #>> '{}')::time, '21:00');
$function$;

CREATE OR REPLACE FUNCTION public.kj__n_isian(p_jenis text, p_kunci text)
 RETURNS integer
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case when p_jenis = 'isian' and position(';' in regexp_replace(coalesce(p_kunci, ''), '\([^()]*\)', '', 'g')) > 0
    then array_length(regexp_split_to_array(btrim(regexp_replace(p_kunci, '\([^()]*\)', '', 'g')), '\s*;\s*'), 1) else 1 end;
$function$;

CREATE OR REPLACE FUNCTION public.kj__nama_pendek(p text)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case when array_length(regexp_split_to_array(btrim(p), '\s+'), 1) > 1
    then split_part(btrim(p), ' ', 1) || ' ' || left(split_part(regexp_replace(btrim(p), '\s+', ' ', 'g'), ' ', 2), 1) || '.'
    else btrim(p) end;
$function$;

CREATE OR REPLACE FUNCTION public.kj__norm(s text)
 RETURNS text
 LANGUAGE plpgsql
 IMMUTABLE
AS $function$
declare r text := coalesce(s, ''); r2 text;
begin
  r := regexp_replace(r, '\[([^\[\]|]+)\|[^\[\]|]+\]', '\1', 'g');
  r := regexp_replace(r, '(\d)\s*\{', '\1 {', 'g');
  r := regexp_replace(r, '\{\s*([^{}/]+?)\s*/\s*([^{}/]+?)\s*\}', '\1/\2', 'g');
  r := translate(r, '−–—×÷  ', '---x:  ');
  r := lower(btrim(r));
  r := regexp_replace(r, '\s+', ' ', 'g');
  r := regexp_replace(r, '\s*/\s*', '/', 'g');
  r2 := regexp_replace(r, '^["''“”‘’«»]+|["''“”‘’«»]+$', '', 'g');
  if btrim(r2) <> '' then r := r2; end if;
  r2 := regexp_replace(r, '[\s.!?。！？,，]+$', '');
  if btrim(r2) <> '' then r := r2; end if;
  return btrim(r);
end $function$;

CREATE OR REPLACE FUNCTION public.kj__perangkat()
 RETURNS text
 LANGUAGE plpgsql
 STABLE
AS $function$
declare ua text := coalesce(public.kj__hdr('user-agent'), ''); os text; br text;
begin
  os := case when ua ~* 'android' then 'Android' when ua ~* 'iphone|ipad|ipod' then 'iPhone/iPad' when ua ~* 'cros' then 'Chromebook'
             when ua ~* 'windows' then 'Windows' when ua ~* 'mac os|macintosh' then 'Mac' when ua ~* 'linux' then 'Linux' else 'Perangkat lain' end;
  br := case when ua ~* 'edg/|edga/|edgios/' then 'Edge' when ua ~* 'opr/|opera' then 'Opera' when ua ~* 'samsungbrowser' then 'Samsung Internet'
             when ua ~* 'firefox|fxios' then 'Firefox' when ua ~* 'chrome|crios' then 'Chrome' when ua ~* 'safari' then 'Safari' else '' end;
  return os || case when br <> '' then ' · ' || br else '' end;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__pin_cek(p text)
 RETURNS text
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare n int := coalesce((public.kj__atur('pin_panjang'))::int, 4);
begin
  if coalesce(p, '') !~ '^\d{4,6}$' then return 'PIN harus 4–6 angka.'; end if;
  if char_length(p) < n then return 'PIN minimal ' || n || ' angka.'; end if;
  if public.kj__pin_lemah(p) then return 'PIN terlalu mudah ditebak (misalnya 1234, 1111, atau tahun). Pilih angka lain.'; end if;
  return null;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__pin_lemah(p text)
 RETURNS boolean
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select p ~ '^(\d)\1+$'
      or position(p in '0123456789012345') > 0
      or position(p in '9876543210987654') > 0
      or p ~ '^(\d\d)\1+$' or p ~ '^(\d\d\d)\1$' or p ~ '^(\d)\1(\d)\2$' or p ~ '^(\d)\1(\d)\2(\d)\3$'
      or (char_length(p) = 4 and p ~ '^(19[5-9]\d|20[0-3]\d)$')
      or p in ('2580','0852','1004','6969','1313','1379','7777','0007','1984','4444');
$function$;

CREATE OR REPLACE FUNCTION public.kj__rapor_json(s kj_siswa)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select jsonb_build_object('topik', public.kj__topik_json(s.username, s.kelas), 'statistik', public.kj__statistik(s),
    'akurasi', (select coalesce(jsonb_agg(jsonb_build_object('mapel', mapel, 'benar', bn, 'total', tt) order by mapel), '[]'::jsonb) from (
        select so.mapel, count(*) filter (where j.benar) bn, count(*) tt from public.kj_jawab j join bank.soal so on so.id = j.soal_id
        where j.username = s.username and j.dijawab > now() - interval '30 days' group by so.mapel) z),
    'harian', (select jsonb_agg(jsonb_build_object('tgl', d::date, 'total', coalesce(x.tt, 0), 'benar', coalesce(x.bn, 0),
                 'misi', exists (select 1 from public.kj_harian h where h.username = s.username and h.tanggal = d::date and h.selesai_pada is not null)) order by d)
      from generate_series(public.kj__hari() - 13, public.kj__hari(), interval '1 day') d left join (
          select (dijawab at time zone 'Asia/Jakarta')::date tg, count(*) tt, count(*) filter (where benar) bn from public.kj_jawab
          where username = s.username and dijawab > now() - interval '15 days' group by 1) x on x.tg = d::date),
    'waktu', (select jsonb_agg(jsonb_build_object('tgl', d::date, 'detik', coalesce(w.detik, 0)) order by d)
      from generate_series(public.kj__hari() - 13, public.kj__hari(), interval '1 day') d
      left join public.kj_waktu w on w.username = s.username and w.tanggal = d::date),
    'pr', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'judul', p.judul, 'mapel', p.mapel, 'nilai', k.nilai_terbaik, 'coba', k.coba,
              'selesai', k.selesai, 'perlu_dinilai', k.perlu_dinilai, 'tenggat', p.tenggat) order by k.selesai desc), '[]'::jsonb)
           from public.kj_pr_kerja k join public.kj_pr p on p.id = k.pr_id where k.username = s.username and k.coba > 0),
    'log', (select coalesce(jsonb_agg(jsonb_build_object('jenis', jenis, 'koin', koin, 'xp', xp, 'ket', ket, 'waktu', waktu) order by waktu desc), '[]'::jsonb)
            from (select * from public.kj_log where username = s.username order by waktu desc limit 15) l));
$function$;

CREATE OR REPLACE FUNCTION public.kj__runtun_kini(s kj_siswa)
 RETURNS integer
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select case when s.runtun_tgl is null then 0
    when s.runtun_tgl >= public.kj__hari() - 1 then s.runtun
    when public.kj__terlewat(s.runtun_tgl, public.kj__hari()) <= s.pembeku then s.runtun
    else 0 end;
$function$;

CREATE OR REPLACE FUNCTION public.kj__sama(p_kunci text, p_jawab text)
 RETURNS boolean
 LANGUAGE plpgsql
 IMMUTABLE
AS $function$
declare
  x text := public.kj__norm(p_kunci); y text := public.kj__norm(p_jawab);
  mx text[]; my text[]; nx numeric; ny numeric; lx text[]; ly text[]; semua_angka boolean;
begin
  if x = '' or y = '' then return false; end if;
  if x = y then return true; end if;
  if x ~ '[一-鿿]' and replace(x, ' ', '') = replace(y, ' ', '') then return true; end if;
  mx := regexp_match(x, '^(rp\.? ?)?(-?[0-9][0-9.,]*)\s*([a-z%°²³][a-z0-9²³]*)?$');
  my := regexp_match(y, '^(rp\.? ?)?(-?[0-9][0-9.,]*)\s*([a-z%°²³][a-z0-9²³]*)?$');
  if mx is not null and my is not null then
    nx := public.kj__angka(mx[2]); ny := public.kj__angka(my[2]);
    if nx is not null and ny is not null and nx = ny
       and (mx[3] is null or my[3] is null or mx[3] = my[3]) then return true; end if;
  end if;
  if x ~ ', ' then
    lx := regexp_split_to_array(regexp_replace(x, ',?\s+dan\s+', ', ', 'g'), '\s*,\s*');
    semua_angka := not exists (select 1 from unnest(lx) t where public.kj__angka(t) is null);
    if semua_angka then
      ly := regexp_split_to_array(regexp_replace(y, '\s+dan\s+', ' ', 'g'), '[,;\s]+');
      return (select array_agg(public.kj__angka(t) order by public.kj__angka(t)) from unnest(lx) t)
           = (select array_agg(public.kj__angka(t) order by public.kj__angka(t)) from unnest(ly) t where t <> '');
    else
      ly := regexp_split_to_array(regexp_replace(y, ',?\s+dan\s+', ', ', 'g'), '\s*[,;]\s*');
      return (select array_agg(btrim(t) order by btrim(t)) from unnest(lx) t)
           = (select array_agg(btrim(t) order by btrim(t)) from unnest(ly) t where btrim(t) <> '');
    end if;
  end if;
  return false;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__sama_alt(p_kunci text, p_jawab text)
 RETURNS boolean
 LANGUAGE plpgsql
 IMMUTABLE
AS $function$
declare alts text[] := '{}'; m text[]; a text; b text; jw text[];
begin
  alts := alts || btrim(regexp_replace(p_kunci, '\s*\([^()]*\)', '', 'g')) || btrim(p_kunci);
  for m in select regexp_matches(p_kunci, '\(([^()]*)\)', 'g') loop
    alts := alts || btrim(regexp_replace(m[1], '^\s*(sama dengan|atau|yaitu|=)\s*', '', 'i'));
  end loop;
  jw := array[p_jawab];
  if p_jawab ~ '\([^()]*\)' then jw := jw || btrim(regexp_replace(p_jawab, '\s*\([^()]*\)', '', 'g')); end if;
  foreach a in array alts loop
    foreach b in array regexp_split_to_array(a, '\s+atau\s+', 'i') loop
      if btrim(b) <> '' and (public.kj__sama(b, jw[1]) or (cardinality(jw) > 1 and public.kj__sama(b, jw[2]))) then return true; end if;
    end loop;
  end loop;
  return false;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__sandi_cek(p text, p_username text)
 RETURNS text
 LANGUAGE plpgsql
 IMMUTABLE
AS $function$
declare l text := lower(coalesce(p, ''));
begin
  if char_length(coalesce(p, '')) < 8 then return 'Kata sandi minimal 8 karakter.'; end if;
  if char_length(p) > 72 then return 'Kata sandi maksimal 72 karakter.'; end if;
  if p !~ '[A-Za-z]' or p !~ '[0-9]' then return 'Kata sandi harus memuat huruf dan angka.'; end if;
  if char_length(coalesce(p_username, '')) >= 3 and position(lower(p_username) in l) > 0 then return 'Kata sandi tidak boleh memuat username.'; end if;
  if l ~ '^(password|passw0rd|sandi|katasandi|admin|administrator|guru|sekolah|qwerty|asdf|abc|abcd|bismillah|indonesia|kelasjuara|tunasharum|semarang|rahasia)[0-9!@#.]*$'
     or l ~ '^[0-9]+[a-z]{1,2}$' or l ~ '^[a-z]{1,2}[0-9]+$' or l ~ '^(.)\1+$' then
    return 'Kata sandi terlalu mudah ditebak. Gabungkan beberapa kata dan angka, misalnya: Mangga7Hijau29.';
  end if;
  return null;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__sesi_baru(p_peran text, p_pemilik text)
 RETURNS text
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare tok text := public.kj__token(); h text;
begin
  h := public.kj__hash(tok);
  delete from public.kj_sesi where kedaluwarsa < now() or terakhir < now() - interval '1 day';
  insert into public.kj_sesi (token_hash, peran, pemilik, kedaluwarsa, dibuat, terakhir, perangkat, ip)
  values (h, p_peran, p_pemilik, now() + case when p_peran = 'siswa' then interval '12 hours' else interval '8 hours' end,
          clock_timestamp(), clock_timestamp(), public.kj__perangkat(), public.kj__ip());
  -- paling banyak 3 perangkat sekaligus: sesi baru + 2 sesi terakhir lainnya; yang lebih lama ditutup
  delete from public.kj_sesi where pemilik = p_pemilik and peran = p_peran and token_hash <> h and token_hash not in (
    select token_hash from public.kj_sesi where pemilik = p_pemilik and peran = p_peran and token_hash <> h
    order by terakhir desc, dibuat desc limit 2);
  return tok;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__sesi_habis()
 RETURNS jsonb
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select jsonb_build_object('ok', false, 'sesi', true, 'pesan', 'Sesi berakhir. Silakan masuk lagi.');
$function$;

CREATE OR REPLACE FUNCTION public.kj__siswa(p_t text)
 RETURNS kj_siswa
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r public.kj_siswa; x public.kj_sesi;
begin
  if coalesce(p_t, '') = '' then return r; end if;
  select * into x from public.kj_sesi where token_hash = public.kj__hash(p_t) and peran = 'siswa';
  if not found then return r; end if;
  if x.kedaluwarsa <= now() or x.terakhir < now() - interval '45 minutes' then   -- habis / lama tidak aktif
    delete from public.kj_sesi where token_hash = x.token_hash;
    return r;
  end if;
  select * into r from public.kj_siswa where username = x.pemilik and status = 'aktif';
  if r.username is not null and x.terakhir < now() - interval '15 seconds' then
    update public.kj_sesi set terakhir = now() where token_hash = x.token_hash;
  end if;
  return r;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__soal_json(s bank.soal)
 RETURNS jsonb
 LANGUAGE sql
 STABLE
AS $function$
  select jsonb_build_object('id', s.id, 'jenis', s.jenis, 'soal', s.soal,
    'opsi', case when s.jenis = 'pg' then s.opsi else '[]'::jsonb end,
    'n', public.kj__n_isian(s.jenis, s.kunci), 'mapel', s.mapel, 'materi', s.materi,
    'bacaan', nullif(s.bacaan, ''), 'gambar', nullif(s.gambar, ''));
$function$;

CREATE OR REPLACE FUNCTION public.kj__statistik(s kj_siswa)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select jsonb_build_object('benar', s.benar_total, 'misi', s.misi_selesai, 'sempurna', s.misi_sempurna, 'pr', s.pr_selesai,
    'emas', (select count(*) from public.kj_kuasai k where k.username = s.username and public.kj__medali(k.skor, k.total) = 'emas'),
    'perak', (select count(*) from public.kj_kuasai k where k.username = s.username and public.kj__medali(k.skor, k.total) in ('emas','perak')),
    'barang', cardinality(s.barang), 'runtun_maks', s.runtun_maks);
$function$;

CREATE OR REPLACE FUNCTION public.kj__tambah_waktu(p_u text)
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare d timestamptz; tambah int := 0; total int;
begin
  select detak into d from public.kj_siswa where username = p_u for update;
  if d is not null and d > now() - interval '50 seconds' and d <= now() then
    tambah := least(50, greatest(0, round(extract(epoch from now() - d))::int));
  end if;
  update public.kj_siswa set detak = now() where username = p_u;
  insert into public.kj_waktu (username, tanggal, detik) values (p_u, public.kj__hari(), tambah)
  on conflict (username, tanggal) do update set detik = least(public.kj_waktu.detik + excluded.detik, 57600)
  returning detik into total;
  return total;
end $function$;

CREATE OR REPLACE FUNCTION public.kj__terkunci(p_kunci text)
 RETURNS integer
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce((select greatest(1, ceil(extract(epoch from kunci_sampai - now()) / 60))::int
                   from public.kj_percobaan where kunci = p_kunci and kunci_sampai > now()), 0);
$function$;

CREATE OR REPLACE FUNCTION public.kj__terlewat(p_dari date, p_sampai date)
 RETURNS integer
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select count(*)::int from generate_series(p_dari + 1, p_sampai - 1, interval '1 day') d
  where not (coalesce((public.kj__atur('akhir_pekan_libur'))::boolean, true) and extract(isodow from d) in (6, 7));
$function$;

CREATE OR REPLACE FUNCTION public.kj__token()
 RETURNS text
 LANGUAGE sql
AS $function$
  select encode(extensions.gen_random_bytes(24), 'hex');
$function$;

CREATE OR REPLACE FUNCTION public.kj__topik_json(p_u text, p_kelas smallint)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(jsonb_agg(jsonb_build_object('mapel', t.mapel, 'materi', t.materi, 'n', t.n, 'n_semua', t.n_semua,
      'skor', round(coalesce(t.skor, 0)), 'total', coalesce(t.total, 0), 'medali', public.kj__medali(t.skor, t.total),
      'ada_materi', exists (select 1 from public.kj_materi m where m.kelas = p_kelas and m.mapel = t.mapel and m.materi = t.materi and btrim(m.isi) <> ''))
    order by t.mapel, t.materi), '[]'::jsonb)
  from (select so.mapel, so.materi, count(*) filter (where so.jenis in ('pg','isian')) n, count(*) n_semua, max(k.skor) skor, max(k.total) total
        from bank.soal so left join public.kj_kuasai k on k.username = p_u and k.kelas = so.kelas and k.mapel = so.mapel and k.materi = so.materi
        where so.kelas = p_kelas and so.mapel = any((select public.kj__mapel_siswa(p_kelas, (select agama from public.kj_siswa where username = p_u)))::text[]) group by so.mapel, so.materi) t;
$function$;

CREATE OR REPLACE FUNCTION public.kj__ulang_ids(p_u text, p_kelas smallint)
 RETURNS text[]
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select coalesce(array_agg(distinct j.soal_id), '{}') from public.kj_jawab j join bank.soal so on so.id = j.soal_id and so.kelas = p_kelas
  where j.username = p_u and not j.benar and so.jenis in ('pg','isian')
    and so.mapel = any((select public.kj__mapel_siswa(p_kelas, (select agama from public.kj_siswa where username = p_u)))::text[])
    and not exists (select 1 from public.kj_jawab j2 where j2.username = j.username and j2.soal_id = j.soal_id and j2.benar and j2.dijawab > j.dijawab);
$function$;

CREATE OR REPLACE FUNCTION public.kj_avatar(p_t text, p_avatar jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; j text; v text; hasil jsonb := '{}'::jsonb;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  foreach j in array array['warna', 'topi', 'aksesori', 'latar'] loop
    v := coalesce(p_avatar ->> j, '');
    if v <> '' then
      if not exists (select 1 from public.kj_barang b where b.id = v and b.jenis = j and (b.harga = 0 or b.id = any(s.barang))) then
        return jsonb_build_object('ok', false, 'pesan', 'Barang belum dimiliki.');
      end if;
      hasil := hasil || jsonb_build_object(j, v);
    end if;
  end loop;
  update public.kj_siswa set avatar = hasil where username = s.username;
  return jsonb_build_object('ok', true, 'avatar', hasil);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_beli(p_t text, p_id text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; b public.kj_barang;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  select * into s from public.kj_siswa where username = s.username for update;
  if not coalesce((public.kj__atur('toko'))::boolean, true) then return jsonb_build_object('ok', false, 'pesan', 'Toko sedang ditutup oleh guru.'); end if;
  select * into b from public.kj_barang where id = p_id;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Barang tidak ditemukan.'); end if;
  if b.jenis = 'pembeku' then
    if s.pembeku >= 2 then return jsonb_build_object('ok', false, 'pesan', 'Kamu sudah punya 2 pembeku (paling banyak 2).'); end if;
  elsif b.harga = 0 or b.id = any(s.barang) then return jsonb_build_object('ok', false, 'pesan', 'Barang ini sudah kamu miliki.');
  end if;
  if s.koin < b.harga then return jsonb_build_object('ok', false, 'pesan', 'Koinmu belum cukup. Kerjakan misi harian untuk menambah koin!'); end if;
  update public.kj_siswa set koin = koin - b.harga,
    barang = case when b.jenis = 'pembeku' then barang else barang || b.id end,
    pembeku = pembeku + case when b.jenis = 'pembeku' then 1 else 0 end
  where username = s.username returning * into s;
  insert into public.kj_log (username, jenis, koin, xp, ket) values (s.username, 'beli', -b.harga, 0, 'Membeli ' || b.nama);
  return jsonb_build_object('ok', true, 'koin', s.koin, 'barang', to_jsonb(s.barang), 'pembeku', s.pembeku, 'nama', b.nama);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_bonus(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; hari date := public.kj__hari(); n int; k int;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if s.bonus_tgl = hari then return jsonb_build_object('ok', false, 'pesan', 'Bonus hari ini sudah diambil. Datang lagi besok!'); end if;
  n := case when s.bonus_tgl is not null and (s.bonus_tgl = hari - 1 or public.kj__terlewat(s.bonus_tgl, hari) = 0) then s.bonus_hari + 1 else 1 end;
  k := 2 + least(n, 7);
  update public.kj_siswa set bonus_tgl = hari, bonus_hari = n, koin = koin + k, xp = xp + 5 where username = s.username;
  insert into public.kj_log (username, jenis, koin, xp, ket) values (s.username, 'bonus', k, 5, 'Bonus harian hari ke-' || n);
  return jsonb_build_object('ok', true, 'koin', k, 'xp', 5, 'hari', n);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_daftar(p_nama text, p_kelas integer, p_rombel text, p_username text, p_pin text, p_agama text DEFAULT NULL::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare ip text := public.kj__ip(); galat text; ag text;
begin
  if not coalesce((public.kj__atur('pendaftaran'))::boolean, false) then
    return jsonb_build_object('ok', false, 'pesan', 'Pendaftaran sedang ditutup. Minta akun kepada gurumu.');
  end if;
  if ip <> '' and public.kj__terkunci('daftar:' || ip) > 0 then
    return jsonb_build_object('ok', false, 'pesan', 'Sudah banyak pendaftaran dari jaringan ini. Coba lagi nanti atau minta akun kepada gurumu.');
  end if;
  if (select count(*) from public.kj_siswa where status = 'menunggu') >= 300 then
    return jsonb_build_object('ok', false, 'pesan', 'Antrean pendaftaran penuh. Minta gurumu menyetujui pendaftaran lain dulu.');
  end if;
  p_username := lower(btrim(coalesce(p_username, '')));
  if p_username !~ '^[a-z0-9_.]{3,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Username 3–20 huruf kecil/angka, tanpa spasi.'); end if;
  galat := public.kj__pin_cek(p_pin);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat); end if;
  if coalesce(btrim(p_nama), '') = '' or char_length(p_nama) > 60 then return jsonb_build_object('ok', false, 'pesan', 'Isi nama lengkapmu.'); end if;
  if p_kelas is null or p_kelas not between 1 and 6 then return jsonb_build_object('ok', false, 'pesan', 'Pilih kelas 1–6.'); end if;
  ag := public.kj__agama_norm(p_agama);
  if coalesce(btrim(p_agama), '') <> '' and ag is null then return jsonb_build_object('ok', false, 'pesan', 'Pilih agama dari daftar.'); end if;
  if exists (select 1 from public.kj_siswa where username = p_username) then return jsonb_build_object('ok', false, 'pesan', 'Username sudah dipakai. Pilih yang lain.'); end if;
  insert into public.kj_siswa (username, pin_hash, nama, kelas, rombel, status, agama)
  values (p_username, extensions.crypt(p_pin, extensions.gen_salt('bf', 10)), btrim(p_nama), p_kelas, upper(left(btrim(coalesce(p_rombel, '')), 10)), 'menunggu', ag);
  if ip <> '' then perform public.kj__gagal('daftar:' || ip, 15, interval '1 hour', array[interval '1 hour']); end if;
  perform public.kj__audit(p_username, 'siswa', 'daftar', p_username, 'Kelas ' || p_kelas);
  return jsonb_build_object('ok', true, 'pesan', 'Pendaftaran terkirim! Tunggu gurumu menyetujui akunmu.');
end $function$;

CREATE OR REPLACE FUNCTION public.kj_detak(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; total int;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  total := public.kj__tambah_waktu(s.username);
  return jsonb_build_object('ok', true, 'detik', total);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_analisis(p_t text, p_kelas integer, p_rombel text DEFAULT ''::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; peserta text[];
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if not public.kj__g_kelas_ok(g, p_kelas) then return jsonb_build_object('ok', false, 'pesan', 'Kelas ini di luar kelas yang Anda ampu.'); end if;
  select coalesce(array_agg(username), '{}') into peserta from public.kj_siswa
   where status = 'aktif' and kelas = p_kelas and (coalesce(p_rombel, '') = '' or rombel = upper(p_rombel));
  return jsonb_build_object('ok', true, 'peserta', cardinality(peserta),
    'topik', (select coalesce(jsonb_agg(jsonb_build_object('mapel', t.mapel, 'materi', t.materi,
        'rata', (select round(avg(k.skor)) from public.kj_kuasai k where k.username = any(peserta) and k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi),
        'berlatih', (select count(*) from public.kj_kuasai k where k.username = any(peserta) and k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi),
        'emas', (select count(*) from public.kj_kuasai k where k.username = any(peserta) and k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi
                 and public.kj__medali(k.skor, k.total) = 'emas'),
        'benar', a.bn, 'total', a.tt) order by t.mapel, t.materi), '[]'::jsonb)
      from (select distinct mapel, materi from bank.soal where kelas = p_kelas) t
      left join lateral (select count(*) filter (where j.benar) bn, count(*) tt from public.kj_jawab j join bank.soal so on so.id = j.soal_id
                         where j.username = any(peserta) and so.kelas = p_kelas and so.mapel = t.mapel and so.materi = t.materi
                           and j.dijawab > now() - interval '30 days') a on true),
    'sulit', (select coalesce(jsonb_agg(jsonb_build_object('id', so.id, 'soal', so.soal, 'jenis', so.jenis, 'opsi', so.opsi, 'mapel', so.mapel, 'materi', so.materi,
        'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci), 'benar', x.bn, 'total', x.tt) order by x.bn::numeric / x.tt, x.tt desc), '[]'::jsonb)
      from (select j.soal_id, count(*) filter (where j.benar) bn, count(*) tt from public.kj_jawab j
            where j.username = any(peserta) and j.dijawab > now() - interval '30 days' and j.percobaan = 1
            group by j.soal_id having count(*) >= 3 order by count(*) filter (where j.benar)::numeric / count(*), count(*) desc limit 15) x
      join bank.soal so on so.id = x.soal_id),
    'bantuan', (select coalesce(jsonb_agg(jsonb_build_object('username', s.username, 'nama', s.nama, 'rombel', s.rombel, 'benar', a.bn, 'total', a.tt)
        order by a.bn::numeric / a.tt), '[]'::jsonb)
      from public.kj_siswa s join lateral (select count(*) filter (where benar) bn, count(*) tt from public.kj_jawab j
                                           where j.username = s.username and j.dijawab > now() - interval '30 days') a on true
      where s.username = any(peserta) and a.tt >= 10 and a.bn::numeric / a.tt < 0.6));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_atur(p_t text, p_kunci text, p_nilai jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; ok boolean := false;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin yang bisa mengubah pengaturan.'); end if;
  ok := case p_kunci
    when 'sekolah' then jsonb_typeof(p_nilai) = 'string' and char_length(p_nilai #>> '{}') between 1 and 80
    when 'mapel_aktif' then jsonb_typeof(p_nilai) = 'null' or (jsonb_typeof(p_nilai) = 'array' and jsonb_array_length(p_nilai) > 0)
    when 'misi_jumlah' then jsonb_typeof(p_nilai) = 'number' and (p_nilai #>> '{}')::numeric between 3 and 20
    when 'misi_buka' then jsonb_typeof(p_nilai) = 'string' and (p_nilai #>> '{}') ~ '^([01]\d|2[0-3]):[0-5]\d$'
    when 'misi_tutup' then jsonb_typeof(p_nilai) = 'string' and (p_nilai #>> '{}') ~ '^([01]\d|2[0-3]):[0-5]\d$'
    when 'akhir_pekan_libur' then jsonb_typeof(p_nilai) = 'boolean'
    when 'peringkat' then jsonb_typeof(p_nilai) = 'boolean'
    when 'toko' then jsonb_typeof(p_nilai) = 'boolean'
    when 'pendaftaran' then jsonb_typeof(p_nilai) = 'boolean'
    when 'pin_panjang' then jsonb_typeof(p_nilai) = 'number' and (p_nilai #>> '{}') in ('4', '6')
    else false end;
  if not ok then return jsonb_build_object('ok', false, 'pesan', 'Nilai pengaturan tidak valid.'); end if;
  insert into public.kj_pengaturan (kunci, nilai) values (p_kunci, p_nilai) on conflict (kunci) do update set nilai = excluded.nilai;
  perform public.kj__audit(g.username, 'guru', 'atur', p_kunci, left(p_nilai::text, 200));
  return jsonb_build_object('ok', true, 'atur', public.kj__atur_semua());
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_buka_kunci(p_t text, p_kunci text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; s public.kj_siswa;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if p_kunci like 's:%' then
    select * into s from public.kj_siswa where 's:' || username = p_kunci;
    if s.username is null or not public.kj__g_kelas_ok(g, s.kelas) then return jsonb_build_object('ok', false, 'pesan', 'Siswa ini di luar kelas yang Anda ampu.'); end if;
  elsif g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin yang bisa membuka kunci ini.');
  end if;
  delete from public.kj_percobaan where kunci = p_kunci;
  perform public.kj__audit(g.username, 'guru', 'buka_kunci', p_kunci, '');
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_ganti_sandi(p_t text, p_lama text, p_baru text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; galat text; sisa int;
begin
  g := public.kj__guru_sesi(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.sandi_hash <> extensions.crypt(coalesce(p_lama, ''), g.sandi_hash) then
    galat := public.kj__g_konfirmasi(g, p_lama);
    return jsonb_build_object('ok', false, 'pesan', replace(galat, 'Kata sandi salah', 'Kata sandi lama salah'));
  end if;
  galat := public.kj__sandi_cek(p_baru, g.username);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat); end if;
  if p_baru = p_lama then return jsonb_build_object('ok', false, 'pesan', 'Kata sandi baru harus berbeda dari yang lama.'); end if;
  update public.kj_guru set sandi_hash = extensions.crypt(p_baru, extensions.gen_salt('bf', 10)), wajib_ganti = false where username = g.username;
  delete from public.kj_sesi where pemilik = g.username and peran = 'guru' and token_hash <> public.kj__hash(p_t);
  perform public.kj__audit(g.username, 'guru', 'ganti_sandi', g.username, 'Sesi di perangkat lain ditutup');
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_guru(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'daftar', (select coalesce(jsonb_agg(jsonb_build_object('username', x.username, 'nama', x.nama, 'peran', x.peran,
    'terakhir', x.terakhir, 'kelas', case when x.kelas is null or cardinality(x.kelas) = 0 then null else to_jsonb(x.kelas) end,
    'wajib_ganti', x.wajib_ganti, 'terkunci', public.kj__terkunci('g:' || x.username)) order by x.peran, x.nama), '[]'::jsonb)
    from public.kj_guru x where g.peran = 'admin' or x.username = g.username));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_guru_hapus(p_t text, p_username text, p_sandi text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; galat text;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin.'); end if;
  if p_username = g.username then return jsonb_build_object('ok', false, 'pesan', 'Tidak bisa menghapus akun sendiri.'); end if;
  galat := public.kj__g_konfirmasi(g, p_sandi);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat, 'sandi', true); end if;
  delete from public.kj_sesi where pemilik = p_username and peran = 'guru';
  delete from public.kj_guru where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Guru tidak ditemukan.'); end if;
  delete from public.kj_percobaan where kunci = 'g:' || p_username;
  perform public.kj__audit(g.username, 'guru', 'guru_hapus', p_username, '');
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_guru_sandi(p_t text, p_username text, p_sandi text, p_sandi_admin text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; galat text;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin.'); end if;
  if p_username = g.username then return jsonb_build_object('ok', false, 'pesan', 'Untuk akun sendiri, pakai menu Ganti kata sandi.'); end if;
  galat := public.kj__g_konfirmasi(g, p_sandi_admin);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat, 'sandi', true); end if;
  galat := public.kj__sandi_cek(p_sandi, p_username);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', 'Kata sandi sementara: ' || galat); end if;
  update public.kj_guru set sandi_hash = extensions.crypt(p_sandi, extensions.gen_salt('bf', 10)), wajib_ganti = true where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Guru tidak ditemukan.'); end if;
  delete from public.kj_sesi where pemilik = p_username and peran = 'guru';
  delete from public.kj_percobaan where kunci = 'g:' || p_username;
  perform public.kj__audit(g.username, 'guru', 'guru_sandi', p_username, 'Kata sandi sementara diberikan');
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_guru_tambah(p_t text, p_username text, p_nama text, p_sandi text, p_peran text, p_kelas jsonb, p_sandi_admin text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; galat text;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin yang bisa menambah guru.'); end if;
  galat := public.kj__g_konfirmasi(g, p_sandi_admin);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat, 'sandi', true); end if;
  p_username := lower(btrim(coalesce(p_username, '')));
  if p_username !~ '^[a-z0-9_.]{3,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Username 3–20 huruf kecil/angka, tanpa spasi.'); end if;
  galat := public.kj__sandi_cek(p_sandi, p_username);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', 'Kata sandi sementara: ' || galat); end if;
  if coalesce(btrim(p_nama), '') = '' then return jsonb_build_object('ok', false, 'pesan', 'Isi nama guru.'); end if;
  if exists (select 1 from public.kj_guru where username = p_username) then return jsonb_build_object('ok', false, 'pesan', 'Username sudah dipakai.'); end if;
  insert into public.kj_guru (username, nama, sandi_hash, peran, kelas, wajib_ganti)
  values (p_username, left(btrim(p_nama), 60), extensions.crypt(p_sandi, extensions.gen_salt('bf', 10)),
          case when p_peran = 'admin' then 'admin' else 'guru' end, case when p_peran = 'admin' then null else public.kj__kelas_arr(p_kelas) end, true);
  perform public.kj__audit(g.username, 'guru', 'guru_tambah', p_username, 'Peran ' || case when p_peran = 'admin' then 'admin' else 'guru' end);
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_guru_ubah(p_t text, p_username text, p_data jsonb, p_sandi_admin text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; x public.kj_guru; galat text; pr text;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin.'); end if;
  galat := public.kj__g_konfirmasi(g, p_sandi_admin);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat, 'sandi', true); end if;
  select * into x from public.kj_guru where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Guru tidak ditemukan.'); end if;
  pr := coalesce(p_data->>'peran', x.peran);
  if pr not in ('admin', 'guru') then return jsonb_build_object('ok', false, 'pesan', 'Peran tidak dikenal.'); end if;
  if x.username = g.username and pr <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Anda tidak bisa menurunkan peran akun sendiri.'); end if;
  if p_data ? 'nama' and (btrim(coalesce(p_data->>'nama', '')) = '' or char_length(p_data->>'nama') > 60) then return jsonb_build_object('ok', false, 'pesan', 'Nama tidak valid.'); end if;
  update public.kj_guru set nama = coalesce(nullif(btrim(p_data->>'nama'), ''), nama), peran = pr,
    kelas = case when pr = 'admin' then null when p_data ? 'kelas' then public.kj__kelas_arr(p_data->'kelas') else kelas end
  where username = x.username;
  perform public.kj__audit(g.username, 'guru', 'guru_ubah', x.username, 'Peran ' || pr ||
    case when pr = 'guru' and p_data ? 'kelas' then ', kelas ' || coalesce(array_to_string(public.kj__kelas_arr(p_data->'kelas'), ','), 'semua') else '' end);
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_keamanan(p_t text, p_jenis text DEFAULT NULL::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; adm boolean;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  adm := g.peran = 'admin';
  return jsonb_build_object('ok', true, 'admin', adm,
    'terkunci', (select coalesce(jsonb_agg(jsonb_build_object('kunci', c.kunci, 'menit', public.kj__terkunci(c.kunci),
        'jenis', case split_part(c.kunci, ':', 1) when 's' then 'Siswa' when 'g' then 'Guru' when 'ip' then 'Jaringan' when 'daftar' then 'Pendaftaran' else 'Penyiapan' end,
        'nama', case when c.kunci like 's:%' then coalesce((select nama || ' (' || kelas || rombel || ')' from public.kj_siswa where 's:' || username = c.kunci), substr(c.kunci, 3))
                     when c.kunci like 'g:%' then coalesce((select nama from public.kj_guru where 'g:' || username = c.kunci), substr(c.kunci, 3))
                     when c.kunci like 'ip:%' or c.kunci like 'daftar:%' then 'Alamat ' || regexp_replace(split_part(c.kunci, ':', 2), '\.\d+$', '.x')
                     else c.kunci end) order by c.kunci_sampai desc), '[]'::jsonb)
      from public.kj_percobaan c where c.kunci_sampai > now()
        and (adm or (c.kunci like 's:%' and exists (select 1 from public.kj_siswa s where 's:' || s.username = c.kunci and public.kj__g_kelas_ok(g, s.kelas))))),
    'aktif', case when adm then jsonb_build_object(
        'siswa', (select count(*) from public.kj_sesi where peran = 'siswa' and kedaluwarsa > now() and terakhir > now() - interval '45 minutes'),
        'guru', (select count(*) from public.kj_sesi where peran = 'guru' and kedaluwarsa > now() and terakhir > now() - interval '30 minutes')) end,
    'perangkat', (select coalesce(jsonb_agg(jsonb_build_object('perangkat', perangkat, 'dibuat', dibuat, 'terakhir', terakhir,
        'ini', token_hash = public.kj__hash(p_t)) order by terakhir desc), '[]'::jsonb)
      from public.kj_sesi where pemilik = g.username and peran = 'guru' and kedaluwarsa > now()),
    'log', (select coalesce(jsonb_agg(jsonb_build_object('waktu', a.waktu, 'pelaku', a.pelaku, 'peran', a.peran, 'aksi', a.aksi, 'sasaran', a.sasaran,
        'ket', a.ket, 'perangkat', a.perangkat, 'ip', regexp_replace(a.ip, '\.\d+$', '.x')) order by a.waktu desc), '[]'::jsonb)
      from (select * from public.kj_audit a
            where (adm or a.pelaku = g.username)
              and (p_jenis is null or p_jenis = '' or (p_jenis = 'masuk' and a.aksi in ('masuk', 'gagal_masuk', 'akun_dikunci', 'keluar_semua'))
                   or (p_jenis = 'guru' and a.peran = 'guru') or (p_jenis = 'penting' and a.aksi not in ('masuk', 'daftar')))
            order by a.waktu desc limit 300) a));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_keluar(p_t text, p_semua boolean DEFAULT false)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare x public.kj_sesi;
begin
  select * into x from public.kj_sesi where token_hash = public.kj__hash(p_t) and peran = 'guru';
  if not found then return jsonb_build_object('ok', true); end if;
  if coalesce(p_semua, false) then
    delete from public.kj_sesi where pemilik = x.pemilik and peran = 'guru';
    perform public.kj__audit(x.pemilik, 'guru', 'keluar_semua', x.pemilik, 'Keluar dari semua perangkat');
  else
    delete from public.kj_sesi where token_hash = x.token_hash;
  end if;
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_keluarkan_semua(p_t text, p_sandi text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; galat text; n int;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin.'); end if;
  galat := public.kj__g_konfirmasi(g, p_sandi);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat, 'sandi', true); end if;
  update public.kj_siswa set detak = null where username in (select pemilik from public.kj_sesi where peran = 'siswa');
  delete from public.kj_sesi where peran = 'siswa';
  get diagnostics n = row_count;
  perform public.kj__audit(g.username, 'guru', 'keluarkan_semua', '', n || ' sesi siswa ditutup');
  return jsonb_build_object('ok', true, 'jumlah', n);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_laporan(p_t text, p_semua boolean DEFAULT false)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'daftar', (select coalesce(jsonb_agg(jsonb_build_object('id', l.id, 'soal_id', l.soal_id, 'alasan', l.alasan,
      'jawaban', l.jawaban, 'dibuat', l.dibuat, 'selesai', l.selesai,
      'siswa', coalesce((select nama || ' (' || kelas || rombel || ')' from public.kj_siswa where username = l.username), '-'),
      'soal', so.soal, 'jenis', so.jenis, 'opsi', so.opsi, 'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci),
      'kelas', so.kelas, 'mapel', so.mapel, 'materi', so.materi) order by l.dibuat desc), '[]'::jsonb)
    from (select * from public.kj_laporan where p_semua or not selesai order by dibuat desc limit 200) l left join bank.soal so on so.id = l.soal_id));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_laporan_selesai(p_t text, p_id bigint)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  update public.kj_laporan set selesai = true where id = p_id;
  return jsonb_build_object('ok', found);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_materi(p_t text, p_kelas integer, p_mapel text, p_materi text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; m public.kj_materi;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into m from public.kj_materi where kelas = p_kelas and mapel = p_mapel and materi = p_materi;
  return jsonb_build_object('ok', true, 'isi', coalesce(m.isi, ''), 'video', coalesce(m.video, ''), 'diubah', m.diubah,
    'oleh', (select nama from public.kj_guru where username = m.diubah_oleh));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_materi_simpan(p_t text, p_kelas integer, p_mapel text, p_materi text, p_isi text, p_video text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if char_length(coalesce(p_isi, '')) > 40000 then return jsonb_build_object('ok', false, 'pesan', 'Materi terlalu panjang (maks. 40.000 huruf).'); end if;
  if coalesce(p_video, '') <> '' and p_video !~ '^https://(www\.)?(youtube\.com/(watch\?v=|embed/|shorts/)|youtu\.be/)[A-Za-z0-9_-]{6,}' then
    return jsonb_build_object('ok', false, 'pesan', 'Tautan video harus dari YouTube (https://www.youtube.com/... atau https://youtu.be/...).');
  end if;
  if not exists (select 1 from bank.soal where kelas = p_kelas and mapel = p_mapel and materi = p_materi) then
    return jsonb_build_object('ok', false, 'pesan', 'Topik tidak ditemukan di Bank Soal.');
  end if;
  insert into public.kj_materi (kelas, mapel, materi, isi, video, diubah, diubah_oleh)
  values (p_kelas, p_mapel, p_materi, coalesce(p_isi, ''), coalesce(p_video, ''), now(), g.username)
  on conflict (kelas, mapel, materi) do update set isi = excluded.isi, video = excluded.video, diubah = now(), diubah_oleh = g.username;
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_naik_kelas(p_t text, p_konfirmasi text, p_sandi text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; lulus int; naik int; galat text;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya admin yang bisa menaikkan kelas.'); end if;
  if coalesce(p_konfirmasi, '') <> 'NAIK KELAS' then return jsonb_build_object('ok', false, 'pesan', 'Ketik NAIK KELAS untuk konfirmasi.'); end if;
  galat := public.kj__g_konfirmasi(g, p_sandi);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat, 'sandi', true); end if;
  update public.kj_siswa set status = 'lulus' where kelas = 6 and status in ('aktif', 'menunggu');
  get diagnostics lulus = row_count;
  update public.kj_siswa set kelas = kelas + 1 where kelas < 6 and status in ('aktif', 'menunggu');
  get diagnostics naik = row_count;
  delete from public.kj_sesi s using public.kj_siswa x where s.pemilik = x.username and s.peran = 'siswa' and x.status = 'lulus';
  perform public.kj__audit(g.username, 'guru', 'naik_kelas', '', naik || ' naik, ' || lulus || ' lulus');
  return jsonb_build_object('ok', true, 'naik', naik, 'lulus', lulus);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_pengumuman(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'daftar', (select coalesce(jsonb_agg(jsonb_build_object('id', a.id, 'judul', a.judul, 'isi', a.isi, 'kelas', a.kelas,
    'rombel', a.rombel, 'dibuat', a.dibuat, 'guru', coalesce((select nama from public.kj_guru where username = a.guru), a.guru),
    'milik', a.guru = g.username or g.peran = 'admin') order by a.dibuat desc), '[]'::jsonb)
    from (select * from public.kj_pengumuman order by dibuat desc limit 60) a));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_pengumuman_hapus(p_t text, p_id bigint)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  delete from public.kj_pengumuman where id = p_id and (guru = g.username or g.peran = 'admin');
  return jsonb_build_object('ok', found);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_pengumuman_simpan(p_t text, p_kelas integer, p_rombel text, p_judul text, p_isi text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if btrim(coalesce(p_judul, '')) = '' then return jsonb_build_object('ok', false, 'pesan', 'Isi judul pengumuman.'); end if;
  if p_kelas is not null and p_kelas not between 1 and 6 then return jsonb_build_object('ok', false, 'pesan', 'Kelas tidak valid.'); end if;
  if p_kelas is null and not (g.peran = 'admin' or g.kelas is null or cardinality(g.kelas) = 0) then
    return jsonb_build_object('ok', false, 'pesan', 'Pilih kelas yang Anda ampu (pengumuman untuk semua kelas hanya oleh admin).');
  end if;
  if p_kelas is not null and not public.kj__g_kelas_ok(g, p_kelas) then return jsonb_build_object('ok', false, 'pesan', 'Kelas ini di luar kelas yang Anda ampu.'); end if;
  insert into public.kj_pengumuman (guru, kelas, rombel, judul, isi)
  values (g.username, p_kelas, case when p_kelas is null then '' else upper(btrim(coalesce(p_rombel, ''))) end, left(btrim(p_judul), 120), left(coalesce(p_isi, ''), 2000));
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_pr_daftar(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'pr', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'judul', p.judul, 'kelas', p.kelas, 'rombel', p.rombel,
      'mapel', p.mapel, 'mulai', p.mulai, 'tenggat', p.tenggat, 'jumlah', cardinality(p.soal), 'maks_coba', p.maks_coba, 'tampil_kunci', p.tampil_kunci,
      'acak', p.acak, 'catatan', p.catatan, 'soal', to_jsonb(p.soal),
      'guru', coalesce((select nama from public.kj_guru where username = p.guru), p.guru),
      'target', (select count(*) from public.kj_siswa s where s.status = 'aktif' and s.kelas = p.kelas and (p.rombel = '' or s.rombel = p.rombel)
                 and (public.kj__agama_mapel(p.mapel) is null or public.kj__agama_mapel(p.mapel) = s.agama)),
      'milik', p.guru = g.username or g.peran = 'admin',
      'kumpul', (select count(*) from public.kj_pr_kerja k where k.pr_id = p.id and k.coba > 0),
      'rata', (select round(avg(k.nilai_terbaik), 1) from public.kj_pr_kerja k where k.pr_id = p.id and k.coba > 0),
      'perlu', (select count(*) from public.kj_pr_kerja k where k.pr_id = p.id and k.perlu_dinilai))
    order by p.dibuat desc), '[]'::jsonb) from (select * from public.kj_pr where public.kj__g_kelas_ok(g, kelas) order by dibuat desc limit 200) p));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_pr_hapus(p_t text, p_id bigint)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; jd text;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  delete from public.kj_pr where id = p_id and (guru = g.username or g.peran = 'admin') returning judul into jd;
  if jd is null then return jsonb_build_object('ok', false, 'pesan', 'Hanya pembuat PR atau admin yang bisa menghapus.'); end if;
  perform public.kj__audit(g.username, 'guru', 'pr_hapus', '', 'PR: ' || jd);
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_pr_hasil(p_t text, p_id bigint)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; p public.kj_pr;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into p from public.kj_pr where id = p_id;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  if not public.kj__g_kelas_ok(g, p.kelas) then return jsonb_build_object('ok', false, 'pesan', 'Kelas ini di luar kelas yang Anda ampu.'); end if;
  return jsonb_build_object('ok', true,
    'pr', jsonb_build_object('id', p.id, 'judul', p.judul, 'kelas', p.kelas, 'rombel', p.rombel, 'mapel', p.mapel, 'mulai', p.mulai,
      'tenggat', p.tenggat, 'maks_coba', p.maks_coba, 'tampil_kunci', p.tampil_kunci, 'catatan', p.catatan),
    'soal', (select coalesce(jsonb_agg(jsonb_build_object('id', so.id, 'jenis', so.jenis, 'soal', so.soal, 'opsi', so.opsi, 'kunci', so.kunci,
        'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci), 'materi', so.materi, 'bacaan', nullif(so.bacaan, '')) order by array_position(p.soal, so.id)), '[]'::jsonb)
      from bank.soal so where so.id = any(p.soal)),
    'siswa', (select coalesce(jsonb_agg(jsonb_build_object('username', s.username, 'nama', s.nama, 'rombel', s.rombel, 'coba', coalesce(k.coba, 0),
        'nilai', k.nilai, 'nilai_terbaik', k.nilai_terbaik, 'benar', k.benar, 'jumlah', k.jumlah, 'perlu_dinilai', coalesce(k.perlu_dinilai, false),
        'selesai', k.selesai, 'jawaban', k.jawaban, 'hasil', k.hasil, 'nilai_uraian', k.nilai_uraian) order by s.rombel, s.nama), '[]'::jsonb)
      from public.kj_siswa s left join public.kj_pr_kerja k on k.pr_id = p.id and k.username = s.username
      where (s.status = 'aktif' and s.kelas = p.kelas and (p.rombel = '' or s.rombel = p.rombel) and (public.kj__agama_mapel(p.mapel) is null or public.kj__agama_mapel(p.mapel) = s.agama)) or k.pr_id is not null),
    'bacaan', public.kj__bacaan(p.soal));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_pr_nilai(p_t text, p_id bigint, p_username text, p_nilai jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; p public.kj_pr; k public.kj_pr_kerja; nu jsonb; e record; v_perlu boolean; v_total numeric; v_nilai numeric;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into p from public.kj_pr where id = p_id;
  select * into k from public.kj_pr_kerja where pr_id = p_id and username = p_username for update;
  if p.id is null or k.pr_id is null then return jsonb_build_object('ok', false, 'pesan', 'Pekerjaan siswa tidak ditemukan.'); end if;
  if not public.kj__g_kelas_ok(g, p.kelas) then return jsonb_build_object('ok', false, 'pesan', 'Kelas ini di luar kelas yang Anda ampu.'); end if;
  nu := k.nilai_uraian;
  for e in select key, value from jsonb_each(coalesce(p_nilai, '{}'::jsonb)) loop
    if exists (select 1 from bank.soal so where so.id = e.key and so.jenis = 'uraian' and so.id = any(p.soal)) and jsonb_typeof(e.value) = 'number' then
      nu := nu || jsonb_build_object(e.key, greatest(0, least(1, (e.value #>> '{}')::numeric)));
    end if;
  end loop;
  v_perlu := exists (select 1 from bank.soal so where so.id = any(p.soal) and so.jenis = 'uraian' and not (nu ? so.id));
  select coalesce(sum((t.v #>> '{}')::numeric), 0) into v_total from jsonb_each(nu) as t(kk, v);
  v_nilai := case when k.jumlah > 0 then round(100.0 * (k.benar + v_total) / k.jumlah, 1) else 0 end;
  update public.kj_pr_kerja w set nilai_uraian = nu, nilai = v_nilai, nilai_terbaik = greatest(coalesce(w.nilai_terbaik, 0), v_nilai), perlu_dinilai = v_perlu
  where w.pr_id = p_id and w.username = p_username;
  return jsonb_build_object('ok', true, 'nilai', v_nilai, 'perlu_dinilai', v_perlu);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_pr_reset(p_t text, p_id bigint, p_username text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; p public.kj_pr;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into p from public.kj_pr where id = p_id;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  if not public.kj__g_kelas_ok(g, p.kelas) then return jsonb_build_object('ok', false, 'pesan', 'Kelas ini di luar kelas yang Anda ampu.'); end if;
  delete from public.kj_pr_kerja where pr_id = p_id and username = p_username;
  if found then perform public.kj__audit(g.username, 'guru', 'pr_reset', p_username, 'PR: ' || p.judul); end if;
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_pr_simpan(p_t text, p_data jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; ids text[]; kl int; mp text; rb text; v_materi text[]; n int; v_jenis text[]; v_mulai timestamptz; v_tenggat timestamptz; pid bigint;
  v_agama text[]; v_umum int; lama public.kj_pr;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  kl := (p_data->>'kelas')::int;
  if kl is null or kl not between 1 and 6 then return jsonb_build_object('ok', false, 'pesan', 'Pilih kelas.'); end if;
  if not public.kj__g_kelas_ok(g, kl) then return jsonb_build_object('ok', false, 'pesan', 'Kelas ini di luar kelas yang Anda ampu.'); end if;
  if coalesce(p_data->>'id', '') <> '' then
    select * into lama from public.kj_pr where id = (p_data->>'id')::bigint;
    if lama.id is null then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
    if lama.guru <> g.username and g.peran <> 'admin' then return jsonb_build_object('ok', false, 'pesan', 'Hanya pembuat PR atau admin yang bisa mengubahnya.'); end if;
  end if;
  if btrim(coalesce(p_data->>'judul', '')) = '' then return jsonb_build_object('ok', false, 'pesan', 'Isi judul PR.'); end if;
  mp := coalesce(p_data->>'mapel', ''); rb := upper(btrim(coalesce(p_data->>'rombel', '')));
  begin
    v_mulai := coalesce(nullif(p_data->>'mulai', '')::timestamptz, now());
    v_tenggat := (p_data->>'tenggat')::timestamptz;
  exception when others then return jsonb_build_object('ok', false, 'pesan', 'Tanggal tidak valid.'); end;
  if v_tenggat is null or v_tenggat <= v_mulai then return jsonb_build_object('ok', false, 'pesan', 'Tenggat harus sesudah waktu mulai.'); end if;

  if jsonb_typeof(p_data->'soal') = 'array' and jsonb_array_length(p_data->'soal') > 0 then
    select array_agg(x order by o) into ids from (select x, min(o) o from jsonb_array_elements_text(p_data->'soal') with ordinality t(x, o) group by x) z;
  else
    n := greatest(1, least(50, coalesce((p_data->>'jumlah')::int, 10)));
    select coalesce(array_agg(x), '{}') into v_materi from jsonb_array_elements_text(coalesce(p_data->'materi', '[]'::jsonb)) x;
    v_jenis := case when coalesce((p_data->>'uraian')::boolean, false) then array['pg','isian','uraian'] else array['pg','isian'] end;
    select array_agg(z.id) into ids from (select so.id from bank.soal so where so.kelas = kl and (mp = '' or so.mapel = mp)
      and (cardinality(v_materi) = 0 or so.materi = any(v_materi)) and so.jenis = any(v_jenis)
      and (mp <> '' or public.kj__agama_mapel(so.mapel) is null) order by random() limit n) z;
  end if;
  if ids is null or cardinality(ids) = 0 then return jsonb_build_object('ok', false, 'pesan', 'Belum ada soal yang dipilih.'); end if;
  if cardinality(ids) > 60 then return jsonb_build_object('ok', false, 'pesan', 'Paling banyak 60 soal per PR.'); end if;
  if (select count(*) from bank.soal so where so.id = any(ids) and so.kelas = kl) <> cardinality(ids) then
    return jsonb_build_object('ok', false, 'pesan', 'Ada soal yang bukan untuk kelas ' || kl || '.');
  end if;
  select coalesce(array_agg(distinct public.kj__agama_mapel(so.mapel)) filter (where public.kj__agama_mapel(so.mapel) is not null), '{}'),
         count(*) filter (where public.kj__agama_mapel(so.mapel) is null)
    into v_agama, v_umum from bank.soal so where so.id = any(ids);
  if cardinality(v_agama) > 1 or (cardinality(v_agama) = 1 and v_umum > 0) then
    return jsonb_build_object('ok', false, 'pesan', 'Soal Pendidikan Agama tidak bisa dicampur dengan mapel lain atau agama lain dalam satu PR, karena hanya diterima siswa seagama.');
  end if;
  if cardinality(v_agama) = 1 then mp := (select so.mapel from bank.soal so where so.id = ids[1]); end if;

  if coalesce(p_data->>'id', '') <> '' then
    update public.kj_pr p set judul = left(btrim(p_data->>'judul'), 120), catatan = left(coalesce(p_data->>'catatan', ''), 1000), kelas = kl, rombel = rb,
      mapel = mp, soal = ids, mulai = v_mulai, tenggat = v_tenggat,
      maks_coba = greatest(1, least(5, coalesce((p_data->>'maks_coba')::int, 1))),
      tampil_kunci = coalesce(nullif(p_data->>'tampil_kunci', ''), 'selesai'), acak = coalesce((p_data->>'acak')::boolean, true)
    where p.id = lama.id returning p.id into pid;
    if pid is null then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  else
    insert into public.kj_pr (judul, catatan, guru, kelas, rombel, mapel, soal, mulai, tenggat, maks_coba, tampil_kunci, acak)
    values (left(btrim(p_data->>'judul'), 120), left(coalesce(p_data->>'catatan', ''), 1000), g.username, kl, rb, mp, ids, v_mulai, v_tenggat,
      greatest(1, least(5, coalesce((p_data->>'maks_coba')::int, 1))), coalesce(nullif(p_data->>'tampil_kunci', ''), 'selesai'),
      coalesce((p_data->>'acak')::boolean, true))
    returning id into pid;
  end if;
  return jsonb_build_object('ok', true, 'id', pid, 'jumlah', cardinality(ids));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_ringkas(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; hari date := public.kj__hari(); awal timestamptz;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  awal := hari::timestamp at time zone 'Asia/Jakarta';
  return jsonb_build_object('ok', true,
    'kelas', (select coalesce(jsonb_agg(jsonb_build_object('kelas', kelas, 'rombel', rombel, 'siswa', n, 'aktif', aktif, 'misi', misi,
                'benar7', coalesce(bn, 0), 'total7', coalesce(tt, 0), 'detik', detik) order by kelas, rombel), '[]'::jsonb) from (
        select s.kelas, s.rombel, count(*) n, count(*) filter (where s.terakhir >= awal) aktif,
          coalesce(sum((select w.detik from public.kj_waktu w where w.username = s.username and w.tanggal = hari)), 0) detik,
          count(h.username) filter (where h.selesai_pada is not null) misi,
          sum(a.bn) bn, sum(a.tt) tt
        from public.kj_siswa s
        left join public.kj_harian h on h.username = s.username and h.tanggal = hari
        left join lateral (select count(*) filter (where benar) bn, count(*) tt from public.kj_jawab j
                           where j.username = s.username and j.dijawab > now() - interval '7 days') a on true
        where s.status = 'aktif' and public.kj__g_kelas_ok(g, s.kelas) group by s.kelas, s.rombel) z),
    'menunggu', (select count(*) from public.kj_siswa where status = 'menunggu' and public.kj__g_kelas_ok(g, kelas)),
    'tanpa_agama', (select count(*) from public.kj_siswa where status = 'aktif' and agama is null and public.kj__g_kelas_ok(g, kelas)),
    'terkunci', (select count(*) from public.kj_percobaan c join public.kj_siswa s on 's:' || s.username = c.kunci
                 where c.kunci_sampai > now() and public.kj__g_kelas_ok(g, s.kelas)),
    'laporan', (select count(*) from public.kj_laporan where not selesai),
    'pr_aktif', (select count(*) from public.kj_pr where tenggat > now() and public.kj__g_kelas_ok(g, kelas)),
    'perlu_dinilai', (select count(*) from public.kj_pr_kerja k join public.kj_pr p on p.id = k.pr_id where k.perlu_dinilai and public.kj__g_kelas_ok(g, p.kelas)),
    'soal', (select jsonb_object_agg(kelas, n) from (select kelas, count(*) n from bank.soal where jenis in ('pg','isian') group by kelas) z),
    'materi', (select count(*) from public.kj_materi where btrim(isi) <> ''),
    'topik', (select count(*) from (select distinct kelas, mapel, materi from bank.soal) z),
    'aktivitas', (select jsonb_agg(jsonb_build_object('tgl', d::date, 'jawab', coalesce(x.n, 0), 'siswa', coalesce(x.u, 0)) order by d)
       from generate_series(hari - 6, hari, interval '1 day') d left join (
         select (dijawab at time zone 'Asia/Jakarta')::date tg, count(*) n, count(distinct username) u from public.kj_jawab
         where dijawab > now() - interval '8 days' group by 1) x on x.tg = d::date));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_saya(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; sebelum public.kj_audit;
begin
  g := public.kj__guru_sesi(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if g.wajib_ganti then
    return jsonb_build_object('ok', true, 'wajib_ganti', true, 'guru', jsonb_build_object('username', g.username, 'nama', g.nama, 'peran', g.peran));
  end if;
  perform public.kj__bersih();
  select * into sebelum from public.kj_audit where pelaku = g.username and peran = 'guru' and aksi = 'masuk' order by waktu desc offset 1 limit 1;
  return jsonb_build_object('ok', true, 'wajib_ganti', false,
    'guru', jsonb_build_object('username', g.username, 'nama', g.nama, 'peran', g.peran,
      'kelas', case when g.peran = 'admin' or g.kelas is null or cardinality(g.kelas) = 0 then null else to_jsonb(g.kelas) end),
    'atur', public.kj__atur_semua(),
    'mapel', (select coalesce(jsonb_agg(m order by m), '[]'::jsonb) from (select distinct mapel m from bank.soal) z),
    'rombel', (select coalesce(jsonb_agg(jsonb_build_object('kelas', kelas, 'rombel', rombel) order by kelas, rombel), '[]'::jsonb)
               from (select distinct kelas, rombel from public.kj_siswa where status <> 'lulus' and public.kj__g_kelas_ok(g, kelas)) z),
    'masuk_sebelum', case when sebelum.id is null then null else jsonb_build_object('waktu', sebelum.waktu, 'perangkat', sebelum.perangkat) end,
    'gagal_sejak', (select count(*) from public.kj_audit where pelaku = g.username and aksi in ('gagal_masuk', 'akun_dikunci', 'konfirmasi_gagal')
                    and waktu > coalesce(sebelum.waktu, now() - interval '30 days')));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_siswa(p_t text, p_kelas integer DEFAULT NULL::integer, p_status text DEFAULT NULL::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; hari date := public.kj__hari();
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'siswa', (select coalesce(jsonb_agg(jsonb_build_object('username', s.username, 'nama', s.nama,
      'kelas', s.kelas, 'rombel', s.rombel, 'status', s.status, 'koin', s.koin, 'xp', s.xp, 'runtun', public.kj__runtun_kini(s),
      'terakhir', s.terakhir, 'dibuat', s.dibuat, 'misi', s.misi_selesai, 'pr', s.pr_selesai, 'benar_total', s.benar_total,
      'benar30', a.bn, 'total30', a.tt,
      'misi7', (select count(*) from public.kj_harian h where h.username = s.username and h.tanggal > hari - 7 and h.selesai_pada is not null),
      'emas', (select count(*) from public.kj_kuasai k where k.username = s.username and k.kelas = s.kelas and public.kj__medali(k.skor, k.total) = 'emas'),
      'avatar', s.avatar, 'agama', s.agama,
      'detik_hari', coalesce((select w.detik from public.kj_waktu w where w.username = s.username and w.tanggal = hari), 0),
      'detik7', coalesce((select sum(w.detik) from public.kj_waktu w where w.username = s.username and w.tanggal > hari - 7), 0),
      'terkunci', public.kj__terkunci('s:' || s.username))
    order by s.kelas, s.rombel, s.nama), '[]'::jsonb)
    from public.kj_siswa s
    left join lateral (select count(*) filter (where benar) bn, count(*) tt from public.kj_jawab j
                       where j.username = s.username and j.dijawab > now() - interval '30 days') a on true
    where (p_kelas is null or s.kelas = p_kelas) and (p_status is null or s.status = p_status) and public.kj__g_kelas_ok(g, s.kelas)));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_siswa_detail(p_t text, p_username text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; s public.kj_siswa;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into s from public.kj_siswa where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Siswa tidak ditemukan.'); end if;
  if not public.kj__g_kelas_ok(g, s.kelas) then return jsonb_build_object('ok', false, 'pesan', 'Siswa ini di luar kelas yang Anda ampu.'); end if;
  return jsonb_build_object('ok', true, 'siswa', jsonb_build_object('username', s.username, 'nama', s.nama, 'kelas', s.kelas, 'rombel', s.rombel,
      'status', s.status, 'koin', s.koin, 'xp', s.xp, 'runtun', public.kj__runtun_kini(s), 'runtun_maks', s.runtun_maks,
      'terakhir', s.terakhir, 'dibuat', s.dibuat, 'avatar', s.avatar, 'agama', s.agama,
      'terkunci', public.kj__terkunci('s:' || s.username),
      'sesi', (select count(*) from public.kj_sesi x where x.pemilik = s.username and x.peran = 'siswa' and x.kedaluwarsa > now()
               and x.terakhir > now() - interval '45 minutes'))) || public.kj__rapor_json(s);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_siswa_hapus(p_t text, p_username text, p_sandi text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; s public.kj_siswa; galat text;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  galat := public.kj__g_konfirmasi(g, p_sandi);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat, 'sandi', true); end if;
  select * into s from public.kj_siswa where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Siswa tidak ditemukan.'); end if;
  if not public.kj__g_kelas_ok(g, s.kelas) then return jsonb_build_object('ok', false, 'pesan', 'Siswa ini di luar kelas yang Anda ampu.'); end if;
  delete from public.kj_sesi where pemilik = p_username and peran = 'siswa';
  delete from public.kj_percobaan where kunci = 's:' || p_username;
  delete from public.kj_siswa where username = p_username;
  perform public.kj__audit(g.username, 'guru', 'siswa_hapus', p_username, s.nama || ' (kelas ' || s.kelas || s.rombel || ')');
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_siswa_tambah(p_t text, p_daftar jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; r jsonb; u text; pin text; nm text; kl int; rb text; ag text; galat text; dibuat int := 0; gagal jsonb := '[]'::jsonb;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  if jsonb_typeof(p_daftar) <> 'array' or jsonb_array_length(p_daftar) > 60 then
    return jsonb_build_object('ok', false, 'pesan', 'Kirim paling banyak 60 siswa sekali kirim.');
  end if;
  for r in select * from jsonb_array_elements(p_daftar) loop
    u := lower(btrim(coalesce(r->>'username', ''))); pin := btrim(coalesce(r->>'pin', '')); nm := btrim(coalesce(r->>'nama', ''));
    rb := upper(left(btrim(coalesce(r->>'rombel', '')), 10)); ag := public.kj__agama_norm(r->>'agama');
    begin kl := (r->>'kelas')::int; exception when others then kl := null; end;
    galat := public.kj__pin_cek(pin);
    if u !~ '^[a-z0-9_.]{3,20}$' then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'username tidak valid');
    elsif galat is not null then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', galat);
    elsif nm = '' or char_length(nm) > 60 then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'nama kosong/terlalu panjang');
    elsif kl is null or kl not between 1 and 6 then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'kelas harus 1–6');
    elsif not public.kj__g_kelas_ok(g, kl) then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'kelas di luar kelas yang Anda ampu');
    elsif coalesce(btrim(r->>'agama'), '') <> '' and ag is null then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'agama tidak dikenal');
    elsif exists (select 1 from public.kj_siswa where username = u) then gagal := gagal || jsonb_build_object('username', u, 'nama', nm, 'alasan', 'username sudah dipakai');
    else
      insert into public.kj_siswa (username, pin_hash, nama, kelas, rombel, status, agama)
      values (u, extensions.crypt(pin, extensions.gen_salt('bf', 10)), nm, kl, rb, 'aktif', ag);
      dibuat := dibuat + 1;
    end if;
  end loop;
  if dibuat > 0 then perform public.kj__audit(g.username, 'guru', 'siswa_tambah', dibuat || ' siswa', ''); end if;
  return jsonb_build_object('ok', true, 'dibuat', dibuat, 'gagal', gagal);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_siswa_ubah(p_t text, p_username text, p_data jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; s public.kj_siswa; kl int; ag text; galat text; ket text[] := '{}';
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select * into s from public.kj_siswa where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Siswa tidak ditemukan.'); end if;
  if not public.kj__g_kelas_ok(g, s.kelas) then return jsonb_build_object('ok', false, 'pesan', 'Siswa ini di luar kelas yang Anda ampu.'); end if;
  if p_data ? 'kelas' then
    kl := (p_data->>'kelas')::int;
    if kl is null or kl not between 1 and 6 then return jsonb_build_object('ok', false, 'pesan', 'Kelas harus 1–6.'); end if;
    if not public.kj__g_kelas_ok(g, kl) then return jsonb_build_object('ok', false, 'pesan', 'Kelas tujuan di luar kelas yang Anda ampu.'); end if;
  end if;
  if p_data ? 'agama' then
    ag := public.kj__agama_norm(p_data->>'agama');
    if coalesce(btrim(p_data->>'agama'), '') <> '' and ag is null then return jsonb_build_object('ok', false, 'pesan', 'Agama tidak dikenal.'); end if;
  end if;
  if p_data ? 'status' and (p_data->>'status') not in ('aktif', 'menunggu', 'lulus') then return jsonb_build_object('ok', false, 'pesan', 'Status tidak dikenal.'); end if;
  if p_data ? 'nama' and (btrim(coalesce(p_data->>'nama', '')) = '' or char_length(p_data->>'nama') > 60) then return jsonb_build_object('ok', false, 'pesan', 'Nama tidak valid.'); end if;
  if p_data ? 'pin' and coalesce(p_data->>'pin', '') <> '' then
    galat := public.kj__pin_cek(p_data->>'pin');
    if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat); end if;
    update public.kj_siswa set pin_hash = extensions.crypt(p_data->>'pin', extensions.gen_salt('bf', 10)) where username = s.username;
    delete from public.kj_sesi where pemilik = s.username and peran = 'siswa';
    perform public.kj__berhasil('s:' || s.username);
    ket := ket || 'PIN direset'::text;
  end if;
  update public.kj_siswa set
    nama = coalesce(nullif(btrim(p_data->>'nama'), ''), nama),
    kelas = coalesce(kl, kelas),
    rombel = case when p_data ? 'rombel' then upper(left(btrim(coalesce(p_data->>'rombel', '')), 10)) else rombel end,
    status = coalesce(p_data->>'status', status),
    agama = case when p_data ? 'agama' then ag else agama end
  where username = s.username;
  if p_data ? 'status' and (p_data->>'status') <> 'aktif' then delete from public.kj_sesi where pemilik = s.username and peran = 'siswa'; end if;
  if p_data ? 'status' and (p_data->>'status') is distinct from s.status then ket := ket || ('status ' || (p_data->>'status')); end if;
  if kl is not null and kl <> s.kelas then ket := ket || ('kelas ' || s.kelas || '→' || kl); end if;
  if p_data ? 'agama' and ag is distinct from s.agama then ket := ket || 'agama diubah'::text; end if;
  if cardinality(ket) > 0 then perform public.kj__audit(g.username, 'guru', 'siswa_ubah', s.username, array_to_string(ket, ', ')); end if;
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_soal(p_t text, p_kelas integer, p_mapel text, p_materi text DEFAULT NULL::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; ids text[];
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  select array_agg(id) into ids from bank.soal where kelas = p_kelas and mapel = p_mapel and (p_materi is null or materi = p_materi) and jenis in ('pg','isian','uraian');
  return jsonb_build_object('ok', true,
    'soal', (select coalesce(jsonb_agg(jsonb_build_object('id', so.id, 'jenis', so.jenis, 'soal', so.soal, 'opsi', so.opsi, 'kunci', so.kunci,
        'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci), 'materi', so.materi, 'bacaan', nullif(so.bacaan, ''), 'gambar', nullif(so.gambar, ''),
        'n', public.kj__n_isian(so.jenis, so.kunci)) order by so.materi, so.jenis, so.dibuat), '[]'::jsonb) from bank.soal so where so.id = any(coalesce(ids, '{}'))),
    'bacaan', public.kj__bacaan(coalesce(ids, '{}')));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_g_topik(p_t text, p_kelas integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru;
begin
  g := public.kj__guru(p_t);
  if g.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'topik', (select coalesce(jsonb_agg(jsonb_build_object('mapel', t.mapel, 'materi', t.materi,
      'pg', t.pg, 'isian', t.isian, 'uraian', t.uraian,
      'ada_materi', exists (select 1 from public.kj_materi m where m.kelas = p_kelas and m.mapel = t.mapel and m.materi = t.materi and btrim(m.isi) <> ''),
      'rata', (select round(avg(k.skor)) from public.kj_kuasai k join public.kj_siswa s on s.username = k.username and s.status = 'aktif' and s.kelas = p_kelas
               where k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi),
      'berlatih', (select count(*) from public.kj_kuasai k join public.kj_siswa s on s.username = k.username and s.status = 'aktif' and s.kelas = p_kelas
               where k.kelas = p_kelas and k.mapel = t.mapel and k.materi = t.materi))
    order by t.mapel, t.materi), '[]'::jsonb)
    from (select mapel, materi, count(*) filter (where jenis = 'pg') pg, count(*) filter (where jenis = 'isian') isian,
            count(*) filter (where jenis = 'uraian') uraian from bank.soal where kelas = p_kelas group by mapel, materi) t));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_gambar(p_t text, p_id text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare d text; s public.kj_siswa; g public.kj_guru;
begin
  s := public.kj__siswa(p_t); g := public.kj__guru(p_t);
  if s.username is null and g.username is null then return public.kj__sesi_habis(); end if;
  select data into d from bank.gambar where id = p_id;
  return jsonb_build_object('ok', d is not null, 'data', d);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_ganti_pin(p_t text, p_lama text, p_baru text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; sisa int; galat text;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if s.pin_hash <> extensions.crypt(coalesce(p_lama, ''), s.pin_hash) then
    sisa := public.kj__gagal('s:' || s.username, 5, interval '30 minutes', array[interval '5 minutes', interval '15 minutes', interval '60 minutes']);
    if sisa = 0 then
      delete from public.kj_sesi where pemilik = s.username and peran = 'siswa';
      perform public.kj__audit(s.username, 'siswa', 'akun_dikunci', s.username, 'PIN lama salah berulang saat ganti PIN');
      return public.kj__sesi_habis();
    end if;
    return jsonb_build_object('ok', false, 'pesan', 'PIN lama salah. Sisa ' || sisa || ' kali percobaan.');
  end if;
  galat := public.kj__pin_cek(p_baru);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat); end if;
  if p_baru = p_lama then return jsonb_build_object('ok', false, 'pesan', 'PIN baru harus berbeda dari PIN lama.'); end if;
  update public.kj_siswa set pin_hash = extensions.crypt(p_baru, extensions.gen_salt('bf', 10)) where username = s.username;
  delete from public.kj_sesi where pemilik = s.username and peran = 'siswa' and token_hash <> public.kj__hash(p_t);
  perform public.kj__berhasil('s:' || s.username);
  perform public.kj__audit(s.username, 'siswa', 'ganti_pin', s.username, 'Sesi di perangkat lain ditutup');
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_guru_masuk(p_username text, p_sandi text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare g public.kj_guru; tok text; k text; ip text := public.kj__ip(); m int; sisa int; cocok boolean; lemah boolean;
begin
  p_username := lower(btrim(coalesce(p_username, '')));
  if p_username !~ '^[a-z0-9_.]{3,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Username atau kata sandi salah.'); end if;
  k := 'g:' || p_username;
  m := public.kj__terkunci(k);
  if m > 0 then return jsonb_build_object('ok', false, 'pesan', 'Akun dikunci sementara karena terlalu banyak percobaan. Coba lagi ' || m || ' menit lagi.'); end if;
  if ip <> '' and public.kj__terkunci('ip:' || ip) > 0 then
    return jsonb_build_object('ok', false, 'pesan', 'Terlalu banyak percobaan masuk dari jaringan ini. Coba lagi ' || public.kj__terkunci('ip:' || ip) || ' menit lagi.');
  end if;
  select * into g from public.kj_guru where username = p_username;
  if found then cocok := g.sandi_hash = extensions.crypt(coalesce(p_sandi, ''), g.sandi_hash);
  else perform extensions.crypt(coalesce(p_sandi, ''), extensions.gen_salt('bf', 10)); cocok := false; end if;
  if not cocok then
    sisa := public.kj__gagal(k, 5, interval '30 minutes', array[interval '15 minutes', interval '60 minutes', interval '240 minutes']);
    if ip <> '' then perform public.kj__gagal('ip:' || ip, 150, interval '15 minutes', array[interval '15 minutes']); end if;
    if g.username is not null then
      perform public.kj__audit(p_username, 'guru', case when sisa = 0 then 'akun_dikunci' else 'gagal_masuk' end, p_username, 'Kata sandi salah');
    end if;
    if sisa = 0 then return jsonb_build_object('ok', false, 'pesan', 'Terlalu banyak percobaan. Akun dikunci ' || public.kj__terkunci(k) || ' menit.'); end if;
    return jsonb_build_object('ok', false, 'pesan', 'Username atau kata sandi salah. Sisa ' || sisa || ' kali percobaan.');
  end if;
  perform public.kj__berhasil(k);
  lemah := public.kj__sandi_cek(p_sandi, g.username) is not null;
  update public.kj_guru set salah = 0, terkunci_sampai = null, terakhir = now(), wajib_ganti = wajib_ganti or lemah,
    sandi_hash = case when sandi_hash like '$2a$08$%' then extensions.crypt(p_sandi, extensions.gen_salt('bf', 10)) else sandi_hash end
  where username = g.username;
  tok := public.kj__sesi_baru('guru', g.username);
  perform public.kj__audit(g.username, 'guru', 'masuk', g.username, case when lemah then 'Kata sandi belum memenuhi aturan baru; wajib diganti' else '' end);
  return jsonb_build_object('ok', true, 'token', tok, 'wajib_ganti', g.wajib_ganti or lemah, 'sandi_lemah', lemah);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_guru_siapkan(p_username text, p_nama text, p_sandi text, p_kode text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare tok text; galat text; sisa int; kode jsonb := public.kj__atur('_kode_siapkan');
begin
  if exists (select 1 from public.kj_guru) then return jsonb_build_object('ok', false, 'pesan', 'Akun admin sudah dibuat. Silakan masuk.'); end if;
  if kode is null then return jsonb_build_object('ok', false, 'pesan', 'Kode penyiapan belum dibuat oleh pengelola sistem.'); end if;
  if public.kj__terkunci('siapkan') > 0 then
    return jsonb_build_object('ok', false, 'pesan', 'Terlalu banyak kode salah. Coba lagi ' || public.kj__terkunci('siapkan') || ' menit lagi.');
  end if;
  if public.kj__hash(upper(regexp_replace(coalesce(p_kode, ''), '[^A-Za-z0-9]', '', 'g'))) <> (kode #>> '{}') then
    sisa := public.kj__gagal('siapkan', 5, interval '1 hour', array[interval '60 minutes', interval '240 minutes']);
    perform public.kj__audit(lower(coalesce(p_username, '')), 'guru', 'siapkan_gagal', '', 'Kode penyiapan salah');
    return jsonb_build_object('ok', false, 'pesan', 'Kode penyiapan salah.' || case when sisa > 0 then ' Sisa ' || sisa || ' kali percobaan.' else ' Penyiapan dikunci sementara.' end);
  end if;
  p_username := lower(btrim(coalesce(p_username, '')));
  if p_username !~ '^[a-z0-9_.]{3,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Username 3–20 huruf kecil/angka, tanpa spasi.'); end if;
  galat := public.kj__sandi_cek(p_sandi, p_username);
  if galat is not null then return jsonb_build_object('ok', false, 'pesan', galat); end if;
  if coalesce(btrim(p_nama), '') = '' then return jsonb_build_object('ok', false, 'pesan', 'Isi nama guru.'); end if;
  insert into public.kj_guru (username, nama, sandi_hash, peran, terakhir)
  values (p_username, left(btrim(p_nama), 60), extensions.crypt(p_sandi, extensions.gen_salt('bf', 10)), 'admin', now());
  delete from public.kj_pengaturan where kunci = '_kode_siapkan';
  perform public.kj__berhasil('siapkan');
  tok := public.kj__sesi_baru('guru', p_username);
  perform public.kj__audit(p_username, 'guru', 'admin_pertama', p_username, 'Akun admin pertama dibuat');
  return jsonb_build_object('ok', true, 'token', tok);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_info()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select jsonb_build_object('ok', true, 'sekolah', public.kj__atur('sekolah'),
    'pendaftaran', coalesce((public.kj__atur('pendaftaran'))::boolean, false),
    'pin_panjang', coalesce((public.kj__atur('pin_panjang'))::int, 4),
    'guru_ada', exists (select 1 from public.kj_guru));
$function$;

CREATE OR REPLACE FUNCTION public.kj_jawab(p_t text, p_soal text, p_jawab text, p_sumber text, p_coba integer DEFAULT 1)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare
  s public.kj_siswa; so bank.soal; hari date := public.kj__hari(); h public.kj_harian; st jsonb; st2 jsonb;
  c int; b boolean; kn int := 0; xn int := 0; tampil boolean; selesai boolean := false; bonus jsonb; sudah boolean;
  smp boolean; lewat int; pakai int := 0; baru int; bk int; bx int;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if p_sumber not in ('misi', 'latihan', 'ulang') then return jsonb_build_object('ok', false, 'pesan', 'Sumber tidak dikenal.'); end if;
  if (select count(*) from public.kj_jawab where username = s.username and dijawab > now() - interval '1 minute') >= 30 then
    return jsonb_build_object('ok', false, 'pesan', 'Pelan-pelan, ya. Baca soalnya dulu baik-baik, lalu jawab lagi sebentar lagi.');
  end if;
  select * into so from bank.soal where id = p_soal;
  if not found or so.kelas <> s.kelas or so.jenis not in ('pg', 'isian') or (p_sumber <> 'misi' and not public.kj__mapel_boleh(so.mapel, s.agama)) then
    return jsonb_build_object('ok', false, 'pesan', 'Soal ini tidak tersedia untuk kelasmu.');
  end if;
  b := coalesce(public.kj__cek(so.jenis, so.kunci, left(coalesce(p_jawab, ''), 500)), false);

  if p_sumber = 'misi' then
    if not public.kj__misi_buka() then return jsonb_build_object('ok', false, 'pesan', 'Misi harian sedang tutup.'); end if;
    select * into h from public.kj_harian where username = s.username and tanggal = hari for update;
    if not found or not (p_soal = any(h.soal)) then return jsonb_build_object('ok', false, 'pesan', 'Soal ini bukan bagian misi hari ini.'); end if;
    st := coalesce(h.status -> p_soal, '{}'::jsonb);
    if coalesce((st->>'b')::boolean, false) or coalesce((st->>'c')::int, 0) >= 2 then
      return jsonb_build_object('ok', false, 'pesan', 'Soal ini sudah selesai.', 'status', st);
    end if;
    c := coalesce((st->>'c')::int, 0) + 1;
    if b then kn := case when c = 1 then 5 else 2 end; xn := case when c = 1 then 10 else 5 end; else xn := 1; end if;
    tampil := b or c >= 2;
    st := jsonb_build_object('c', c, 'b', b, 'j', left(coalesce(p_jawab, ''), 200))
      || case when tampil then jsonb_build_object('kunci', so.kunci, 'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci)) else '{}'::jsonb end;
    update public.kj_harian set status = status || jsonb_build_object(p_soal, st) where username = s.username and tanggal = hari
      returning status into st2;
  else
    c := greatest(1, least(2, coalesce(p_coba, 1)));
    sudah := exists (select 1 from public.kj_jawab j where j.username = s.username and j.soal_id = p_soal and j.benar
                     and j.dijawab >= (hari::timestamp at time zone 'Asia/Jakarta'));
    if b and not sudah then
      if p_sumber = 'ulang' then kn := case when c = 1 then 2 else 1 end; xn := case when c = 1 then 6 else 3 end;
      else kn := case when c = 1 then 1 else 0 end; xn := case when c = 1 then 4 else 2 end; end if;
    end if;
    tampil := b or c >= 2;
  end if;

  insert into public.kj_jawab (username, soal_id, sumber, benar, percobaan, koin, xp) values (s.username, p_soal, p_sumber, b, c, kn, xn);
  if c = 1 then perform public.kj__kuasai(s.username, so.kelas, so.mapel, so.materi, b); end if;
  update public.kj_siswa set koin = koin + kn, xp = xp + xn, benar_total = benar_total + case when b then 1 else 0 end, terakhir = now()
  where username = s.username;

  if p_sumber = 'misi' and h.selesai_pada is null then
    if not exists (select 1 from unnest(h.soal) x where exists (select 1 from bank.soal where id = x)
                   and not (coalesce(((st2 -> x) ->> 'b')::boolean, false) or coalesce(((st2 -> x) ->> 'c')::int, 0) >= 2)) then
      selesai := true;
      smp := not exists (select 1 from unnest(h.soal) x where exists (select 1 from bank.soal where id = x)
                         and not (coalesce(((st2 -> x) ->> 'b')::boolean, false) and coalesce(((st2 -> x) ->> 'c')::int, 0) = 1));
      select * into s from public.kj_siswa where username = s.username;
      if s.runtun_tgl is null then baru := 1;
      elsif s.runtun_tgl >= hari then baru := s.runtun;
      elsif s.runtun_tgl = hari - 1 then baru := s.runtun + 1;
      else
        lewat := public.kj__terlewat(s.runtun_tgl, hari);
        if lewat = 0 then baru := s.runtun + 1;
        elsif lewat <= s.pembeku then baru := s.runtun + 1; pakai := lewat;
        else baru := 1; end if;
      end if;
      bk := 20 + case when smp then 10 else 0 end; bx := 30;
      update public.kj_harian set selesai_pada = now(), sempurna = smp where username = s.username and tanggal = hari;
      update public.kj_siswa set runtun = baru, runtun_maks = greatest(runtun_maks, baru), runtun_tgl = hari, pembeku = pembeku - pakai,
        koin = koin + bk, xp = xp + bx, misi_selesai = misi_selesai + 1, misi_sempurna = misi_sempurna + case when smp then 1 else 0 end
      where username = s.username;
      insert into public.kj_log (username, jenis, koin, xp, ket)
      values (s.username, 'misi', bk, bx, 'Misi harian selesai' || case when smp then ' — sempurna!' else '' end);
      bonus := jsonb_build_object('koin', bk, 'xp', bx, 'sempurna', smp, 'runtun', baru, 'pembeku_dipakai', pakai);
    end if;
  end if;

  return jsonb_build_object('ok', true, 'benar', b, 'coba', c, 'boleh_ulang', not tampil,
    'kunci', case when tampil then so.kunci end,
    'kunci_teks', case when tampil then public.kj__kunci_teks(so.jenis, so.opsi, so.kunci) end,
    'koin', kn, 'xp', xn, 'misi_selesai', selesai, 'bonus', bonus, 'mapel', so.mapel, 'materi', so.materi);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_jeda(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; total int;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  total := public.kj__tambah_waktu(s.username);
  update public.kj_siswa set detak = null where username = s.username;
  return jsonb_build_object('ok', true, 'detik', total);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_keluar(p_t text, p_semua boolean DEFAULT false)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare x public.kj_sesi;
begin
  select * into x from public.kj_sesi where token_hash = public.kj__hash(p_t) and peran = 'siswa';
  if not found then return jsonb_build_object('ok', true); end if;
  perform public.kj__tambah_waktu(x.pemilik);
  update public.kj_siswa set detak = null where username = x.pemilik;
  if coalesce(p_semua, false) then
    delete from public.kj_sesi where pemilik = x.pemilik and peran = 'siswa';
    perform public.kj__audit(x.pemilik, 'siswa', 'keluar_semua', x.pemilik, 'Keluar dari semua perangkat');
  else
    delete from public.kj_sesi where token_hash = x.token_hash;
  end if;
  return jsonb_build_object('ok', true);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_lapor(p_t text, p_soal text, p_alasan text, p_jawaban text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not exists (select 1 from bank.soal where id = p_soal) then return jsonb_build_object('ok', false, 'pesan', 'Soal tidak ditemukan.'); end if;
  if (select count(*) from public.kj_laporan where username = s.username and not selesai) >= 20 then
    return jsonb_build_object('ok', false, 'pesan', 'Laporanmu sudah banyak. Tunggu guru memeriksanya dulu, ya.');
  end if;
  if exists (select 1 from public.kj_laporan where username = s.username and soal_id = p_soal and not selesai) then
    return jsonb_build_object('ok', true, 'pesan', 'Soal ini sudah kamu laporkan. Terima kasih!');
  end if;
  insert into public.kj_laporan (soal_id, username, alasan, jawaban) values (p_soal, s.username, left(coalesce(p_alasan, ''), 300), left(coalesce(p_jawaban, ''), 300));
  return jsonb_build_object('ok', true, 'pesan', 'Terima kasih! Gurumu akan memeriksa soal ini.');
end $function$;

CREATE OR REPLACE FUNCTION public.kj_latihan(p_t text, p_mapel text, p_materi text, p_jumlah integer DEFAULT 10)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; ids text[];
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not public.kj__mapel_boleh(p_mapel, s.agama) then return jsonb_build_object('ok', false, 'pesan', 'Topik ini tidak tersedia untukmu.'); end if;
  select array_agg(id) into ids from (
    select so.id from bank.soal so where so.kelas = s.kelas and so.mapel = p_mapel and so.materi = p_materi and so.jenis in ('pg','isian')
    order by exists (select 1 from public.kj_jawab j where j.username = s.username and j.soal_id = so.id and j.benar and j.dijawab > now() - interval '7 days'), random()
    limit greatest(5, least(20, coalesce(p_jumlah, 10)))) z;
  if ids is null then return jsonb_build_object('ok', false, 'pesan', 'Belum ada soal latihan untuk topik ini.'); end if;
  return jsonb_build_object('ok', true, 'soal', (select jsonb_agg(public.kj__soal_json(so) order by random()) from bank.soal so where so.id = any(ids)),
    'bacaan', public.kj__bacaan(ids));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_masuk(p_username text, p_pin text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; tok text; k text; ip text := public.kj__ip(); m int; sisa int; cocok boolean;
begin
  p_username := lower(btrim(coalesce(p_username, '')));
  if p_username !~ '^[a-z0-9_.]{3,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Username atau PIN salah.'); end if;
  k := 's:' || p_username;
  m := public.kj__terkunci(k);
  if m > 0 then
    return jsonb_build_object('ok', false, 'kunci', true, 'pesan', 'Akun ini dikunci sementara karena PIN salah berkali-kali. Coba lagi ' || m || ' menit lagi, atau minta gurumu membukanya.');
  end if;
  if ip <> '' and public.kj__terkunci('ip:' || ip) > 0 then
    return jsonb_build_object('ok', false, 'kunci', true, 'pesan', 'Terlalu banyak percobaan masuk dari jaringan ini. Coba lagi ' || public.kj__terkunci('ip:' || ip) || ' menit lagi.');
  end if;
  select * into s from public.kj_siswa where username = p_username;
  if found then cocok := s.pin_hash = extensions.crypt(coalesce(p_pin, ''), s.pin_hash);
  else perform extensions.crypt(coalesce(p_pin, ''), extensions.gen_salt('bf', 10)); cocok := false; end if;
  if not cocok then
    sisa := public.kj__gagal(k, 5, interval '30 minutes', array[interval '5 minutes', interval '15 minutes', interval '60 minutes']);
    if ip <> '' then perform public.kj__gagal('ip:' || ip, 150, interval '15 minutes', array[interval '15 minutes']); end if;
    if sisa = 0 then
      if s.username is not null then perform public.kj__audit(p_username, 'siswa', 'akun_dikunci', p_username, 'PIN salah berulang'); end if;
      return jsonb_build_object('ok', false, 'kunci', true, 'pesan', 'PIN salah terlalu sering. Akun dikunci ' || public.kj__terkunci(k) || ' menit. Minta gurumu membukanya bila perlu.');
    end if;
    return jsonb_build_object('ok', false, 'pesan', 'Username atau PIN salah. Sisa ' || sisa || ' kali percobaan.');
  end if;
  if s.status = 'menunggu' then return jsonb_build_object('ok', false, 'pesan', 'Akunmu belum disetujui guru. Coba lagi nanti, ya.'); end if;
  if s.status = 'lulus' then return jsonb_build_object('ok', false, 'pesan', 'Akun ini sudah lulus. Selamat!'); end if;
  perform public.kj__berhasil(k);
  update public.kj_siswa set terakhir = now(), detak = now(),
    pin_hash = case when pin_hash like '$2a$08$%' then extensions.crypt(p_pin, extensions.gen_salt('bf', 10)) else pin_hash end
  where username = s.username;
  tok := public.kj__sesi_baru('siswa', s.username);
  perform public.kj__audit(s.username, 'siswa', 'masuk', s.username, '');
  return jsonb_build_object('ok', true, 'token', tok, 'nama', s.nama, 'pin_lemah', public.kj__pin_cek(p_pin) is not null);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_materi_buka(p_t text, p_mapel text, p_materi text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; m public.kj_materi; k public.kj_kuasai;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not public.kj__mapel_boleh(p_mapel, s.agama) or not exists (select 1 from bank.soal where kelas = s.kelas and mapel = p_mapel and materi = p_materi) then
    return jsonb_build_object('ok', false, 'pesan', 'Materi ini bukan untuk kelasmu.');
  end if;
  select * into m from public.kj_materi where kelas = s.kelas and mapel = p_mapel and materi = p_materi;
  select * into k from public.kj_kuasai where username = s.username and kelas = s.kelas and mapel = p_mapel and materi = p_materi;
  return jsonb_build_object('ok', true, 'mapel', p_mapel, 'materi', p_materi, 'kelas', s.kelas,
    'isi', coalesce(m.isi, ''), 'video', coalesce(m.video, ''),
    'skor', round(coalesce(k.skor, 0)), 'total', coalesce(k.total, 0), 'medali', public.kj__medali(k.skor, k.total),
    'n', (select count(*) from bank.soal where kelas = s.kelas and mapel = p_mapel and materi = p_materi and jenis in ('pg','isian')),
    'contoh', (select coalesce(jsonb_agg(public.kj__soal_json(so) || jsonb_build_object('kunci', so.kunci, 'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci))), '[]'::jsonb)
               from (select * from bank.soal where kelas = s.kelas and mapel = p_mapel and materi = p_materi and jenis in ('pg','isian')
                     and coalesce(bacaan, '') = '' order by md5(id) limit 3) so));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_misi(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; hari date := public.kj__hari(); h public.kj_harian; arr text[];
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not public.kj__misi_buka() then
    return jsonb_build_object('ok', true, 'tutup', true, 'buka', public.kj__atur('misi_buka'), 'jam_tutup', public.kj__atur('misi_tutup'));
  end if;
  select * into h from public.kj_harian where username = s.username and tanggal = hari;
  if not found then
    arr := public.kj__misi_buat(s.username, s.kelas);
    if arr is null or cardinality(arr) = 0 then return jsonb_build_object('ok', false, 'pesan', 'Belum ada soal untuk kelasmu. Beri tahu gurumu, ya.'); end if;
    insert into public.kj_harian (username, tanggal, soal) values (s.username, hari, arr) on conflict do nothing;
    select * into h from public.kj_harian where username = s.username and tanggal = hari;
  end if;
  return jsonb_build_object('ok', true, 'tutup', false, 'tanggal', hari, 'selesai', h.selesai_pada is not null, 'sempurna', h.sempurna,
    'status', h.status,
    'soal', (select coalesce(jsonb_agg(public.kj__soal_json(so) order by array_position(h.soal, so.id)), '[]'::jsonb) from bank.soal so where so.id = any(h.soal)));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_peringkat(p_t text, p_lingkup text DEFAULT 'rombel'::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; mulai timestamptz;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if not coalesce((public.kj__atur('peringkat'))::boolean, true) then return jsonb_build_object('ok', false, 'pesan', 'Papan peringkat sedang dimatikan guru.'); end if;
  mulai := date_trunc('week', now() at time zone 'Asia/Jakarta') at time zone 'Asia/Jakarta';
  return (with peserta as (
      select username, nama, avatar from public.kj_siswa where status = 'aktif' and kelas = s.kelas and (p_lingkup = 'kelas' or rombel = s.rombel)),
    skor as (select p.username, p.nama, p.avatar,
      coalesce((select sum(xp) from public.kj_jawab j where j.username = p.username and j.dijawab >= mulai), 0)
      + coalesce((select sum(xp) from public.kj_log l where l.username = p.username and l.waktu >= mulai), 0) as xp from peserta p),
    urut as (select *, rank() over (order by xp desc) nomor from skor)
    select jsonb_build_object('ok', true, 'mulai', mulai, 'lingkup', p_lingkup,
      'daftar', coalesce((select jsonb_agg(jsonb_build_object('nomor', nomor, 'nama', public.kj__nama_pendek(nama), 'avatar', avatar, 'xp', xp,
                 'saya', username = s.username) order by nomor, nama) from (select * from urut where xp > 0 order by nomor limit 30) t), '[]'::jsonb),
      'saya', (select jsonb_build_object('nomor', nomor, 'xp', xp) from urut where username = s.username)));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_pr_buka(p_t text, p_id bigint)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; p public.kj_pr; k public.kj_pr_kerja; tampil boolean;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  select * into p from public.kj_pr where id = p_id and kelas = s.kelas and (rombel = '' or rombel = s.rombel) and mulai <= now()
    and (public.kj__agama_mapel(mapel) is null or public.kj__agama_mapel(mapel) = s.agama);
  if not found then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  select * into k from public.kj_pr_kerja where pr_id = p.id and username = s.username;
  tampil := coalesce(k.coba, 0) > 0 and ((p.tampil_kunci = 'selesai' and (k.coba >= p.maks_coba or now() > p.tenggat))
                                       or (p.tampil_kunci = 'tenggat' and now() > p.tenggat));
  return jsonb_build_object('ok', true,
    'pr', jsonb_build_object('id', p.id, 'judul', p.judul, 'catatan', p.catatan, 'mapel', p.mapel, 'tenggat', p.tenggat,
      'maks_coba', p.maks_coba, 'acak', p.acak, 'tampil_kunci', p.tampil_kunci, 'lewat', now() > p.tenggat),
    'kerja', case when k.pr_id is null then null else jsonb_build_object('coba', k.coba, 'jawaban', k.jawaban, 'nilai', k.nilai,
      'nilai_terbaik', k.nilai_terbaik, 'benar', k.benar, 'jumlah', k.jumlah, 'perlu_dinilai', k.perlu_dinilai, 'selesai', k.selesai) end,
    'boleh', coalesce(k.coba, 0) < p.maks_coba, 'tampil', tampil,
    'soal', (select coalesce(jsonb_agg(public.kj__soal_json(so) || case when tampil then jsonb_build_object('kunci', so.kunci,
                'kunci_teks', public.kj__kunci_teks(so.jenis, so.opsi, so.kunci), 'hasil', k.hasil -> so.id, 'nilai_uraian', k.nilai_uraian -> so.id) else '{}'::jsonb end
              order by array_position(p.soal, so.id)), '[]'::jsonb) from bank.soal so where so.id = any(p.soal)),
    'bacaan', public.kj__bacaan(p.soal));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_pr_daftar(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'pr', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'judul', p.judul, 'catatan', p.catatan, 'mapel', p.mapel,
      'mulai', p.mulai, 'tenggat', p.tenggat, 'jumlah', cardinality(p.soal), 'maks_coba', p.maks_coba, 'coba', coalesce(k.coba, 0),
      'nilai', k.nilai, 'nilai_terbaik', k.nilai_terbaik, 'perlu_dinilai', coalesce(k.perlu_dinilai, false), 'selesai', k.selesai,
      'lewat', p.tenggat < now(), 'guru', coalesce((select g.nama from public.kj_guru g where g.username = p.guru), p.guru))
    order by (coalesce(k.coba, 0) > 0), p.tenggat), '[]'::jsonb)
    from public.kj_pr p left join public.kj_pr_kerja k on k.pr_id = p.id and k.username = s.username
    where p.kelas = s.kelas and (p.rombel = '' or p.rombel = s.rombel) and p.mulai <= now() and p.tenggat > now() - interval '45 days'
      and (public.kj__agama_mapel(p.mapel) is null or public.kj__agama_mapel(p.mapel) = s.agama)));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_pr_kumpul(p_t text, p_id bigint, p_jawaban jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; p public.kj_pr; k public.kj_pr_kerja; so bank.soal; hasil jsonb := '{}'::jsonb; bn int := 0; jml int := 0;
  ada_uraian boolean := false; b boolean; nilai numeric; pertama boolean; kn int := 0; xn int := 0;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if p_jawaban is null or jsonb_typeof(p_jawaban) <> 'object' or pg_column_size(p_jawaban) > 200000 then
    return jsonb_build_object('ok', false, 'pesan', 'Jawaban tidak valid.');
  end if;
  select * into p from public.kj_pr where id = p_id and kelas = s.kelas and (rombel = '' or rombel = s.rombel) and mulai <= now()
    and (public.kj__agama_mapel(mapel) is null or public.kj__agama_mapel(mapel) = s.agama);
  if not found then return jsonb_build_object('ok', false, 'pesan', 'PR tidak ditemukan.'); end if;
  select * into k from public.kj_pr_kerja where pr_id = p.id and username = s.username for update;
  if coalesce(k.coba, 0) >= p.maks_coba then return jsonb_build_object('ok', false, 'pesan', 'Kesempatan mengerjakan PR ini sudah habis.'); end if;
  pertama := coalesce(k.coba, 0) = 0;
  for so in select * from bank.soal where id = any(p.soal) loop
    jml := jml + 1;
    if so.jenis in ('pg', 'isian') then
      b := coalesce(public.kj__cek(so.jenis, so.kunci, left(coalesce(p_jawaban ->> so.id, ''), 500)), false);
      hasil := hasil || jsonb_build_object(so.id, b);
      if b then bn := bn + 1; end if;
      insert into public.kj_jawab (username, soal_id, sumber, benar) values (s.username, so.id, 'pr', b);
      perform public.kj__kuasai(s.username, so.kelas, so.mapel, so.materi, b);
    else
      ada_uraian := true;
      hasil := hasil || jsonb_build_object(so.id, null);
    end if;
  end loop;
  nilai := case when jml > 0 then round(100.0 * bn / jml, 1) else 0 end;
  insert into public.kj_pr_kerja as w (pr_id, username, coba, jawaban, hasil, nilai_uraian, benar, jumlah, nilai, nilai_terbaik, perlu_dinilai, selesai)
  values (p.id, s.username, 1, p_jawaban, hasil, '{}'::jsonb, bn, jml, nilai, nilai, ada_uraian, now())
  on conflict (pr_id, username) do update set coba = w.coba + 1, jawaban = excluded.jawaban, hasil = excluded.hasil, nilai_uraian = '{}'::jsonb,
    benar = excluded.benar, jumlah = excluded.jumlah, nilai = excluded.nilai,
    nilai_terbaik = greatest(coalesce(w.nilai_terbaik, 0), excluded.nilai), perlu_dinilai = excluded.perlu_dinilai, selesai = now();
  if pertama then
    kn := 10 + case when nilai = 100 and not ada_uraian then 10 else 0 end; xn := 20;
    update public.kj_siswa set koin = koin + kn, xp = xp + xn, pr_selesai = pr_selesai + 1, benar_total = benar_total + bn where username = s.username;
    insert into public.kj_log (username, jenis, koin, xp, ket) values (s.username, 'pr', kn, xn, 'PR: ' || p.judul);
  else
    update public.kj_siswa set benar_total = benar_total + bn where username = s.username;
  end if;
  return jsonb_build_object('ok', true, 'nilai', nilai, 'benar', bn, 'jumlah', jml, 'perlu_dinilai', ada_uraian, 'koin', kn, 'xp', xn);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_rapor(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true) || public.kj__rapor_json(s);
end $function$;

CREATE OR REPLACE FUNCTION public.kj_saya(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; hari date := public.kj__hari(); h public.kj_harian;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  update public.kj_siswa set terakhir = now() where username = s.username;
  select * into h from public.kj_harian where username = s.username and tanggal = hari;
  return jsonb_build_object('ok', true,
    'siswa', jsonb_build_object('username', s.username, 'nama', s.nama, 'kelas', s.kelas, 'rombel', s.rombel,
      'koin', s.koin, 'xp', s.xp, 'runtun', public.kj__runtun_kini(s), 'runtun_maks', s.runtun_maks, 'pembeku', s.pembeku,
      'avatar', s.avatar, 'barang', to_jsonb(s.barang), 'agama', s.agama),
    'waktu_hari', coalesce((select detik from public.kj_waktu w where w.username = s.username and w.tanggal = hari), 0),
    'atur', jsonb_build_object('sekolah', public.kj__atur('sekolah'), 'toko', public.kj__atur('toko'), 'peringkat', public.kj__atur('peringkat'),
      'misi_buka', public.kj__atur('misi_buka'), 'misi_tutup', public.kj__atur('misi_tutup'),
      'misi_jumlah', public.kj__atur('misi_jumlah'), 'buka', public.kj__misi_buka()),
    'misi', case when h.username is null then null else jsonb_build_object('jumlah', cardinality(h.soal),
      'dijawab', (select count(*) from jsonb_each(h.status) e where coalesce((e.value->>'b')::boolean, false) or coalesce((e.value->>'c')::int, 0) >= 2),
      'benar', (select count(*) from jsonb_each(h.status) e where coalesce((e.value->>'b')::boolean, false)),
      'selesai', h.selesai_pada is not null, 'sempurna', h.sempurna) end,
    'bonus', s.bonus_tgl is distinct from hari, 'bonus_hari', s.bonus_hari,
    'pr', (select coalesce(jsonb_agg(x), '[]'::jsonb) from (
        select jsonb_build_object('id', p.id, 'judul', p.judul, 'mapel', p.mapel, 'tenggat', p.tenggat, 'jumlah', cardinality(p.soal)) x
        from public.kj_pr p where p.kelas = s.kelas and (p.rombel = '' or p.rombel = s.rombel) and p.mulai <= now() and p.tenggat > now()
          and (public.kj__agama_mapel(p.mapel) is null or public.kj__agama_mapel(p.mapel) = s.agama)
          and not exists (select 1 from public.kj_pr_kerja k where k.pr_id = p.id and k.username = s.username and k.coba > 0)
        order by p.tenggat limit 5) z),
    'pengumuman', (select coalesce(jsonb_agg(x), '[]'::jsonb) from (
        select jsonb_build_object('id', a.id, 'judul', a.judul, 'isi', a.isi, 'dibuat', a.dibuat,
          'guru', coalesce((select g.nama from public.kj_guru g where g.username = a.guru), a.guru)) x
        from public.kj_pengumuman a where (a.kelas is null or a.kelas = s.kelas) and (a.rombel = '' or a.rombel = s.rombel)
          and a.dibuat > now() - interval '30 days' order by a.dibuat desc limit 3) z),
    'statistik', public.kj__statistik(s),
    'ulang', cardinality(public.kj__ulang_ids(s.username, s.kelas)));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_topik(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  return jsonb_build_object('ok', true, 'kelas', s.kelas, 'topik', public.kj__topik_json(s.username, s.kelas),
    'ulang', cardinality(public.kj__ulang_ids(s.username, s.kelas)));
end $function$;

CREATE OR REPLACE FUNCTION public.kj_ulang(p_t text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s public.kj_siswa; semua text[]; ids text[];
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  semua := public.kj__ulang_ids(s.username, s.kelas);
  select array_agg(x) into ids from (select x from unnest(semua) x order by random() limit 10) z;
  if ids is null then return jsonb_build_object('ok', true, 'total', 0, 'soal', '[]'::jsonb, 'bacaan', '{}'::jsonb); end if;
  return jsonb_build_object('ok', true, 'total', cardinality(semua),
    'soal', (select jsonb_agg(public.kj__soal_json(so)) from bank.soal so where so.id = any(ids)), 'bacaan', public.kj__bacaan(ids));
end $function$;

-- ---------- hak akses: hanya fungsi RPC yang boleh dipanggil dari web ----------
revoke execute on function public.kj_avatar(text,jsonb) from public;
revoke execute on function public.kj_beli(text,text) from public;
revoke execute on function public.kj_bonus(text) from public;
revoke execute on function public.kj_daftar(text,integer,text,text,text,text) from public;
revoke execute on function public.kj_detak(text) from public;
revoke execute on function public.kj_g_analisis(text,integer,text) from public;
revoke execute on function public.kj_g_atur(text,text,jsonb) from public;
revoke execute on function public.kj_g_buka_kunci(text,text) from public;
revoke execute on function public.kj_g_ganti_sandi(text,text,text) from public;
revoke execute on function public.kj_g_guru(text) from public;
revoke execute on function public.kj_g_guru_hapus(text,text,text) from public;
revoke execute on function public.kj_g_guru_sandi(text,text,text,text) from public;
revoke execute on function public.kj_g_guru_tambah(text,text,text,text,text,jsonb,text) from public;
revoke execute on function public.kj_g_guru_ubah(text,text,jsonb,text) from public;
revoke execute on function public.kj_g_keamanan(text,text) from public;
revoke execute on function public.kj_g_keluar(text,boolean) from public;
revoke execute on function public.kj_g_keluarkan_semua(text,text) from public;
revoke execute on function public.kj_g_laporan(text,boolean) from public;
revoke execute on function public.kj_g_laporan_selesai(text,bigint) from public;
revoke execute on function public.kj_g_materi(text,integer,text,text) from public;
revoke execute on function public.kj_g_materi_simpan(text,integer,text,text,text,text) from public;
revoke execute on function public.kj_g_naik_kelas(text,text,text) from public;
revoke execute on function public.kj_g_pengumuman(text) from public;
revoke execute on function public.kj_g_pengumuman_hapus(text,bigint) from public;
revoke execute on function public.kj_g_pengumuman_simpan(text,integer,text,text,text) from public;
revoke execute on function public.kj_g_pr_daftar(text) from public;
revoke execute on function public.kj_g_pr_hapus(text,bigint) from public;
revoke execute on function public.kj_g_pr_hasil(text,bigint) from public;
revoke execute on function public.kj_g_pr_nilai(text,bigint,text,jsonb) from public;
revoke execute on function public.kj_g_pr_reset(text,bigint,text) from public;
revoke execute on function public.kj_g_pr_simpan(text,jsonb) from public;
revoke execute on function public.kj_g_ringkas(text) from public;
revoke execute on function public.kj_g_saya(text) from public;
revoke execute on function public.kj_g_siswa(text,integer,text) from public;
revoke execute on function public.kj_g_siswa_detail(text,text) from public;
revoke execute on function public.kj_g_siswa_hapus(text,text,text) from public;
revoke execute on function public.kj_g_siswa_tambah(text,jsonb) from public;
revoke execute on function public.kj_g_siswa_ubah(text,text,jsonb) from public;
revoke execute on function public.kj_g_soal(text,integer,text,text) from public;
revoke execute on function public.kj_g_topik(text,integer) from public;
revoke execute on function public.kj_gambar(text,text) from public;
revoke execute on function public.kj_ganti_pin(text,text,text) from public;
revoke execute on function public.kj_guru_masuk(text,text) from public;
revoke execute on function public.kj_guru_siapkan(text,text,text,text) from public;
revoke execute on function public.kj_info() from public;
revoke execute on function public.kj_jawab(text,text,text,text,integer) from public;
revoke execute on function public.kj_jeda(text) from public;
revoke execute on function public.kj_keluar(text,boolean) from public;
revoke execute on function public.kj_lapor(text,text,text,text) from public;
revoke execute on function public.kj_latihan(text,text,text,integer) from public;
revoke execute on function public.kj_masuk(text,text) from public;
revoke execute on function public.kj_materi_buka(text,text,text) from public;
revoke execute on function public.kj_misi(text) from public;
revoke execute on function public.kj_peringkat(text,text) from public;
revoke execute on function public.kj_pr_buka(text,bigint) from public;
revoke execute on function public.kj_pr_daftar(text) from public;
revoke execute on function public.kj_pr_kumpul(text,bigint,jsonb) from public;
revoke execute on function public.kj_rapor(text) from public;
revoke execute on function public.kj_saya(text) from public;
revoke execute on function public.kj_topik(text) from public;
revoke execute on function public.kj_ulang(text) from public;
revoke execute on function public.kj__agama_mapel(text) from public, anon, authenticated;
revoke execute on function public.kj__agama_norm(text) from public, anon, authenticated;
revoke execute on function public.kj__angka(text) from public, anon, authenticated;
revoke execute on function public.kj__atur(text) from public, anon, authenticated;
revoke execute on function public.kj__atur_semua() from public, anon, authenticated;
revoke execute on function public.kj__audit(text,text,text,text,text) from public, anon, authenticated;
revoke execute on function public.kj__bacaan(text[]) from public, anon, authenticated;
revoke execute on function public.kj__berhasil(text) from public, anon, authenticated;
revoke execute on function public.kj__bersih() from public, anon, authenticated;
revoke execute on function public.kj__cek(text,text,text) from public, anon, authenticated;
revoke execute on function public.kj__g_kelas_ok(kj_guru,integer) from public, anon, authenticated;
revoke execute on function public.kj__g_konfirmasi(kj_guru,text) from public, anon, authenticated;
revoke execute on function public.kj__gagal(text,integer,interval,interval[]) from public, anon, authenticated;
revoke execute on function public.kj__guru(text) from public, anon, authenticated;
revoke execute on function public.kj__guru_sesi(text) from public, anon, authenticated;
revoke execute on function public.kj__hari() from public, anon, authenticated;
revoke execute on function public.kj__hash(text) from public, anon, authenticated;
revoke execute on function public.kj__hdr(text) from public, anon, authenticated;
revoke execute on function public.kj__ip() from public, anon, authenticated;
revoke execute on function public.kj__kelas_arr(jsonb) from public, anon, authenticated;
revoke execute on function public.kj__kuasai(text,smallint,text,text,boolean) from public, anon, authenticated;
revoke execute on function public.kj__kunci_teks(text,jsonb,text) from public, anon, authenticated;
revoke execute on function public.kj__mapel_boleh(text,text) from public, anon, authenticated;
revoke execute on function public.kj__mapel_ok(text) from public, anon, authenticated;
revoke execute on function public.kj__mapel_siswa(smallint,text) from public, anon, authenticated;
revoke execute on function public.kj__medali(real,integer) from public, anon, authenticated;
revoke execute on function public.kj__misi_buat(text,smallint) from public, anon, authenticated;
revoke execute on function public.kj__misi_buka() from public, anon, authenticated;
revoke execute on function public.kj__n_isian(text,text) from public, anon, authenticated;
revoke execute on function public.kj__nama_pendek(text) from public, anon, authenticated;
revoke execute on function public.kj__norm(text) from public, anon, authenticated;
revoke execute on function public.kj__perangkat() from public, anon, authenticated;
revoke execute on function public.kj__pin_cek(text) from public, anon, authenticated;
revoke execute on function public.kj__pin_lemah(text) from public, anon, authenticated;
revoke execute on function public.kj__rapor_json(kj_siswa) from public, anon, authenticated;
revoke execute on function public.kj__runtun_kini(kj_siswa) from public, anon, authenticated;
revoke execute on function public.kj__sama(text,text) from public, anon, authenticated;
revoke execute on function public.kj__sama_alt(text,text) from public, anon, authenticated;
revoke execute on function public.kj__sandi_cek(text,text) from public, anon, authenticated;
revoke execute on function public.kj__sesi_baru(text,text) from public, anon, authenticated;
revoke execute on function public.kj__sesi_habis() from public, anon, authenticated;
revoke execute on function public.kj__siswa(text) from public, anon, authenticated;
revoke execute on function public.kj__soal_json(bank.soal) from public, anon, authenticated;
revoke execute on function public.kj__statistik(kj_siswa) from public, anon, authenticated;
revoke execute on function public.kj__tambah_waktu(text) from public, anon, authenticated;
revoke execute on function public.kj__terkunci(text) from public, anon, authenticated;
revoke execute on function public.kj__terlewat(date,date) from public, anon, authenticated;
revoke execute on function public.kj__token() from public, anon, authenticated;
revoke execute on function public.kj__topik_json(text,smallint) from public, anon, authenticated;
revoke execute on function public.kj__ulang_ids(text,smallint) from public, anon, authenticated;
grant execute on function public.kj_avatar(text,jsonb) to anon, authenticated;
grant execute on function public.kj_beli(text,text) to anon, authenticated;
grant execute on function public.kj_bonus(text) to anon, authenticated;
grant execute on function public.kj_daftar(text,integer,text,text,text,text) to anon, authenticated;
grant execute on function public.kj_detak(text) to anon, authenticated;
grant execute on function public.kj_g_analisis(text,integer,text) to anon, authenticated;
grant execute on function public.kj_g_atur(text,text,jsonb) to anon, authenticated;
grant execute on function public.kj_g_buka_kunci(text,text) to anon, authenticated;
grant execute on function public.kj_g_ganti_sandi(text,text,text) to anon, authenticated;
grant execute on function public.kj_g_guru(text) to anon, authenticated;
grant execute on function public.kj_g_guru_hapus(text,text,text) to anon, authenticated;
grant execute on function public.kj_g_guru_sandi(text,text,text,text) to anon, authenticated;
grant execute on function public.kj_g_guru_tambah(text,text,text,text,text,jsonb,text) to anon, authenticated;
grant execute on function public.kj_g_guru_ubah(text,text,jsonb,text) to anon, authenticated;
grant execute on function public.kj_g_keamanan(text,text) to anon, authenticated;
grant execute on function public.kj_g_keluar(text,boolean) to anon, authenticated;
grant execute on function public.kj_g_keluarkan_semua(text,text) to anon, authenticated;
grant execute on function public.kj_g_laporan(text,boolean) to anon, authenticated;
grant execute on function public.kj_g_laporan_selesai(text,bigint) to anon, authenticated;
grant execute on function public.kj_g_materi(text,integer,text,text) to anon, authenticated;
grant execute on function public.kj_g_materi_simpan(text,integer,text,text,text,text) to anon, authenticated;
grant execute on function public.kj_g_naik_kelas(text,text,text) to anon, authenticated;
grant execute on function public.kj_g_pengumuman(text) to anon, authenticated;
grant execute on function public.kj_g_pengumuman_hapus(text,bigint) to anon, authenticated;
grant execute on function public.kj_g_pengumuman_simpan(text,integer,text,text,text) to anon, authenticated;
grant execute on function public.kj_g_pr_daftar(text) to anon, authenticated;
grant execute on function public.kj_g_pr_hapus(text,bigint) to anon, authenticated;
grant execute on function public.kj_g_pr_hasil(text,bigint) to anon, authenticated;
grant execute on function public.kj_g_pr_nilai(text,bigint,text,jsonb) to anon, authenticated;
grant execute on function public.kj_g_pr_reset(text,bigint,text) to anon, authenticated;
grant execute on function public.kj_g_pr_simpan(text,jsonb) to anon, authenticated;
grant execute on function public.kj_g_ringkas(text) to anon, authenticated;
grant execute on function public.kj_g_saya(text) to anon, authenticated;
grant execute on function public.kj_g_siswa(text,integer,text) to anon, authenticated;
grant execute on function public.kj_g_siswa_detail(text,text) to anon, authenticated;
grant execute on function public.kj_g_siswa_hapus(text,text,text) to anon, authenticated;
grant execute on function public.kj_g_siswa_tambah(text,jsonb) to anon, authenticated;
grant execute on function public.kj_g_siswa_ubah(text,text,jsonb) to anon, authenticated;
grant execute on function public.kj_g_soal(text,integer,text,text) to anon, authenticated;
grant execute on function public.kj_g_topik(text,integer) to anon, authenticated;
grant execute on function public.kj_gambar(text,text) to anon, authenticated;
grant execute on function public.kj_ganti_pin(text,text,text) to anon, authenticated;
grant execute on function public.kj_guru_masuk(text,text) to anon, authenticated;
grant execute on function public.kj_guru_siapkan(text,text,text,text) to anon, authenticated;
grant execute on function public.kj_info() to anon, authenticated;
grant execute on function public.kj_jawab(text,text,text,text,integer) to anon, authenticated;
grant execute on function public.kj_jeda(text) to anon, authenticated;
grant execute on function public.kj_keluar(text,boolean) to anon, authenticated;
grant execute on function public.kj_lapor(text,text,text,text) to anon, authenticated;
grant execute on function public.kj_latihan(text,text,text,integer) to anon, authenticated;
grant execute on function public.kj_masuk(text,text) to anon, authenticated;
grant execute on function public.kj_materi_buka(text,text,text) to anon, authenticated;
grant execute on function public.kj_misi(text) to anon, authenticated;
grant execute on function public.kj_peringkat(text,text) to anon, authenticated;
grant execute on function public.kj_pr_buka(text,bigint) to anon, authenticated;
grant execute on function public.kj_pr_daftar(text) to anon, authenticated;
grant execute on function public.kj_pr_kumpul(text,bigint,jsonb) to anon, authenticated;
grant execute on function public.kj_rapor(text) to anon, authenticated;
grant execute on function public.kj_saya(text) to anon, authenticated;
grant execute on function public.kj_topik(text) to anon, authenticated;
grant execute on function public.kj_ulang(text) to anon, authenticated;

reset check_function_bodies;


-- =====================================================================
--  v1.4.0 — karakter avatar: Komo, Lumi si lumba-lumba, 30 monster + 30 topi/aksesori
-- =====================================================================
create table if not exists public.kj_karakter (
  id text primary key,
  nama text not null,
  harga integer not null default 0 check (harga >= 0),
  bonus text references public.kj_barang (id),
  urutan integer not null default 0
);
alter table public.kj_karakter enable row level security;
revoke all on public.kj_karakter from anon, authenticated;

insert into public.kj_barang (id, nama, jenis, harga) values
  ('t-kupluk', 'Kupluk Rajut', 'topi', 80),
  ('t-pita', 'Pita Besar', 'topi', 80),
  ('t-pesta', 'Topi Pesta', 'topi', 90),
  ('t-telinga-kucing', 'Bando Telinga Kucing', 'topi', 90),
  ('t-helm-proyek', 'Helm Proyek', 'topi', 90),
  ('t-koki', 'Topi Koki', 'topi', 100),
  ('t-bunga', 'Mahkota Bunga', 'topi', 100),
  ('t-baling', 'Topi Baling-baling', 'topi', 110),
  ('t-antena-bintang', 'Bando Antena Bintang', 'topi', 120),
  ('t-udeng', 'Udeng Bali', 'topi', 120),
  ('t-headphone', 'Headphone', 'topi', 130),
  ('t-tanduk-pelangi', 'Bando Tanduk Pelangi', 'topi', 140),
  ('t-bajak', 'Topi Bajak Laut', 'topi', 150),
  ('t-penyihir', 'Topi Penyihir', 'topi', 160),
  ('t-halo', 'Lingkaran Cahaya', 'topi', 180),
  ('a-permen', 'Permen Lolipop', 'aksesori', 60),
  ('a-kumis', 'Kumis Tebal', 'aksesori', 70),
  ('a-balon', 'Balon Merah', 'aksesori', 70),
  ('a-es-krim', 'Es Krim', 'aksesori', 70),
  ('a-kipas', 'Kipas Batik', 'aksesori', 80),
  ('a-kacamata-hitam', 'Kacamata Hitam', 'aksesori', 90),
  ('a-gelembung', 'Gelembung Sabun', 'aksesori', 90),
  ('a-kalung-bunga', 'Kalung Melati', 'aksesori', 90),
  ('a-monokel', 'Monokel', 'aksesori', 100),
  ('a-kacamata-bintang', 'Kacamata Bintang', 'aksesori', 110),
  ('a-angklung', 'Angklung', 'aksesori', 110),
  ('a-kalung-mutiara', 'Kalung Mutiara', 'aksesori', 120),
  ('a-tongkat-sihir', 'Tongkat Sihir', 'aksesori', 140),
  ('a-jubah', 'Jubah Pahlawan', 'aksesori', 160),
  ('a-sayap-kupu', 'Sayap Kupu-kupu', 'aksesori', 170)
on conflict (id) do nothing;

insert into public.kj_karakter (id, nama, harga, bonus, urutan) values
  ('k-komo', 'Komo si Komodo', 0, null, 1),
  ('k-lumba', 'Lumi si Lumba-lumba', 0, null, 2),
  ('k-cilok', 'Monster Cilok', 150, 't-koki', 3),
  ('k-klepon', 'Monster Klepon', 150, 't-bunga', 4),
  ('k-bakpao', 'Monster Bakpao', 150, 't-pita', 5),
  ('k-getuk', 'Monster Getuk', 160, 'a-kalung-bunga', 6),
  ('k-serabi', 'Monster Serabi', 160, 't-kupluk', 7),
  ('k-onde', 'Monster Onde', 170, 't-antena-bintang', 8),
  ('k-cimol', 'Monster Cimol', 170, 'a-kipas', 9),
  ('k-dawet', 'Monster Dawet', 180, 'a-gelembung', 10),
  ('k-wingko', 'Monster Wingko', 190, 'a-kacamata-hitam', 11),
  ('k-lemper', 'Monster Lemper', 200, 't-udeng', 12),
  ('k-bolu', 'Monster Bolu', 200, 't-pesta', 13),
  ('k-putu', 'Monster Putu', 200, 'a-angklung', 14),
  ('k-cendol', 'Monster Cendol', 210, 'a-es-krim', 15),
  ('k-combro', 'Monster Combro', 220, 't-tanduk-pelangi', 16),
  ('k-lupis', 'Monster Lupis', 220, 'a-permen', 17),
  ('k-kerupuk', 'Monster Kerupuk', 230, 't-helm-proyek', 18),
  ('k-rengginang', 'Monster Rengginang', 230, 't-baling', 19),
  ('k-apem', 'Monster Apem', 240, 't-telinga-kucing', 20),
  ('k-bakwan', 'Monster Bakwan', 250, 'a-kumis', 21),
  ('k-pempek', 'Monster Pempek', 260, 't-bajak', 22),
  ('k-lontong', 'Monster Lontong', 260, 'a-kalung-mutiara', 23),
  ('k-martabak', 'Monster Martabak', 280, 'a-jubah', 24),
  ('k-risol', 'Monster Risol', 280, 'a-balon', 25),
  ('k-kroket', 'Monster Kroket', 300, 't-penyihir', 26),
  ('k-pastel', 'Monster Pastel', 300, 'a-monokel', 27),
  ('k-siomay', 'Monster Siomay', 320, 'a-sayap-kupu', 28),
  ('k-batagor', 'Monster Batagor', 340, 't-headphone', 29),
  ('k-molen', 'Monster Molen', 360, 't-halo', 30),
  ('k-gemblong', 'Monster Gemblong', 400, 'a-tongkat-sihir', 31),
  ('k-dodol', 'Monster Dodol', 450, 'a-kacamata-bintang', 32)
on conflict (id) do nothing;

-- avatar: kunci baru "karakter" (bawaan Komo); warna kosong = warna asli karakter
create or replace function public.kj_avatar(p_t text, p_avatar jsonb)
 returns jsonb language plpgsql security definer set search_path to 'public'
as $function$
declare s public.kj_siswa; j text; v text; hasil jsonb := '{}'::jsonb;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  if jsonb_typeof(p_avatar) is distinct from 'object' then return jsonb_build_object('ok', false, 'pesan', 'Data avatar tidak valid.'); end if;
  v := coalesce(p_avatar ->> 'karakter', '');
  if v <> '' then
    if not exists (select 1 from public.kj_karakter k where k.id = v and (k.harga = 0 or k.id = any(s.barang))) then
      return jsonb_build_object('ok', false, 'pesan', 'Karakter belum dimiliki.');
    end if;
    hasil := hasil || jsonb_build_object('karakter', v);
  end if;
  foreach j in array array['warna', 'topi', 'aksesori', 'latar'] loop
    v := coalesce(p_avatar ->> j, '');
    if v <> '' then
      if not exists (select 1 from public.kj_barang b where b.id = v and b.jenis = j and (b.harga = 0 or b.id = any(s.barang))) then
        return jsonb_build_object('ok', false, 'pesan', 'Barang belum dimiliki.');
      end if;
      hasil := hasil || jsonb_build_object(j, v);
    end if;
  end loop;
  update public.kj_siswa set avatar = hasil where username = s.username;
  return jsonb_build_object('ok', true, 'avatar', hasil);
end $function$;

-- beli: barang toko atau karakter; membeli monster sekaligus memberi aksesori bonusnya
create or replace function public.kj_beli(p_t text, p_id text)
 returns jsonb language plpgsql security definer set search_path to 'public'
as $function$
declare s public.kj_siswa; b record; dapat boolean := false; nb text;
begin
  s := public.kj__siswa(p_t);
  if s.username is null then return public.kj__sesi_habis(); end if;
  select * into s from public.kj_siswa where username = s.username for update;
  if not coalesce((public.kj__atur('toko'))::boolean, true) then return jsonb_build_object('ok', false, 'pesan', 'Toko sedang ditutup oleh guru.'); end if;
  select x.id, x.nama, x.jenis, x.harga, x.bonus into b from (
    select g.id, g.nama, g.jenis, g.harga, null::text as bonus from public.kj_barang g
    union all
    select k.id, k.nama, 'karakter'::text, k.harga, k.bonus from public.kj_karakter k
  ) x where x.id = p_id limit 1;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Barang tidak ditemukan.'); end if;
  if b.jenis = 'pembeku' then
    if s.pembeku >= 2 then return jsonb_build_object('ok', false, 'pesan', 'Kamu sudah punya 2 pembeku (paling banyak 2).'); end if;
  elsif b.harga = 0 or b.id = any(s.barang) then return jsonb_build_object('ok', false, 'pesan', 'Barang ini sudah kamu miliki.');
  end if;
  if s.koin < b.harga then return jsonb_build_object('ok', false, 'pesan', 'Koinmu belum cukup. Kerjakan misi harian untuk menambah koin!'); end if;
  if b.bonus is not null and not coalesce(b.bonus = any(s.barang), false) then
    dapat := true;
    select g.nama into nb from public.kj_barang g where g.id = b.bonus;
  end if;
  update public.kj_siswa set koin = koin - b.harga,
    barang = case when b.jenis = 'pembeku' then barang
                  when dapat then coalesce(barang, '{}') || b.id::text || b.bonus::text
                  else coalesce(barang, '{}') || b.id::text end,
    pembeku = pembeku + case when b.jenis = 'pembeku' then 1 else 0 end
  where username = s.username returning * into s;
  insert into public.kj_log (username, jenis, koin, xp, ket)
    values (s.username, 'beli', -b.harga, 0, 'Membeli ' || b.nama || case when dapat then ' (bonus ' || nb || ')' else '' end);
  return jsonb_build_object('ok', true, 'koin', s.koin, 'barang', to_jsonb(s.barang), 'pembeku', s.pembeku, 'nama', b.nama, 'bonus', nb);
end $function$;

-- ---------- bagian: kelas_juara_12_benar_salah (v1.5.0) ----------
-- Kelas Juara v1.5.0: soal Benar/Salah (jenis 'bs') bisa dijawab dan dinilai otomatis
create or replace function public.kj__bs(p text) returns text language sql immutable set search_path = '' as $f$
  select coalesce(string_agg(upper(left(x.m[1], 1)), '' order by x.o), '')
  from regexp_matches(coalesce(p, ''), '\m(benar|salah|b|s)\M', 'gi') with ordinality x(m, o);
$f$;
create or replace function public.kj__bs_tepat(p_kunci text, p_jawab text) returns integer language sql immutable set search_path = '' as $f$
  select count(*)::int from generate_series(1, length(public.kj__bs(p_kunci))) i
  where length(public.kj__bs(p_kunci)) = length(public.kj__bs(p_jawab)) and substr(public.kj__bs(p_kunci), i, 1) = substr(public.kj__bs(p_jawab), i, 1);
$f$;
revoke all on function public.kj__bs(text) from public, anon, authenticated;
revoke all on function public.kj__bs_tepat(text, text) from public, anon, authenticated;
do $mig$
declare r record; d text; n int;
begin
  for r in select * from (values
    ('public.kj__cek(text,text,text)', $a$if p_jenis <> 'isian' then return null; end if;$a$, $a$if p_jenis = 'bs' then return public.kj__bs(p_kunci) <> '' and public.kj__bs(p_kunci) = public.kj__bs(p_jawab); end if;
  if p_jenis <> 'isian' then return null; end if;$a$, 1),
    ('public.kj__misi_buat(text,smallint)', $a$s.jenis in ('pg','isian')$a$, $a$s.jenis in ('pg','bs','isian')$a$, 3),
    ('public.kj__topik_json(text,smallint)', $a$so.jenis in ('pg','isian')$a$, $a$so.jenis in ('pg','bs','isian')$a$, 1),
    ('public.kj__ulang_ids(text,smallint)', $a$so.jenis in ('pg','isian')$a$, $a$so.jenis in ('pg','bs','isian')$a$, 1),
    ('public.kj_jawab(text,text,text,text,integer)', $a$so.jenis not in ('pg', 'isian')$a$, $a$so.jenis not in ('pg', 'bs', 'isian')$a$, 1),
    ('public.kj_jawab(text,text,text,text,integer)', $a$'koin', kn, 'xp', xn, 'misi_selesai'$a$, $a$'tepat', case when so.jenis = 'bs' then public.kj__bs_tepat(so.kunci, p_jawab) end, 'butir', case when so.jenis = 'bs' then length(public.kj__bs(so.kunci)) end,
    'koin', kn, 'xp', xn, 'misi_selesai'$a$, 1),
    ('public.kj_latihan(text,text,text,integer)', $a$so.jenis in ('pg','isian')$a$, $a$so.jenis in ('pg','bs','isian')$a$, 1),
    ('public.kj_materi_buka(text,text,text)', $a$jenis in ('pg','isian')$a$, $a$jenis in ('pg','bs','isian')$a$, 2),
    ('public.kj_pr_kumpul(text,bigint,jsonb)', $a$so.jenis in ('pg', 'isian')$a$, $a$so.jenis in ('pg', 'bs', 'isian')$a$, 1),
    ('public.kj_g_ringkas(text)', $a$jenis in ('pg','isian')$a$, $a$jenis in ('pg','bs','isian')$a$, 1),
    ('public.kj_g_pr_simpan(text,jsonb)', $a$array['pg','isian','uraian'] else array['pg','isian']$a$, $a$array['pg','bs','isian','uraian'] else array['pg','bs','isian']$a$, 1),
    ('public.kj_g_soal(text,integer,text,text)', $a$jenis in ('pg','isian','uraian')$a$, $a$jenis in ('pg','bs','isian','uraian')$a$, 1),
    ('public.kj_g_topik(text,integer)', $a$'pg', t.pg,$a$, $a$'pg', t.pg, 'bs', t.bs,$a$, 1),
    ('public.kj_g_topik(text,integer)', $a$count(*) filter (where jenis = 'pg') pg,$a$, $a$count(*) filter (where jenis = 'pg') pg, count(*) filter (where jenis = 'bs') bs,$a$, 1),
    ('public.kj_g_pr_hasil(text,bigint)', $a$'bacaan', nullif(so.bacaan, '')) order by$a$, $a$'bacaan', nullif(so.bacaan, ''), 'gambar', nullif(so.gambar, '')) order by$a$, 1),
    ('public.kj_g_laporan(text,boolean)', $a$'opsi', so.opsi, 'kunci_teks'$a$, $a$'opsi', so.opsi, 'gambar', nullif(so.gambar, ''), 'kunci_teks'$a$, 1)
  ) t(f, a, b, n) loop
    d := pg_get_functiondef(r.f::regprocedure);
    n := (length(d) - length(replace(d, r.a, ''))) / length(r.a);
    if n <> r.n then raise exception 'Pola tidak cocok di %: % kali', r.f, n; end if;
    execute replace(d, r.a, r.b);
  end loop;
end $mig$;


-- ---------- bagian: kelas_juara_13_sesuai_fakta (v1.6.0) ----------
-- Kelas Juara v1.6.0: kunci Sesuai/Tidak Sesuai dan Fakta/Tidak Fakta dinilai seperti Benar/Salah
create or replace function public.kj__bs(p text) returns text language sql immutable set search_path = '' as $f$
  select coalesce(string_agg(case when (x.m[1] is not null) = (lower(x.m[2]) in ('salah', 's')) then 'B' else 'S' end, '' order by x.o), '')
  from regexp_matches(coalesce(p, ''), '\m(?:(tidak|bukan)\s+)?(benar|salah|sesuai|fakta|b|s)\M', 'gi') with ordinality x(m, o);
$f$;
revoke all on function public.kj__bs(text) from public, anon, authenticated;
