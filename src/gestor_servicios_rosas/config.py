"""Constantes fijas del proyecto. Unico lugar con valores hardcodeados."""
from __future__ import annotations

from pathlib import Path

# Ruta real actualizada por vos. No es valor genérico.
ROOT_DIR: Path = Path("/home/andres/martinez_rosas/servicios")

# Tu URL real 2026. No es valor genérico.
URL_SHEET_SERVICIOS: str = "https://docs.google.com/spreadsheets/d/1fquCRGb7uGguPpcLHtF8Qddlxna35zx7badAHD5MVOc/edit"

# Valor fijo por año.
ANIO: str = "2026"

# VALOR GENÉRICO: reemplazar por el ID real de tu carpeta Drive del Paso 1.
# Qué poner acá: solo el ID, no la URL completa.
# Ejemplo formato real: "1aBcDeFgHiJkLmNoPqRsTuVwXyZ123456"
DRIVE_FOLDER_ID: str = "1EBUNVt_fTaJZefTkofHyCosn7K9xr1a4"

ALLOWED_EXTS: frozenset[str] = frozenset({".jpg", ".jpeg", ".png", ".webp", ".pdf"})

TIMEZONE_STR: str = "America/Argentina/Buenos_Aires"
CREDENTIALS_ENV_VAR: str = "GOOGLE_APPLICATION_CREDENTIALS"

HEADERS: list[str] = ["nombre", "monto", "mes_emision", "mes_pago", "comprobante"]


def month_to_sheet_title(mes: int) -> str:
    """Convierte 1-12 a titulo de hoja '01'..'12'. Cambiar aqui si queres 'febrero'."""
    return f"{mes:02d}"


def comprobante_to_drive_name(comprobante: str) -> str:
    """Convierte '2026/12/gas_7666.pdf' a '2026_12_gas_7666.pdf' para evitar choques en Drive plano."""
    return comprobante.replace("/", "_")