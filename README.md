# e-Bayar PBB-P2 — Tes Take-Home Data Engineer

Pipeline batch untuk data pembayaran PBB-P2 online di lingkungan BPKD (data dan
aturan dalam repo ini fiktif). Saat ini pipeline baru memuat ekspor e-Bayar dan
menghitung penerimaan harian per kecamatan, dan hasilnya belum bisa dipercaya.
Tugas kamu membuat pipeline ini **benar, inkremental, dan aman dijalankan
ulang**, lalu menambahkan **rekonsiliasi dengan file settlement bank**.

Kamu **boleh dan diharapkan memakai AI coding assistant**. Yang kami nilai
adalah hasil akhirnya dan cara kamu mengarahkan AI: ketelitian, kebenaran,
dan kode yang mudah dirawat.

## Tugas

Penuhi `docs/requirements.md` (sumber kebenaran), dengan format input di
`docs/format-export-ebayar.md` dan `docs/format-file-bank.md`:

1. Tabel `file_masuk`: registry file yang sudah diproses (inkremental, idempoten,
   file tidak valid ditolak seluruhnya).
2. Tabel `rekon_transaksi`: rekonsiliasi per NTPD antara e-Bayar dan bank.
3. Tabel `penerimaan_harian` yang benar.

Ketentuan:

- Baca **seluruh** dokumen di `docs/`. Format file dari sistem lain punya
  detail yang mudah terlewat.
- Perintah `ebayar-pipeline run --input <folder>`, env `DATABASE_URL`, dan
  kolom tabel output adalah **kontrak**; jangan diubah.
- Tulis test untuk perilaku yang kamu buat.
- Jika menemukan hal yang tidak jelas atau saling bertentangan, ambil keputusan
  yang bisa kamu pertanggungjawabkan dan **catat di `DECISIONS.md`**.
- Catat prompt penting dan koreksi yang kamu lakukan terhadap AI di `AI_LOG.md`.
- Commit secara bertahap (jangan satu commit besar di akhir).

Waktu pengerjaan 3 jam, sesuai sesi tes (Sesi I, pukul 09.00–12.00 WIB).

## Setup

Kebutuhan: Python 3.12+, [uv](https://docs.astral.sh/uv/), Docker (atau Podman) dengan Compose.

```bash
make db-up        # PostgreSQL di 127.0.0.1:5434
uv sync           # buat .venv dan pasang dependency
make test         # semua test (butuh database dari langkah di atas)
make lint         # ruff
make run          # jalankan pipeline pada docs/contoh-input
psql postgres://ebayar:ebayar-dev@127.0.0.1:5434/ebayar -c 'TABLE penerimaan_harian'
```

`docs/contoh-input/` berisi contoh file dua hari. Jangan berasumsi semua kasus
ada di contoh itu.

## Struktur

```
src/ebayar_pipeline/
  cli.py            entry point `ebayar-pipeline`
  pipeline.py       alur satu run: migrasi, master, ekspor, tabel output
  parse_ebayar.py   baca ekspor e-Bayar (JSON Lines)
  parse_master.py   baca master/kecamatan.csv
  db.py             koneksi dan migrasi (migrations/*.sql, berurutan nama file)
  wib.py            helper tanggal WIB
  migrations/       skema SQL
tests/              unit test + integration test (schema PostgreSQL kosong per test)
docs/               requirements, format file, contoh input
```

## Pengumpulan

1. Commit semua pekerjaanmu.
2. Zip **seluruh folder repo ini, termasuk folder tersembunyi `.git`** (riwayat
   commit ikut dinilai), tanpa `node_modules/` dan `.venv/`. Buka zip-nya dan
   pastikan folder `.git` ada di dalamnya.
3. Beri nama `P-xxxx_data-engineer.zip` (P-xxxx = nomor ujianmu di lampiran
   pengumuman), lalu unggah lewat Google Form
   *Unggah Jawaban — Sesi I* paling lambat **12.15 WIB**. Waktu kirim di Google Form yang menjadi acuan.

Yang dinilai: kode, test, `DECISIONS.md`, dan `AI_LOG.md` yang sudah diisi. Setelah itu ada sesi live 35 menit untuk membahas keputusanmu dan mengerjakan perubahan kecil bersama.
