# Spesifikasi File Settlement — Bank Mitra (fiktif)

Versi 2.1. Dokumen dari Bank Mitra untuk mitra pemerintah daerah.

## 1. Nama file dan revisi

- File harian: `SETTLE_YYYYMMDD.csv`, di folder `bank/`.
- Jika ada koreksi, bank mengirim **file revisi** `SETTLE_YYYYMMDD_R1.csv`,
  `SETTLE_YYYYMMDD_R2.csv`, dan seterusnya. File revisi **menggantikan
  seluruh isi** file sebelumnya untuk tanggal yang sama (file asli dan
  revisi dengan nomor lebih kecil). Revisi bisa datang beberapa hari
  kemudian.

## 2. Format

- Encoding UTF-8 **dengan BOM**, akhir baris CRLF, pemisah `;`.
- Baris pertama header, persis:
  `NO;TGL_TRANSAKSI;JAM_TRANSAKSI;NTPD;KODE_BAYAR;NOMINAL;STATUS`
- Baris terakhir **trailer**: `TOTAL;<jumlah baris data>;<jumlah NOMINAL baris berstatus SUKSES>`

| Kolom | Format | Keterangan |
| --- | --- | --- |
| `NO` | angka | Nomor urut baris dalam file |
| `TGL_TRANSAKSI` | `dd/mm/yyyy` | Tanggal transaksi (WIB) |
| `JAM_TRANSAKSI` | `HH:MM:SS` | Jam transaksi (WIB) |
| `NTPD` | teks | Rata kiri, bisa diakhiri spasi |
| `KODE_BAYAR` | 16 digit | |
| `NOMINAL` | angka dengan pemisah ribuan titik, mis. `1.500.000` | Rupiah, tanpa desimal |
| `STATUS` | `SUKSES` atau `REVERSAL` | `REVERSAL` = pembatalan transaksi sebelumnya; `NTPD` dan `NOMINAL` sama dengan transaksi aslinya |

Angka di trailer tanpa pemisah ribuan. File yang trailernya tidak ada atau
tidak cocok dengan isinya **tidak boleh diproses**.

## 3. Periode (cut-off)

Hari bank ditutup pukul **23.00 WIB**. File `SETTLE_YYYYMMDD` berisi
transaksi dari **23.00.00 WIB hari sebelumnya** sampai **22.59.59 WIB
tanggal YYYYMMDD**. Transaksi pukul 23.30 WIB tanggal 19 ada di file
tanggal 20, dengan `TGL_TRANSAKSI` 19.

Baris `REVERSAL` dikirim di file hari terjadinya pembatalan, yang bisa
berbeda dengan file transaksi aslinya.

## Contoh

```
NO;TGL_TRANSAKSI;JAM_TRANSAKSI;NTPD;KODE_BAYAR;NOMINAL;STATUS
1;19/08/2026;23:30:05;NTPD2608190000009  ;3175000000000009;2.500.000;SUKSES
2;20/08/2026;10:15:02;NTPD2608200000001  ;3175000000000001;1.000.000;SUKSES
TOTAL;2;3500000
```
