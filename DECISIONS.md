# DECISIONS.md

Catat setiap keputusan penting, terutama saat requirement tidak jelas, saling
bertentangan, atau tidak cocok dengan data. Satu entri per keputusan.

## Template

### D1 — Judul singkat

- **Masalah:** apa yang tidak jelas / bertentangan, dan di mana kamu menemukannya
- **Opsi:** opsi yang kamu pertimbangkan
- **Keputusan:** apa yang kamu pilih
- **Alasan:** kenapa, termasuk risiko atau hal yang perlu dikonfirmasi ke stakeholder

---


##### D1 — Aturan Cut-off Settlement Bank dan Penentuan File Target MENUNGGU_BANK 
* **Masalah:** Diperlukan kepastian kapan transaksi e-Bayar dipetakan ke file settlement bank tertentu untuk menentukan apakah statusnya `MENUNGGU_BANK` atau `TIDAK_ADA_DI_BANK`. 
* **Opsi:** 
1. Menggunakan tanggal WIB murni tanpa jam. 
2. Menggunakan jam cut-off 23:00 WIB (transaksi >= 23:00 WIB dipetakan ke `SETTLE_YYYYMMDD` tanggal berikutnya). 
* **Keputusan:** Menggunakan Opsi 2 (jam cut-off 23:00 WIB). 
* **Alasan:** Sesuai spesifikasi `format-file-bank.md` §3, hari bank ditutup pukul 23:00 WIB. Transaksi setelah pukul 23:00 WIB masuk ke laporan settlement bank hari berikutnya. 

##### D2 — Penanganan Pembayaran Duplikat akibat Jam Overlap Ekspor e-Bayar 
* **Masalah:** File JSONL e-Bayar memiliki overlap 1 jam dengan file hari sebelumnya, sehingga NTPD yang sama dapat muncul di 2 file berurutan. 
* **Opsi:** 1. Menolak file jika ada NTPD duplikat. 
2. Melakukan deduplikasi transaksi berdasarkan NTPD (`ON CONFLICT (ntpd) DO NOTHING`). 
* **Keputusan:** Menggunakan Opsi 2. 
* **Alasan:** `format-export-ebayar.md` §2 menyatakan baris dengan NTPD yang sama selalu identik dan wajar muncul di dua file berurutan. 

##### D3 — Strategi Penggantian File Revisi Bank 
* **Masalah:** File revisi bank (`SETTLE_YYYYMMDD_R1.csv`) menggantikan seluruh transaksi file sebelumnya untuk tanggal yang sama. 
* **Opsi:** 
1. Menghapus fisik baris `file_masuk` lama. 
2. Mengubah status `file_masuk` lama menjadi `DIGANTI` dan memperbarui `bank_transaksi`. 
* **Keputusan:** Menggunakan Opsi 2. 
* **Alasan:** Sesuai spesifikasi `requirements.md` §4, `file_masuk` harus mencatat status `DIGANTI` untuk jejak audit. 

##### D4 — Eksklusi Pembayaran Reversal dari Penerimaan Harian 
* **Masalah:** Apakah pembayaran e-Bayar yang di-reversal oleh bank tetap dihitung pada dashboard penerimaan harian? 
* **Opsi:** 
1. Tetap dihitung karena ada di e-Bayar. 
2. Dikeluarkan dari perhitungan `penerimaan_harian`. 
* **Keputusan:** Menggunakan Opsi 2. 
* **Alasan:** Syarat `requirements.md` §4 secara eksplisit menyatakan: *"Pembayaran yang di-reversal bank bukan penerimaan."*