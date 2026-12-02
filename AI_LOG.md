<!-- # AI_LOG.md

Ringkasan cara kamu bekerja dengan AI. Tidak perlu menyalin semua percakapan;
cukup bagian yang penting.

## Tools yang dipakai

- (mis. Claude Code / Cursor / Copilot / ChatGPT, beserta model jika tahu)

## Prompt penting

| # | Tujuan | Ringkasan prompt | Hasil |
| --- | --- | --- | --- |
| 1 | | | |

## Koreksi terhadap AI

Kapan output AI salah, kurang, atau tidak sesuai pola repo, dan bagaimana
kamu mengetahuinya serta memperbaikinya.

| # | Apa yang salah dari AI | Bagaimana kamu tahu | Perbaikan |
| --- | --- | --- | --- |
| 1 | | | | -->


### AI_LOG.md 

#### Tools yang dipakai 
* Gemini Notebook / AI Coding Assistant (Gemini 2.5) 

#### Prompt penting | # | Tujuan | Ringkasan prompt | Hasil | 
|---|---|---|---| 
| 1 | Arsitektur &amp; Parsing | Minta dibuatkan logika parsing e-Bayar, Bank CSV (dengan BOM), dan migrasi SQL inkremental | Struktur modul Python dan SQL yang modular | 
| 2 | Logika Rekonsiliasi | Minta pemetaan urutan status rekon (REVERSAL, COCOK, SELISIH_NOMINAL, TIDAK_ADA_DI_BANK, MENUNGGU_BANK) | Fungsi recalculate_rekon_transaksi yang tepat | 

#### Koreksi terhadap AI 
| # | Apa yang salah dari AI | Bagaimana kamu tahu | Perbaikan | 
|---|---|---|---| 
| 1 | Menggunakan `schema.tabel` pada perintah SQL | Peringatan di `requirements.md` §3 ("jangan menulis nama schema di SQL") | Menghapus prefiks schema dan hanya memakai nama tabel murni | 
| 2 | Menggunakan tanggal kalender biasa tanpa memperhatikan cut-off 23:00 WIB | Pengecekan terhadap `format-file-bank.md` §3 | Menambahkan fungsi `get_target_bank_file()` pada `wib.py` |