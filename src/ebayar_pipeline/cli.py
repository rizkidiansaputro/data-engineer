import argparse
import logging
import sys
from pathlib import Path

import psycopg

from . import db, pipeline
from .config import ConfigError, database_url
from .parse_master import MasterTidakValid


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ebayar-pipeline")
    sub = parser.add_subparsers(dest="command", required=True)
    run_cmd = sub.add_parser("run", help="muat file input dan bangun ulang tabel output")
    run_cmd.add_argument("--input", required=True, type=Path, help="folder berisi ebayar/, bank/, master/")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    try:
        with db.connect(database_url()) as conn:
            jumlah = pipeline.run(conn, args.input)
    except (ConfigError, FileNotFoundError, MasterTidakValid, psycopg.Error) as e:
        print(f"ebayar-pipeline: gagal: {e}", file=sys.stderr)
        return 2
    print(f"dimuat {jumlah} file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
