"""Genera ventas sintéticas y les añade ocho tipos de error a propósito."""

import numpy as np
import pandas as pd

TIENDAS = {
    f"Tienda_{i}": [f"Tienda_{i}", f"TIENDA_{i}", f"tienda {i}", f"Tienda{i}"] for i in range(1, 6)
}
CATEGORIAS = {
    "Electronica": ["Electronica", "ELECTRONICA", "electronica ", "Electrónica"],
    "Hogar": ["Hogar", "HOGAR", " hogar", "Hogar "],
    "Ropa": ["Ropa", "ropa", "ROPA "],
    "Deportes": ["Deportes", "deportes", " DEPORTES"],
    "Juguetes": ["Juguetes", "juguetes ", "JUGUETES"],
    "Alimentacion": ["Alimentacion", "alimentación", "ALIMENTACION "],
}
PRECIO_BASE = {
    "Electronica": 250,
    "Hogar": 60,
    "Ropa": 35,
    "Deportes": 45,
    "Juguetes": 25,
    "Alimentacion": 8,
}
PRODUCTOS_POR_CATEGORIA = 8


def generar(semilla: int = 42, inicio: str = "2023-01-01", fin: str = "2024-12-31") -> pd.DataFrame:
    """Devuelve las ventas ya ensuciadas. La misma semilla da siempre los mismos datos."""
    azar = np.random.RandomState(semilla)
    return _ensuciar(_ventas(azar, inicio, fin), azar)


def _ventas(azar: np.random.RandomState, inicio: str, fin: str) -> pd.DataFrame:
    productos = []
    for categoria in CATEGORIAS:
        for i in range(1, PRODUCTOS_POR_CATEGORIA + 1):
            sku = f"{categoria[:3].upper()}-{i:02d}"
            productos.append(([sku, f"{sku.lower()} ", f" {sku}"], categoria))

    filas = []
    for dia in pd.date_range(inicio, fin, freq="D"):
        estacional = 1 + 0.3 * np.sin(2 * np.pi * dia.month / 12)
        for variantes in TIENDAS.values():
            tienda = azar.choice(variantes)
            for _ in range(azar.poisson(15)):
                skus, categoria = productos[azar.randint(0, len(productos))]
                filas.append(
                    {
                        "fecha": dia.strftime("%Y-%m-%d"),
                        "tienda": tienda,
                        "producto_id": azar.choice(skus),
                        "categoria": azar.choice(CATEGORIAS[categoria]),
                        "precio_unitario": round(
                            PRECIO_BASE[categoria] * azar.uniform(0.8, 1.3), 2
                        ),
                        "unidades_vendidas": max(1, int(azar.poisson(3) * estacional)),
                    }
                )
    return pd.DataFrame(filas)


def _ensuciar(df: pd.DataFrame, azar: np.random.RandomState) -> pd.DataFrame:
    n = len(df)

    def elegir(cuantas: int):
        return azar.choice(df.index, size=cuantas, replace=False)

    df["unidades_vendidas"] = df["unidades_vendidas"].astype(float)
    # 1. Valores que faltan
    df.loc[elegir(int(n * 0.02)), "precio_unitario"] = np.nan
    df.loc[elegir(int(n * 0.015)), "unidades_vendidas"] = np.nan
    # 2. Precios con el signo cambiado
    df.loc[elegir(200), "precio_unitario"] *= -1
    # 3. Precios escritos como texto: "$45,50"
    df["precio_unitario"] = df["precio_unitario"].astype(object)
    for i in elegir(300):
        if pd.notnull(valor := df.at[i, "precio_unitario"]):
            df.at[i, "precio_unitario"] = f"${abs(valor):.2f}".replace(".", ",")
    # 4. Unidades multiplicadas por 100 al teclear
    df.loc[elegir(50), "unidades_vendidas"] *= 100
    # 5. Unidades negativas
    i = elegir(80)
    df.loc[i, "unidades_vendidas"] = -df.loc[i, "unidades_vendidas"].abs()
    # 6. Filas repetidas
    df = pd.concat([df, df.sample(500, random_state=1)], ignore_index=True)
    # 7. Fechas en otro formato
    i = elegir(150)
    df.loc[i, "fecha"] = pd.to_datetime(df.loc[i, "fecha"]).dt.strftime("%d/%m/%Y")
    # 8. Fechas imposibles
    df.loc[elegir(25), "fecha"] = "31/02/2023"
    df.loc[elegir(15), "fecha"] = "fecha_desconocida"
    return df
