"""Capa de acceso a Google Sheets con Service Account + hoja por mes."""
from __future__ import annotations

import logging
import os

import gspread
from gspread.exceptions import GSpreadException, WorksheetNotFound

from .config import CREDENTIALS_ENV_VAR, HEADERS

logger = logging.getLogger(__name__)


class SheetsRepo:
    """Abre el spreadsheet anual y asegura la hoja del mes. No parsea filenames."""

    def __init__(self, sheet_url: str, sheet_title: str) -> None:
        """Autentica con Service Account y hace get-or-create de la hoja mensual."""
        creds_path = os.environ.get(CREDENTIALS_ENV_VAR, "")
        if not creds_path:
            raise RuntimeError(
                f"Falta variable de entorno {CREDENTIALS_ENV_VAR} "
                "con ruta al JSON de Service Account"
            )
        try:
            client = gspread.service_account(filename=creds_path)
            spreadsheet = client.open_by_url(sheet_url)
            try:
                self._worksheet = spreadsheet.worksheet(sheet_title)
                logger.info("Hoja existente: %s", sheet_title)
            except WorksheetNotFound:
                self._worksheet = spreadsheet.add_worksheet(
                    title=sheet_title, rows=1000, cols=5
                )
                self._worksheet.append_row(HEADERS, value_input_option="USER_ENTERED")
                logger.info("Hoja creada con header: %s", sheet_title)
        except (FileNotFoundError, GSpreadException, ValueError) as exc:
            raise RuntimeError(f"No se pudo abrir Sheets {sheet_url}: {exc}") from exc

        self._ensure_headers()

    def _ensure_headers(self) -> None:
        """Verifica fila 1 sea exactamente nombre,monto,mes_emision,mes_pago,comprobante."""
        try:
            first_row: list[str] = self._worksheet.row_values(1)
        except GSpreadException as exc:
            raise RuntimeError(f"Fallo lectura header: {exc}") from exc
        if first_row != HEADERS:
            logger.warning("Header inesperado %s, se esperaba %s", first_row, HEADERS)
            if not first_row:
                self._worksheet.append_row(HEADERS, value_input_option="USER_ENTERED")

    def get_existing_comprobantes(self) -> set[str]:
        """Lee columna E y retorna set de ids ya cargados. Omite header fila 1."""
        try:
            values: list[str] = self._worksheet.col_values(5)
        except GSpreadException as exc:
            raise RuntimeError(f"Fallo lectura columna E: {exc}") from exc
        existing = {v.strip() for v in values[1:] if v.strip()}
        logger.info("Existen %d comprobantes en hoja", len(existing))
        return existing

    def append_new(self, rows: list[list[str]]) -> None:
        """Inserta solo filas faltantes con un unico append_rows."""
        if not rows:
            logger.info("Nada nuevo para insertar, se omite append")
            return
        try:
            self._worksheet.append_rows(rows, value_input_option="USER_ENTERED")
        except GSpreadException as exc:
            raise RuntimeError(f"Fallo append_rows con {len(rows)} filas: {exc}") from exc
        logger.info("Insertadas %d filas nuevas", len(rows))