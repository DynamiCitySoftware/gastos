"""Constantes fijas del proyecto. Unico lugar con valores hardcodeados."""
from __future__ import annotations

from pathlib import Path

# Constante fija pedida. No es generica.
ROOT_DIR: Path = Path("/home/andres/martinez_rosas/servicios")

# Hardcodeado por año. Este spreadsheet contiene 12 hojas, una por mes.
# VALOR GENERICO: reemplazar por URL real del spreadsheet 2026.
# Que poner: la URL completa, formato real:
# "https://docs.google.com/spreadsheets/d/TU_ID_REAL_2026/edit"
URL_SHEET_SERVICIOS: str = "https://docs.google.com/spreadsheets/d/1fquCRGb7uGguPpcLHtF8Qddlxna35zx7badAHD5MVOc/edit"

# Hardcodeado por año. Cambiar manualmente cada enero junto con la URL.
ANIO: str = "2026"

ALLOWED_EXTS: frozenset[str] = frozenset({".jpg", ".jpeg", ".png", ".webp"})

TIMEZONE_STR: str = "America/Argentina/Buenos_Aires"
CREDENTIALS_ENV_VAR: str = "GOOGLE_APPLICATION_CREDENTIALS"

HEADERS: list[str] = ["nombre", "monto", "mes_emision", "mes_pago", "comprobante"]


def month_to_sheet_title(mes: int) -> str:
    """Convierte 1-12 a titulo de hoja '01'..'12'. Cambiar aqui si queres 'febrero'."""
    return f"{mes:02d}"