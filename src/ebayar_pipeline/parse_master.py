import csv
import io
from dataclasses import dataclass

COLUMNS = ["kode_provinsi", "kode_kabupaten", "kode_kecamatan", "nama_kecamatan"]
_LENGTHS = {"kode_provinsi": 2, "kode_kabupaten": 2, "kode_kecamatan": 3}


class MasterTidakValid(Exception):
    pass


@dataclass(frozen=True)
class Kecamatan:
    kode_provinsi: str
    kode_kabupaten: str
    kode_kecamatan: str
    nama_kecamatan: str


def parse_kecamatan(text: str) -> list[Kecamatan]:
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    if reader.fieldnames != COLUMNS:
        raise MasterTidakValid(f"kolom master kecamatan harus {','.join(COLUMNS)}")
    rows = []
    for no, rec in enumerate(reader, 2):
        for col, length in _LENGTHS.items():
            value = (rec[col] or "").strip()
            if len(value) != length or not value.isdigit():
                raise MasterTidakValid(f"baris {no}: {col} harus {length} digit")
        rows.append(Kecamatan(*(rec[c].strip() for c in COLUMNS)))
    return rows
