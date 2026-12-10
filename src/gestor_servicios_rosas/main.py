"""Entrypoint CLI. Unico lugar con datetime.now() y argparse --mes."""
from __future__ import annotations

import argparse
import logging
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from .config import (
    ANIO,
    CREDENTIALS_ENV_VAR,
    DRIVE_CLIENT_SECRETS,
    DRIVE_FOLDER_ID,
    DRIVE_TOKEN_PATH,
    ROOT_DIR,
    TIMEZONE_STR,
    URL_SHEET_SERVICIOS,
    comprobante_to_drive_name,
    month_to_sheet_title,
)
from .drive_repo import DriveRepo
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
    """Flujo: --mes -> scan -> diff Sheets -> upload Drive OAuth -> append con links."""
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

    creds_path = os.environ.get(CREDENTIALS_ENV_VAR, "")
    if not creds_path:
        raise RuntimeError(f"Falta variable {CREDENTIALS_ENV_VAR}")

    sheets = SheetsRepo(URL_SHEET_SERVICIOS, sheet_title)
    existing = sheets.get_existing_comprobantes()
    missing = filter_missing(scanned, existing)
    logger.info("Escaneados=%d existentes=%d faltantes=%d", len(scanned), len(existing), len(missing))
    if not missing:
        return 0

    drive = DriveRepo(DRIVE_CLIENT_SECRETS, DRIVE_TOKEN_PATH, DRIVE_FOLDER_ID)
    drive_map = drive.get_existing_name_to_id()

    rows: list[list[str]] = []
    for comp in missing:
        local_path = ROOT_DIR / comp.comprobante
        drive_name = comprobante_to_drive_name(comp.comprobante)
        file_id = drive_map.get(drive_name)
        if file_id is None:
            file_id = drive.upload_file(local_path, drive_name)
            drive_map[drive_name] = file_id
        else:
            logger.info("Reuso Drive existente %s id=%s", drive_name, file_id)
        url = DriveRepo.file_id_to_view_url(file_id)
        rows.append(comp.to_row_with_link(url))

    sheets.append_new(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())