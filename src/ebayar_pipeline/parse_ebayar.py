import json
import logging
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Pembayaran:
    ntpd: str
    kode_bayar: str
    nop: str
    tahun_pajak: int
    kode_insentif: str | None
    pokok: int
    potongan: int
    denda: int
    total_bayar: int
    dibayar_pada: datetime
    kanal: str

    @property
    def kode_kecamatan(self) -> str:
        return self.nop[:7]

    @property
    def tanggal_wib(self) -> date:
        # dibayar_pada dari e-Bayar sudah ditulis dalam WIB.
        return self.dibayar_pada.date()


def _parse_line(line: str) -> Pembayaran:
    obj = json.loads(line)
    return Pembayaran(
        ntpd=obj["ntpd"].strip(),
        kode_bayar=obj["kode_bayar"],
        nop=obj["nop"],
        tahun_pajak=obj["tahun_pajak"],
        kode_insentif=obj["kode_insentif"],
        pokok=obj["pokok"],
        potongan=obj["potongan"],
        denda=obj["denda"],
        total_bayar=obj["total_bayar"],
        dibayar_pada=datetime.fromisoformat(obj["dibayar_pada"]),
        kanal=obj["kanal"],
    )


def parse_ebayar(lines: Iterable[str]) -> list[Pembayaran]:
    rows = []
    for no, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            rows.append(_parse_line(line))
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            log.warning("baris %d dilewati: %s", no, e)
    return rows
