# Format Ekspor Pembayaran e-Bayar

Disusun oleh tim e-Bayar (Pusdatin).

## 1. File

- Nama: `pembayaran_YYYYMMDD.jsonl`, satu file per hari, di folder `ebayar/`.
- Isi: JSON Lines, UTF-8, satu objek pembayaran per baris. Baris kosong
  diabaikan.

## 2. Periode dan duplikasi

Job ekspor berjalan setiap hari pukul 07.15 WIB. File `YYYYMMDD` berisi
pembayaran dengan `dibayar_pada` pada tanggal `YYYYMMDD` **menurut jam
server (UTC)**, ditambah **overlap 1 jam terakhir hari sebelumnya** untuk
menangkap transaksi yang terlambat di-commit.

Akibatnya satu pembayaran bisa muncul di dua file berurutan. Baris dengan
NTPD yang sama selalu identik.

## 3. Field

| Field | Tipe | Keterangan |
| --- | --- | --- |
| `ntpd` | string | Unik per pembayaran |
| `kode_bayar` | string | 16 digit |
| `nop` | string | NOP 18 digit. Data dari aplikasi versi lama tersimpan dengan format bertitik, mis. `31.75.050.003.003-0005.0` (= `317505000300300050`) |
| `tahun_pajak` | integer | |
| `kode_insentif` | string atau `null` | |
| `pokok`, `potongan`, `denda`, `total_bayar` | integer | Rupiah; `total_bayar = pokok − potongan + denda` |
| `dibayar_pada` | string | RFC 3339 dengan offset. Aplikasi versi baru menulis offset WIB (`2026-08-20T10:15:00+07:00`), versi lama menulis UTC (`2026-08-20T03:15:00Z`) |
| `kanal` | string | `WEB` atau `BANK` |

Struktur NOP: provinsi (2) · kabupaten/kota (2) · kecamatan (3) ·
kelurahan (3) · blok (3) · nomor urut (4) · jenis (1).

## 4. Validitas

File tidak valid jika ada baris yang bukan JSON objek, ada field wajib yang
hilang atau bertipe salah, NOP tidak menjadi 18 digit setelah titik dan
tanda hubung dibuang, atau `dibayar_pada` tanpa offset.

## Contoh

```json
{"ntpd":"NTPD2608200000001","kode_bayar":"3175000000000001","nop":"317505000300300050","tahun_pajak":2026,"kode_insentif":null,"pokok":1000000,"potongan":0,"denda":0,"total_bayar":1000000,"dibayar_pada":"2026-08-20T10:15:00+07:00","kanal":"WEB"}
```
