"""Constantes fijas del proyecto. Unico lugar con valores hardcodeados."""
from __future__ import annotations

from pathlib import Path

# Ruta real actualizada por vos. No es valor genérico.
ROOT_DIR: Path = Path("/home/andres/martinez_rosas/servicios")

# Tu URL real 2026. No es valor genérico.
URL_SHEET_SERVICIOS: str = "https://docs.google.com/spreadsheets/d/1RDqG0QCoHLQ4nHqwytlamtg6Y4DT9iIyZ5Lcrug122k/edit"

# Valor fijo por año.
ANIO: str = "2026"

# ID real que ya corregiste. Solo ID, sin URL.
DRIVE_FOLDER_ID: str = "1Lgf8t5nFbqT_kONZXh4vGMbTAl7bRmVu"

# Ruta real del client_secret OAuth que creaste en Paso 1. No es valor genérico.
DRIVE_CLIENT_SECRETS: str = "/home/andres/Programacion/secret/client_secret_834595987815-s36t4nb3lolmt6epie0cq46qvd01g4iq.apps.googleusercontent.com.json"

# Ruta real donde se guardará el token de usuario tras autorizar una vez.
DRIVE_TOKEN_PATH: str = "/home/andres/Programacion/secret/drive-token.json"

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