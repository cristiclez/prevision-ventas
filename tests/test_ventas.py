import math

import pandas as pd
import pytest

from ventas.consultas import MENSUAL, PARTICIPACION, consultar
from ventas.datos import CATEGORIAS, TIENDAS, generar
from ventas.limpieza import leer_fechas, leer_precio, limpiar
from ventas.prevision import comparar, variables


@pytest.fixture(scope="session")
def sucio():
    return generar()


@pytest.fixture(scope="session")
def limpio(sucio):
    return limpiar(sucio)


def test_precio():
    assert leer_precio("$45,50") == 45.5
    assert leer_precio(-3) == 3
    assert math.isnan(leer_precio("sin precio"))


def test_fechas():
    fechas = leer_fechas(pd.Series(["2023-02-01", "01/02/2023", "31/02/2023", "fecha_desconocida"]))
    assert fechas[0] == fechas[1] == pd.Timestamp("2023-02-01")
    assert fechas[2:].isna().all()


def test_limpieza_no_deja_errores(sucio, limpio):
    assert len(limpio) == 55130 < len(sucio)
    assert not limpio.isna().any().any()
    assert set(limpio["tienda"]) == set(TIENDAS)
    assert set(limpio["categoria"]) == set(CATEGORIAS)
    assert (limpio[["precio_unitario", "unidades_vendidas"]] > 0).all().all()


def test_sql_cuadra_con_las_ventas(limpio):
    total = limpio["ingresos"].sum()
    assert consultar(MENSUAL, limpio)["ingresos"].sum() == pytest.approx(total)
    assert consultar(PARTICIPACION, limpio)["porcentaje"].sum() == pytest.approx(100)


def test_cambiar_un_mes_no_altera_sus_propias_variables():
    serie = pd.Series(
        range(24), index=pd.date_range("2023-01-01", periods=24, freq="MS"), dtype=float
    )
    antes, _ = variables(serie)
    serie.iloc[-1] = 1e6
    despues, _ = variables(serie)
    pd.testing.assert_frame_equal(antes, despues)


def test_resultados_del_readme(limpio):
    errores, _ = comparar(consultar(MENSUAL, limpio))
    assert errores.loc["Deportes", "arbol"] == pytest.approx(2280.2, abs=1)
    assert errores.loc["Alimentacion", "regresion"] == pytest.approx(457.6, abs=1)
    assert (errores["mejora_%"] > 0).all()
