"""Prevé el mes siguiente de cada categoría y compara con repetir el último mes."""

import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

MESES_PRUEBA = 6


def regresion():
    """Regresión con penalización.

    Hay 14 variables y entre 14 y 19 meses para aprender. Sin penalización, el
    resultado depende de la versión de la librería. Se usa el valor por defecto.
    """
    return make_pipeline(StandardScaler(), Ridge())


def variables(serie: pd.Series) -> tuple[pd.DataFrame, pd.Series]:
    """Todo lo que entra al modelo se conoce antes del mes que se quiere prever."""
    anterior = serie.shift(1)
    x = pd.DataFrame(
        {"t": range(len(serie)), "mes_anterior": anterior, "media_3": anterior.rolling(3).mean()},
        index=serie.index,
    )
    meses = pd.get_dummies(serie.index.month, prefix="mes", drop_first=True).set_index(serie.index)
    x = pd.concat([x, meses], axis=1).dropna()
    return x, serie.loc[x.index]


def prever(serie: pd.Series) -> pd.DataFrame:
    """Repite seis veces: entrenar con los meses pasados y prever el siguiente."""
    x, y = variables(serie)
    filas = []
    for i in range(len(y) - MESES_PRUEBA, len(y)):
        pasado, objetivo = (x.iloc[:i], y.iloc[:i]), x.iloc[[i]]
        filas.append(
            {
                "mes": y.index[i],
                "real": y.iloc[i],
                "ultimo_mes": y.iloc[i - 1],
                "regresion": regresion().fit(*pasado).predict(objetivo)[0],
                "arbol": DecisionTreeRegressor(max_depth=3, random_state=42)
                .fit(*pasado)
                .predict(objetivo)[0],
            }
        )
    return pd.DataFrame(filas)


def comparar(mensual: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve el error medio absoluto por categoría y todas las previsiones."""
    previsiones = pd.concat(
        prever(grupo.set_index("mes")["ingresos"]).assign(categoria=categoria)
        for categoria, grupo in mensual.groupby("categoria")
    )
    metodos = ["ultimo_mes", "regresion", "arbol"]
    errores = previsiones[metodos].sub(previsiones["real"], axis=0).abs()
    tabla = errores.groupby(previsiones["categoria"]).mean()
    mejor = tabla[["regresion", "arbol"]].min(axis=1)
    tabla["mejora_%"] = 100 * (1 - mejor / tabla["ultimo_mes"])
    return tabla.sort_values("mejora_%", ascending=False), previsiones
