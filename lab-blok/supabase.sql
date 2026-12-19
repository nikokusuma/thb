-- =====================================================================
--  LAB BLOK v1.0.0 — database (Supabase proyek thb-app)
--  Akun siswa (username + PIN), catatan progres per siswa, dan panel guru.
--  Semua nama memakai awalan "lb_" agar aman berbagi proyek dengan aplikasi lain.
--  Tabel tidak bisa dibaca/ditulis langsung dari halaman web; semua lewat fungsi di bawah.
--  Aman dijalankan ulang (tidak menghapus data siswa).
-- =====================================================================

create extension if not exists pgcrypto with schema extensions;

create table if not exists public.lb_pengaturan (
  kunci text primary key,
  nilai text not null
);

create table if not exists public.lb_siswa (
  username        text primary key check (username ~ '^[a-z0-9_.]{3,20}$'),
  pin_hash        text not null,
  nama            text not null check (char_length(nama) between 1 and 40),
  kelas           text not null check (char_length(kelas) between 1 and 12),
  salah_pin       smallint not null default 0,
  terkunci_sampai timestamptz,
  dibuat          timestamptz not null default now(),
  terakhir        timestamptz not null default now()
);

create table if not exists public.lb_progres (
  username   text not null references public.lb_siswa(username) on delete cascade on update cascade,
  item       text not null check (item ~ '^[a-z0-9-]{2,20}$'),
  bintang    smallint not null default 0 check (bintang between 0 and 3),
  percobaan  integer not null default 0 check (percobaan >= 0),
  kode       jsonb,
  lulus_pada timestamptz,
  diperbarui timestamptz not null default now(),
  primary key (username, item)
);

insert into public.lb_pengaturan (kunci, nilai) values
  ('pendaftaran', 'buka'),
  ('buka_semua',  'tidak'),
  ('guru_gagal',  '0'),
  ('guru_kunci_sampai', '')
on conflict (kunci) do nothing;
-- Kode guru diisi terpisah (lihat PANDUAN.md): disimpan sebagai hash bcrypt di kunci 'kode_guru'.

alter table public.lb_pengaturan enable row level security;
alter table public.lb_siswa      enable row level security;
alter table public.lb_progres    enable row level security;
revoke all on table public.lb_pengaturan, public.lb_siswa, public.lb_progres from anon, authenticated;

-- ---------- pembantu (tidak bisa dipanggil dari browser) ----------

create or replace function public.lb_atur_info()
returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'pendaftaran', coalesce((select nilai from public.lb_pengaturan where kunci = 'pendaftaran'), 'buka'),
    'buka_semua',  coalesce((select nilai from public.lb_pengaturan where kunci = 'buka_semua'), 'tidak'));
$$;

-- username + PIN. Salah PIN 5 kali -> akun dikunci 5 menit.
create or replace function public.lb_verifikasi(p_username text, p_pin text)
returns text language plpgsql security definer set search_path = public, extensions as $$
declare s public.lb_siswa%rowtype; u text := lower(btrim(coalesce(p_username, '')));
begin
  select * into s from public.lb_siswa where username = u for update;
  if not found then perform pg_sleep(0.5); return 'Username atau PIN salah.'; end if;
  if s.terkunci_sampai is not null and s.terkunci_sampai > now() then
    return 'Terlalu banyak PIN salah. Coba lagi beberapa menit lagi atau minta guru mengatur ulang PIN.';
  end if;
  if p_pin is not null and extensions.crypt(p_pin, s.pin_hash) = s.pin_hash then
    update public.lb_siswa set salah_pin = 0, terkunci_sampai = null, terakhir = now() where username = u;
    return null;
  end if;
  if s.salah_pin + 1 >= 5 then
    update public.lb_siswa set salah_pin = 0, terkunci_sampai = now() + interval '5 minutes' where username = u;
  else
    update public.lb_siswa set salah_pin = s.salah_pin + 1 where username = u;
  end if;
  perform pg_sleep(0.5);
  return 'Username atau PIN salah.';
end $$;

-- kode guru. Salah 8 kali -> panel guru dikunci 10 menit.
create or replace function public.lb_guru_ok(p_kode text)
returns text language plpgsql security definer set search_path = public, extensions as $$
declare h text; g int; k text;
begin
  select nilai into h from public.lb_pengaturan where kunci = 'kode_guru';
  if h is null then return 'Kode guru belum diatur di database.'; end if;
  select nilai into k from public.lb_pengaturan where kunci = 'guru_kunci_sampai' for update;
  if coalesce(k, '') <> '' and k::timestamptz > now() then return 'Panel guru terkunci sementara. Coba lagi 10 menit lagi.'; end if;
  if p_kode is not null and extensions.crypt(p_kode, h) = h then
    update public.lb_pengaturan set nilai = '0' where kunci = 'guru_gagal';
    return null;
  end if;
  select coalesce(nilai, '0')::int into g from public.lb_pengaturan where kunci = 'guru_gagal';
  if g + 1 >= 8 then
    update public.lb_pengaturan set nilai = '0' where kunci = 'guru_gagal';
    update public.lb_pengaturan set nilai = (now() + interval '10 minutes')::text where kunci = 'guru_kunci_sampai';
  else
    update public.lb_pengaturan set nilai = (g + 1)::text where kunci = 'guru_gagal';
  end if;
  perform pg_sleep(1);
  return 'Kode guru salah.';
