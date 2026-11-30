import logging
from pathlib import Path

import psycopg

from . import db
from .parse_ebayar import parse_ebayar
from .parse_master import parse_kecamatan

log = logging.getLogger(__name__)

_PENERIMAAN = """
INSERT INTO penerimaan_harian (tanggal_wib, kode_kecamatan, nama_kecamatan, jumlah_transaksi,
                               pokok, potongan, denda, total_bayar)
WITH per_kecamatan AS (
    SELECT tanggal_wib, substr(nop, 1, 7) AS kode_kecamatan, count(*) AS jumlah_transaksi,
           sum(pokok) AS pokok, sum(potongan) AS potongan, sum(denda) AS denda, sum(total_bayar) AS total_bayar
    FROM stg_ebayar
    GROUP BY tanggal_wib, substr(nop, 1, 7)
)
SELECT p.tanggal_wib, p.kode_kecamatan,
       (SELECT k.nama_kecamatan FROM kecamatan k
        WHERE k.kode_kecamatan = substr(p.kode_kecamatan, 5, 3)
        ORDER BY k.kode_kabupaten LIMIT 1),
       p.jumlah_transaksi, p.pokok, p.potongan, p.denda, p.total_bayar
FROM per_kecamatan p
"""


def _muat_master(conn: psycopg.Connection, input_dir: Path) -> None:
    path = input_dir / "master" / "kecamatan.csv"
    if not path.is_file():
        return
    rows = parse_kecamatan(path.read_text(encoding="utf-8"))
    with conn.transaction():
        conn.execute("DELETE FROM kecamatan")
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO kecamatan (kode_provinsi, kode_kabupaten, kode_kecamatan, nama_kecamatan)"
                " VALUES (%s, %s, %s, %s)",
                [(k.kode_provinsi, k.kode_kabupaten, k.kode_kecamatan, k.nama_kecamatan) for k in rows],
            )


def _muat_ebayar(conn: psycopg.Connection, path: Path) -> int:
    rows = parse_ebayar(path.read_text(encoding="utf-8").splitlines())
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO stg_ebayar (ntpd, kode_bayar, nop, tahun_pajak, kode_insentif, pokok, potongan,"
            " denda, total_bayar, dibayar_pada, tanggal_wib, kanal)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [
                (
                    r.ntpd,
                    r.kode_bayar,
                    r.nop,
                    r.tahun_pajak,
                    r.kode_insentif,
                    r.pokok,
                    r.potongan,
                    r.denda,
                    r.total_bayar,
                    r.dibayar_pada,
                    r.tanggal_wib,
                    r.kanal,
                )
                for r in rows
            ],
        )
    return len(rows)


def run(conn: psycopg.Connection, input_dir: Path) -> int:
    """Muat semua file ekspor e-Bayar lalu hitung ulang penerimaan_harian. Mengembalikan jumlah file."""
    if not input_dir.is_dir():
        raise FileNotFoundError(f"folder input tidak ada: {input_dir}")
    db.migrate(conn)
    _muat_master(conn, input_dir)

    files = sorted((input_dir / "ebayar").glob("pembayaran_*.jsonl")) if (input_dir / "ebayar").is_dir() else []
    for path in files:
        n = _muat_ebayar(conn, path)
        log.info("%s: %d baris", path.name, n)

    with conn.transaction():
        conn.execute("DELETE FROM penerimaan_harian")
        conn.execute(_PENERIMAAN)
    return len(files)
