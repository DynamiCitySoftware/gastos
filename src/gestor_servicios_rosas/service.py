"""Logica idempotente pura, sin I/O."""
from __future__ import annotations

from .models import Comprobante


def filter_missing(
    scanned: list[Comprobante], existing: set[str]
) -> list[Comprobante]:
    """Idempotencia: retorna solo aquellos cuyo comprobante no esta en existing."""
    return [c for c in scanned if c.comprobante not in existing]