end $$;

create or replace function public.lb_progres_siswa(p_username text)
returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('item', item, 'b', bintang, 'p', percobaan, 't', lulus_pada) order by item), '[]'::jsonb)
  from public.lb_progres where username = p_username;
$$;

revoke execute on function public.lb_atur_info() from public, anon, authenticated;
revoke execute on function public.lb_verifikasi(text, text) from public, anon, authenticated;
revoke execute on function public.lb_guru_ok(text) from public, anon, authenticated;
revoke execute on function public.lb_progres_siswa(text) from public, anon, authenticated;

-- ---------- fungsi untuk halaman web ----------

create or replace function public.lb_info()
returns jsonb language sql stable security definer set search_path = public as $$
  select public.lb_atur_info();
$$;

create or replace function public.lb_daftar(p_username text, p_pin text, p_nama text, p_kelas text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare u text := lower(btrim(coalesce(p_username, ''))); n text := btrim(coalesce(p_nama, '')); k text := upper(btrim(coalesce(p_kelas, '')));
begin
  if coalesce((select nilai from public.lb_pengaturan where kunci = 'pendaftaran'), 'buka') <> 'buka' then
    return jsonb_build_object('ok', false, 'pesan', 'Pendaftaran sedang ditutup guru. Minta guru membukanya.');
  end if;
  if u !~ '^[a-z0-9_.]{3,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Username 3–20 karakter: huruf kecil, angka, titik, atau garis bawah.'); end if;
  if p_pin is null or p_pin !~ '^[0-9]{4}$' then return jsonb_build_object('ok', false, 'pesan', 'PIN harus 4 angka.'); end if;
  if char_length(n) < 1 or char_length(n) > 40 then return jsonb_build_object('ok', false, 'pesan', 'Nama harus diisi (maksimal 40 huruf).'); end if;
  if char_length(k) < 1 or char_length(k) > 12 then return jsonb_build_object('ok', false, 'pesan', 'Kelas harus diisi, misalnya 5A.'); end if;
  if exists (select 1 from public.lb_siswa where username = u) then
    return jsonb_build_object('ok', false, 'pesan', 'Username sudah dipakai. Pilih username lain.');
  end if;
  insert into public.lb_siswa (username, pin_hash, nama, kelas) values (u, extensions.crypt(p_pin, extensions.gen_salt('bf')), n, k);
  return jsonb_build_object('ok', true, 'siswa', jsonb_build_object('username', u, 'nama', n, 'kelas', k),
                            'progres', '[]'::jsonb, 'atur', public.lb_atur_info());
end $$;

