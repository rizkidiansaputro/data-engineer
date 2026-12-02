# import json
# import logging
# from collections.abc import Iterable
# from dataclasses import dataclass
# from datetime import date, datetime

# log = logging.getLogger(__name__)


# @dataclass(frozen=True)
# class Pembayaran:
#     ntpd: str
#     kode_bayar: str
#     nop: str
#     tahun_pajak: int
#     kode_insentif: str | None
#     pokok: int
#     potongan: int
#     denda: int
#     total_bayar: int
#     dibayar_pada: datetime
#     kanal: str

#     @property
#     def kode_kecamatan(self) -> str:
#         return self.nop[:7]

#     @property
#     def tanggal_wib(self) -> date:
#         # dibayar_pada dari e-Bayar sudah ditulis dalam WIB.
#         return self.dibayar_pada.date()


# def _parse_line(line: str) -> Pembayaran:
#     obj = json.loads(line)
#     return Pembayaran(
#         ntpd=obj["ntpd"].strip(),
#         kode_bayar=obj["kode_bayar"],
#         nop=obj["nop"],
#         tahun_pajak=obj["tahun_pajak"],
#         kode_insentif=obj["kode_insentif"],
#         pokok=obj["pokok"],
#         potongan=obj["potongan"],
#         denda=obj["denda"],
#         total_bayar=obj["total_bayar"],
#         dibayar_pada=datetime.fromisoformat(obj["dibayar_pada"]),
#         kanal=obj["kanal"],
#     )


# def parse_ebayar(lines: Iterable[str]) -> list[Pembayaran]:
#     rows = []
#     for no, line in enumerate(lines, 1):
#         if not line.strip():
#             continue
#         try:
#             rows.append(_parse_line(line))
#         except (ValueError, KeyError, TypeError, AttributeError) as e:
#             log.warning("baris %d dilewati: %s", no, e)
#     return rows


import json
import re
from pathlib import Path
from typing import Any

from .wib import get_target_bank_file, get_wib_date_str, parse_iso_datetime


def clean_nop(raw_nop: str) -> str:
    """Membersihkan NOP dan memvalidasi panjang 18 digit."""
    cleaned = re.sub(r"[.-]", "", str(raw_nop).strip())
    if len(cleaned) != 18 or not cleaned.isdigit():
        raise ValueError(f"NOP tidak valid setelah dibersihkan (harus 18 digit): '{raw_nop}'")
    return cleaned


def parse_ebayar_file(file_path: Path) -> list[dict[str, Any]]:
    """
    Membaca dan memvalidasi file e-Bayar JSON Lines.
    Melempar ValueError jika file tidak valid secara atomik.
    """
    records = []
    with open(file_path, encoding="utf-8") as f:
        lines = f.readlines()

    for line_num, line in enumerate(lines, start=1):
        line = line.strip()
        if not line:
            continue

        try:
            data = json.loads(line)
        except Exception as e:
            raise ValueError(f"Baris {line_num} bukan JSON valid: {e}")

        if not isinstance(data, dict):
            raise ValueError(f"Baris {line_num} harus berupa JSON object")

        required = [
            "ntpd",
            "kode_bayar",
            "nop",
            "tahun_pajak",
            "pokok",
            "potongan",
            "denda",
            "total_bayar",
            "dibayar_pada",
            "kanal",
        ]
        for field in required:
            if field not in data or data[field] is None:
                raise ValueError(f"Baris {line_num}: field '{field}' wajib ada")

            if not isinstance(data["ntpd"], str) or not data["ntpd"].strip():
                raise ValueError(f"Baris {line_num}: ntpd tidak valid")

            for num_field in ["pokok", "potongan", "denda", "total_bayar"]:
                if not isinstance(data[num_field], int):
                    raise ValueError(f"Baris {line_num}: field '{num_field}' harus integer")

                if data["total_bayar"] != data["pokok"] - data["potongan"] + data["denda"]:
                    raise ValueError(
                        f"Baris {line_num}: total_bayar ({data['total_bayar']}) != pokok ({data['pokok']}) - potongan ({data['potongan']}) + denda ({data['denda']})"
                    )

                nop_clean = clean_nop(data["nop"])
                kode_kecamatan = nop_clean[:7]
                dibayar_pada_dt = parse_iso_datetime(data["dibayar_pada"])
                tanggal_wib = get_wib_date_str(dibayar_pada_dt)
                target_bank = get_target_bank_file(dibayar_pada_dt)

                records.append(
                    {
                        "ntpd": data["ntpd"].strip(),
                        "kode_bayar": str(data["kode_bayar"]).strip(),
                        "nop": nop_clean,
                        "kode_kecamatan": kode_kecamatan,
                        "tahun_pajak": data["tahun_pajak"],
                        "kode_insentif": data.get("kode_insentif"),
                        "pokok": data["pokok"],
                        "potongan": data["potongan"],
                        "denda": data["denda"],
                        "total_bayar": data["total_bayar"],
                        "dibayar_pada": dibayar_pada_dt,
                        "tanggal_wib": tanggal_wib,
                        "target_bank_file": target_bank,
                    }
                )

                return records
