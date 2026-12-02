# """Integration: pipeline.run terhadap PostgreSQL (butuh TEST_DATABASE_URL)."""

# import json
# from pathlib import Path

# import psycopg

# from ebayar_pipeline import pipeline


# def bayar(ntpd: str, dibayar_pada: str, total: int, nop: str) -> dict:
#     return {
#         "ntpd": ntpd,
#         "kode_bayar": "3171000000000001",
#         "nop": nop,
#         "tahun_pajak": 2026,
#         "kode_insentif": None,
#         "pokok": total,
#         "potongan": 0,
#         "denda": 0,
#         "total_bayar": total,
#         "dibayar_pada": dibayar_pada,
#         "kanal": "WEB",
#     }


# def test_penerimaan_per_tanggal_dan_kecamatan(db_url: str, tmp_path: Path) -> None:
#     (tmp_path / "master").mkdir()
#     (tmp_path / "master" / "kecamatan.csv").write_text(
#         "kode_provinsi,kode_kabupaten,kode_kecamatan,nama_kecamatann31,71,090,Tebetn31,71,100,Setiabudin"
#     )
#     (tmp_path / "ebayar").mkdir()
#     rows = [
#         bayar("N1", "2026-08-20T09:00:00+07:00", 1_000_000, "317109000300300050"),
#         bayar("N2", "2026-08-20T10:00:00+07:00", 500_000, "317109000300300051"),
#         bayar("N3", "2026-08-20T11:00:00+07:00", 250_000, "317110000100100020"),
#     ]
#     (tmp_path / "ebayar" / "pembayaran_20260820.jsonl").write_text("".join(json.dumps(r) + "n" for r in rows))

#     with psycopg.connect(db_url, autocommit=True) as conn:
#         pipeline.run(conn, tmp_path)
#         got = conn.execute(
#             "SELECT tanggal_wib::text, kode_kecamatan, nama_kecamatan, jumlah_transaksi, total_bayar"
#             " FROM penerimaan_harian ORDER BY kode_kecamatan"
#         ).fetchall()
#     assert got == [
#         ("2026-08-20", "3171090", "Tebet", 2, 1_500_000),
#         ("2026-08-20", "3171100", "Setiabudi", 1, 250_000),
#     ]


import pytest from pathlib 
import Path from ebayar_pipeline.parse_ebayar 
import clean_nop, parse_ebayar_file 
from ebayar_pipeline.wib import get_target_bank_file, parse_iso_datetime 


def test_clean_nop_valid(): 
    raw_nop = "31.75.050.003.003-0005.0" 
    assert clean_nop(raw_nop) == "317505000300300050" 
    
def test_clean_nop_invalid(): 
    with pytest.raises(ValueError): 
        clean_nop("12345") 
        
def test_target_bank_file_cutoff(): 
    # Jam 22:30 WIB -&gt; file bank tanggal sama 
    dt1 = parse_iso_datetime("2026-08-20T22:30:00+07:00") 
    assert get_target_bank_file(dt1) == "SETTLE_20260820.csv" 
    
    # Jam 23:15 WIB -&gt; file bank tanggal berikutnya 
    dt2 = parse_iso_datetime("2026-08-20T23:15:00+07:00") 
    assert get_target_bank_file(dt2) == "SETTLE_20260821.csv"