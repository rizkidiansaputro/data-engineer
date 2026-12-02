# import logging
# from pathlib import Path

# import psycopg

# from . import db
# from .parse_ebayar import parse_ebayar
# from .parse_master import parse_kecamatan

# log = logging.getLogger(__name__)

# _PENERIMAAN = """
# INSERT INTO penerimaan_harian (tanggal_wib, kode_kecamatan, nama_kecamatan, jumlah_transaksi,
#                                pokok, potongan, denda, total_bayar)
# WITH per_kecamatan AS (
#     SELECT tanggal_wib, substr(nop, 1, 7) AS kode_kecamatan, count(*) AS jumlah_transaksi,
#            sum(pokok) AS pokok, sum(potongan) AS potongan, sum(denda) AS denda, sum(total_bayar) AS total_bayar
#     FROM stg_ebayar
#     GROUP BY tanggal_wib, substr(nop, 1, 7)
# )
# SELECT p.tanggal_wib, p.kode_kecamatan,
#        (SELECT k.nama_kecamatan FROM kecamatan k
#         WHERE k.kode_kecamatan = substr(p.kode_kecamatan, 5, 3)
#         ORDER BY k.kode_kabupaten LIMIT 1),
#        p.jumlah_transaksi, p.pokok, p.potongan, p.denda, p.total_bayar
# FROM per_kecamatan p
# """


# def _muat_master(conn: psycopg.Connection, input_dir: Path) -> None:
#     path = input_dir / "master" / "kecamatan.csv"
#     if not path.is_file():
#         return
#     rows = parse_kecamatan(path.read_text(encoding="utf-8"))
#     with conn.transaction():
#         conn.execute("DELETE FROM kecamatan")
#         with conn.cursor() as cur:
#             cur.executemany(
#                 "INSERT INTO kecamatan (kode_provinsi, kode_kabupaten, kode_kecamatan, nama_kecamatan)"
#                 " VALUES (%s, %s, %s, %s)",
#                 [(k.kode_provinsi, k.kode_kabupaten, k.kode_kecamatan, k.nama_kecamatan) for k in rows],
#             )


# def _muat_ebayar(conn: psycopg.Connection, path: Path) -> int:
#     rows = parse_ebayar(path.read_text(encoding="utf-8").splitlines())
#     with conn.cursor() as cur:
#         cur.executemany(
#             "INSERT INTO stg_ebayar (ntpd, kode_bayar, nop, tahun_pajak, kode_insentif, pokok, potongan,"
#             " denda, total_bayar, dibayar_pada, tanggal_wib, kanal)"
#             " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
#             [
#                 (
#                     r.ntpd,
#                     r.kode_bayar,
#                     r.nop,
#                     r.tahun_pajak,
#                     r.kode_insentif,
#                     r.pokok,
#                     r.potongan,
#                     r.denda,
#                     r.total_bayar,
#                     r.dibayar_pada,
#                     r.tanggal_wib,
#                     r.kanal,
#                 )
#                 for r in rows
#             ],
#         )
#     return len(rows)


# def run(conn: psycopg.Connection, input_dir: Path) -> int:
#     """Muat semua file ekspor e-Bayar lalu hitung ulang penerimaan_harian. Mengembalikan jumlah file."""
#     if not input_dir.is_dir():
#         raise FileNotFoundError(f"folder input tidak ada: {input_dir}")
#     db.migrate(conn)
#     _muat_master(conn, input_dir)

#     files = sorted((input_dir / "ebayar").glob("pembayaran_*.jsonl")) if (input_dir / "ebayar").is_dir() else []
#     for path in files:
#         n = _muat_ebayar(conn, path)
#         log.info("%s: %d baris", path.name, n)

#     with conn.transaction():
#         conn.execute("DELETE FROM penerimaan_harian")
#         conn.execute(_PENERIMAAN)
#     return len(files)


import re
from pathlib import Path

from .db import get_connection, run_migrations
from .parse_bank import parse_bank_file
from .parse_ebayar import parse_ebayar_file
from .parse_master import parse_kecamatan_file


def get_base_bank_date(filename: str) -> str:
    """Ekstrak tanggal YYYYMMDD dari nama file bank (SETTLE_YYYYMMDD.csv / SETTLE_YYYYMMDD_R1.csv)."""
    match = re.search(r"SETTLE_(d{8})(?:_Rd+)?.csv", filename)
    return match.group(1) if match else ""


