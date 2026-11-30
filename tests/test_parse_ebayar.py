import json
from datetime import date

from ebayar_pipeline.parse_ebayar import parse_ebayar

BASE = {
    "ntpd": "NTPD1",
    "kode_bayar": "3175000000000001",
    "nop": "317505000300300050",
    "tahun_pajak": 2026,
    "kode_insentif": None,
    "pokok": 1000000,
    "potongan": 0,
    "denda": 0,
    "total_bayar": 1000000,
    "dibayar_pada": "2026-08-20T10:15:00+07:00",
    "kanal": "WEB",
}


def line(**changes: object) -> str:
    return json.dumps(BASE | changes)


def test_parses_a_payment() -> None:
    [p] = parse_ebayar([line()])
    assert p.ntpd == "NTPD1"
    assert p.total_bayar == 1000000
    assert p.kode_kecamatan == "3175050"
    assert p.tanggal_wib == date(2026, 8, 20)


def test_blank_lines_are_ignored() -> None:
    assert len(parse_ebayar(["", line(), "  "])) == 1
