"""Modelo tipado de una fila A-E."""
from __future__ import annotations

from decimal import Decimal
from pydantic import BaseModel, Field


class Comprobante(BaseModel):
    """Fila validada lista para Sheets A-E."""

    nombre: str = Field(min_length=1, description="Parte antes del _ en filename")
    monto: Decimal = Field(gt=0, description="Parte despues del _ validada como numero")
    mes_emision: str = Field(
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$",
        description="YYYY-MM desde carpetas",
    )
    mes_pago: str = Field(
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$",
        description="YYYY-MM de datetime.now()",
    )
    comprobante: str = Field(
        min_length=1, description="Ruta relativa YYYY/MM/archivo"
    )

    def to_row(self) -> list[str]:
        """Convierte a fila A-E en orden: nombre, monto, mes_emision, mes_pago, comprobante."""
        return [
            self.nombre,
            str(self.monto),
            self.mes_emision,
            self.mes_pago,
            self.comprobante,
        ]

    def to_row_with_link(self, file_url: str) -> list[str]:
        """Misma fila A-E pero E es fórmula HYPERLINK con texto visible = comprobante."""
        safe_url = file_url.replace('"', "")
        display = self.comprobante.replace('"', "")
        formula = f'=HYPERLINK("{safe_url}";"{display}")'
        return [
            self.nombre,
            str(self.monto),
            self.mes_emision,
            self.mes_pago,
            formula,
        ]