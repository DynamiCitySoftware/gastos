"""Entrypoint CLI. Unico lugar con datetime.now() y argparse --mes."""
from __future__ import annotations

import argparse
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from .config import (
    ANIO,
    ROOT_DIR,
    TIMEZONE_STR,
    URL_SHEET_SERVICIOS,
    month_to_sheet_title,
)
from .scanner import scan_month
from .service import filter_missing
from .sheets_repo import SheetsRepo

logger = logging.getLogger(__name__)


def get_mes_pago_now() -> str:
    """Retorna YYYY-MM con datetime.now(tz=America/Argentina/Buenos_Aires)."""
    now = datetime.now(ZoneInfo(TIMEZONE_STR))
    return now.strftime("%Y-%m")


def parse_args() -> int:
    """Parsea --mes 1-12. Retorna int validado."""
    parser = argparse.ArgumentParser(description="Carga comprobantes del mes a Sheets")
    parser.add_argument("--mes", type=int, required=True, help="Numero de mes 1-12")
    args = parser.parse_args()
    mes: int = args.mes
    if not 1 <= mes <= 12:
        parser.error("--mes debe estar entre 1 y 12")
    return mes


def main() -> int:
    """Flujo: --mes -> scan_month(ANIO/MM) -> get-or-create hoja -> diff -> append."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    mes_num = parse_args()
    mes_str = f"{mes_num:02d}"
    sheet_title = month_to_sheet_title(mes_num)
    mes_pago = get_mes_pago_now()

    logger.info("Inicio anio=%s mes=%s hoja=%s mes_pago=%s", ANIO, mes_str, sheet_title, mes_pago)

    scanned = scan_month(ROOT_DIR, ANIO, mes_str, mes_pago)
    if not scanned:
        logger.info("Sin archivos validos en %s/%s, nada para hacer", ANIO, mes_str)
        return 0

    repo = SheetsRepo(URL_SHEET_SERVICIOS, sheet_title)
    existing = repo.get_existing_comprobantes()
    missing = filter_missing(scanned, existing)
    logger.info("Escaneados=%d existentes=%d faltantes=%d", len(scanned), len(existing), len(missing))

    repo.append_new([c.to_row() for c in missing])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())