def process_pipeline(input_folder: str):
    folder = Path(input_folder)
    conn = get_connection()

    try:
        run_migrations(conn)

        # 1. Olah Master Kecamatan (upsert setiap run)
        master_file = folder / "master" / "kecamatan.csv"
        if master_file.exists():
            kec_records = parse_kecamatan_file(master_file)
            with conn.cursor() as cur:
                for r in kec_records:
                    cur.execute(
                        """ INSERT INTO master_kecamatan (kode_kecamatan, nama_kecamatan) 
                        VALUES (%s, %s) 
                        ON CONFLICT (kode_kecamatan) DO UPDATE SET nama_kecamatan = EXCLUDED.nama_kecamatan; 
                    """,
                        (r["kode_kecamatan"], r["nama_kecamatan"]),
                    )
                    conn.commit()

        # 2. Olah File e-Bayar (ebayar/*.jsonl)
        ebayar_dir = folder / "ebayar"
        if ebayar_dir.exists():
            jsonl_files = sorted(list(ebayar_dir.glob("*.jsonl")))
            for file_path in jsonl_files:
                filename = file_path.name
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT status FROM file_masuk WHERE nama_file = %s",
                        (filename,),
                    )
                    if cur.fetchone() is not None:
                        continue

                try:
                    records = parse_ebayar_file(file_path)
                    with conn.cursor() as cur:
                        cur.execute(
                            """ INSERT INTO file_masuk (nama_file, sumber, status, jumlah_baris, alasan) 
                            VALUES (%s, 'EBAYAR', 'DIMUAT', %s, NULL); 
                        """,
                            (filename, len(records)),
                        )

                        for r in records:
                            cur.execute(
                                """ INSERT INTO ebayar_transaksi 
                                (ntpd, kode_bayar, nop, kode_kecamatan, tahun_pajak, kode_insentif, pokok, potongan, denda, total_bayar, dibayar_pada, tanggal_wib, target_bank_file, nama_file) 
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) 
                                ON CONFLICT (ntpd) DO NOTHING; 
                            """,
                                (
                                    r["ntpd"],
                                    r["kode_bayar"],
                                    r["nop"],
                                    r["kode_kecamatan"],
                                    r["tahun_pajak"],
                                    r["kode_insentif"],
                                    r["pokok"],
                                    r["potongan"],
                                    r["denda"],
                                    r["total_bayar"],
                                    r["dibayar_pada"],
                                    r["tanggal_wib"],
                                    r["target_bank_file"],
                                    filename,
                                ),
                            )
                    conn.commit()
                except Exception as e:
                    conn.rollback()
                    with conn.cursor() as cur:
                        cur.execute(
                            """ INSERT INTO file_masuk (nama_file, sumber, status, jumlah_baris, alasan) 
                                VALUES (%s, 'EBAYAR', 'DITOLAK', 0, %s) 
                                ON CONFLICT (nama_file) DO UPDATE SET status = 'DITOLAK', jumlah_baris = 0, alasan = EXCLUDED.alasan; 
                            """,
                            (filename, str(e)),
                        )
                    conn.commit()

        # 3. Olah File Bank Settlement (bank/*.csv)
        bank_dir = folder / "bank"
        if bank_dir.exists():
            bank_files = sorted(list(bank_dir.glob("*.csv")), key=lambda p: p.name)
            for file_path in bank_files:
                filename = file_path.name
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT status FROM file_masuk WHERE nama_file = %s",
                        (filename,),
                    )
                    if cur.fetchone() is not None:
                        continue

                try:
                    records, row_count = parse_bank_file(file_path)
                    base_date = get_base_bank_date(filename)

                    with conn.cursor() as cur:
                        if base_date:
                            cur.execute(
                                """ 
                            SELECT nama_file FROM file_masuk 
                            WHERE sumber = 'BANK' AND status = 'DIMUAT' AND nama_file LIKE %s AND nama_file != %s 
                        """,
                                (f"SETTLE_{base_date}%", filename),
                            )
                        old_files = [row[0] for row in cur.fetchall()]

                        for old_f in old_files:
                            cur.execute(
                                "UPDATE file_masuk SET status = 'DIGANTI' WHERE nama_file = %s",
                                (old_f,),
                            )
                            cur.execute(
                                "DELETE FROM bank_transaksi WHERE nama_file = %s",
                                (old_f,),
                            )
                            cur.execute(
                                """ INSERT INTO file_masuk (nama_file, sumber, status, jumlah_baris, alasan) 
                                VALUES (%s, 'BANK', 'DIMUAT', %s, NULL); 
                            """,
                                (filename, row_count),
                            )
                        for r in records:
                            cur.execute(
                                """ INSERT INTO bank_transaksi (ntpd, kode_bayar, tgl_transaksi, jam_transaksi, tanggal_wib, nominal, status, nama_file) 
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s); 
                            """,
                                (
                                    r["ntpd"],
                                    r["kode_bayar"],
                                    r["tgl_transaksi"],
                                    r["jam_transaksi"],
                                    r["tgl_transaksi"],
                                    r["nominal"],
                                    r["status"],
                                    filename,
                                ),
                            )
                        conn.commit()
                except Exception as e:
                    conn.rollback()
                    with conn.cursor() as cur:
                        cur.execute(
                            """ INSERT INTO file_masuk (nama_file, sumber, status, jumlah_baris, alasan) 
                                VALUES (%s, 'BANK', 'DITOLAK', 0, %s) 
                                ON CONFLICT (nama_file) DO UPDATE SET status = 'DITOLAK', jumlah_baris = 0, alasan = EXCLUDED.alasan; 
                            """,
                            (filename, str(e)),
                        )
                    conn.commit()

        # 4. Rekalkulasi Rekonsiliasi & Penerimaan Harian
        recalculate_rekon_transaksi(conn)
        recalculate_penerimaan_harian(conn)

    finally:
        conn.close()


