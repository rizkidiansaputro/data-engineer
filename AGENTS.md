# AGENTS.md

Panduan untuk AI coding assistant dan manusia yang bekerja di repo ini.

## Perintah

```bash
make db-up   # jalankan PostgreSQL lokal
make test    # pytest (butuh database; setiap test memakai schema kosong sendiri)
make lint    # ruff check + ruff format --check
make run     # pipeline pada docs/contoh-input
```

Semua test harus hijau dan `make lint` bersih sebelum commit.

## Konvensi

- Kode, nama identifier, dan komentar dalam bahasa Inggris atau Indonesia,
  konsisten dengan file di sekitarnya; istilah domain tetap Bahasa Indonesia
  (`pembayaran`, `pokok`, `denda`, `kecamatan`). Pesan log/error untuk
  operator dalam Bahasa Indonesia.
- Uang dalam `int` Rupiah penuh di Python dan `bigint` di PostgreSQL. Jangan
  memakai `float` atau `numeric` berdesimal untuk uang.
- Waktu selalu timezone-aware. Tanggal bisnis dihitung dengan helper di
  `wib.py`, bukan dengan `.date()` langsung.
- Parsing file terpisah dari akses database: modul `parse_*` tidak
  meng-import `psycopg`.
- SQL memakai parameter (`%s`), tidak pernah string formatting dari isi file.
  Jangan menulis nama schema di SQL (lihat requirements §3).
- Perubahan skema = file migrasi baru di `src/ebayar_pipeline/migrations/`
  dengan nomor berikutnya. Jangan mengubah migrasi yang sudah ada: migrasi
  `001` sudah berjalan di server produksi.
- Integration test memakai fixture `db_url` dari `tests/conftest.py`.

## Larangan

- Jangan mengubah, menghapus, atau men-skip test yang sudah ada agar lulus.
  Jika menurutmu sebuah test salah, jelaskan di `DECISIONS.md`.
- Jangan menambah dependency tanpa alasan yang ditulis di `DECISIONS.md`.
- Jangan mengubah kontrak di requirements §3–§4 (perintah CLI, env
  `DATABASE_URL`, nama/arti kolom tabel output).
- Jangan commit `.env` atau kredensial.
