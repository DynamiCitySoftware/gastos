"""Escaneo de disco con pathlib. Solo el mes pedido por CLI."""
from __future__ import annotations

import logging
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

from pydantic import ValidationError

from .config import ALLOWED_EXTS
from .models import Comprobante

logger = logging.getLogger(__name__)

_YEAR_RE = re.compile(r"^\d{4}$")
_MONTH_RE = re.compile(r"^(0[1-9]|1[0-2])$")


def parse_filename_to_comprobante(
    path: Path, root: Path, mes_pago: str
) -> Comprobante | None:
    """Parsea <nombre>_<monto>.<ext> + deduce mes_emision de padres.

    Retorna None y loggea warning si es invalido, sin lanzar excepcion.
    """
    try:
        rel = path.relative_to(root)
    except ValueError:
        logger.warning("Archivo fuera de root %s: %s", root, path)
        return None

    if len(rel.parts) != 3:
        logger.warning("Profundidad invalida, se esperaba YYYY/MM/archivo: %s", rel)
        return None

    year_str, month_str, _filename = rel.parts
    if not _YEAR_RE.fullmatch(year_str) or not _MONTH_RE.fullmatch(month_str):
        logger.warning("Carpetas padre mal formateadas en: %s", rel)
        return None

    mes_emision = f"{year_str}-{month_str}"
    stem = path.stem

    if "_" not in stem:
        logger.warning("Filename sin _: %s", rel)
        return None

    # rsplit: el monto es lo ultimo, permite nombres con _ previos.
    nombre_part, monto_part = stem.rsplit("_", 1)
    nombre = nombre_part.replace("-", " ").strip().lower()
    if not nombre:
        logger.warning("Nombre vacio en: %s", rel)
        return None

    try:
        monto = Decimal(monto_part)
    except InvalidOperation:
        logger.warning("Monto no numerico '%s' en: %s", monto_part, rel)
        return None

    comprobante = rel.as_posix()

    try:
        return Comprobante(
            nombre=nombre,
            monto=monto,
            mes_emision=mes_emision,
            mes_pago=mes_pago,
            comprobante=comprobante,
        )
    except ValidationError as exc:
        logger.warning("Validacion fallo para %s: %s", rel, exc)
        return None


def scan_month(root: Path, anio: str, mes: str, mes_pago: str) -> list[Comprobante]:
    """Escanea solo root/<anio>/<mes>/, acumula validos, loggea warnings sin frenar."""
    month_dir = root / anio / mes
    if not month_dir.is_dir():
        logger.warning("No existe carpeta del mes: %s", month_dir)
        return []

    resultados: list[Comprobante] = []
    for file_path in sorted(month_dir.iterdir()):
        if not file_path.is_file():
            continue
        if file_path.name.startswith("."):
            logger.warning("Ignorado archivo oculto: %s", file_path)
            continue
        if file_path.suffix.lower() not in ALLOWED_EXTS:
            logger.warning("Extension no permitida %s: %s", file_path.suffix, file_path)
            continue
        parsed = parse_filename_to_comprobante(file_path, root, mes_pago)
        if parsed is not None:
            resultados.append(parsed)

    logger.info("Escaneo %s/%s: %d validos", anio, mes, len(resultados))
    return resultados