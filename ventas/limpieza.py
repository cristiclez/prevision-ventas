"""Corrige los errores de las ventas, un paso cada vez."""

import numpy as np
import pandas as pd

from .datos import CATEGORIAS, TIENDAS


def _clave(texto: str) -> str:
    return texto.strip().lower().replace(" ", "_")


def _mapa(variantes: dict[str, list[str]]) -> dict[str, str]:
    return {_clave(v): bueno for bueno, lista in variantes.items() for v in lista}


def leer_precio(valor) -> float:
    """Convierte "$45,50" en 45.5. Lo que no se entiende queda como dato que falta."""
    if isinstance(valor, str):
        valor = valor.replace("$", "").replace(",", ".")
    try:
        return abs(float(valor))
    except (TypeError, ValueError):
        return np.nan


def leer_fechas(fechas: pd.Series) -> pd.Series:
    """Acepta AAAA-MM-DD y DD/MM/AAAA. Una fecha imposible queda como dato que falta."""
    iso = pd.to_datetime(fechas, format="%Y-%m-%d", errors="coerce")
    return iso.fillna(pd.to_datetime(fechas, format="%d/%m/%Y", errors="coerce"))


def limpiar(sucio: pd.DataFrame) -> pd.DataFrame:
    df = sucio.drop_duplicates().copy()
    df["tienda"] = df["tienda"].map(_clave).map(_mapa(TIENDAS))
    df["categoria"] = df["categoria"].map(_clave).map(_mapa(CATEGORIAS))
    df["producto_id"] = df["producto_id"].str.strip().str.upper()
    df["precio_unitario"] = df["precio_unitario"].map(leer_precio).astype(float)
    df["fecha"] = leer_fechas(df["fecha"])

    # Los extremos se acotan en lugar de borrarse, para no perder la venta.
    unidades = df["unidades_vendidas"].abs()
    df["unidades_vendidas"] = unidades.clip(upper=unidades.quantile(0.99))

    # Mediana de cada categoría: un precio de electrónica no sirve para alimentación.
    for columna in ("precio_unitario", "unidades_vendidas"):
        mediana = df.groupby("categoria")[columna].transform("median")
        df[columna] = df[columna].fillna(mediana)

    df["ingresos"] = df["precio_unitario"] * df["unidades_vendidas"]
    return df.dropna().reset_index(drop=True)
