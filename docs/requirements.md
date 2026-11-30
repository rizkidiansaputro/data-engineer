# Requirements — Rekonsiliasi & Penerimaan Harian e-Bayar PBB-P2

Versi 1.2 · Pemilik: Bidang Perbendaharaan BPKD (fiktif, untuk keperluan tes)

Dokumen ini adalah sumber kebenaran. Format file input dijelaskan di
`format-export-ebayar.md` dan `format-file-bank.md`. Jika kode di repo
berbeda dengan dokumen ini, ikuti dokumen ini dan catat perbedaannya di
`DECISIONS.md`.

## 1. Konteks

Setiap pembayaran PBB-P2 di e-Bayar menghasilkan NTPD dan disetorkan
melalui Bank Mitra. Bidang Perbendaharaan membutuhkan:

1. **Rekonsiliasi per transaksi**: apakah setiap pembayaran di e-Bayar
   tercatat di settlement bank dengan nominal yang sama, dan sebaliknya.
2. **Penerimaan harian per kecamatan** untuk dashboard pimpinan.

Pipeline berjalan sebagai batch setelah file bank masuk (sekitar pukul
23.00 WIB) dan **boleh dijalankan ulang kapan saja**, termasuk oleh operator
yang tidak tahu apakah run sebelumnya sudah selesai.

## 2. Aturan umum

- Semua nominal dalam **Rupiah penuh** (bilangan bulat).
- **Tanggal bisnis = tanggal kalender WIB (Asia/Jakarta, UTC+7)**. Server dan
  database berjalan dalam UTC.
- NTPD dibandingkan setelah spasi di awal/akhir dibuang.

## 3. Menjalankan pipeline (kontrak, jangan diubah)

```bash
uv run ebayar-pipeline run --input <folder>
```

- Koneksi dari env `DATABASE_URL`. Semua tabel dibuat di **schema default
  koneksi** (`search_path`); jangan menulis nama schema di SQL.
- Pipeline membuat/memperbarui tabelnya sendiri (migrasi) saat dijalankan.
- `<folder>` berisi subfolder `ebayar/`, `bank/`, dan `master/`. Subfolder
  boleh kosong atau tidak ada.
- **Inkremental:** setiap file input diproses **satu kali**, dikenali dari
  nama filenya. File baru di folder yang sama diproses pada run berikutnya.
- **Idempoten:** menjalankan ulang dengan input yang sama tidak mengubah
  isi tabel output.
- File yang tidak valid **ditolak seluruhnya**: tidak ada baris dari file itu
  yang dipakai. Penolakan dicatat di `file_masuk` beserta alasannya, lalu
  pipeline lanjut ke file berikutnya.
- Exit code `0` jika run selesai (termasuk bila ada file ditolak); bukan `0`
  untuk kegagalan yang menghentikan run (mis. database tidak bisa dihubungi).
- `master/kecamatan.csv` dibaca ulang setiap run dan tidak dicatat di
  `file_masuk`.

## 4. Tabel output (kontrak, jangan diubah)

Kolom di bawah wajib ada dengan nama dan arti yang sama. Tabel lain
(staging, dsb.) bebas.

### `file_masuk` — satu baris per file e-Bayar/bank yang pernah dilihat

| Kolom | Tipe | Arti |
| --- | --- | --- |
| `nama_file` | text, PK | Nama file tanpa folder, mis. `SETTLE_20260820.csv` |
| `sumber` | text | `EBAYAR` atau `BANK` |
| `status` | text | `DIMUAT`, `DITOLAK`, atau `DIGANTI` (file bank yang digantikan revisi) |
| `jumlah_baris` | integer | Jumlah baris data yang dimuat dari file itu (0 jika ditolak) |
| `alasan` | text | Alasan penolakan; `NULL` jika tidak ditolak |

### `rekon_transaksi` — satu baris per NTPD dari kedua sumber

| Kolom | Tipe | Arti |
| --- | --- | --- |
| `ntpd` | text, PK | NTPD |
| `kode_bayar` | text | Kode bayar (dari e-Bayar; dari bank jika tidak ada di e-Bayar) |
| `tanggal_wib` | date | Tanggal WIB pembayaran (dari e-Bayar; dari bank jika tidak ada di e-Bayar) |
| `nominal_ebayar` | bigint | `total_bayar` di e-Bayar; `NULL` jika tidak ada |
| `nominal_bank` | bigint | `NOMINAL` baris `SUKSES` di bank; `NULL` jika tidak ada |
| `status_rekon` | text | Lihat di bawah |

`status_rekon`, dicek berurutan:

1. `REVERSAL` — bank mengirim baris `REVERSAL` untuk NTPD ini.
2. `COCOK` — ada di kedua sumber dan nominalnya sama.
3. `SELISIH_NOMINAL` — ada di kedua sumber, nominal berbeda.
4. `TIDAK_ADA_DI_EBAYAR` — hanya ada di bank.
5. `TIDAK_ADA_DI_BANK` — hanya ada di e-Bayar, dan file bank yang
   seharusnya memuat transaksi itu (lihat `format-file-bank.md` §3) sudah dimuat.
6. `MENUNGGU_BANK` — hanya ada di e-Bayar, dan file bank itu belum dimuat.

### `penerimaan_harian` — penerimaan per tanggal WIB per kecamatan

| Kolom | Tipe | Arti |
| --- | --- | --- |
| `tanggal_wib` | date | Tanggal WIB pembayaran |
| `kode_kecamatan` | text | 7 digit: provinsi (2) + kabupaten/kota (2) + kecamatan (3), diambil dari NOP |
| `nama_kecamatan` | text | Dari `master/kecamatan.csv`; `NULL` jika kode tidak ada di master |
| `jumlah_transaksi` | integer | Jumlah pembayaran |
| `pokok`, `potongan`, `denda`, `total_bayar` | bigint | Jumlah masing-masing komponen |

PK (`tanggal_wib`, `kode_kecamatan`). Sumbernya pembayaran di e-Bayar
(apa pun status rekonnya). Pembayaran yang di-reversal bank bukan
penerimaan.
