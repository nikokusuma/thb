-- Susun Kalimat Mandarin v1.0.0 — database (Supabase proyek thb-app)
-- Paket kalimat buatan guru disimpan di tabel sk_paket. Murid membuka paket dengan kode 5 huruf (tanpa login).
-- Guru mengubah/menghapus paket dengan PIN miliknya sendiri (disimpan sebagai hash bcrypt).
-- Tabel tidak bisa dibaca langsung dari halaman web; semua lewat fungsi di bawah.

create table if not exists public.sk_paket (
  kode        text primary key,
  judul       text not null,
  data        jsonb not null,
  pin_hash    text not null,
  dibuat      timestamptz not null default now(),
  diperbarui  timestamptz not null default now(),
  dibuka      integer not null default 0,
  gagal       integer not null default 0,
  kunci_sampai timestamptz
);
alter table public.sk_paket enable row level security;
revoke all on public.sk_paket from anon, authenticated;

-- cek isi paket (dipakai fungsi lain)
create or replace function public.sk_cek_data(p_judul text, p_data jsonb)
returns text language plpgsql immutable set search_path = public as $$
begin
  if p_judul is null or length(btrim(p_judul)) = 0 then return 'Judul paket belum diisi.'; end if;
  if length(p_judul) > 120 then return 'Judul terlalu panjang.'; end if;
  if p_data is null or jsonb_typeof(p_data) <> 'object' or jsonb_typeof(p_data->'kalimat') <> 'array' then return 'Data paket tidak valid.'; end if;
  if jsonb_array_length(p_data->'kalimat') = 0 then return 'Paket belum berisi kalimat.'; end if;
  if jsonb_array_length(p_data->'kalimat') > 100 then return 'Maksimal 100 kalimat per paket.'; end if;
  if octet_length(p_data::text) > 200000 then return 'Paket terlalu besar.'; end if;
  return null;
end $$;

-- cek PIN guru untuk satu paket (terkunci 10 menit setelah 8 kali salah)
create or replace function public.sk_cek_pin(p_kode text, p_pin text)
returns text language plpgsql security definer set search_path = public, extensions as $$
declare r public.sk_paket%rowtype;
begin
  select * into r from public.sk_paket where kode = upper(btrim(p_kode)) for update;
  if not found then return 'Kode paket tidak ditemukan.'; end if;
  if r.kunci_sampai is not null and r.kunci_sampai > now() then
    return 'Terlalu banyak PIN salah. Coba lagi beberapa menit lagi.';
  end if;
  if p_pin is not null and extensions.crypt(p_pin, r.pin_hash) = r.pin_hash then
    if r.gagal <> 0 then update public.sk_paket set gagal = 0 where kode = r.kode; end if;
    return null;
  end if;
  if r.gagal + 1 >= 8 then
    update public.sk_paket set gagal = 0, kunci_sampai = now() + interval '10 minutes' where kode = r.kode;
  else
    update public.sk_paket set gagal = r.gagal + 1 where kode = r.kode;
  end if;
  perform pg_sleep(1);
  return 'PIN guru salah.';
end $$;

-- guru membuat paket baru -> kode 5 huruf
create or replace function public.sk_buat(p_judul text, p_pin text, p_data jsonb)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare v_err text := public.sk_cek_data(p_judul, p_data);
        v_abc text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
        v_kode text; i int; n int := 0;
begin
  if v_err is not null then return jsonb_build_object('ok', false, 'pesan', v_err); end if;
  if p_pin is null or p_pin !~ '^[0-9]{4,8}$' then
    return jsonb_build_object('ok', false, 'pesan', 'PIN guru harus 4–8 angka.');
  end if;
  loop
    v_kode := '';
    for i in 1..5 loop
      v_kode := v_kode || substr(v_abc, 1 + floor(random() * length(v_abc))::int, 1);
    end loop;
    exit when not exists (select 1 from public.sk_paket where kode = v_kode);
    n := n + 1;
    if n > 20 then return jsonb_build_object('ok', false, 'pesan', 'Gagal membuat kode, coba lagi.'); end if;
  end loop;
  insert into public.sk_paket(kode, judul, data, pin_hash)
  values (v_kode, btrim(p_judul), p_data, extensions.crypt(p_pin, extensions.gen_salt('bf')));
  return jsonb_build_object('ok', true, 'kode', v_kode);
end $$;

-- guru mengubah paket
create or replace function public.sk_ubah(p_kode text, p_pin text, p_judul text, p_data jsonb)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare v_err text := public.sk_cek_data(p_judul, p_data);
begin
  if v_err is not null then return jsonb_build_object('ok', false, 'pesan', v_err); end if;
  v_err := public.sk_cek_pin(p_kode, p_pin);
  if v_err is not null then return jsonb_build_object('ok', false, 'pesan', v_err); end if;
  update public.sk_paket set judul = btrim(p_judul), data = p_data, diperbarui = now()
  where kode = upper(btrim(p_kode));
  return jsonb_build_object('ok', true, 'kode', upper(btrim(p_kode)));
end $$;

-- guru membuka paket untuk diedit (perlu PIN)
create or replace function public.sk_buka_guru(p_kode text, p_pin text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare v_err text := public.sk_cek_pin(p_kode, p_pin); r public.sk_paket%rowtype;
begin
  if v_err is not null then return jsonb_build_object('ok', false, 'pesan', v_err); end if;
  select * into r from public.sk_paket where kode = upper(btrim(p_kode));
  return jsonb_build_object('ok', true, 'kode', r.kode, 'judul', r.judul, 'data', r.data,
                            'diperbarui', r.diperbarui, 'dibuka', r.dibuka);
end $$;

-- guru menghapus paket
create or replace function public.sk_hapus(p_kode text, p_pin text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare v_err text := public.sk_cek_pin(p_kode, p_pin);
begin
  if v_err is not null then return jsonb_build_object('ok', false, 'pesan', v_err); end if;
  delete from public.sk_paket where kode = upper(btrim(p_kode));
  return jsonb_build_object('ok', true);
end $$;

-- murid membuka paket dengan kode (tanpa login)
create or replace function public.sk_ambil(p_kode text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare r public.sk_paket%rowtype;
begin
  update public.sk_paket set dibuka = dibuka + 1 where kode = upper(btrim(p_kode)) returning * into r;
  if not found then return jsonb_build_object('ok', false, 'pesan', 'Kode paket tidak ditemukan. Periksa lagi hurufnya.'); end if;
  return jsonb_build_object('ok', true, 'kode', r.kode, 'judul', r.judul, 'data', r.data, 'diperbarui', r.diperbarui);
end $$;

revoke all on function public.sk_cek_data(text, jsonb) from public, anon, authenticated;
revoke all on function public.sk_cek_pin(text, text) from public, anon, authenticated;
revoke all on function public.sk_buat(text, text, jsonb) from public;
revoke all on function public.sk_ubah(text, text, text, jsonb) from public;
revoke all on function public.sk_buka_guru(text, text) from public;
revoke all on function public.sk_hapus(text, text) from public;
revoke all on function public.sk_ambil(text) from public;
grant execute on function public.sk_buat(text, text, jsonb) to anon, authenticated;
grant execute on function public.sk_ubah(text, text, text, jsonb) to anon, authenticated;
grant execute on function public.sk_buka_guru(text, text) to anon, authenticated;
grant execute on function public.sk_hapus(text, text) to anon, authenticated;
grant execute on function public.sk_ambil(text) to anon, authenticated;
