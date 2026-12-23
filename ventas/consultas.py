"""Consultas SQL sobre las ventas limpias, con DuckDB."""

import duckdb
import pandas as pd

MENSUAL = """
SELECT date_trunc('month', fecha) AS mes, categoria, SUM(ingresos) AS ingresos
FROM ventas
GROUP BY 1, 2
ORDER BY 2, 1
"""

PARTICIPACION = """
SELECT categoria,
       SUM(ingresos) AS ingresos,
       100.0 * SUM(ingresos) / SUM(SUM(ingresos)) OVER () AS porcentaje
FROM ventas
GROUP BY 1
ORDER BY 2 DESC
"""

RANKING = """
SELECT producto_id, categoria, SUM(ingresos) AS ingresos,
       RANK() OVER (ORDER BY SUM(ingresos) DESC) AS puesto
FROM ventas
GROUP BY 1, 2
ORDER BY puesto
LIMIT 10
"""


def consultar(sql: str, ventas: pd.DataFrame) -> pd.DataFrame:
    with duckdb.connect() as con:
        con.register("ventas", ventas)
        return con.execute(sql).df()