create or replace function public.lb_masuk(p_username text, p_pin text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare e text := public.lb_verifikasi(p_username, p_pin); s public.lb_siswa%rowtype;
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  select * into s from public.lb_siswa where username = lower(btrim(p_username));
  return jsonb_build_object('ok', true, 'siswa', jsonb_build_object('username', s.username, 'nama', s.nama, 'kelas', s.kelas),
                            'progres', public.lb_progres_siswa(s.username), 'atur', public.lb_atur_info());
end $$;

-- simpan hasil periksa / draf kode. Bintang hanya naik, tidak pernah turun.
create or replace function public.lb_simpan(p_username text, p_pin text, p_item text, p_bintang int, p_coba int, p_kode jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare e text := public.lb_verifikasi(p_username, p_pin); u text := lower(btrim(p_username)); b int := greatest(0, least(3, coalesce(p_bintang, 0)));
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  if p_item is null or p_item !~ '^[a-z0-9-]{2,20}$' then return jsonb_build_object('ok', false, 'pesan', 'Kode misi tidak valid.'); end if;
  if p_kode is not null and octet_length(p_kode::text) > 80000 then return jsonb_build_object('ok', false, 'pesan', 'Program terlalu besar untuk disimpan.'); end if;
  insert into public.lb_progres as g (username, item, bintang, percobaan, kode, lulus_pada)
  values (u, p_item, b, greatest(0, least(1, coalesce(p_coba, 0))), p_kode, case when b > 0 then now() end)
  on conflict (username, item) do update set
    bintang    = greatest(g.bintang, excluded.bintang),
    percobaan  = g.percobaan + excluded.percobaan,
    kode       = coalesce(excluded.kode, g.kode),
    lulus_pada = coalesce(g.lulus_pada, excluded.lulus_pada),
    diperbarui = now();
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.lb_kode(p_username text, p_pin text, p_item text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare e text := public.lb_verifikasi(p_username, p_pin); k jsonb;
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  select kode into k from public.lb_progres where username = lower(btrim(p_username)) and item = p_item;
  return jsonb_build_object('ok', true, 'kode', k);
end $$;

create or replace function public.lb_ganti_pin(p_username text, p_pin text, p_pin_baru text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare e text := public.lb_verifikasi(p_username, p_pin);
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  if p_pin_baru is null or p_pin_baru !~ '^[0-9]{4}$' then return jsonb_build_object('ok', false, 'pesan', 'PIN baru harus 4 angka.'); end if;
  update public.lb_siswa set pin_hash = extensions.crypt(p_pin_baru, extensions.gen_salt('bf')) where username = lower(btrim(p_username));
  return jsonb_build_object('ok', true);
end $$;

-- ---------- panel guru ----------

create or replace function public.lb_guru_data(p_kode text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare e text := public.lb_guru_ok(p_kode);
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  return jsonb_build_object('ok', true, 'atur', public.lb_atur_info(), 'siswa', coalesce((
    select jsonb_agg(jsonb_build_object('username', s.username, 'nama', s.nama, 'kelas', s.kelas, 'dibuat', s.dibuat, 'terakhir', s.terakhir,
                                        'progres', public.lb_progres_siswa(s.username)) order by s.kelas, s.nama)
    from public.lb_siswa s), '[]'::jsonb));
end $$;

create or replace function public.lb_guru_kode(p_kode text, p_username text, p_item text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare e text := public.lb_guru_ok(p_kode); k jsonb;
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  select kode into k from public.lb_progres where username = p_username and item = p_item;
  return jsonb_build_object('ok', true, 'kode', k);
end $$;

create or replace function public.lb_guru_reset_pin(p_kode text, p_username text, p_pin_baru text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare e text := public.lb_guru_ok(p_kode);
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  if p_pin_baru is null or p_pin_baru !~ '^[0-9]{4}$' then return jsonb_build_object('ok', false, 'pesan', 'PIN baru harus 4 angka.'); end if;
  update public.lb_siswa set pin_hash = extensions.crypt(p_pin_baru, extensions.gen_salt('bf')), salah_pin = 0, terkunci_sampai = null where username = p_username;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Siswa tidak ditemukan.'); end if;
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.lb_guru_hapus(p_kode text, p_username text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare e text := public.lb_guru_ok(p_kode);
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  delete from public.lb_siswa where username = p_username;
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.lb_guru_atur(p_kode text, p_kunci text, p_nilai text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare e text := public.lb_guru_ok(p_kode);
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  if p_kunci = 'pendaftaran' and p_nilai in ('buka', 'tutup') or p_kunci = 'buka_semua' and p_nilai in ('ya', 'tidak') then
    update public.lb_pengaturan set nilai = p_nilai where kunci = p_kunci;
    return jsonb_build_object('ok', true, 'atur', public.lb_atur_info());
  end if;
  return jsonb_build_object('ok', false, 'pesan', 'Pengaturan tidak dikenal.');
end $$;

create or replace function public.lb_guru_ganti_kode(p_kode text, p_kode_baru text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare e text := public.lb_guru_ok(p_kode);
begin
  if e is not null then return jsonb_build_object('ok', false, 'pesan', e); end if;
  if p_kode_baru is null or char_length(p_kode_baru) < 8 then return jsonb_build_object('ok', false, 'pesan', 'Kode guru baru minimal 8 karakter.'); end if;
  update public.lb_pengaturan set nilai = extensions.crypt(p_kode_baru, extensions.gen_salt('bf')) where kunci = 'kode_guru';
  return jsonb_build_object('ok', true);
end $$;

grant execute on function public.lb_info() to anon, authenticated;
grant execute on function public.lb_daftar(text, text, text, text) to anon, authenticated;
grant execute on function public.lb_masuk(text, text) to anon, authenticated;
grant execute on function public.lb_simpan(text, text, text, int, int, jsonb) to anon, authenticated;
grant execute on function public.lb_kode(text, text, text) to anon, authenticated;
grant execute on function public.lb_ganti_pin(text, text, text) to anon, authenticated;
grant execute on function public.lb_guru_data(text) to anon, authenticated;
grant execute on function public.lb_guru_kode(text, text, text) to anon, authenticated;
grant execute on function public.lb_guru_reset_pin(text, text, text) to anon, authenticated;
grant execute on function public.lb_guru_hapus(text, text) to anon, authenticated;
grant execute on function public.lb_guru_atur(text, text, text) to anon, authenticated;
grant execute on function public.lb_guru_ganti_kode(text, text) to anon, authenticated;