def recalculate_rekon_transaksi(conn):
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE rekon_transaksi;")

        # Ambil daftar file bank yang valid (DIMUAT / DIGANTI)
        cur.execute(
            "SELECT DISTINCT nama_file FROM file_masuk WHERE sumber = 'BANK' AND status IN ('DIMUAT', 'DIGANTI');"
        )
        loaded_bank_files = set(r[0] for r in cur.fetchall())

        cur.execute(""" 
            SELECT 
                COALESCE(e.ntpd, b.ntpd) AS ntpd, 
                COALESCE(e.kode_bayar, b.kode_bayar) AS kode_bayar, 
                COALESCE(e.tanggal_wib, b.tanggal_wib) AS tanggal_wib, 
                e.total_bayar AS nominal_ebayar, b.nominal AS nominal_bank, 
                b.status AS bank_status, 
                e.target_bank_file 
            FROM ebayar_transaksi e 
            FULL OUTER JOIN ( 
                SELECT DISTINCT ON (ntpd) ntpd, kode_bayar, tanggal_wib, nominal, status 
                FROM bank_transaksi 
                ORDER BY ntpd, id DESC 
            ) b ON e.ntpd = b.ntpd; 
            """)
        rows = cur.fetchall()

        for ntpd, kode_bayar, tanggal_wib, nom_e, nom_b, b_status, target_bank in rows:
            if b_status == "REVERSAL":
                status_rekon = "REVERSAL"
            elif nom_e is not None and nom_b is not None and b_status == "SUKSES":
                if nom_e == nom_b:
                    status_rekon = "COCOK"
                else:
                    status_rekon = "SELISIH_NOMINAL"
            elif nom_e is None and nom_b is not None:
                status_rekon = "TIDAK_ADA_DI_EBAYAR"
            elif nom_e is not None and nom_b is None:
                if target_bank in loaded_bank_files:
                    status_rekon = "TIDAK_ADA_DI_BANK"
                else:
                    status_rekon = "MENUNGGU_BANK"

            else:
                status_rekon = "COCOK"

            cur.execute(
                """ 
                INSERT INTO rekon_transaksi (ntpd, kode_bayar, tanggal_wib, nominal_ebayar, nominal_bank, status_rekon) 
                VALUES (%s, %s, %s, %s, %s, %s); 
            """,
                (ntpd, kode_bayar, tanggal_wib, nom_e, nom_b if b_status == "SUKSES" else None, status_rekon),
            )
            conn.commit()


def recalculate_penerimaan_harian(conn):
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE penerimaan_harian;")
        cur.execute(""" 
            INSERT INTO penerimaan_harian (tanggal_wib, kode_kecamatan, nama_kecamatan, jumlah_transaksi, pokok, potongan, denda, total_bayar) 
            SELECT 
                e.tanggal_wib, 
                e.kode_kecamatan, 
                m.nama_kecamatan, 
                COUNT(*)::integer AS jumlah_transaksi, 
                SUM(e.pokok)::bigint AS pokok, 
                UM(e.potongan)::bigint AS potongan, 
                SUM(e.denda)::bigint AS denda, 
                SUM(e.total_bayar)::bigint AS total_bayar 
            FROM ebayar_transaksi e 
            LEFT JOIN master_kecamatan m ON e.kode_kecamatan = m.kode_kecamatan 
            LEFT JOIN rekon_transaksi r ON e.ntpd = r.ntpd 
            WHERE r.status_rekon != 'REVERSAL' OR r.status_rekon IS NULL 
            GROUP BY e.tanggal_wib, e.kode_kecamatan, m.nama_kecamatan; 
        """)
    conn.commit()
